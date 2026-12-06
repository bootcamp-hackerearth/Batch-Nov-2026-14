
from datetime import datetime, time, timedelta

from src.config import (
    DATA_GAP_THRESHOLD_SECONDS,
    GAP_ALERT_MINUTES,
    MINOR_STOP_SECONDS,
    SHIFT_A_START,
    SHIFT_B_START,
    SHIFT_C_START,
    plant_timezone
)
from src.models.machine_event import MachineEvent


class OEEService:

    SHIFT_DURATION_MINUTES = 480
    MAX_READING_INTERVAL_SECONDS = DATA_GAP_THRESHOLD_SECONDS
    GAP_ALERT_THRESHOLD_SECONDS = GAP_ALERT_MINUTES * 60
    MAJOR_STOP_THRESHOLD_SECONDS = MINOR_STOP_SECONDS

    # --------------------------------------------------
    # 1. Basic OEE Calculation
    # --------------------------------------------------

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

        if run_time < 0 or run_time > planned_production_time:
            raise ValueError("Invalid run time")

        if total_count < 0 or good_count < 0:
            raise ValueError("Production values cannot be negative")

        if good_count > total_count:
            raise ValueError("Good count cannot exceed total count")

        if ideal_cycle_time <= 0:
            raise ValueError("Ideal cycle time must be positive")

        availability = run_time / planned_production_time

        performance = (
            ((ideal_cycle_time / 60) * total_count) / run_time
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

    # --------------------------------------------------
    # 2. Shift Identification
    # --------------------------------------------------

    def get_shift_window(self, timestamp: datetime):
        if timestamp.tzinfo is not None:
            timestamp = timestamp.astimezone(plant_timezone())

        starts = {
            "A": time.fromisoformat(SHIFT_A_START),
            "B": time.fromisoformat(SHIFT_B_START),
            "C": time.fromisoformat(SHIFT_C_START)
        }
        current_time = timestamp.time().replace(tzinfo=None)
        shift_date = timestamp.date()

        if starts["A"] <= current_time < starts["B"]:
            shift = "A"
            start = datetime.combine(shift_date, starts["A"], timestamp.tzinfo)
            end = datetime.combine(shift_date, starts["B"], timestamp.tzinfo)
        elif starts["B"] <= current_time < starts["C"]:
            shift = "B"
            start = datetime.combine(shift_date, starts["B"], timestamp.tzinfo)
            end = datetime.combine(shift_date, starts["C"], timestamp.tzinfo)
        elif current_time >= starts["C"]:
            shift = "C"
            start = datetime.combine(shift_date, starts["C"], timestamp.tzinfo)
            end = datetime.combine(
                shift_date + timedelta(days=1),
                starts["A"],
                timestamp.tzinfo
            )
        else:
            shift = "C"
            end = datetime.combine(shift_date, starts["A"], timestamp.tzinfo)
            start = datetime.combine(
                shift_date - timedelta(days=1),
                starts["C"],
                timestamp.tzinfo
            )

        return {
            "shift": shift,
            "start": start,
            "end": end
        }

    # --------------------------------------------------
    # 3. Counter Difference and Reset Detection
    # --------------------------------------------------

    def calculate_counter_differences(self, records, machine_id):

        total_count = 0
        good_count = 0
        reset_events = []

        for previous, current in zip(records, records[1:]):

            interval = (
                current.timestamp - previous.timestamp
            ).total_seconds()

            # Ignore invalid intervals and data gaps.
            if (
                interval <= 0
                or interval > self.MAX_READING_INTERVAL_SECONDS
            ):
                continue

            # Total production counter
            if current.part_count >= previous.part_count:

                total_count += (
                    current.part_count - previous.part_count
                )

            else:
                # Counter reset: new value is production after reset.
                total_count += current.part_count

                reset_events.append(
                    MachineEvent(
                        event="counter_reset",
                        timestamp=current.timestamp,
                        machine_id=machine_id,
                        details="part_count counter reset"
                    )
                )

            # Good production counter
            if current.good_count >= previous.good_count:

                good_count += (
                    current.good_count - previous.good_count
                )

            else:
                good_count += current.good_count

                reset_events.append(
                    MachineEvent(
                        event="counter_reset",
                        timestamp=current.timestamp,
                        machine_id=machine_id,
                        details="good_count counter reset"
                    )
                )

        return total_count, good_count, reset_events

    def detect_data_gaps(self, readings, machine_id=None):
        readings_by_machine = {}
        for reading in readings:
            if machine_id is None or reading.machine_id == machine_id:
                readings_by_machine.setdefault(
                    reading.machine_id, []
                ).append(reading)

        gaps = []
        for current_machine_id, records in readings_by_machine.items():
            records.sort(key=lambda reading: reading.timestamp)
            for previous, current in zip(records, records[1:]):
                interval = (
                    current.timestamp - previous.timestamp
                ).total_seconds()
                if interval > self.MAX_READING_INTERVAL_SECONDS:
                    gaps.append({
                        "machine_id": current_machine_id,
                        "start_time": previous.timestamp,
                        "end_time": current.timestamp,
                        "duration_seconds": interval,
                        "status": "unknown",
                        "alert":interval > self.GAP_ALERT_THRESHOLD_SECONDS
                    })
        return gaps

    # --------------------------------------------------
    # 4. Stop Classification
    # --------------------------------------------------

    def classify_stop(self, duration_seconds):

        if duration_seconds >= self.MAJOR_STOP_THRESHOLD_SECONDS:
            return "MAJOR"

        return "MINOR"

    # --------------------------------------------------
    # 5. Calculate OEE from Machine Readings
    # --------------------------------------------------

    def calculate_oee_from_readings(
        self,
        readings,
        machine_id,
        timestamp,
        ideal_cycle_time
    ):

        window = self.get_shift_window(timestamp)

        # Filter readings for the selected machine and shift.
        records = [
            reading for reading in readings
            if reading.machine_id == machine_id
            and window["start"] <= reading.timestamp < window["end"]
        ]

        records.sort(key=lambda reading: reading.timestamp)

        if len(records) < 2:
            raise ValueError(
                "At least two readings are required for OEE calculation"
            )

        # Calculate production and detect counter resets.
        total_count, good_count, reset_events = (
            self.calculate_counter_differences(records, machine_id)
        )

        if good_count > total_count:
            raise ValueError("Good count cannot exceed total count")

        planned_stop_seconds = 0
        major_stop_seconds = 0
        minor_stop_seconds = 0
        data_gap_seconds = 0

        current_stop_duration = 0

        # Examine consecutive readings.
        for previous, current in zip(records, records[1:]):

            interval = (
                current.timestamp - previous.timestamp
            ).total_seconds()

            if interval <= 0:
                continue

            # Data gap: exclude unknown time.
            if interval >= self.MAX_READING_INTERVAL_SECONDS:   
                if current_stop_duration > 0:
                    stop_type = self.classify_stop(
                        current_stop_duration
                    )

                    if stop_type == "MAJOR":
                        major_stop_seconds += current_stop_duration
                    else:
                        minor_stop_seconds += current_stop_duration

                    current_stop_duration = 0

                data_gap_seconds += interval
                continue

            # Planned downtime.
            if previous.state == "PLANNED_STOP":

                planned_stop_seconds += interval
                current_stop_duration = 0

            # Unplanned downtime.
            elif previous.state == "STOP":

                current_stop_duration += interval

                # Stop ends when the next state is not STOP.
                if current.state != "STOP":

                    stop_type = self.classify_stop(
                        current_stop_duration
                    )

                    if stop_type == "MAJOR":
                        major_stop_seconds += current_stop_duration
                    else:
                        minor_stop_seconds += current_stop_duration

                    current_stop_duration = 0

            else:
                current_stop_duration = 0

        # A stop still continuing at the last reading is not
        # classified yet because its final duration is unknown.

        result = self.calculate_shift_oee(
            shift=window["shift"],
            planned_stop_minutes=planned_stop_seconds / 60,
            major_stop_minutes=major_stop_seconds / 60,
            minor_stop_minutes=minor_stop_seconds / 60,
            data_gap_minutes=data_gap_seconds / 60,
            total_count=total_count,
            good_count=good_count,
            ideal_cycle_time=ideal_cycle_time
        )

        result["reset_events"] = reset_events

        return result

    # --------------------------------------------------
    # 6. Shift OEE Calculation
    # --------------------------------------------------

    def calculate_shift_oee(
        self,
        shift,
        planned_stop_minutes,
        major_stop_minutes,
        minor_stop_minutes,
        data_gap_minutes,
        total_count,
        good_count,
        ideal_cycle_time
    ):

        shift_duration = self.SHIFT_DURATION_MINUTES

        if min(
            planned_stop_minutes,
            major_stop_minutes,
            minor_stop_minutes,
            data_gap_minutes
        ) < 0:
            raise ValueError("Stop and data gap durations cannot be negative")

        if planned_stop_minutes + data_gap_minutes >= shift_duration:
            raise ValueError("Insufficient planned production time")

        planned_production_time = (
            shift_duration
            - planned_stop_minutes
            - data_gap_minutes
        )

        if major_stop_minutes > planned_production_time:
            raise ValueError("Major stop time exceeds planned production time")

        run_time = planned_production_time - major_stop_minutes

        result = self.calculate_oee(
            planned_production_time=planned_production_time,
            run_time=run_time,
            total_count=total_count,
            good_count=good_count,
            ideal_cycle_time=ideal_cycle_time
        )

        result.update({
            "shift": shift,
            "shift_duration": shift_duration,
            "planned_stop_minutes": planned_stop_minutes,
            "major_stop_minutes": major_stop_minutes,
            "minor_stop_minutes": minor_stop_minutes,
            "data_gap_minutes": data_gap_minutes,
            "planned_production_time": planned_production_time,
            "run_time": run_time,
            "total_count": total_count,
            "good_count": good_count
        })

        return result
