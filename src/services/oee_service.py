
class OEEService:

    def calculate_oee(
        self,
        planned_production_time,
        run_time,
        total_count,
        good_count,
        ideal_cycle_time
    ):

        if planned_production_time <= 0:
            raise ValueError("Planned production time must be positive")

        if run_time < 0 or total_count < 0 or good_count < 0:
            raise ValueError("Production values cannot be negative")

        if good_count > total_count:
            raise ValueError("Good count cannot exceed total count")

        if ideal_cycle_time <= 0:
            raise ValueError("Ideal cycle time must be positive")

        availability = run_time / planned_production_time

        performance = (
            (ideal_cycle_time / 60 * total_count) / run_time
            if run_time > 0 else 0
        )

        quality = (
            good_count / total_count
            if total_count > 0 else 0
        )

        oee = availability * performance * quality

        return {
            "availability": availability * 100,
            "performance": performance * 100,
            "quality": quality * 100,
            "oee": oee * 100
        }
