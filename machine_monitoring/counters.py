
from datetime import datetime

from .models import CounterEvent


def calculate_production_counts(
    readings: list[dict],
    machine_id: str
) -> tuple[int, int, list[CounterEvent]]:

    machine_readings = [
        reading for reading in readings
        if reading["machine_id"] == machine_id
    ]

    machine_readings.sort(key=lambda reading: reading["ts"])

    if len(machine_readings) < 2:
        return 0, 0, []

    total_count = 0
    good_count = 0
    counter_events = []

    previous = machine_readings[0]

    for current in machine_readings[1:]:
        current_total = current["total_count"]
        previous_total = previous["total_count"]

        current_good = current["good_count"]
        previous_good = previous["good_count"]

        if current_total < previous_total:
            total_increment = current_total

            counter_events.append(
                CounterEvent(
                    machine_id=machine_id,
                    ts=datetime.fromisoformat(current["ts"]),
                    previous_count=previous_total,
                    new_count=current_total,
                    increment=current_total
                )
            )
        else:
            total_increment = current_total - previous_total

        if current_good < previous_good:
            good_increment = current_good
        else:
            good_increment = current_good - previous_good

        total_count += total_increment
        good_count += good_increment

        previous = current

    return total_count, good_count, counter_events
