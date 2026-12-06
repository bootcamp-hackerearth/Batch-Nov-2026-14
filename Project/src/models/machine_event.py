
from dataclasses import dataclass
from datetime import datetime

@dataclass
class MachineEvent:
    event: str
    timestamp: datetime
    machine_id: str = ""
    details: str = ""
