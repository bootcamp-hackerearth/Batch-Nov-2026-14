
import pytest
from src.services.machine_service import MachineService
from src.models.machine import Machine
from src.utils.exceptions import (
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
