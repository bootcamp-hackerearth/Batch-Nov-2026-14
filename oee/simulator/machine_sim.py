import random
import requests
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

MACHINES = ["M1", "M2", "M3"]
API_URL = "http://127.0.0.1:5000/api/v1/ingest/states"
START_TIME = datetime.now(ZoneInfo("Asia/Kolkata"))
TOTAL_SECONDS = 60

# Stop conditions (inclusive)
MAJOR_STOP_SECONDS = range(10, 26)  # 16 seconds
MINOR_STOP_SECONDS = range(40, 45)  # 5 seconds

# M3 misses these 5 consecutive readings
DATA_GAP_SECONDS = range(30, 35)

# M2 counter reset
COUNTER_RESET_SECOND = 50
random_generator = random.Random(42)

def generate_machine_data():
    total_counts = {
        machine_id: 1000 + random_generator.randint(10, 100)
        for machine_id in MACHINES
    }
    print("===== MACHINE SIMULATION STARTED =====")
    for second in range(TOTAL_SECONDS):
        timestamp = START_TIME + timedelta(seconds=second)
        readings = []
        print(f"\n===== SECOND {second} =====")
        for machine_id in MACHINES:
            # M3 data gap: skip sending its reading
            if machine_id == "M3" and second in DATA_GAP_SECONDS:
                print(f"{machine_id}: DATA MISSING")
                continue

            # Determine machine state
            if (
                second in MAJOR_STOP_SECONDS
                or second in MINOR_STOP_SECONDS
            ):
                state = "STOP"
            else:
                state = "RUN"

            # M2 counter reset
            if (
                machine_id == "M2"
                and second == COUNTER_RESET_SECOND
            ):
                total_counts[machine_id] = random_generator.randint(5, 10)

            # Increase product count only when machine is running
            elif state == "RUN" and second != 0:
                total_counts[machine_id] += random_generator.randint(1, 5)
            record = {
                "machine_id": machine_id,
                "ts": timestamp.isoformat(),
                "state": state,
                "total_count": total_counts[machine_id]
            }
            readings.append(record)
            print(record)
        # Send all available machine readings together
        if readings:
            try:
                response = requests.post(
                    API_URL,
                    json=readings,
                    timeout=5
                )
                response.raise_for_status()
                print("\nDatabase insertion successful")
                print(response.json())
            except requests.RequestException as error:
                print("\nAPI request failed:", error)
    print("\n===== SIMULATION COMPLETED =====")

if __name__ == "__main__":
    generate_machine_data()