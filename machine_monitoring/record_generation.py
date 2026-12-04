
from .storage import load_json, save_json
from .stops import detect_stops
from .gaps import detect_data_gaps
from .counters import calculate_production_counts


def generate_stop_records():
    existing_events = load_json("machine_events.json")

    # Preserve existing stop classifications.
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
