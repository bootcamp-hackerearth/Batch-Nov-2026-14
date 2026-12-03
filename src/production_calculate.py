
import csv
from datetime import datetime


def calculate_total_production(filename):

    previous_counts = {}
    previous_times = {}
    total_produced = {}

    with open(filename, "r") as file:

        reader = csv.DictReader(file)

        for row in reader:

            machine_id = row["machine_id"]
            current_count = int(row["part_count"])
            current_time = datetime.strptime(
                row["timestamp"], "%Y-%m-%d %H:%M:%S"
            )

            if machine_id not in previous_counts:
                previous_counts[machine_id] = current_count
                previous_times[machine_id] = current_time
                total_produced[machine_id] = 0
                continue

            time_difference = (
                current_time - previous_times[machine_id]
            ).total_seconds()

            if time_difference > 1:
                previous_counts[machine_id] = current_count
                previous_times[machine_id] = current_time
                continue

            previous_count = previous_counts[machine_id]

            if current_count >= previous_count:
                produced = current_count - previous_count
            else:
                produced = current_count

            total_produced[machine_id] += produced

            previous_counts[machine_id] = current_count
            previous_times[machine_id] = current_time

    return total_produced


if __name__ == "__main__":

    results = calculate_total_production("./data/Machine_Data.csv")
    # display_data_gaps(results)
    print(results)