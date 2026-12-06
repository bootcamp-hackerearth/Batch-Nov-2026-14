from datetime import datetime, date, time, timedelta, timezone
from zoneinfo import ZoneInfo

from machine_monitoring.storage import load_json
from machine_monitoring.oee import calculate_oee, calculate_shift_oee
from machine_monitoring.config import TIMEZONE
from .validation import validate_machine_id

def view_machine_oee():
    machines = load_json("machines.json", [])
    readings = load_json("machine_readings.json", [])
    stop_events = load_json("machine_events.json", [])
    data_gaps = load_json("machine_gaps.json", [])

    machine_id = input("\nEnter Machine ID: ").strip().upper()

    if not validate_machine_id(machine_id):
        return

    machine = next(
        (item for item in machines if item["machine_id"] == machine_id),
        None
    )

    try:
        result = calculate_oee(
            machine,
            readings,
            stop_events,
            data_gaps
        )
    except ValueError as error:
        print(f"\nUnable to calculate OEE: {error}")
        return

    print("\n========== MACHINE OEE REPORT ==========")
    print(f"Machine ID: {result['machine_id']}")
    print(f"Observation Time: {result['observation_time_min']} minutes")
    print(f"Planned Production Time: {result['planned_production_time_min']} minutes")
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


def view_shift_oee():
    machines = load_json("machines.json", [])
    readings = load_json("machine_readings.json", [])
    stop_events = load_json("machine_events.json", [])
    data_gaps = load_json("machine_gaps.json", [])

    machine_id = input("\nEnter Machine ID: ").strip().upper()

    if not validate_machine_id(machine_id):
        return

    machine = next(
        (item for item in machines if item["machine_id"] == machine_id),
        None
    )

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