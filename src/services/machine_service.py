from src.models.machine import Machine
from src.utils.exceptions import MachineNotFoundError

class MachineService:
    def __init__(self):
        self.machines: dict[str,Machine]= {}
        self.machine_counter = 1


    def generate_machine_id(self) -> str:
        machine_id = f"M{self.machine_counter:03d}"
        self.machine_counter += 1
        return machine_id
    
    def register_machine(self,machine_name:str):
        machine_id = self.generate_machine_id()

        machine = Machine(machine_id,machine_name)
        self.machines[machine_id]=machine

        print("Machine registered successfully!")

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