
import pytest
from datetime import datetime, timedelta

from Project.src.services.oee_service import OEEService
from Project.src.services.stop_service import StopService
from Project.src.models.machine_reading import MachineReading


# Existing OEE tests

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


# Stop service test helper

def create_reading(machine_id, state, seconds):
    return MachineReading(
        machine_id=machine_id,
        state=state,
        part_count=0,
        timestamp=datetime(2026, 12, 3, 10, 0) + timedelta(seconds=seconds)
    )


# Stop service tests

def test_minor_stop():
    readings = [
        create_reading("M001", "STOP", 0),
        create_reading("M001", "RUN", 120)
    ]

    stops = StopService().calculate_downtime(readings)

    assert len(stops) == 1
    assert stops[0]["type"] == "MINOR"
    assert stops[0]["duration_seconds"] == 120


def test_major_stop():
    readings = [
        create_reading("M001", "STOP", 0),
        create_reading("M001", "RUN", 400)
    ]

    stops = StopService().calculate_downtime(readings)

    assert len(stops) == 1
    assert stops[0]["type"] == "MAJOR"
    assert stops[0]["duration_seconds"] == 400


def test_planned_stop():
    readings = [
        create_reading("M001", "PLANNED_STOP", 0),
        create_reading("M001", "RUN", 600)
    ]

    stops = StopService().calculate_downtime(readings)

    assert len(stops) == 1
    assert stops[0]["type"] == "PLANNED"
    assert stops[0]["duration_seconds"] == 600


def test_ongoing_stop():
    readings = [
        create_reading("M001", "RUN", 0),
        create_reading("M001", "STOP", 10),
        create_reading("M001", "STOP", 130)
    ]

    stops = StopService().calculate_downtime(readings)

    assert len(stops) == 1
    assert stops[0]["type"] == "MINOR"
    assert stops[0]["duration_seconds"] == 120
    assert stops[0]["ongoing"] is True
    assert stops[0]["end_time"] is None


def test_data_gap_does_not_extend_stop_duration():
    service = StopService()
    readings = [
        create_reading("M001", "STOP", 0),
        create_reading("M001", "STOP", 120),
        create_reading(
            "M001",
            "RUN",
            120 + service.MAX_READING_INTERVAL_SECONDS + 1
        )
    ]

    stops = service.calculate_downtime(readings)

    assert len(stops) == 1
    assert stops[0]["duration_seconds"] == 120
    assert stops[0]["end_time"] == readings[1].timestamp
    assert stops[0]["data_gap_after"] is True


def test_multiple_machines():
    readings = [
        create_reading("M001", "STOP", 0),
        create_reading("M002", "STOP", 0),
        create_reading("M001", "RUN", 120),
        create_reading("M002", "RUN", 400)
    ]

    stops = StopService().calculate_downtime(readings)

    assert len(stops) == 2

    machine_types = {
        stop["machine_id"]: stop["type"]
        for stop in stops
    }

    assert machine_types["M001"] == "MINOR"
    assert machine_types["M002"] == "MAJOR"
