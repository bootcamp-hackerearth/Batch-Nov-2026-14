from datetime import datetime, date, time, timedelta, timezone
from zoneinfo import ZoneInfo

from machine_monitoring.simulator import generate_initial_data
from machine_monitoring.storage import load_json, save_json
from machine_monitoring.stops import detect_stops
from machine_monitoring.gaps import detect_data_gaps
from machine_monitoring.counters import calculate_production_counts
from machine_monitoring.oee import calculate_oee, calculate_shift_oee
from machine_monitoring.config import TIMEZONE


def generate_stop_records():
    existing_events = load_json("machine_events.json")

    # Keep existing records instead of overwriting them.
    if existing_events is not None:
        return

    readings = load_json("machine_readings.json", [])
    stops = detect_stops(readings)

    events_data = []

    for stop in stops:
        events_data.append({
            "stop_id": stop.stop_id,
            "machine_id": stop.machine_id,
            "start_ts": stop.start_ts.isoformat(),
            "end_ts": stop.end_ts.isoformat(),
            "duration_s": stop.duration_s,
            "is_minor": stop.is_minor,
            "category": None,
            "reason": None
        })

    save_json("machine_events.json", events_data)


def generate_data_quality_records():
    readings = load_json("machine_readings.json", [])
    machines = load_json("machines.json", [])

    # Detect and save data gaps.
    gaps = detect_data_gaps(readings)

    gap_records = []

    for gap in gaps:
        gap_records.append({
            "machine_id": gap.machine_id,
            "start_ts": gap.start_ts.isoformat(),
            "end_ts": gap.end_ts.isoformat(),
            "duration_s": gap.duration_s,
            "alert": gap.alert
        })

    save_json("machine_gaps.json", gap_records)

    # Detect and save counter resets.
    counter_records = []

    for machine in machines:
        _, _, counter_events = calculate_production_counts(
            readings,
            machine["machine_id"]
        )

        for event in counter_events:
            counter_records.append({
                "machine_id": event.machine_id,
                "ts": event.ts.isoformat(),
                "previous_count": event.previous_count,
                "new_count": event.new_count,
                "increment": event.increment,
                "event": "counter_reset"
            })

    save_json("counter_events.json", counter_records)


def view_machines():
    machines = load_json("machines.json", [])

    if not machines:
        print("\nNo machine records found.")
        return

    print("\n========== MACHINES ==========")

    for machine in machines:
        print(f"\nMachine ID: {machine['machine_id']}")
        print(f"Line ID: {machine['line_id']}")
        print(f"Ideal Cycle Time: {machine['ideal_cycle_s']} seconds")


def view_production_records():
    readings = load_json("machine_readings.json", [])

    if not readings:
        print("\nNo production records found.")
        return

    machine_id = input("\nEnter Machine ID: ").strip().upper()

    machine_readings = [
        reading for reading in readings
        if reading["machine_id"] == machine_id
    ]

    if not machine_readings:
        print("\nNo records found for this machine.")
        return

    machine_readings.sort(key=lambda reading: reading["ts"])

    print(f"\nTotal records: {len(machine_readings)}")
    print("\nShowing the latest 10 records:")

    for reading in machine_readings[-10:]:
        print(
            f"Timestamp: {reading['ts']} | "
            f"State: {reading['state']} | "
            f"Total Count: {reading['total_count']}"
        )


def view_stop_records():
    events = load_json("machine_events.json", [])

    if not events:
        print("\nNo stop records found.")
        return

    machine_id = input("\nEnter Machine ID: ").strip().upper()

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

    categories = [
        "Equipment",
        "Material",
        "Changeover",
        "Operator",
        "Quality",
        "Other"
    ]

    for event in major_stops:
        print(f"\nStop ID: {event['stop_id']}")
        print(f"Machine ID: {event['machine_id']}")
        print(f"Duration: {event['duration_s']} seconds")

        print("\nSelect stop category:")

        for index, category in enumerate(categories, start=1):
            print(f"{index}. {category}")

        print("0. Back to Main Menu")

        while True:
            choice = input("Enter category number: ").strip()

            if choice == "0":
                save_json("machine_events.json", events)
                print("\nReturning to main menu.")
                return

            if choice.isdigit() and 1 <= int(choice) <= len(categories):
                event["category"] = categories[int(choice) - 1]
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


def view_machine_oee():
    machines = load_json("machines.json", [])
    readings = load_json("machine_readings.json", [])
    stop_events = load_json("machine_events.json", [])

    machine_id = input("\nEnter Machine ID: ").strip().upper()

    machine = next(
        (item for item in machines if item["machine_id"] == machine_id),
        None
    )

    if machine is None:
        print("\nMachine not found.")
        return

    try:
        result = calculate_oee(machine, readings, stop_events)
    except ValueError as error:
        print(f"\nUnable to calculate OEE: {error}")
        return

    print("\n========== MACHINE OEE REPORT ==========")
    print(f"Machine ID: {result['machine_id']}")
    print(f"Observation Time: {result['observation_time_min']} minutes")
    print(f"Planned Production Time: {result['planned_production_time_min']} minutes")
    print(f"Run Time: {result['run_time_min']} minutes")
    print(f"Major Stop Time: {result['major_stop_time_min']} minutes")

    print("\nProduction:")
    print(f"Total Count: {result['total_count']}")
    print(f"Good Count: {result['good_count']}")

    print("\nOEE Metrics:")
    print(f"Availability: {result['availability']}%")
    print(f"Performance: {result['performance']}%")
    print(f"Quality: {result['quality']}%")
    print(f"Overall OEE: {result['oee']}%")


def view_shift_oee():
    machines = load_json("machines.json", [])
    readings = load_json("machine_readings.json", [])
    stop_events = load_json("machine_events.json", [])
    data_gaps = load_json("machine_gaps.json", [])

    machine_id = input("\nEnter Machine ID: ").strip().upper()

    machine = next(
        (item for item in machines if item["machine_id"] == machine_id),
        None
    )

    if machine is None:
        print("\nMachine not found.")
        return

    date_input = input("Enter shift date (YYYY-MM-DD): ").strip()

    try:
        shift_date = date.fromisoformat(date_input)
    except ValueError:
        print("\nInvalid date. Use YYYY-MM-DD.")
        return

    print("\nSelect Shift:")
    print("1. Shift A (06:00 - 14:00)")
    print("2. Shift B (14:00 - 22:00)")
    print("3. Shift C (22:00 - 06:00)")

    shift_choice = input("Enter shift number: ").strip()

    shift_times = {
        "1": ("A", time(6, 0), time(14, 0)),
        "2": ("B", time(14, 0), time(22, 0)),
        "3": ("C", time(22, 0), time(6, 0))
    }

    if shift_choice not in shift_times:
        print("\nInvalid shift selection.")
        return

    shift_name, start_time, end_time = shift_times[shift_choice]

    plant_timezone = ZoneInfo(TIMEZONE)

    shift_start = datetime.combine(
        shift_date,
        start_time,
        tzinfo=plant_timezone
    )

    end_date = shift_date

    if end_time <= start_time:
        end_date += timedelta(days=1)

    shift_end = datetime.combine(
        end_date,
        end_time,
        tzinfo=plant_timezone
    )

    # Readings are stored in UTC; convert shift boundaries to UTC.
    shift_start = shift_start.astimezone(timezone.utc)
    shift_end = shift_end.astimezone(timezone.utc)

    machine_readings = [
        reading for reading in readings
        if reading["machine_id"] == machine_id
    ]

    if not machine_readings:
        print("\nNo readings found for this machine.")
        return

    machine_readings.sort(key=lambda reading: reading["ts"])

    first_reading = datetime.fromisoformat(machine_readings[0]["ts"])
    last_reading = datetime.fromisoformat(machine_readings[-1]["ts"])

    # Use only the part of the shift covered by available readings.
    available_start = max(shift_start, first_reading)
    available_end = min(
        shift_end,
        last_reading + timedelta(seconds=1)
    )

    if available_end <= available_start:
        print("\nNo readings are available for the selected shift.")
        return

    try:
        result = calculate_shift_oee(
            machine,
            readings,
            stop_events,
            data_gaps,
            available_start,
            available_end
        )
    except (ValueError, KeyError) as error:
        print(f"\nUnable to calculate shift OEE: {error}")
        return

    print("\n========== SHIFT OEE REPORT ==========")
    print(f"Machine ID: {result['machine_id']}")
    print(f"Shift: {shift_name}")
    print(f"Available Data Window: {available_start} to {available_end}")
    print(f"Observation Time: {result['observation_time_min']} minutes")
    print(
        f"Planned Production Time: "
        f"{result['planned_production_time_min']} minutes"
    )
    print(f"Run Time: {result['run_time_min']} minutes")
    print(f"Major Stop Time: {result['major_stop_time_min']} minutes")
    print(f"Data Gap Time: {result['data_gap_time_min']} minutes")

    print("\nProduction:")
    print(f"Total Count: {result['total_count']}")
    print(f"Good Count: {result['good_count']}")

    print("\nOEE Metrics:")
    print(f"Availability: {result['availability']}%")
    print(f"Performance: {result['performance']}%")
    print(f"Quality: {result['quality']}%")
    print(f"Overall OEE: {result['oee']}%")


def view_data_gaps():
    gaps = load_json("machine_gaps.json", [])

    if not gaps:
        print("\nNo data gaps detected.")
        return

    machine_id = input("\nEnter Machine ID: ").strip().upper()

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


def main():
    generate_initial_data()
    generate_stop_records()
    generate_data_quality_records()

    while True:
        print("\n==============================================")
        print("       MFG-CP-02 MACHINE MONITORING")
        print("==============================================")
        print("1. View Machines")
        print("2. View Production Records")
        print("3. View Stop Records")
        print("4. Calculate Machine OEE")
        print("5. Classify Major Stops")
        print("6. Calculate Shift OEE")
        print("7. View Data Gaps")
        print("8. View Counter Reset Events")
        print("9. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            view_machines()

        elif choice == "2":
            view_production_records()

        elif choice == "3":
            view_stop_records()

        elif choice == "4":
            view_machine_oee()

        elif choice == "5":
            classify_stop_records()

        elif choice == "6":
            view_shift_oee()

        elif choice == "7":
            view_data_gaps()

        elif choice == "8":
            view_counter_events()

        elif choice == "9":
            print("\nExiting application. Goodbye!")
            break

        else:
            print("\nInvalid choice. Please try again.")


if __name__ == "__main__":
    main()