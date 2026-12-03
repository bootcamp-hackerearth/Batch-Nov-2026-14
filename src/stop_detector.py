
import csv
from datetime import datetime


def detect_stops(filename:str)->dict[str ,list[dict]]:

    machine_stops: dict[str, list[dict]] = {}

    with open(filename, "r") as file:

        reader = csv.DictReader(file)
        prev = None
        stop_start = None

        for row in reader:

            curr = row
            machine_id = curr["machine_id"]

            if machine_id not in machine_stops:
                machine_stops[machine_id] = []

            curr_time = datetime.strptime(curr["timestamp"], "%Y-%m-%d %H:%M:%S")

            # RUN -> STOP
            if (prev is not None and prev["machine_id"] == machine_id and prev["machine_state"] == "RUN" and curr["machine_state"] == "STOP"):
                stop_start = curr_time

            # STOP -> RUN
            elif (
                prev is not None
                and prev["machine_id"] == machine_id
                and prev["machine_state"] == "STOP"
                and curr["machine_state"] == "RUN"
                and stop_start is not None
            ):

                duration = abs((curr_time - stop_start).total_seconds())

                stop_type = classify_Stops(duration)

                machine_stops[machine_id].append({
                    "start": stop_start,
                    "end": curr_time,
                    "duration": duration,
                    "type": stop_type
                })

                stop_start = None

            prev = curr

    return machine_stops

def classify_Stops(duration):
    return "Minor Stop" if duration < 2 else "Major Stop"


def display_stops(machine_stops):
    print("-" * 75)
    print(
                f"{'M_ID'.ljust(8)}"
                f"{'Start'.ljust(22)}"
                f"{'End'.ljust(22)}"
                f"{'Duration'.ljust(10)}"
                f"{'Type'}"
            )
    print("-" * 75)
    for machine_id, machine in machine_stops.items():

        # print(f"\nMachine: {machine_id}")

        if len(machine) == 0:
            print(f"{'M_ID'.ljust(8)}"
                f"No completed stops detected")
          
            continue

        for stop in machine:

            print(
                f"{machine_id.ljust(8)}"
                f"{str(stop['start']).ljust(22)}"
                f"{str(stop['end']).ljust(22)}"
                f"{str(stop['duration']).ljust(10)}"
                f"{stop['type']}"
            )

    print("-" * 75)
       


if __name__ == "__main__":

    results = detect_stops("./data/Machine_Data.csv")
    # print(results)
    display_stops(results)
