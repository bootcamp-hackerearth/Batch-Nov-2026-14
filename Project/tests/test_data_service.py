from datetime import datetime
from Project.src.models.machine_event import MachineEvent
from Project.src.services.data_service import DataService


def test_save_and_load_events(tmp_path):
    service = DataService()

    # Use a temporary file so the real project data isn't changed.
    service.file_path = tmp_path / "machines.json"

    event = MachineEvent(
        event="counter_reset",
        machine_id="M001",
        timestamp=datetime(2026, 12, 3, 10, 0),
        details="part_count counter reset"
    )

    service.events_path = tmp_path / "machine_events.json"
    service.save_events([event])

    loaded_events = service.load_events()

    assert len(loaded_events) == 1
    assert loaded_events[0].event == "counter_reset"
    assert loaded_events[0].machine_id == "M001"


def test_saving_same_event_twice_does_not_duplicate_it(tmp_path):
    service = DataService()
    service.events_path = tmp_path / "machine_events.json"
    event = MachineEvent(
        event="counter_reset",
        machine_id="M001",
        timestamp=datetime(2026, 12, 3, 10, 0),
        details="part_count counter reset"
    )

    service.save_events([event])
    service.save_events([event])

    assert len(service.load_events()) == 1
