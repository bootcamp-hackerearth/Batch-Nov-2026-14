
from datetime import datetime

from sqlalchemy import func


class CounterTracker:

    def __init__(self):
        self.previous_counts = {}
        self.previous_rejected_counts = {}

        self.total_production = {}
        self.total_rejected = {}

    def restore_state(self):
        """
        Restore counter baselines and cumulative totals
        from the database after a Flask restart.
        """
        from app.models import MachineReading, ShiftProduction

        # Restore cumulative production totals from persisted shifts
        production_totals = (
            ShiftProduction.query.with_entities(
                ShiftProduction.machine_id,
                func.coalesce(func.sum(ShiftProduction.total_count), 0),
                func.coalesce(func.sum(ShiftProduction.rejected_count), 0)
            )
            .group_by(ShiftProduction.machine_id)
            .all()
        )

        for machine_id, total, rejected in production_totals:
            self.total_production[machine_id] = int(total)
            self.total_rejected[machine_id] = int(rejected)

        # Restore the latest counter reading for each machine
        latest_readings = (
            MachineReading.query
            .order_by(
                MachineReading.machine_id,
                MachineReading.timestamp.desc(),
                MachineReading.id.desc()
            )
            .all()
        )

        restored_machines = set()

        for reading in latest_readings:
            machine_id = reading.machine_id

            if machine_id in restored_machines:
                continue

            self.previous_counts[machine_id] = reading.total_count
            self.previous_rejected_counts[machine_id] = reading.rejected_count

            self.total_production.setdefault(machine_id, 0)
            self.total_rejected.setdefault(machine_id, 0)

            restored_machines.add(machine_id)

    def reset_after_gap(self, data):

        machine_id = data["machine_id"]

        # Establish new counter baselines after data recovery
        self.previous_counts[machine_id] = data["total_count"]
        self.previous_rejected_counts[machine_id] = data["rejected_count"]

        # Preserve existing cumulative production totals
        self.total_production.setdefault(machine_id, 0)
        self.total_rejected.setdefault(machine_id, 0)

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

            self.total_production.setdefault(machine_id, 0)
            self.total_rejected.setdefault(machine_id, 0)

            return {
                "production": 0,
                "rejected_production": 0,
                "good_production": 0,
                "total_production": self.total_production[machine_id],
                "total_rejected": self.total_rejected[machine_id],
                "good_count": (
                    self.total_production[machine_id]
                    - self.total_rejected[machine_id]
                ),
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
