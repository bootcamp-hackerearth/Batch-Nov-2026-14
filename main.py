import csv
from pathlib import Path

from domain.models import MachineReading, OEERecord, ClassifiedStop
from domain.stops import detect_stops
from domain.classify import classify_major_stops
from domain.gaps import detect_data_gaps
from domain.counters import detect_counter_resets
from domain.oee import calculate_oee

BASE_DIR = Path(__file__).resolve().parent
DOMAIN_DIR = BASE_DIR / "domain"
MACHINE_DATA_FILE = BASE_DIR / "machine_data.csv"


def display_menu():
    print("\n===== MFG-CP-02 MACHINE MONITORING =====")
    print("0. View Machines")
    print("1. Detect Stops")
    print("2. Classify Stops / View Classification Records")
    print("3. View Production Records")
    print("4. Detect Data Gaps")
    print("5. Counter Reset")
    print("6. Calculate OEE")
    print("7. View Machine Report")
    print("8. Exit")


def view_data_gaps():
    gap_file = BASE_DIR / "domain" / "data_gaps.csv"

    if not gap_file.exists():
        print("No data gap records found.")
        return

    with open(gap_file, "r", newline="") as file:
        reader = csv.DictReader(file)
        gaps = list(reader)

    if not gaps:
        print("\nNo data gaps detected.")
        return

    print("\n========== DATA GAP RECORDS ==========")

    for gap in gaps:
        print("\nMachine ID:", gap["machine_id"])
        print("Gap Start:", gap["gap_start"])
        print("Gap End:", gap["gap_end"])
        print("Gap Duration:", gap["gap_duration_s"], "seconds")
        print("Status:", gap["status"])
        print("Alert:", gap["alert"])
        print("--------------------------------------")

    print("Total Data Gaps:", len(gaps))

def load_machine_data():  # loading machine data from csv file
    with MACHINE_DATA_FILE.open("r", newline="", encoding="utf-8-sig") as file:
        return [MachineReading.from_dict(row) for row in csv.DictReader(file)]  # csv row to object


def load_oee_records():  # loading oee calculation data from csv file
    path = DOMAIN_DIR / "oee_records.csv"
    with path.open("r", newline="", encoding="utf-8-sig") as file:
        return [OEERecord.from_dict(row) for row in csv.DictReader(file)]   # csv row to object


# def view_machines():   # viewing machine data
#     print("\n========== MACHINE DETAILS ==========")
#     readings = load_machine_data()
#     machine_ids = sorted({reading.machine_id for reading in readings})   # {"M1", "M2", "m3"}
#     for machine_id in machine_ids:
#         print(f"Machine ID: {machine_id}")
#         print("-" * 40)


def view_machine_data():   # for displaying machine data at each second
    print("\n========== MACHINE DATA ==========")
    for reading in load_machine_data():
        print(f"Machine ID: {reading.machine_id}")
        print(f"Current State: {reading.state}")
        print(f"Timestamp: {reading.timestamp}")
        print(f"Total Count: {reading.total_count}")
        print("-" * 40)


def display_production_records():
    print("\n========== PRODUCTION RECORDS ==========")
    path = DOMAIN_DIR / "oee_records.csv"
    if not path.exists():
        print("Production records not found. Select option 3 to calculate OEE first.")
        return

    records = load_oee_records()
    if not records:
        print("No production records available.")
        return

    for record in records:
        print(f"Machine ID: {record.machine_id}")
        print(f"Shift: {record.shift}")
        print(f"Planned Production: {record.planned_production_min} minutes")
        print(f"Run Time: {record.run_min} minutes")
        print(f"Total Count: {record.total_count}")
        print(f"Good Count: {record.good_count}")
        print(f"Rejected Count: {record.rejected_count}")
        print("-" * 40)


def view_machine_report():
    print("\n========== MACHINE PERFORMANCE REPORT ==========")
    path = DOMAIN_DIR / "oee_records.csv"
    if not path.exists():
        print("OEE records not found. Calculate OEE first.")
        return

    records = load_oee_records()
    if not records:
        print("No machine performance records available.")
        return

    for record in records:
        print(f"\nMachine ID: {record.machine_id}")
        print(f"Shift: {record.shift}")
        print(f"Total Production: {record.total_count}")
        print(f"Good Count: {record.good_count}")
        print(f"Rejected Count: {record.rejected_count}")
        print(f"Availability: {record.availability * 100:.2f}%")
        print(f"Performance: {record.performance * 100:.2f}%")
        print(f"Quality: {record.quality * 100:.2f}%")
        print(f"OEE: {record.oee * 100:.2f}%")
        print("-" * 40)


def display_classified_stops():
    path = DOMAIN_DIR / "classified_stops.csv"
    print("\n========== CLASSIFIED STOP RECORDS ==========")

    if not path.exists():
        print("No classification records found.")
        return

    with path.open("r", newline="", encoding="utf-8-sig") as file:
        records = [ClassifiedStop.from_dict(row) for row in csv.DictReader(file)]

    if not records:
        print("No classified stops available.")
        return

    for record in records:
        print(f"Machine ID: {record.machine_id}")
        print(f"Stop ID: {record.stop_id}")
        print(f"Duration: {record.duration_s} seconds")
        print(f"Category: {record.category}")
        print(f"Reason Code: {record.reason_code}")
        print(f"Classified By: {record.classified_by}")
        print(f"Status: {record.classification_status}")
        print("-" * 40)


def main():
    while True:
        display_menu()
        choice = input("\nEnter your choice: ").strip()

        if choice == "0":
            #view_machines()
            view_machine_data()
        elif choice == "1":
            detect_stops()
        elif choice == "2":
            classify_major_stops()
            display_classified_stops()
        elif choice == "3":
            display_production_records()
        elif choice == "4":
            detect_data_gaps()
            view_data_gaps()
        elif choice == "5":
            detect_counter_resets()
        elif choice == "6":
            calculate_oee()
        elif choice == "7":
            view_machine_report()
        elif choice == "8":
            print("Exiting machine monitoring system.")
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
