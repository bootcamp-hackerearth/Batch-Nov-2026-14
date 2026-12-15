
from datetime import datetime


class CounterTracker:

    def __init__(self):
        self.previous_counts = {}
        self.previous_rejected_counts = {}

        self.total_production = {}
        self.total_rejected = {}

    def process_reading(self, data):

        machine_id = data["machine_id"]
        current_count = data["total_count"]
        current_rejected = data["rejected_count"]

        timestamp = datetime.fromisoformat(data["ts"])

        if current_count < 0 or current_rejected < 0:
            raise ValueError("Counters cannot be negative")

        if current_rejected > current_count:
            raise ValueError("Rejected count cannot exceed total count")

        # First reading: establish baseline
        if machine_id not in self.previous_counts:

            self.previous_counts[machine_id] = current_count
            self.previous_rejected_counts[machine_id] = current_rejected

            self.total_production[machine_id] = 0
            self.total_rejected[machine_id] = 0

            return {
                "production": 0,
                "rejected_production": 0,
                "good_production": 0,
                "total_production": 0,
                "total_rejected": 0,
                "good_count": 0,
                "counter_reset": None
            }

        previous_count = self.previous_counts[machine_id]
        previous_rejected = self.previous_rejected_counts[machine_id]

        counter_reset = None

        # Calculate total production
        if current_count < previous_count:

            production = current_count

            counter_reset = {
                "machine_id": machine_id,
                "ts": timestamp,
                "event": "counter_reset",
                "counter": "total_count"
            }

        else:
            production = current_count - previous_count

        # Calculate rejected production
        if current_rejected < previous_rejected:

            rejected_production = current_rejected

            if counter_reset is None:
                counter_reset = {
                    "machine_id": machine_id,
                    "ts": timestamp,
                    "event": "counter_reset",
                    "counter": "rejected_count"
                }

        else:
            rejected_production = current_rejected - previous_rejected

        if rejected_production > production:
            raise ValueError("Rejected production cannot exceed new production")

        # Update cumulative values
        self.total_production[machine_id] += production
        self.total_rejected[machine_id] += rejected_production

        good_production = production - rejected_production
        good_count = (
            self.total_production[machine_id]
            - self.total_rejected[machine_id]
        )

        # Update previous readings
        self.previous_counts[machine_id] = current_count
        self.previous_rejected_counts[machine_id] = current_rejected

        return {
            "production": production,
            "rejected_production": rejected_production,
            "good_production": good_production,
            "total_production": self.total_production[machine_id],
            "total_rejected": self.total_rejected[machine_id],
            "good_count": good_count,
            "counter_reset": counter_reset
        }
