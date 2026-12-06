from datetime import datetime
from .config import MINOR_STOP_SECONDS
from .models import StopEvent

def detect_stops(readings: list[dict]) -> list[StopEvent]:
    stop_events = []
    stop_id = 1

    machine_readings: dict[str, list[dict]] = {}
    
    for reading in readings:
        machine_id = reading["machine_id"]

        if machine_id not in machine_readings:
            machine_readings[machine_id] = []

        machine_readings[machine_id].append(reading)

    for machine_id, records in machine_readings.items():
        records.sort(key=lambda record: record["ts"])

        previous_state = None
        stop_start = None

        for record in records:
            current_state = record["state"]
            timestamp = datetime.fromisoformat(record["ts"])

            if previous_state == "RUN" and current_state == "STOP":
                stop_start = timestamp

            elif previous_state == "STOP" and current_state == "RUN":
                if stop_start is not None:
                    duration = int((timestamp - stop_start).total_seconds())

                    stop_event = StopEvent(
                        stop_id=stop_id,
                        machine_id=machine_id,
                        start_ts=stop_start,
                        end_ts=timestamp,
                        duration_s=duration,
                        is_minor=duration < MINOR_STOP_SECONDS
                    )

                    stop_events.append(stop_event)
                    stop_id += 1
                    stop_start = None

            previous_state = current_state

    return stop_events