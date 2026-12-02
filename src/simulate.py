
import random
import csv
from datetime import datetime, timedelta

from models import Machine


def simulate_machine(machine, duration_seconds):

    records = []

    current_time = datetime(2026, 12, 2, 6, 0, 0)

    # Simulate machine activity
    for second in range(1,duration_seconds+1):
        
        if second%4==0:
            machine.machine_state = "STOP"
        elif second%3==0:
            machine.machine_state = "PLANNED_STOP"
        else:
            machine.machine_state = "RUN"
            machine.produce()
        
        # Demonstrate a counter reset on M003
        if machine.machine_id == "M003" and second == duration_seconds // 2:
            machine.reset_counter()

        # Create a 5-second data gap on M002
        if machine.machine_id == "M002":
            if 5 <= second < 7:
                current_time += timedelta(seconds=1)
                continue

        # Randomly simulate individual missing records
        if random.random() > 0.01:
            records.append(machine.get_data(current_time))

        current_time += timedelta(seconds=1)

    return records


def save_to_csv(records, filename):

    fieldnames = [
        "machine_id",
        "timestamp",
        "machine_state",
        "part_count"
    ]

    with open(filename, "w", newline="") as file:

        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(records)


def main():

    machines = [
        Machine("M001"),
        Machine("M002"),
        Machine("M003")
    ]

    all_records = []

    for machine in machines:

        records = simulate_machine(machine, 10)

        all_records.extend(records)

    save_to_csv(all_records, "./data/Machine_Data.csv")

    print("Machine simulation completed!")
    print(f"Total records generated: {len(all_records)}")


if __name__ == "__main__":
    main()
