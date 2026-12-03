
import pytest
@pytest.fixture
def sample_machine():
    return Machine("M001", "CNC Machine 1", "Line A", "running")

from oee.domain.models import (
    Machine,
    ProductionRecord,
    DowntimeRecord
)


@pytest.mark.parametrize(
    "machine_id, name, location, status",
    [
        ("M001", "CNC Machine 1", "Production Line A", "running"),
        ("M002", "Drilling Machine 1", "Production Line A", "stopped"),
        ("M003", "Lathe Machine 1", "Production Line B", "running"),
        ("M004", "Milling Machine 1", "Production Line B", "stopped"),
        ("M005", "Grinding Machine 1", "Production Line C", "running")
    ]
)
def test_machine_creation(machine_id, name, location, status):
    # Arrange
    # Values are provided by parametrize.

    # Act
    machine = Machine(machine_id, name, location, status)

    # Assert
    assert machine.machine_id == machine_id
    assert machine.machine_name == name
    assert machine.location == location
    assert machine.status == status


@pytest.mark.parametrize(
    "record_id, machine_id, shift, total, good, rejected",
    [
        ("P001", "M001", "Morning", 100, 95, 5),
        ("P002", "M002", "Morning", 80, 76, 4),
        ("P003", "M003", "Evening", 150, 145, 5),
        ("P004", "M004", "Morning", 120, 110, 10),
        ("P005", "M005", "Evening", 200, 195, 5)
    ]
)
def test_production_record_inheritance(
    record_id, machine_id, shift, total, good, rejected
):
    # Arrange
    # Values are provided by parametrize.

    # Act
    production = ProductionRecord(
        record_id, machine_id, shift, total, good, rejected
    )

    # Assert
    assert production.record_id == record_id
    assert production.machine_id == machine_id
    assert production.shift == shift
    assert production.total_count == total
    assert production.good_count == good
    assert production.rejected_count == rejected


@pytest.mark.parametrize(
    "record_id, machine_id, shift, duration, reason, stop_type",
    [
        ("D001", "M001", "Morning", 15, "Tool replacement", "minor"),
        ("D002", "M002", "Morning", 40, "Machine breakdown", "major"),
        ("D003", "M003", "Evening", 20, "Material shortage", "major"),
        ("D004", "M004", "Morning", 10, "Tool adjustment", "minor"),
        ("D005", "M005", "Evening", 30, "Machine maintenance", "major")
    ]
)
def test_downtime_record_inheritance(
    record_id, machine_id, shift, duration, reason, stop_type
):
    # Arrange
    # Values are provided by parametrize.

    # Act
    downtime = DowntimeRecord(
        record_id, machine_id, shift, duration, reason, stop_type
    )

    # Assert
    assert downtime.record_id == record_id
    assert downtime.machine_id == machine_id
    assert downtime.shift == shift
    assert downtime.duration_minutes == duration
    assert downtime.reason == reason
    assert downtime.stop_type == stop_type


def test_machine_display_details(sample_machine, capsys):
    # Act
    sample_machine.display_details()
    output = capsys.readouterr().out

    # Assert
    assert "CNC Machine 1" in output
    assert "Line A" in output
    assert "running" in output