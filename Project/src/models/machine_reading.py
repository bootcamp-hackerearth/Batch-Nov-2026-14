
from dataclasses import dataclass
from datetime import datetime

@dataclass
class MachineReading:
    machine_id: str
    state: str
    part_count: int
    timestamp: datetime
    good_count: int = 0
