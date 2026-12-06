from datetime import datetime

from src.models.machine import Machine
from src.models.machine_event import MachineEvent
from src.utils.exceptions import MachineNotFoundError

class MachineService:
    def __init__(self):
        self.machines: dict[str,Machine]= {}
        self.machine_counter = 1


    def generate_machine_id(self) -> str:
        machine_id = f"M{self.machine_counter:03d}"
        self.machine_counter += 1
        return machine_id
    
    def register_machine(
        self,
        machine_name: str,
        line_id: str = "LINE-01",
        ideal_cycle_s: float = 60.0,
        opc_endpoint: str = ""
    ):
        if not machine_name.strip():
            raise ValueError("Machine name is required")
        if ideal_cycle_s <= 0:
            raise ValueError("Ideal cycle time must be positive")

        machine_id = self.generate_machine_id()

        machine = Machine(
            machine_id,
            machine_name,
            line_id=line_id,
            ideal_cycle_s=ideal_cycle_s,
            opc_endpoint=opc_endpoint
        )
        self.machines[machine_id]=machine

        print("Machine registered successfully!")
        return machine_id

    def restore_machines(self, records):
        machines = {}
        for machine_id, record in records.items():
            machine = Machine(
                machine_id=machine_id,
                machine_name=record["machine_name"],
                line_id=record.get("line_id", "LINE-01"),
                ideal_cycle_s=record.get("ideal_cycle_s", 60.0),
                opc_endpoint=record.get("opc_endpoint", "")
            )
            machine.status = record["status"]
            machine.history = [
                MachineEvent(
                    event=event["event"],
                    timestamp=datetime.fromisoformat(event["timestamp"]),
                    machine_id=machine_id,
                    details=event.get("details", "")
                )
                for event in record.get("history", [])
            ]
            machines[machine_id] = machine

        self.machines = machines
        numeric_ids = [
            int(machine_id[1:])
            for machine_id in machines
            if machine_id.startswith("M") and machine_id[1:].isdigit()
        ]
        self.machine_counter = max(numeric_ids, default=0) + 1

    def get_machine(self,machine_id:str):
        if machine_id not in self.machines:
            raise MachineNotFoundError(
                f"Machine {machine_id} not found !"
            )
        return self.machines[machine_id]
    
    def get_machine_iterator(self):
        return iter(self.machines.values())

    def start_machine(self,machine_id:str):
        machine =self.get_machine(machine_id)
        machine.start()

    def stop_machine(self,machine_id:str):
        machine =self.get_machine(machine_id)
        machine.stop()

    def display_all_machines(self):
        if not self.machines:
            print("No machine registered!")
            return

        for machine in self.machines.values():
            machine.display_status()
            print("--------------------")