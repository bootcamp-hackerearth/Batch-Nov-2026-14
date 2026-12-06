from machine_monitoring.storage import load_json
from .validation import validate_machine_id

def view_data_gaps():
    gaps = load_json("machine_gaps.json", [])

    if not gaps:
        print("\nNo data gaps detected.")
        return

    machine_id = input("\nEnter Machine ID: ").strip().upper()

    if not validate_machine_id(machine_id):
        return

    machine_gaps = [
        gap for gap in gaps
        if gap["machine_id"] == machine_id
    ]

    if not machine_gaps:
        print("\nNo data gaps found for this machine.")
        return

    print(f"\nTotal data gaps: {len(machine_gaps)}")

    for gap in machine_gaps:
        print(f"\nMachine ID: {gap['machine_id']}")
        print(f"Start: {gap['start_ts']}")
        print(f"End: {gap['end_ts']}")
        print(f"Duration: {gap['duration_s']} seconds")

        if gap["alert"]:
            print("Alert: Data gap exceeded 10 minutes.")


def view_counter_events():
    events = load_json("counter_events.json", [])

    if not events:
        print("\nNo counter resets detected.")
        return

    machine_id = input("\nEnter Machine ID: ").strip().upper()

    if not validate_machine_id(machine_id):
        return

    machine_events = [
        event for event in events
        if event["machine_id"] == machine_id
    ]

    if not machine_events:
        print("\nNo counter resets found for this machine.")
        return

    print(f"\nTotal counter resets: {len(machine_events)}")

    for event in machine_events:
        print(f"\nMachine ID: {event['machine_id']}")
        print(f"Timestamp: {event['ts']}")
        print(f"Previous Count: {event['previous_count']}")
        print(f"New Count: {event['new_count']}")
        print(f"Count Increment: {event['increment']}")
        print(f"Event: {event['event']}")