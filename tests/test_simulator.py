
import pytest
import simulator.simulator as simulator_module


@pytest.fixture
def reset_machines(monkeypatch):

    test_machines = {
        "M001": {
            "state": "RUN",
            "total_count": 100,
            "rejected_count": 0,
            "scenario": [("RUN", 10), ("STOP", 5)],
            "step": 0,
            "elapsed": 0
        },
        "M002": {
            "state": "RUN",
            "total_count": 150,
            "rejected_count": 0,
            "scenario": [("RUN", 15), ("PLANNED_STOP", 5)],
            "step": 0,
            "elapsed": 0
        },
        "M003": {
            "state": "RUN",
            "total_count": 200,
            "rejected_count": 0
        }
    }

    monkeypatch.setattr(
        simulator_module,
        "machines",
        test_machines
    )

    return test_machines


def test_simulator_runs_three_machines_for_one_hour(reset_machines):

    expected_machines = {"M001", "M002", "M003"}

    reading_counts = {
        machine_id: 0
        for machine_id in expected_machines
    }

    previous_counts = {
        machine_id: details["total_count"]
        for machine_id, details in reset_machines.items()
    }

    # Simulate 3600 seconds (one hour)
    for second in range(3600):

        readings = simulator_module.generate_machine_data()

        # Three readings should be generated every second
        assert len(readings) == 3

        readings_by_machine = {
            reading["machine_id"]: reading
            for reading in readings
        }

        assert set(readings_by_machine.keys()) == expected_machines

        for machine_id, reading in readings_by_machine.items():

            reading_counts[machine_id] += 1

            current_count = reading["total_count"]

            # Production increases only when machine is RUN
            expected_increment = (
                1 if reading["state"] == "RUN" else 0
            )

            actual_increment = (
                current_count - previous_counts[machine_id]
            )

            assert actual_increment == expected_increment

            previous_counts[machine_id] = current_count

    # Every machine should generate 3600 readings
    for machine_id in expected_machines:
        assert reading_counts[machine_id] == 3600
