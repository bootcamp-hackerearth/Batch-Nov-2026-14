
from datetime import datetime, timedelta


class DataGapDetector:

    def __init__(self):
        self.last_readings = {}
        self.open_gaps = {}
        self.alerted_machines = set()

    def process_reading(self, data):

        machine_id = data["machine_id"]
        timestamp = datetime.fromisoformat(data["ts"])

        result = None

        # Close an existing data gap when reading resumes
        if machine_id in self.open_gaps:

            start_time = self.open_gaps.pop(machine_id)

            duration = int(
                (timestamp - start_time).total_seconds()
            )

            result = {
                "machine_id": machine_id,
                "start_ts": start_time,
                "end_ts": timestamp,
                "duration_s": duration,
                "status": "closed"
            }

            self.alerted_machines.discard(machine_id)

        self.last_readings[machine_id] = timestamp

        return result

    def check_silence(self, machine_id, current_time):

        if machine_id not in self.last_readings:
            return None

        last_reading = self.last_readings[machine_id]

        silence_duration = (
            current_time - last_reading
        ).total_seconds()

        # Start a data gap after 60 seconds without readings
        if (
            silence_duration >= 60
            and machine_id not in self.open_gaps
        ):

            gap_start = last_reading + timedelta(seconds=60)

            self.open_gaps[machine_id] = gap_start

            return {
                "machine_id": machine_id,
                "start_ts": gap_start,
                "status": "started"
            }

        # Raise alert when total silence reaches 10 minutes
        if machine_id in self.open_gaps:

            if (
                silence_duration >= 600
                and machine_id not in self.alerted_machines
            ):

                self.alerted_machines.add(machine_id)

                return {
                    "machine_id": machine_id,
                    "status": "alert",
                    "message": "Machine data missing for more than 10 minutes"
                }

        return None
