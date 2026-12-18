from datetime import datetime, timedelta

from app.domain.machine_state import MachineState, MachineStateRecord


def build_records(machine_id: str, start: datetime, segments: list[tuple[str, int]],
                  start_count: int = 0, cycle_s: int = 60) -> list[MachineStateRecord]:
    """segments = [("RUN", 60), ("STOP", 120), ...]; one record per second.
    The counter goes up by 1 for every `cycle_s` seconds spent in RUN."""
    records, count, run_s, t = [], start_count, 0, 0
    for state, seconds in segments:
        for _ in range(seconds):
            if state == "RUN":
                run_s += 1
                if run_s % cycle_s == 0:
                    count += 1
            records.append(MachineStateRecord(
                machine_id, start + timedelta(seconds=t), MachineState(state), count))
            t += 1
    return records