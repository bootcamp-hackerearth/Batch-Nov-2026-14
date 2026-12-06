
import csv
from pathlib import Path
from datetime import datetime
from uuid import uuid4

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "machine_data.csv"
OUTPUT_FILE = BASE_DIR / "domain" / "stop_records.csv"

MINOR_STOP_SECONDS = 300


def detect_stops():

    # Read machine data
    with open(INPUT_FILE, "r", newline="") as file:
        reader = csv.DictReader(file)
        records = list(reader)  # all machine readings are available in records

    # Group records by machine
    machines = {}   # this contains machine id and corresponding state and timestamp

    for record in records:

        machine_id = record["machine_id"]

        # Standardize machine state
        if record["state"] == "RUNNING":
            record["state"] = "RUN"

        record["timestamp"] = datetime.fromisoformat(
            record["timestamp"]
        )

        machines.setdefault(machine_id, []).append(record)

    stop_records = []   # empty list for stop records

    # Process each machine separately
    for machine_id, machine_records in machines.items():

        machine_records.sort(
            key=lambda record: record["timestamp"]
        )

        stop_start = None

        for record in machine_records:

            state = record["state"]
            timestamp = record["timestamp"]

            # Stop begins
            if state == "STOP" and stop_start is None:
                stop_start = timestamp

            # Stop ends
            elif state == "RUN" and stop_start is not None:

                duration = int(
                    (timestamp - stop_start).total_seconds()
                )

                # Classify stop
                if duration < MINOR_STOP_SECONDS:
                    stop_type = "MINOR"
                    is_minor = True
                else:
                    stop_type = "MAJOR"
                    is_minor = False

                stop_records.append({
                    "stop_id": str(uuid4()),
                    "machine_id": machine_id,
                    "start_ts": stop_start.isoformat(),
                    "end_ts": timestamp.isoformat(),
                    "duration_s": duration,
                    "stop_type": stop_type,
                    "is_minor": is_minor
                })


# Print detected stop details
                print("\n========== STOP DETECTED ==========")
                print("Machine ID:", machine_id)
                print("Start Timestamp:", stop_start)
                print("End Timestamp:", timestamp)
                print("Duration:", duration, "seconds")
                print("Stop Type:", stop_type)
                print("===================================")
                # Reset for next stop
                stop_start = None

    # Save stop records
    fieldnames = [
        "stop_id",
        "machine_id",
        "start_ts",
        "end_ts",
        "duration_s",
        "stop_type",
        "is_minor"
    ]

    with open(OUTPUT_FILE, "w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(stop_records)

    print("Stop detection completed!")
    print("Total stops detected:", len(stop_records))


if __name__ == "__main__":
    detect_stops()
