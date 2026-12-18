from dataclasses import dataclass
from decimal import Decimal
from typing import Optional


@dataclass(frozen=True)
class Machine:
    machine_id: str
    line_id: str
    ideal_cycle_s: Decimal                 # ideal seconds per part
    opc_endpoint: Optional[str] = None     # None when using the simulator