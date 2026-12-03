import csv
from datetime import datetime


def detect_data_gaps(filename:str)->dict[str , list[dict]]:

    machine_gaps: dict[str, list[dict]] = {}

    with open(filename, "r") as file:

        reader = csv.DictReader(file)

        previous_records: dict[str, datetime] = {}

        for row in reader:

            machine_id = row["machine_id"]

            curr_time = datetime.strptime(row["timestamp"], "%Y-%m-%d %H:%M:%S")

            if machine_id not in machine_gaps:
                machine_gaps[machine_id] = []

            if machine_id in previous_records:

                prev_time = previous_records[machine_id]

                time_difference = (curr_time - prev_time).total_seconds()

                if time_difference >= 2:

                    alert = time_difference > 600

                    machine_gaps[machine_id].append({
                        "start": prev_time,
                        "end": curr_time,
                        "duration": time_difference-1,
                        "alert": alert
                    })

            previous_records[machine_id] = curr_time

    return machine_gaps

def display_data_gaps(machine_gaps):

    print("-" * 70)
    print(
        f"{'M_ID'.ljust(8)}"
        f"{'Start'.ljust(25)}"
        f"{'End'.ljust(22)}"
        f"{'Duration'.ljust(12)}"
        f"{'Alert'}"
    )
    print("-" * 70)

    for machine_id, gaps in machine_gaps.items():

        if len(gaps) == 0:
            print(f"{machine_id.ljust(8)}{str("No data gaps detected").rjust(10)}")
            continue

        for gap in gaps:

            alert_status = "YES" if gap["alert"] else "NO"

            print(
                f"{machine_id.ljust(8)}"
                f"{str(gap['start']).ljust(25)}"
                f"{str(gap['end']).ljust(22)}"
                f"{str(gap['duration']).ljust(12)}"
                f"{alert_status}"
            )

    print("-" * 70)


if __name__ == "__main__":

    results = detect_data_gaps("./data/Machine_Data.csv")
    display_data_gaps(results)