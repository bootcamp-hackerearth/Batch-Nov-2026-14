from machine_monitoring.storage import load_json, save_json
from machine_monitoring.config import STOP_CATEGORIES
from .validation import validate_machine_id

def view_stop_records():
    events = load_json("machine_events.json", [])

    if not events:
        print("\nNo stop records found.")
        return

    machine_id = input("\nEnter Machine ID: ").strip().upper()

    if not validate_machine_id(machine_id):
        return

    machine_events = [
        event for event in events
        if event["machine_id"] == machine_id
    ]

    if not machine_events:
        print("\nNo stop records found for this machine.")
        return

    print(f"\nTotal detected stops: {len(machine_events)}")

    for event in machine_events:
        stop_type = "Minor" if event["is_minor"] else "Major"

        print(f"\nStop ID: {event['stop_id']}")
        print(f"Machine ID: {event['machine_id']}")
        print(f"Start: {event['start_ts']}")
        print(f"End: {event['end_ts']}")
        print(f"Duration: {event['duration_s']} seconds")
        print(f"Stop Type: {stop_type}")

        if not event["is_minor"]:
            print(f"Category: {event.get('category') or 'Unclassified'}")
            print(f"Reason: {event.get('reason') or 'Not provided'}")


def classify_stop_records():
    events = load_json("machine_events.json", [])

    major_stops = [
        event for event in events
        if not event["is_minor"] and not event.get("category")
    ]

    if not major_stops:
        print("\nNo unclassified major stops found.")
        return

    for event in major_stops:
        print(f"\nStop ID: {event['stop_id']}")
        print(f"Machine ID: {event['machine_id']}")
        print(f"Duration: {event['duration_s']} seconds")

        print("\nSelect stop category:")

        for index, category in enumerate(STOP_CATEGORIES, start=1):
            print(f"{index}. {category}")

        print("0. Back to Main Menu")

        while True:
            choice = input("Enter category number: ").strip()

            if choice == "0":
                save_json("machine_events.json", events)
                print("\nReturning to main menu.")
                return

            if choice.isdigit() and 1 <= int(choice) <= len(STOP_CATEGORIES):
                event["category"] = STOP_CATEGORIES[int(choice) - 1]
                break

            print("Invalid choice. Please try again.")

        while True:
            reason = input("Enter reason for the stop: ").strip()

            if reason:
                event["reason"] = reason
                break

            print("Reason cannot be empty.")

    save_json("machine_events.json", events)
    print("\nStop classifications saved successfully.")