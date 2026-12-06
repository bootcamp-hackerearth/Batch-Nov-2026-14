
import pytest
from Project.src.models.machine import Machine
from Project.src.services.machine_service import MachineService
from Project.src.utils.exceptions import (
    MachineAlreadyRunningError,
    MachineNotRunningError
)


@pytest.fixture
def machine():
    return Machine("M001", "Cutting Machine")


def test_machine_initial_status(machine):
    assert machine.status == "OFF"


def test_machine_start(machine):
    machine.start()
    assert machine.status == "RUN"


def test_machine_stop(machine):
    machine.start()
    machine.stop()
    assert machine.status == "STOP"


def test_start_already_running(machine):
    machine.start()

    with pytest.raises(MachineAlreadyRunningError):
        machine.start()


def test_stop_not_running(machine):
    with pytest.raises(MachineNotRunningError):
        machine.stop()

@pytest.mark.parametrize(
    "counter, expected",
    [
        (1, "M001"),
        (2, "M002"),
        (3, "M003"),
        (10, "M010"),
        (100, "M100"),
    ]
)
def test_machine_id_generation(counter, expected):
    service = MachineService()
    service.machine_counter = counter

    result = service.generate_machine_id()

    assert result == expected


def test_register_machine_rejects_invalid_values_without_consuming_id():
    service = MachineService()

    with pytest.raises(ValueError, match="Ideal cycle time"):
        service.register_machine("Press", ideal_cycle_s=0)

    assert service.machine_counter == 1
    assert service.machines == {}


def test_restore_machines_preserves_metadata_history_and_next_id():
    service = MachineService()
    service.restore_machines({
        "M007": {
            "machine_name": "Press",
            "line_id": "LINE-02",
            "ideal_cycle_s": 12.5,
            "opc_endpoint": "opc.tcp://machine",
            "status": "RUN",
            "history": [{
                "event": "START",
                "timestamp": "2026-12-03T10:00:00+00:00",
                "details": "shift start"
            }]
        }
    })

    machine = service.get_machine("M007")
    assert machine.line_id == "LINE-02"
    assert machine.ideal_cycle_s == 12.5
    assert machine.status == "RUN"
    assert machine.history[0].details == "shift start"
    assert service.generate_machine_id() == "M008"
