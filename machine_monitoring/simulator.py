from datetime import datetime, timedelta, time, timezone
from typing import Iterator
from zoneinfo import ZoneInfo

from .config import TIMEZONE
from .storage import load_json, save_json

SIMULATION_HOURS = 8

DATA_GAP_MACHINE = "M-001"
DATA_GAP_START = 7200
DATA_GAP_DURATION = 90

COUNTER_RESET_MACHINE = "M-002"
COUNTER_RESET_TIME = 14400



def generate_machine_readings(
    machine: dict,
    start_time: datetime
) -> Iterator[dict]:
    """Generate machine readings one at a time."""

    machine_id = machine["machine_id"]
    ideal_cycle_s = int(machine["ideal_cycle_s"])

    total_count = 0
    good_count = 0
    run_seconds = 0

    total_seconds = SIMULATION_HOURS * 3600

    for elapsed in range(total_seconds):

        if (
            machine_id == DATA_GAP_MACHINE
            and DATA_GAP_START <= elapsed
            < DATA_GAP_START + DATA_GAP_DURATION
        ):
            continue

        timestamp = start_time + timedelta(seconds=elapsed)

        if (
            machine_id == COUNTER_RESET_MACHINE
            and elapsed == COUNTER_RESET_TIME
        ):
            total_count = 0
            good_count = 0

        if 900 <= elapsed < 1020:
            state = "STOP"
        elif 1800 <= elapsed < 2160:
            state = "STOP"
        elif 2700 <= elapsed < 3000:
            state = "PLANNED_STOP"
        else:
            state = "RUN"

        if state == "RUN":
            run_seconds += 1

            if run_seconds % ideal_cycle_s == 0:
                total_count += 1

                if total_count % 20 != 0:
                    good_count += 1

        yield {
            "machine_id": machine_id,
            "ts": timestamp.isoformat(),
            "state": state,
            "total_count": total_count,
            "good_count": good_count
        }


def generate_simulation() -> None:
    """Generate and save simulated readings if they do not exist."""

    existing_readings = load_json("machine_readings.json")

    if existing_readings:
        print("Machine readings already exist.")
        print("Using the existing dataset. Simulation skipped.")
        return

    machines = load_json("machines.json", [])

    if not machines:
        print("No machine configuration found.")
        return

    plant_timezone = ZoneInfo(TIMEZONE)
    current_date = datetime.now(plant_timezone).date()

    local_start = datetime.combine(
        current_date,
        time(6, 0),
        tzinfo=plant_timezone
    )

    start_time = local_start.astimezone(timezone.utc)

    all_readings = []

    for machine in machines:
        print(f"Generating readings for {machine['machine_id']}...")

        readings = list(
            generate_machine_readings(machine, start_time)
        )

        all_readings.extend(readings)

    save_json("machine_readings.json", all_readings)

    print("\nSimulation completed!")
    print(f"Date: {current_date}")
    print("Start time: 06:00 IST")
    print(f"Duration: {SIMULATION_HOURS} hours")
    print(f"Machines: {len(machines)}")
    print(f"Total readings: {len(all_readings)}")
    print("Saved to data/machine_readings.json")