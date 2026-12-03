import json 
from pathlib import Path


class DataService:

    def __init__(self):
        self.file_path = Path("data/machines.json")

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

        except json.JSONDecodeError:
            print("Error: Json file contains invalid data!")
            return{}

    def serialize_machines(self,machines):
        data = {}

        for machine_id, machine in machines.items():
            data[machine_id] = {
                "machine_name":machine.machine_name,
                "status":machine.status,
                "history": [
                    {
                        "event":event.event,
                        "timestamp":event.timestamp.isoformat()
                    }
                    for event in machine.history
                ]
            }
        return data

    
    def save_readings(self, readings):
        readings_path = Path("data/machine_readings.json")
        readings_path.parent.mkdir(parents=True, exist_ok=True)

        data = [
            {
                "machine_id": reading.machine_id,
                "state": reading.state,
                "part_count": reading.part_count,
                "timestamp": reading.timestamp.isoformat()
            }
            for reading in readings
        ]

        with open(readings_path, "w") as file:
            json.dump(data, file, indent=4)


    def load_readings(self):
        readings_path = Path("data/machine_readings.json")

        if not readings_path.exists():
            return []

        with open(readings_path, "r") as file:
            return json.load(file)
