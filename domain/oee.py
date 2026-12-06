import csv
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
MACHINE_DATA_FILE = BASE_DIR / "machine_data.csv"
STOP_DATA_FILE = BASE_DIR / "domain" / "stop_records.csv"
OUTPUT_FILE = BASE_DIR / "domain" / "oee_records.csv"
GAP_DATA_FILE = BASE_DIR / "domain" / "data_gaps.csv"

SHIFT_DURATION_MIN = 480
IDEAL_CYCLE_SECONDS = 60

def get_shift(timestamp):   # determine which shift a machine belong to
    hour = timestamp.hour
    if 6 <= hour < 14:
        return "A"
    elif 14 <= hour < 22:
        return "B"
    else:
        return "C"
    
def calculate_total_count(records):   # calculate the total goods increment at each timestamp
    total_count = 0
    previous_count = None
    for record in records:
        current_count = int(record["total_count"])
        if previous_count is not None:
            if current_count >= previous_count:
                increment = current_count - previous_count
            else:
                # Counter reset: new value is the increment
                increment = current_count
            total_count += increment
        previous_count = current_count
    return total_count

def calculate_oee():
    # Read machine data
    with open(MACHINE_DATA_FILE, "r", newline="") as file:
        machine_records = list(csv.DictReader(file))

    # Read detected stop records
    with open(STOP_DATA_FILE, "r", newline="") as file:
        stop_records = list(csv.DictReader(file))

    # Group machine readings
    machines = {}   # this dictionary store the reading separately for each machine

    for record in machine_records:
        machine_id = record["machine_id"]
        record["timestamp"] = datetime.fromisoformat(
            record["timestamp"]
        )
        machines.setdefault(machine_id, []).append(record)   # setdefault check if machine id already exist in the dictionary.
                                                             #if exist, it retireve the list and append the record
                                                             # if not..it create a new empty list
    oee_records = []
    for machine_id, records in machines.items():
        records.sort(key=lambda x: x["timestamp"])

        # Determine shift from machine timestamp
        shift = get_shift(records[0]["timestamp"])

        # Calculate production count
        total_count = calculate_total_count(records)

        # Calculate good and rejected count
        REJECTED_COUNT = 10
        rejected_count = REJECTED_COUNT
        good_count = max(0, total_count - rejected_count)

        # Planned stops and data gaps
        planned_stop_min = 0
        gap_min = 0

        # with open(GAP_DATA_FILE, "r", newline="") as file:
        #     gap_records = list(csv.DictReader(file))
        # gap_min = sum(
        #     int(gap["gap_duration_s"])
        #     for gap in gap_records
        # ) / 60

        # Calculate planned production time
        planned_production = (SHIFT_DURATION_MIN - planned_stop_min - gap_min)

        # Calculate major stop duration
        major_stop_seconds = 0
        for stop in stop_records:
            if stop["machine_id"] == machine_id:
                if stop["is_minor"] == "False":
                    start_time = datetime.fromisoformat(
                        stop["start_ts"]
                    )
                    if get_shift(start_time) == shift:
                        major_stop_seconds += int(
                            stop["duration_s"]
                        )

        stop_min = major_stop_seconds / 60

        # Calculate run time
        run_min = planned_production - stop_min

        # Calculate Availability
        availability = (
            run_min / planned_production
            if planned_production > 0 else 0
        )

        # Calculate Performance
        performance = (
            (IDEAL_CYCLE_SECONDS * total_count / 60) / run_min
            if run_min > 0 else 0
        )

        # Calculate Quality
        quality = (
            good_count / total_count
            if total_count > 0 else 0
        )

        # Calculate OEE
        oee = availability * performance * quality

        oee_records.append({
            "machine_id": machine_id,
            "shift": shift,
            "planned_production_min": planned_production,
            "run_min": round(run_min, 2),
            "total_count": total_count,
            "good_count": good_count,
            "rejected_count": rejected_count,
            "availability": round(availability, 4),
            "performance": round(performance, 4),
            "quality": round(quality, 4),
            "oee": round(oee, 4)
        })
    # Save OEE results
    fieldnames = [
        "machine_id",
        "shift",
        "planned_production_min",
        "run_min",
        "total_count",
        "good_count",
        "rejected_count",
        "availability",
        "performance",
        "quality",
        "oee"
    ]
    with open(OUTPUT_FILE, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )
        writer.writeheader()
        writer.writerows(oee_records)
    print("OEE calculation completed!")
    # print("Results saved to", OUTPUT_FILE)
if __name__ == "__main__":
    calculate_oee()