
import csv
from pathlib import Path
from datetime import datetime, timedelta

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "domain" / "stop_records.csv"
OUTPUT_FILE = BASE_DIR / "domain" / "classified_stops.csv"

CATEGORIES = {
    "1": {
        "name": "Equipment",
        "reasons": ["MOTOR_FAILURE", "SENSOR_FAILURE", "MACHINE_BREAKDOWN"]
    },
    "2": {
        "name": "Material",
        "reasons": ["MATERIAL_SHORTAGE", "MATERIAL_DELAY", "RAW_MATERIAL_ISSUE"]
    },
    "3": {
        "name": "Changeover",
        "reasons": ["TOOL_CHANGE", "PRODUCT_CHANGE", "SETUP_CHANGE"]
    },
    "4": {
        "name": "Operator",
        "reasons": ["OPERATOR_UNAVAILABLE", "OPERATOR_ERROR"]
    },
    "5": {
        "name": "Quality",
        "reasons": ["QUALITY_REJECTION", "QUALITY_CHECK"]
    },
    "6": {
        "name": "Other",
        "reasons": ["OTHER_REASON"]
    }
}

FIELDNAMES = [
    "stop_id",
    "machine_id",
    "start_ts",
    "end_ts",
    "duration_s",
    "stop_type",
    "category",
    "reason_code",
    "classified_by",
    "classification_status"
]


def classify_major_stops():

    try:
        with open(INPUT_FILE, "r", newline="") as file:
            stops = list(csv.DictReader(file))

    except FileNotFoundError:
        print("Stop records not found. Run stop detection first.")
        return

    try:
        with open(OUTPUT_FILE, "r", newline="") as file:
            classified_records = list(csv.DictReader(file))

    except FileNotFoundError:
        classified_records = []

    # Store existing classifications using stop_id
    existing = {
        record["stop_id"]: record
        for record in classified_records
    }

    for stop in stops:

        # Ignore minor stops
        if stop["stop_type"] != "MAJOR":
            continue

        stop_id = stop["stop_id"]

        # Skip already classified stops
        # if stop_id in existing:
        #     status = existing[stop_id]["classification_status"]
        #     if status in ("CLASSIFIED_ON_TIME", "CLASSIFIED_LATE"):
        #         continue
        
        print("\n========== STOP CLASSIFICATION ==========")
        print("Machine ID:", stop["machine_id"])
        print("Stop ID:", stop_id)
        print("Duration:", stop["duration_s"], "seconds")

        end_time = datetime.fromisoformat(stop["end_ts"])
        deadline = end_time + timedelta(minutes=15)
        current_time = datetime.now(end_time.tzinfo)

        if current_time > deadline:
            print("WARNING: 15-minute classification deadline has passed.")
        else:
            print("Classification deadline:", deadline)

        print("\nSelect Stop Category:")
        for key, category in CATEGORIES.items():
            print(key + ".", category["name"])

        print("0. Skip for now")

        choice = input("Enter your choice: ").strip()

        if choice == "0":
            if current_time > deadline:
                status = "OVERDUE_UNCLASSIFIED"
            else:
                status = "PENDING"

            record = {
                "stop_id": stop_id,
                "machine_id": stop["machine_id"],
                "start_ts": stop["start_ts"],
                "end_ts": stop["end_ts"],
                "duration_s": stop["duration_s"],
                "stop_type": stop["stop_type"],
                "category": "",
                "reason_code": "",
                "classified_by": "",
                "classification_status": status
            }

        elif choice in CATEGORIES:

            selected = CATEGORIES[choice]

            print("\nSelected Category:", selected["name"])
            print("\nSelect Reason Code:")

            for index, reason in enumerate(selected["reasons"], start=1):
                print(index, ".", reason)

            while True:
                try:
                    reason_choice = int(input("Enter reason choice: "))
                    if 1 <= reason_choice <= len(selected["reasons"]):
                        break
                    print("Invalid choice. Try again.")
                except ValueError:
                    print("Please enter a number.")

            reason_code = selected["reasons"][reason_choice - 1]

            classified_by = input("Classified by: ").strip()

            while not classified_by:
                print("Classifier name cannot be empty.")
                classified_by = input("Classified by: ").strip()

            if current_time > deadline:
                status = "CLASSIFIED_LATE"
            else:
                status = "CLASSIFIED_ON_TIME"

            record = {
                "stop_id": stop_id,
                "machine_id": stop["machine_id"],
                "start_ts": stop["start_ts"],
                "end_ts": stop["end_ts"],
                "duration_s": stop["duration_s"],
                "stop_type": stop["stop_type"],
                "category": selected["name"],
                "reason_code": reason_code,
                "classified_by": classified_by,
                "classification_status": status
            }

            print("\nStop classified successfully!")

        else:
            print("Invalid category choice. Skipping this stop.")
            continue

        # Update the record
        existing[stop_id] = record

        # Save after each stop
        with open(OUTPUT_FILE, "w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()
            writer.writerows(existing.values())

    print("\n========== CLASSIFICATION SUMMARY ==========")
    print("Classification records saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    classify_major_stops()
