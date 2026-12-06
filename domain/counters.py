import csv
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "machine_data.csv"
OUTPUT_FILE = BASE_DIR / "domain" / "counter_reset_records.csv"

FIELDNAMES = [    # output csv columns
    "machine_id",
    "timestamp",
    "previous_count",
    "current_count",
    "production_increment",
    "event_type"
]

def detect_counter_resets():
    try:
        with open(INPUT_FILE, "r", newline="") as file:
            records = list(csv.DictReader(file))
    except FileNotFoundError:
        print("Machine data file not found.")
        return
    machines = {}

    # Group records by machine
    for record in records:
        machine_id = record["machine_id"]
        machines.setdefault(machine_id, []).append(record)

    reset_events = []

    print("\n========== COUNTER DETAILS ==========")

    for machine_id, machine_records in machines.items():

        machine_records.sort(
            key=lambda record: datetime.fromisoformat(
                record["timestamp"]
            )
        )

        previous_count = None

        print(f"\nMachine ID: {machine_id}")
        print("-" * 65)

        for record in machine_records:

            current_count = int(record["total_count"])
            timestamp = record["timestamp"]

            if previous_count is None:
                print("Timestamp:", timestamp)
                print("Current Count:", current_count)
                print("Production Increment: N/A (First Reading)")
                print("Event: INITIAL_READING")

            else:

                if current_count < previous_count:

                    # Counter reset detected
                    increment = current_count
                    event_type = "COUNTER_RESET"

                    reset_events.append({
                        "machine_id": machine_id,
                        "timestamp": timestamp,
                        "previous_count": previous_count,
                        "current_count": current_count,
                        "production_increment": increment,
                        "event_type": event_type
                    })

                else:
                    increment = current_count - previous_count
                    event_type = "NORMAL"

                print("Timestamp:", timestamp)
                print("Previous Count:", previous_count)
                print("Current Count:", current_count)
                print("Production Increment:", increment)
                print("Event:", event_type)

            print("-" * 65)

            previous_count = current_count

    # Save only reset events
    with open(OUTPUT_FILE, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=FIELDNAMES
        )
        writer.writeheader()
        writer.writerows(reset_events)

    # print("\n========== COUNTER RESET SUMMARY ==========")
    # print("Total Machines:", len(machines))
    # print("Total Counter Resets:", len(reset_events))
    # print("Reset records saved to:", OUTPUT_FILE.name)


if __name__ == "__main__":
    detect_counter_resets()
