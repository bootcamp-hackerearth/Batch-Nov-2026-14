
import csv
from datetime import datetime


def calculate_total_production(filename:str)->dict[str,int]:

    previous_counts = {}
    previous_times = {}
    total_produced = {}

    try:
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
    except FileNotFoundError:
        raise FileNotFoundError(f"CSV file not found: {filename}")
    except ValueError:
        raise ValueError(f"Invalid part count '{row['part_count']}' for machine {machine_id}"
)
    return total_produced

def display_production(results):

    print("\n" + "=" * 40)
    print("           PRODUCTION REPORT")
    print("=" * 40)

    print(f"{'Machine ID':<20}{'Parts Produced':<20}")
    print("-" * 40)

    for machine_id, total in results.items():
        print(f"{machine_id:<20}{total:<20}")

    print("=" * 40)

if __name__ == "__main__":

    results = calculate_total_production("./data/Machine_Data.csv")
    # display_data_gaps(results)
    print(results)