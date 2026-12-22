
from datetime import datetime, timedelta
import requests

API_URL = "http://127.0.0.1:5000/api/v1/ingest/states"
BATCH_SIZE = 100
INTERVAL_SECONDS = 15

MACHINES = {
    "M001": {
        "ideal_cycle_s": 60,
        "stops": [
            (180, 120, "STOP"),    # Minor stop: 2 minutes
            (480, 420, "STOP"),    # Major stop: overdue
            (1200, 360, "STOP")    # Major stop: recently completed
        ]
    },
    "M002": {
        "ideal_cycle_s": 30,
        "stops": [
            (600, 300, "PLANNED_STOP"),  # Planned stop: 5 minutes
            (1020, 360, "STOP")          # Major stop
        ]
    },
    "M003": {
        "ideal_cycle_s": 45,
        "stops": [
            (720, 60, "STOP")  # Minor stop: 1 minute
        ]
    }
}


def get_shift_key(timestamp):
    hour = timestamp.hour

    if 6 <= hour < 14:
        return timestamp.date(), "A"

    if 14 <= hour < 22:
        return timestamp.date(), "B"

    if hour < 6:
        return timestamp.date() - timedelta(days=1), "C"

    return timestamp.date(), "C"


def get_state(machine, elapsed):
    for start, duration, state in machine["stops"]:
        if start <= elapsed < start + duration:
            return state

    return "RUN"


def generate_machine_readings(machine_id, config, start_time):
    readings = []

    total_count = 100
    rejected_count = 10
    running_seconds = 0

    for elapsed in range(0, 26 * 60 + 1, INTERVAL_SECONDS):

        timestamp = start_time + timedelta(seconds=elapsed)
        state = get_state(config, elapsed)

        if state == "RUN" and elapsed > 0:
            running_seconds += INTERVAL_SECONDS

        produced = running_seconds // config["ideal_cycle_s"]

        total = total_count + produced
        rejected = rejected_count + produced // 10

        readings.append({
            "machine_id": machine_id,
            "ts": timestamp.isoformat(timespec="seconds"),
            "state": state,
            "total_count": total,
            "rejected_count": rejected
        })

    return readings


def generate_dataset():
    now = datetime.now().replace(microsecond=0)

    # Start 32 minutes before the current time.
    start_time = now - timedelta(minutes=32)

    

    all_readings = []

    for machine_id, config in MACHINES.items():
        readings = generate_machine_readings(
            machine_id,
            config,
            start_time
        )
        all_readings.extend(readings)

    all_readings.sort(key=lambda reading: reading["ts"])

    return all_readings


def send_dataset(readings):
    total_accepted = 0
    total_rejected = 0

    for index in range(0, len(readings), BATCH_SIZE):

        batch = readings[index:index + BATCH_SIZE]

        try:
            response = requests.post(
                API_URL,
                json=batch,
                timeout=30
            )

            response.raise_for_status()
            result = response.json()

            accepted = result.get("accepted", 0)
            rejected = result.get("rejected", 0)

            total_accepted += accepted
            total_rejected += rejected

            print(
                f"Batch {index // BATCH_SIZE + 1}: "
                f"Accepted={accepted}, Rejected={rejected}"
            )

            if result.get("rejected_readings"):
                print("Rejected readings:")
                print(result["rejected_readings"])

        except requests.exceptions.RequestException as error:
            print("Failed to send batch:", error)
            break

    print("\n========== DATASET SUMMARY ==========")
    print("Accepted readings:", total_accepted)
    print("Rejected readings:", total_rejected)
    print("=====================================")


if __name__ == "__main__":

    print("Generating Sprint 2 test dataset...")

    readings = generate_dataset()

    print("Total readings:", len(readings))
    print("Machines:", len(MACHINES))

    confirmation = input(
        "\nType LOAD to send this dataset to Flask: "
    )

    if confirmation == "LOAD":
        send_dataset(readings)
    else:
        print("Dataset upload cancelled.")
