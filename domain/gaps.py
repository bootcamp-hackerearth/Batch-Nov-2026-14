import csv
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "machine_data.csv"
OUTPUT_FILE = BASE_DIR / "domain" / "data_gaps.csv"

EXPECTED_INTERVAL_SECONDS = 1
ALERT_THRESHOLD_SECONDS = 600

FIELDNAMES = [
    "machine_id",
    "gap_start",
    "gap_end",
    "gap_duration_s",
    "status",
    "alert"
]


def detect_data_gaps():
    try:
        with open(INPUT_FILE, "r", newline="") as file:
            records = list(csv.DictReader(file))

    except FileNotFoundError:
        print("Machine data file not found.")
        return

    machines = {}

    for record in records:
        machine_id = record["machine_id"]

        timestamp = datetime.fromisoformat(record["timestamp"])

        state = record["state"]

        if state == "RUNNING":
            state = "RUN"

        machines.setdefault(machine_id, []).append({
            "timestamp": timestamp,
            "state": state
        })

    gap_records = []

    for machine_id, machine_records in machines.items():

        machine_records.sort(key=lambda record: record["timestamp"])

        for i in range(1, len(machine_records)):

            previous_record = machine_records[i - 1]
            current_record = machine_records[i]

            previous_time = previous_record["timestamp"]
            current_time = current_record["timestamp"]

            previous_state = previous_record["state"]

            difference = int(
                (current_time - previous_time).total_seconds()
            )

            # Ignore intervals that are part of a machine stop
            if previous_state == "STOP":
                continue

            # Detect missing machine readings
            if difference > EXPECTED_INTERVAL_SECONDS:

                if difference > ALERT_THRESHOLD_SECONDS:
                    alert = "DATA_GAP_ALERT"
                else:
                    alert = "NO_ALERT"

                gap = {
                    "machine_id": machine_id,
                    "gap_start": previous_time.isoformat(),
                    "gap_end": current_time.isoformat(),
                    "gap_duration_s": difference,
                    "status": "UNKNOWN",
                    "alert": alert
                }

                gap_records.append(gap)

                print("\n========== DATA GAP DETECTED ==========")
                print("Machine ID:", machine_id)
                print("Gap Start:", previous_time)
                print("Gap End:", current_time)
                print("Gap Duration:", difference, "seconds")
                print("Status: UNKNOWN")
                print("Alert:", alert)
                print("=======================================")

    with open(OUTPUT_FILE, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(gap_records)

    print("\nData gap detection completed!")
    print("Total data gaps detected:", len(gap_records))
    print("Results saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    detect_data_gaps()
