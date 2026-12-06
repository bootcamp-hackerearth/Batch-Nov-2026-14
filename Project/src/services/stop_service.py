
from datetime import timedelta

from src.config import (
    CLASSIFY_DEADLINE_MINUTES,
    GAP_ALERT_MINUTES,
    MINOR_STOP_SECONDS
)


class StopService:

    MINOR_STOP_LIMIT = MINOR_STOP_SECONDS
    MAX_READING_INTERVAL_SECONDS = GAP_ALERT_MINUTES * 60
    VALID_CATEGORIES = {
        "equipment",
        "material",
        "changeover",
        "operator",
        "quality",
        "other"
    }

    def calculate_downtime(self, readings):
        stops = []
        machine_readings = {}

        # Separate readings by machine
        for reading in readings:
            machine_readings.setdefault(
                reading.machine_id, []
            ).append(reading)

        # Process each machine independently
        for machine_id, records in machine_readings.items():

            records.sort(key=lambda r: r.timestamp)

            stop_start = None
            stop_state = None

            for index, reading in enumerate(records):
                current_state = reading.state

                if index:
                    previous_reading = records[index - 1]
                    interval = (
                        reading.timestamp - previous_reading.timestamp
                    ).total_seconds()
                    if interval > self.MAX_READING_INTERVAL_SECONDS:
                        if stop_state is not None:
                            duration = (
                                previous_reading.timestamp - stop_start
                            ).total_seconds()
                            stop_type = (
                                "PLANNED"
                                if stop_state == "PLANNED_STOP"
                                else (
                                    "MINOR"
                                    if duration < self.MINOR_STOP_LIMIT
                                    else "MAJOR"
                                )
                            )
                            stops.append({
                                "stop_id": (
                                    f"{machine_id}:"
                                    f"{stop_start.isoformat()}"
                                ),
                                "machine_id": machine_id,
                                "start_time": stop_start,
                                "end_time": previous_reading.timestamp,
                                "duration_seconds": duration,
                                "type": stop_type,
                                "category": None,
                                "reason_code": None,
                                "classified_by": None,
                                "data_gap_after": True
                            })
                            stop_start = None
                            stop_state = None

                # If a stop is active and the state changes,
                # close the previous stop.
                if stop_state is not None and current_state != stop_state:

                    duration = (
                        reading.timestamp - stop_start
                    ).total_seconds()

                    if stop_state == "PLANNED_STOP":
                        stop_type = "PLANNED"
                    elif duration < self.MINOR_STOP_LIMIT:
                        stop_type = "MINOR"
                    else:
                        stop_type = "MAJOR"

                    stops.append({
                        "stop_id": (
                            f"{machine_id}:"
                            f"{stop_start.isoformat()}"
                        ),
                        "machine_id": machine_id,
                        "start_time": stop_start,
                        "end_time": reading.timestamp,
                        "duration_seconds": duration,
                        "type": stop_type,
                        "category": None,
                        "reason_code": None,
                        "classified_by": None
                    })

                    stop_start = None
                    stop_state = None

                # Start a new stop
                if current_state in ("STOP", "PLANNED_STOP") and stop_state is None:
                    stop_start = reading.timestamp
                    stop_state = current_state

            # Handle a stop that is still active at the last reading
            if stop_state is not None:
                last_timestamp = records[-1].timestamp

                duration = (
                    last_timestamp - stop_start
                ).total_seconds()

                stops.append({
                    "stop_id": (
                        f"{machine_id}:"
                        f"{stop_start.isoformat()}"
                    ),
                    "machine_id": machine_id,
                    "start_time": stop_start,
                    "end_time": None,
                    "duration_seconds": duration,
                    "type": (
                        "PLANNED"
                        if stop_state == "PLANNED_STOP"
                        else (
                            "MINOR"
                            if duration < self.MINOR_STOP_LIMIT
                            else "MAJOR"
                        )
                    ),
                    "ongoing": True,
                    "category": None,
                    "reason_code": None,
                    "classified_by": None
                })

        return stops

    def classify_stop(
        self,
        stop,
        category,
        reason_code,
        classified_by,
        classified_at
    ):
        if stop["duration_seconds"] < self.MINOR_STOP_LIMIT:
            raise ValueError("Minor stops cannot be classified")
        if stop.get("end_time") is None:
            raise ValueError("An ongoing stop cannot be classified")
        if category not in self.VALID_CATEGORIES:
            raise ValueError("Invalid stop category")
        if not reason_code.strip():
            raise ValueError("A reason code is required")
        if not classified_by.strip():
            raise ValueError("A classifier name is required")

        deadline = stop["end_time"] + timedelta(
            minutes=CLASSIFY_DEADLINE_MINUTES
        )
        if classified_at > deadline:
            raise ValueError("Stop classification deadline has passed")

        stop.update({
            "category": category,
            "reason_code": reason_code.strip(),
            "classified_by": classified_by.strip()
        })
        return stop

    def get_total_downtime(self, stops):
        return sum(
            stop["duration_seconds"]
            for stop in stops
        )

    def calculate_pareto(self, stops, since):
        totals = {}
        for stop in stops:
            end_time = stop.get("end_time")
            category = stop.get("category")
            if (
                end_time is None
                or end_time < since
                or not category
            ):
                continue
            totals[category] = (
                totals.get(category, 0) + stop["duration_seconds"]
            )
        return dict(
            sorted(totals.items(), key=lambda item: item[1], reverse=True)
        )
