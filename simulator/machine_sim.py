import csv
import random
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

MACHINES = ["M1", "M2", "M3"]
START_TIME = datetime.now(ZoneInfo("Asia/Kolkata"))

# Exactly 15 records per machine
READING_SECONDS = [
    1, 2, 3, 5, 6, 7, 8,
    608, 609, 610, 611, 612, 613, 614, 615
]
machine_data = []  # for temp storing machine data before writing to csv
for machine_id in MACHINES:   # for asigning different sequence of random values
    random.seed(42 + int(machine_id[1:]))

    # Different starting count for each machine
    total_count = 1000 + random.randint(10, 100)
    for second in READING_SECONDS:
        timestamp = START_TIME + timedelta(seconds=second)

        # Machine state
        if second in [5, 6, 8]:
            state = "STOP"
        else:
            state = "RUNNING"

        # Counter reset at second 609
        if second == 609:
            total_count = random.randint(5, 30)

        # Increase count when machine is running
        elif state == "RUNNING" and second != 1:
            total_count += random.randint(5, 20)

        # Create record
        record = {
            "machine_id": machine_id,
            "elapsed_second": second,
            "state": state,
            "timestamp": timestamp.isoformat(),
            "total_count": total_count
        }
        machine_data.append(record)

# Save to CSV
with open("machine_data.csv", "w", newline="") as file:
    fieldnames = [
        "machine_id",
        "elapsed_second",
        "state",
        "timestamp",
        "total_count"
    ]
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(machine_data)
print("\n===== MACHINE DATA GENERATED =====")
for machine_id in MACHINES:
    records = [
        record for record in machine_data
        if record["machine_id"] == machine_id
    ]
    print(f"{machine_id}: {len(records)} records")
print("Total records:", len(machine_data))
print("Saved to machine_data.csv")