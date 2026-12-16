
from datetime import datetime


class PlannedStopDetector:

    def __init__(self):
        self.open_stops = {}

    def reset_after_gap(self, data):

        machine_id = data["machine_id"]
        current_state = data["state"]
        timestamp = datetime.fromisoformat(data["ts"])

        # Remove an incomplete planned stop
        self.open_stops.pop(machine_id, None)

        # Start tracking from the recovery time
        if current_state == "PLANNED_STOP":
            self.open_stops[machine_id] = timestamp

            print(f"{machine_id}: Planned stop started after data gap")

    def process_reading(self, data):

        machine_id = data["machine_id"]
        current_state = data["state"]
        timestamp = datetime.fromisoformat(data["ts"])

        # Start planned stop
        if current_state == "PLANNED_STOP":

            if machine_id not in self.open_stops:

                self.open_stops[machine_id] = timestamp

                print(f"{machine_id}: Planned stop started")

            return None

        # End planned stop
        if machine_id in self.open_stops:

            start_time = self.open_stops.pop(machine_id)

            duration = int(
                (timestamp - start_time).total_seconds()
            )

            result = {
                "machine_id": machine_id,
                "start_ts": start_time,
                "end_ts": timestamp,
                "duration_s": duration
            }

            print(f"{machine_id}: Planned stop completed")

            return result

        return None
