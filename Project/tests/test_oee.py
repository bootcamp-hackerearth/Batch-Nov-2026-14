
import pytest

from Project.src.services.oee_service import OEEService


def test_oee_calculation():
    result = OEEService().calculate_oee(
        planned_production_time=480,
        run_time=400,
        total_count=800,
        good_count=760,
        ideal_cycle_time=30
    )

    assert result["availability"] == pytest.approx(83.33, abs=0.01)
    assert result["performance"] == pytest.approx(100.0)
    assert result["quality"] == pytest.approx(95.0)
    assert result["oee"] == pytest.approx(79.17, abs=0.01)


def test_zero_run_time():
    result = OEEService().calculate_oee(
        480, 0, 800, 760, 30
    )

    assert result["performance"] == 0
    assert result["oee"] == 0


def test_invalid_good_count():
    with pytest.raises(ValueError):
        OEEService().calculate_oee(
            480, 400, 100, 110, 30
        )


def test_invalid_planned_time():
    with pytest.raises(ValueError):
        OEEService().calculate_oee(
            0, 400, 100, 90, 30
        )

from datetime import datetime, timedelta
from Project.src.models.machine_reading import MachineReading
from Project.src.services.oee_service import OEEService


def create_shift_readings(machine_id="M001"):
    """Create one-minute readings throughout Shift A."""
    readings = []
    start = datetime(2026, 12, 3, 6, 0)

    for minute in range(480):
        timestamp = start + timedelta(minutes=minute)

        reading = MachineReading(
            machine_id=machine_id,
            state="RUN",
            part_count=minute,
            timestamp=timestamp,
            good_count=minute
        )

        readings.append(reading)

    return readings


def test_oee_from_running_machine_readings():
    service = OEEService()
    readings = create_shift_readings()

    result = service.calculate_oee_from_readings(
        readings=readings,
        machine_id="M001",
        timestamp=datetime(2026, 12, 3, 10, 0),
        ideal_cycle_time=60
    )

    assert result["shift"] == "A"
    assert result["planned_production_time"] == 480
    assert result["major_stop_minutes"] == 0
    assert result["data_gap_minutes"] == 0
    assert result["availability"] == 100


def test_ust_t01_acceptance_oee_is_75_6_percent():
    service = OEEService()
    start = datetime(2026, 12, 3, 6, 0)
    readings = [
        MachineReading(
            machine_id="M001",
            state="RUN",
            part_count=round(index * 1000 / 47),
            good_count=round(index * 840 / 47),
            timestamp=start + timedelta(minutes=index * 10)
        )
        for index in range(48)
    ]

    result = service.calculate_oee_from_readings(
        readings=readings,
        machine_id="M001",
        timestamp=readings[-1].timestamp,
        ideal_cycle_time=25.92
    )

    assert result["oee"] == pytest.approx(75.6)


def test_oee_from_machine_with_major_stop():
    service = OEEService()
    readings = create_shift_readings()

    # Simulate a five-minute stop.
    stop_start = datetime(2026, 12, 3, 10, 0)
    stop_end = datetime(2026, 12, 3, 10, 5)

    for reading in readings:
        if stop_start <= reading.timestamp < stop_end:
            reading.state = "STOP"

    result = service.calculate_oee_from_readings(
        readings=readings,
        machine_id="M001",
        timestamp=datetime(2026, 12, 3, 10, 0),
        ideal_cycle_time=60
    )

    assert result["major_stop_minutes"] == 5
    assert result["run_time"] == 475
    assert result["availability"] == (475 / 480) * 100


def test_oee_excludes_data_gaps():
    service = OEEService()
    readings = create_shift_readings()

    # Remove ten consecutive readings to create an eleven-minute interval.
    readings = [
        reading for reading in readings
        if not (
            datetime(2026, 12, 3, 6, 1)
            <= reading.timestamp
            <= datetime(2026, 12, 3, 6, 10)
        )
    ]

    result = service.calculate_oee_from_readings(
        readings=readings,
        machine_id="M001",
        timestamp=datetime(2026, 12, 3, 10, 0),
        ideal_cycle_time=60
    )

    assert result["data_gap_minutes"] == 11
    assert result["planned_production_time"] == 469


def test_shift_c_window_crosses_midnight():
    window = OEEService().get_shift_window(datetime(2026, 12, 4, 2, 0))

    assert window["shift"] == "C"
    assert window["start"] == datetime(2026, 12, 3, 22, 0)
    assert window["end"] == datetime(2026, 12, 4, 6, 0)


def test_shift_c_accepts_missing_boundary_readings():
    service = OEEService()
    start = datetime(2026, 12, 3, 22, 5)
    readings = [
        MachineReading(
            machine_id="M001",
            state="RUN",
            part_count=index,
            timestamp=start + timedelta(minutes=10 * index),
            good_count=index
        )
        for index in range(48)
    ]

    result = service.calculate_oee_from_readings(
        readings=readings,
        machine_id="M001",
        timestamp=datetime(2026, 12, 4, 5, 55),
        ideal_cycle_time=60
    )

    assert result["shift"] == "C"
    assert result["total_count"] == 47
    assert result["data_gap_minutes"] == 0


def test_oee_detects_counter_reset():
    service = OEEService()
    readings = create_shift_readings()

    # Simulate the total counter resetting at minute 120.
    for minute, reading in enumerate(readings):
        if minute >= 120:
            reading.part_count = minute - 115

    result = service.calculate_oee_from_readings(
        readings=readings,
        machine_id="M001",
        timestamp=datetime(2026, 12, 3, 10, 0),
        ideal_cycle_time=60
    )

    assert result["total_count"] == 483
    assert len(result["reset_events"]) == 1
    assert result["reset_events"][0].event == "counter_reset"
    assert result["reset_events"][0].machine_id == "M001"
