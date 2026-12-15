
from datetime import datetime
from uuid import uuid4


class StopDetector:

    def __init__(self):
        self.previous_states = {}
        self.open_stops = {}

    def reset_after_gap(self, data):
        machine_id = data["machine_id"]
        current_state = data["state"]

        # Discard any stop whose duration crosses an unknown interval
        self.open_stops.pop(machine_id, None)

        # Use the recovered reading as the new baseline
        self.previous_states[machine_id] = current_state

    def process_reading(self, data):

        machine_id = data["machine_id"]
        current_state = data["state"]
        timestamp = datetime.fromisoformat(data["ts"])

        previous_state = self.previous_states.get(machine_id)

        # RUN -> STOP: Start a stop event
        if previous_state == "RUN" and current_state == "STOP":

            self.open_stops[machine_id] = {
                "stop_id": str(uuid4()),
                "machine_id": machine_id,
                "start_ts": timestamp,
                "end_ts": None
            }

            print(f"{machine_id}: Stop started")

        # STOP -> RUN: Close the stop event
        elif previous_state == "STOP" and current_state == "RUN":

            stop = self.open_stops.pop(machine_id, None)

            if stop:
                stop["end_ts"] = timestamp

                duration = int(
                    (stop["end_ts"] - stop["start_ts"]).total_seconds()
                )

                stop["duration_s"] = duration
                stop["is_minor"] = duration < 300

                print(f"{machine_id}: Stop completed")

                self.previous_states[machine_id] = current_state
                return stop

        self.previous_states[machine_id] = current_state

        return None
