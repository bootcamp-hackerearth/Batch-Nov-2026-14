from datetime import datetime
from src.models.machine_event import MachineEvent
from src.utils.exceptions import(
    MachineAlreadyRunningError,
    MachineNotRunningError
)

class Machine:
    def __init__(self,machine_id:str,machine_name:str):
        self.machine_id = machine_id
        self.machine_name = machine_name
        self.status = "OFF"
        self.history : list[MachineEvent] = []

    def start(self):
        if self.status == "RUN":
            raise MachineAlreadyRunningError(
                "Machine is already running!"
            )
        else:
            self.status = "RUN"

            event = MachineEvent("START",datetime.now())
            self.history.append(event)

    

    def stop(self):
        if self.status in ("STOP","OFF"):
            raise MachineNotRunningError(
                "Machine is not running!"
            )
        else:
            self.status = "STOP"

            event = MachineEvent("STOP",datetime.now())
            self.history.append(event)

            
    
    def display_status(self):
        print("Machine ID:", self.machine_id)
        print("Machine Name:", self.machine_name)
        print("Current Status:", self.status)

    def calculate_downtime(self):
        total_downtime = 0
        stop_time = None

        for record in self.history:
            if record.event == "STOP":
                stop_time = record.timestamp

            elif record.event == "START" and stop_time is not None:
                start_time =record.timestamp

                difference = start_time -stop_time
                total_downtime += difference.total_seconds()

                stop_time = None
        return total_downtime / 60

    def get_history_events(self):
        for event in self.history:
            yield event