import csv


def calculate_total_production(filename):

    previous_counts = {}
    total_produced = {}

    with open(filename, "r") as file:

        reader = csv.DictReader(file)

        for row in reader:

            machine_id = row["machine_id"]
            current_count = int(row["part_count"])

            if machine_id not in previous_counts:
                previous_counts[machine_id] = current_count
                total_produced[machine_id] = 0
                continue

            previous_count = previous_counts[machine_id]

            if current_count >= previous_count:
                produced = current_count - previous_count
            else:
                produced = current_count  # Counter reset

            total_produced[machine_id] += produced
            previous_counts[machine_id] = current_count
    
    return total_produced


if __name__ == "__main__":

    results = calculate_total_production("./data/Machine_Data.csv")
    # display_data_gaps(results)
    print(results)