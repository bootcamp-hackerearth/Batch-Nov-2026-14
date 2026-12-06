import json
from pathlib import Path
from datetime import datetime
from src.config import plant_timezone
from src.models.machine_reading import MachineReading
from src.models.machine_event import MachineEvent

class DataService:

    def __init__(self):
        self.file_path = Path("data/machines.json")
        self.readings_path = Path("data/machine_readings.json")
        self.events_path = Path("data/machine_events.json")


    def save_data(self,data):
        self.file_path.parent.mkdir(parents=True,exist_ok=True)

        with open(self.file_path,"w")as file:
            json.dump(data,file,indent=4)

    def load_data(self):
        if not self.file_path.exists():
            return {}

        try:
            with open(self.file_path,"r")as file:
                return json.load(file)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"Machine data file is invalid JSON: {self.file_path}"
            ) from error

    def serialize_machines(self,machines):
        data = {}

        for machine_id, machine in machines.items():
            data[machine_id] = {
                "machine_name":machine.machine_name,
                "line_id": machine.line_id,
                "ideal_cycle_s": machine.ideal_cycle_s,
                "opc_endpoint": machine.opc_endpoint,
                "status":machine.status,
                "history": [
                    {
                        "event":event.event,
                        "timestamp":event.timestamp.isoformat(),
                        "details": event.details
                    }
                    for event in machine.history
                ]
            }
        return data


    def save_readings(self, readings):
        self.readings_path.parent.mkdir(parents=True, exist_ok=True)

        data = [
            {
                "machine_id": reading.machine_id,
                "state": reading.state,
                "part_count": reading.part_count,
                "timestamp": reading.timestamp.isoformat(),
                "good_count": reading.good_count
            }
            for reading in readings
        ]

        with open(self.readings_path, "w") as file:
            json.dump(data, file, indent=4)



    def load_readings(self):
        if not self.readings_path.exists():
            return []

        try:
            with open(self.readings_path, "r") as file:
                data = json.load(file)

            readings = []

            for item in data:
                timestamp = datetime.fromisoformat(item["timestamp"])
                if timestamp.tzinfo is None:
                    timestamp = timestamp.replace(tzinfo=plant_timezone())

                reading = MachineReading(
                    machine_id=item["machine_id"],
                    state=item["state"],
                    part_count=item["part_count"],
                    timestamp=timestamp,
                    good_count=item.get("good_count", item["part_count"])
                )

                readings.append(reading)

            return readings

        except (json.JSONDecodeError, KeyError, ValueError) as error:
            raise ValueError(
                f"Unable to load machine readings: {error}"
            ) from error


    def save_events(self, events):
        self.events_path.parent.mkdir(parents=True, exist_ok=True)

        data = []

        if self.events_path.exists():
            try:
                with open(self.events_path, "r") as file:
                    data = json.load(file)
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Machine events file is invalid JSON: {self.events_path}"
                ) from error

        known_events = {
            (
                item.get("event"),
                item.get("machine_id", ""),
                item.get("timestamp"),
                item.get("details", "")
            )
            for item in data
        }

        for event in events:
            serialized_event = {
                "event": event.event,
                "machine_id": event.machine_id,
                "timestamp": event.timestamp.isoformat(),
                "details": event.details
            }
            event_key = (
                serialized_event["event"],
                serialized_event["machine_id"],
                serialized_event["timestamp"],
                serialized_event["details"]
            )
            if event_key not in known_events:
                data.append(serialized_event)
                known_events.add(event_key)

        with open(self.events_path, "w") as file:
            json.dump(data, file, indent=4)


    def load_events(self):
        if not self.events_path.exists():
            return []

        try:
            with open(self.events_path, "r") as file:
                data = json.load(file)

            return [
                MachineEvent(
                    event=item["event"],
                    machine_id=item.get("machine_id", ""),
                    timestamp=datetime.fromisoformat(item["timestamp"]),
                    details=item.get("details", "")
                )
                for item in data
            ]

        except (json.JSONDecodeError, KeyError, ValueError) as error:
            raise ValueError(
                f"Unable to load machine events: {error}"
            ) from error
