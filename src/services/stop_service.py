
class StopService:

    MINOR_STOP_LIMIT = 300

    def calculate_downtime(self, readings):
        stops = []
        machine_readings = {}

        # Separate readings by machine
        for reading in readings:
            machine_readings.setdefault(
                reading.machine_id, []
            ).append(reading)

        # Calculate stops independently
        for machine_id, records in machine_readings.items():

            records.sort(key=lambda r: r.timestamp)
            stop_start = None

            for reading in records:

                if reading.state == "STOP" and stop_start is None:
                    stop_start = reading.timestamp

                elif reading.state == "RUN" and stop_start is not None:

                    duration = (
                        reading.timestamp - stop_start
                    ).total_seconds()

                    stops.append({
                        "machine_id": machine_id,
                        "start_time": stop_start,
                        "end_time": reading.timestamp,
                        "duration_seconds": duration,
                        "type": (
                            "MINOR"
                            if duration < self.MINOR_STOP_LIMIT
                            else "MAJOR"
                        )
                    })

                    stop_start = None

        return stops

    def get_total_downtime(self, stops):
        return sum(
            stop["duration_seconds"]
            for stop in stops
        )
