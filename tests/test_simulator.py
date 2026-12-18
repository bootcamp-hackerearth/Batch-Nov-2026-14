from datetime import datetime, timedelta, timezone

from simulator import MachineSimulator, MACHINE_CONFIGS


def test_three_machine_simulator():
    """T-08: Generate one hour of readings for three machines."""

    duration_seconds = 3600

    start_time = datetime(
        2026, 12, 16, 6, 0,
        tzinfo=timezone.utc
    )

    machines = [
        MachineSimulator(
            machine_id=config["machine_id"],
            ideal_cycle_s=config["ideal_cycle_s"],
            seed=42 + index
        )
        for index, config in enumerate(MACHINE_CONFIGS)
    ]

    all_readings = {
        machine.machine_id: []
        for machine in machines
    }

    for second in range(duration_seconds):

        timestamp = start_time + timedelta(seconds=second)

        for machine in machines:

            reading = machine.generate_reading(timestamp)

            all_readings[machine.machine_id].append(reading)

    # Verify all three machines generated 3600 readings.
    for machine_id, readings in all_readings.items():

        assert len(readings) == 3600

        # Verify one reading per second.
        assert readings[0]["ts"] == start_time.isoformat()
        assert readings[-1]["ts"] == (
            start_time + timedelta(seconds=3599)
        ).isoformat()

        previous_count = 0

        for reading in readings:

            assert reading["state"] in (
                "RUN",
                "STOP",
                "PLANNED_STOP"
            )

            # Counts must not decrease during normal simulation.
            assert reading["total_count"] >= previous_count

            # Production can increase only while RUN.
            if reading["state"] != "RUN":
                assert reading["total_count"] == previous_count

            assert reading["good_count"] <= reading["total_count"]

            previous_count = reading["total_count"]