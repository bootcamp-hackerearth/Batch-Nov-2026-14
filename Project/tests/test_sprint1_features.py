from datetime import datetime, timedelta

import pytest

from src.main import (
    _classify_stop,
    _collect_machine_data,
    _display_demo_shift,
    _display_data_gaps,
    _display_dashboard,
    _display_stops
)
from src.models.machine_reading import MachineReading
from src.services.data_service import DataService
from src.services.machine_service import MachineService
from src.services.oee_service import OEEService
from src.services.simulator_service import SimulatorService
from src.services.stop_service import StopService


def make_reading(state, second, machine_id="M001"):
    return MachineReading(
        machine_id=machine_id,
        state=state,
        part_count=second,
        timestamp=datetime(2026, 12, 3, 10, 0) + timedelta(seconds=second),
        good_count=second
    )


def test_simulator_collects_states_counts_and_good_counts(monkeypatch):
    from src.services.machine_service import MachineService

    monkeypatch.setattr("src.services.simulator_service.time.sleep", lambda _: None)
    machines = MachineService()
    machine_id = machines.register_machine(
        "Cutting Machine",
        ideal_cycle_s=1
    )
    machines.start_machine(machine_id)

    readings = SimulatorService(machines).collect_readings(2)

    assert len(readings) == 2
    assert [reading.state for reading in readings] == ["RUN", "RUN"]
    assert readings[-1].part_count == 2
    assert readings[-1].good_count == 2


def test_simulator_records_each_machine_state(monkeypatch):
    from src.services.machine_service import MachineService

    monkeypatch.setattr("src.services.simulator_service.time.sleep", lambda _: None)
    machines = MachineService()
    running_id = machines.register_machine(
        "Running Machine",
        ideal_cycle_s=1
    )
    stopped_id = machines.register_machine("Stopped Machine")
    machines.start_machine(running_id)
    machines.start_machine(stopped_id)
    machines.stop_machine(stopped_id)

    readings = SimulatorService(machines).collect_readings(2)

    assert [reading.state for reading in readings if reading.machine_id == running_id] == [
        "RUN",
        "RUN"
    ]
    assert [reading.state for reading in readings if reading.machine_id == stopped_id] == [
        "STOP",
        "STOP"
    ]
    assert all(
        reading.part_count == 0
        for reading in readings
        if reading.machine_id == stopped_id
    )


def test_full_shift_collection_is_saved(monkeypatch):
    now = datetime(2026, 12, 3, 6, 0)
    monkeypatch.setattr("src.main.plant_now", lambda: now)

    class FakeSimulator:
        integrity_alerts = []

        def collect_readings(self, duration_seconds):
            self.duration_seconds = duration_seconds
            return ["reading"]

    class FakeDataService:
        def save_readings(self, readings):
            self.saved_readings = readings

    simulator = FakeSimulator()
    data_service = FakeDataService()
    collected_readings = []
    oee_service = OEEService()
    monkeypatch.setattr(
        oee_service,
        "get_shift_window",
        lambda timestamp: {
            "start": now,
            "end": now + timedelta(hours=8)
        }
    )

    _collect_machine_data(
        simulator,
        collected_readings,
        data_service,
        oee_service
    )

    assert simulator.duration_seconds == 8 * 60 * 60
    assert collected_readings == ["reading"]
    assert data_service.saved_readings == ["reading"]


def test_full_shift_simulation_produces_expected_oee(monkeypatch, capsys):
    from src.services.machine_service import MachineService

    start = datetime(2026, 12, 3, 6, 0)
    sample_seconds = iter(range(8 * 60 * 60))
    monkeypatch.setattr(
        "src.services.simulator_service.plant_now",
        lambda: start + timedelta(seconds=next(sample_seconds))
    )
    monkeypatch.setattr("src.services.simulator_service.time.sleep", lambda _: None)

    machines = MachineService()
    machine_id = machines.register_machine(
        "Cutting Machine",
        ideal_cycle_s=60
    )
    machines.start_machine(machine_id)
    readings = SimulatorService(machines).collect_readings(8 * 60 * 60)
    capsys.readouterr()

    result = OEEService().calculate_oee_from_readings(
        readings=readings,
        machine_id=machine_id,
        timestamp=readings[-1].timestamp,
        ideal_cycle_time=60
    )

    assert result["total_count"] == 480
    assert result["good_count"] == 432
    assert result["performance"] == pytest.approx(100)
    assert result["quality"] == pytest.approx(90)
    assert result["oee"] == pytest.approx(90)


def test_demo_shift_is_instant_and_does_not_change_machine_state(
    monkeypatch,
    capsys
):
    from src.services.machine_service import MachineService

    start = datetime(2026, 12, 3, 6, 0)
    monkeypatch.setattr("src.main.plant_now", lambda: start)
    monkeypatch.setattr(
        "src.services.simulator_service.time.sleep",
        lambda _: pytest.fail("Demo collection must not sleep")
    )
    machines = MachineService()
    machine_id = machines.register_machine(
        "Presentation Machine",
        ideal_cycle_s=60
    )
    initial_status = machines.machines[machine_id].status

    _display_demo_shift(machines, OEEService())
    output = capsys.readouterr().out

    assert "DEMO SHIFT OEE" in output
    assert "machines assumed RUN; not saved" in output
    assert "Performance: 100.00%" in output
    assert "Oee: 90.00%" in output
    assert machines.machines[machine_id].status == initial_status


def test_simulator_records_integrity_alert_when_sampling_slips(monkeypatch):
    from src.services.machine_service import MachineService

    times = iter((0.0, 0.0, 0.0, 3.0, 3.0))
    monkeypatch.setattr(
        "src.services.simulator_service.time.monotonic",
        lambda: next(times)
    )
    monkeypatch.setattr("src.services.simulator_service.time.sleep", lambda _: None)
    simulator = SimulatorService(MachineService())

    simulator.collect_readings(2)

    assert len(simulator.integrity_alerts) == 1
    assert simulator.integrity_alerts[0].event == "sampling_slip"


def test_stop_classification_requires_category_and_is_within_deadline():
    service = StopService()
    end_time = datetime(2026, 12, 3, 10, 5)
    stop = {
        "type": "MAJOR",
        "end_time": end_time,
        "duration_seconds": 300,
        "category": None
    }

    result = service.classify_stop(
        stop,
        "equipment",
        "MOTOR-FAULT",
        "operator-1",
        end_time + timedelta(minutes=15)
    )

    assert result["category"] == "equipment"
    assert result["reason_code"] == "MOTOR-FAULT"
    assert result["classified_by"] == "operator-1"


@pytest.mark.parametrize(
    "stop, category, classified_at, message",
    [
        (
            {
                "type": "MINOR",
                "end_time": datetime(2026, 12, 3, 10, 5),
                "duration_seconds": 120
            },
            "equipment",
            datetime(2026, 12, 3, 10, 6),
            "Minor stops"
        ),
        (
            {
                "type": "MAJOR",
                "end_time": datetime(2026, 12, 3, 10, 5),
                "duration_seconds": 300
            },
            "unknown",
            datetime(2026, 12, 3, 10, 6),
            "Invalid stop category"
        ),
        (
            {
                "type": "MAJOR",
                "end_time": datetime(2026, 12, 3, 10, 5),
                "duration_seconds": 300
            },
            "equipment",
            datetime(2026, 12, 3, 10, 21),
            "deadline"
        )
    ]
)
def test_invalid_stop_classification_is_rejected(
    stop,
    category,
    classified_at,
    message
):
    with pytest.raises(ValueError, match=message):
        StopService().classify_stop(
            stop,
            category,
            "REASON",
            "operator-1",
            classified_at
        )


def test_data_gap_over_alert_threshold_is_reported():
    threshold = OEEService.MAX_READING_INTERVAL_SECONDS
    readings = [
        make_reading("RUN", 0),
        make_reading("RUN", threshold + 1)
    ]

    gaps = OEEService().detect_data_gaps(readings)

    assert len(gaps) == 1
    assert gaps[0]["duration_seconds"] == threshold + 1
    assert gaps[0]["status"] == "unknown"


def test_gap_at_alert_threshold_is_not_reported():
    threshold = OEEService.MAX_READING_INTERVAL_SECONDS
    readings = [
        make_reading("RUN", 0),
        make_reading("RUN", threshold)
    ]

    assert OEEService().detect_data_gaps(readings) == []


def test_cli_gap_report_labels_alert_and_persists_event(tmp_path, capsys):
    threshold = OEEService.MAX_READING_INTERVAL_SECONDS
    readings = [
        make_reading("RUN", 0),
        make_reading("RUN", threshold + 1)
    ]
    data_service = DataService()
    data_service.events_path = tmp_path / "machine_events.json"

    _display_data_gaps(readings, OEEService(), data_service)

    assert "ALERT | M001" in capsys.readouterr().out
    assert data_service.load_events()[0].event == "data_gap"


def test_dashboard_displays_production_counts_per_machine(capsys):
    machine_service = MachineService()
    machine_service.register_machine("Cutting Machine")
    readings = [
        MachineReading("M001", "RUN", 0, datetime(2026, 12, 3, 6, 0), 0),
        MachineReading("M001", "RUN", 10, datetime(2026, 12, 3, 6, 1), 8)
    ]

    _display_dashboard(
        machine_service,
        readings,
        OEEService(),
        StopService(),
        {}
    )

    assert "Output: 10 total, 8 good" in capsys.readouterr().out


def test_gap_limited_stop_is_not_displayed_or_classified_as_closed(
    tmp_path,
    capsys
):
    stop_service = StopService()
    readings = [
        make_reading("STOP", 0),
        make_reading("STOP", 600),
        make_reading(
            "RUN",
            600 + stop_service.MAX_READING_INTERVAL_SECONDS + 1
        )
    ]

    _display_stops(readings, stop_service, {})
    _classify_stop(
        readings,
        stop_service,
        DataService(),
        {}
    )

    output = capsys.readouterr().out
    assert "gap-limited" in output
    assert "No completed, unclassified major stops" in output


def test_stop_time_pareto_sorts_categories_and_ignores_old_or_unclassified():
    service = StopService()
    since = datetime(2026, 12, 1)
    stops = [
        {
            "end_time": datetime(2026, 12, 2),
            "category": "equipment",
            "duration_seconds": 300
        },
        {
            "end_time": datetime(2026, 12, 3),
            "category": "material",
            "duration_seconds": 600
        },
        {
            "end_time": datetime(2026, 11, 30),
            "category": "equipment",
            "duration_seconds": 900
        },
        {
            "end_time": datetime(2026, 12, 3),
            "category": None,
            "duration_seconds": 120
        }
    ]

    assert service.calculate_pareto(stops, since) == {
        "material": 600,
        "equipment": 300
    }
