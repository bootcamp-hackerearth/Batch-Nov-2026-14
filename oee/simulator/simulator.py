import argparse
import math
import random
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Iterator, Optional

from domain.machine import Machine
from domain.machine_state import MachineState, MachineStateRecord

Z_20 = -0.8416212335729143      # z-score of the 20th percentile


class MachineSimulator:
    """Per-second states and counts for several machines (seed 42 by default).

    - stop durations are lognormal, 20% of stops shorter than 300 s
    - allow_gaps=True drops ~1% of seconds at random
    - blackouts={"M2": (start_s, duration_s)} silences a machine (controller offline)
    - reset_offsets={"M1": [1800]} resets that machine's counter at those seconds
    """

    def __init__(self, machines: list[Machine], start: Optional[datetime] = None,
                 hours: float = 1.0, seed: int = 42, allow_gaps: bool = True,
                 missing_rate: float = 0.01, blackouts: Optional[dict] = None,
                 reset_offsets: Optional[dict] = None, initial_count: int = 0,
                 mean_run_s: float = 1200, planned_prob: float = 0.12,
                 reject_rate: float = 0.03, stop_sigma: float = 0.8):
        if not isinstance(hours, (int, float)) or not math.isfinite(hours) or hours <= 0:
            raise ValueError("hours must be a positive number")
        if not 0 <= missing_rate <= 1:
            raise ValueError("missing_rate must be between 0 and 1")
        if not 0 <= planned_prob <= 1:
            raise ValueError("planned_prob must be between 0 and 1")
        if not 0 <= reject_rate <= 1:
            raise ValueError("reject_rate must be between 0 and 1")
        for blackout in (blackouts or {}).values():
            if not isinstance(blackout, (list, tuple)) or len(blackout) != 2:
                raise ValueError("each blackout must contain a start and duration")
            start_s, duration_s = blackout
            if start_s < 0 or duration_s < 0:
                raise ValueError("blackout start and duration must be non-negative")
        self.machines = machines
        self.start = start or datetime(2026, 12, 10, 0, 30, tzinfo=timezone.utc)  # 06:00 IST
        self.seconds = int(hours * 3600)
        self.seed = seed
        self.allow_gaps = allow_gaps
        self.missing_rate = missing_rate
        self.blackouts = blackouts or {}
        self.reset_offsets = reset_offsets or {}
        self.initial_count = initial_count
        self.mean_run_s = mean_run_s
        self.planned_prob = planned_prob
        self.reject_rate = reject_rate
        self.stop_sigma = stop_sigma

    @property
    def end(self) -> datetime:
        return self.start + timedelta(seconds=self.seconds)

    # ---- durations -------------------------------------------------------
    def _run_duration(self, rng: random.Random) -> int:
        return max(60, int(rng.expovariate(1 / self.mean_run_s)))

    def _stop_duration(self, rng: random.Random) -> int:
        mu = math.log(300) - Z_20 * self.stop_sigma
        return int(min(3600, max(10, rng.lognormvariate(mu, self.stop_sigma))))

    def _next_state(self, state: MachineState, rng: random.Random):
        if state == MachineState.RUN:
            if rng.random() < self.planned_prob:
                return MachineState.PLANNED_STOP, int(rng.uniform(300, 600))
            return MachineState.STOP, self._stop_duration(rng)
        return MachineState.RUN, self._run_duration(rng)

    # ---- one machine, one value per second -------------------------------
    def _machine_stream(self, index: int, machine: Machine):
        rng = random.Random(self.seed + index)
        efficiency = rng.uniform(0.92, 1.0)            # speed loss -> performance < 100%
        cycle = float(machine.ideal_cycle_s)
        resets = set(self.reset_offsets.get(machine.machine_id, []))
        count, progress = self.initial_count, 0.0
        state, remaining = MachineState.RUN, self._run_duration(rng)

        for t in range(self.seconds):
            if t in resets:
                count, progress = 0, 0.0
            rejects = 0
            if state == MachineState.RUN:
                progress += efficiency / cycle
                if progress >= 1.0:
                    progress -= 1.0
                    count += 1
                    if rng.random() < self.reject_rate:
                        rejects = 1
            yield state, count, rejects
            remaining -= 1
            if remaining <= 0:
                state, remaining = self._next_state(state, rng)

    # ---- merged stream ---------------------------------------------------
    def iter_records(self) -> Iterator[MachineStateRecord]:
        streams = [self._machine_stream(i, m) for i, m in enumerate(self.machines)]
        miss_rngs = [random.Random(self.seed + 1000 + i) for i in range(len(self.machines))]
        for t in range(self.seconds):
            ts = self.start + timedelta(seconds=t)
            for m, stream, miss in zip(self.machines, streams, miss_rngs):
                state, count, rejects = next(stream)
                dropped = miss.random() < self.missing_rate and self.allow_gaps
                b = self.blackouts.get(m.machine_id)
                if b and b[0] <= t < b[0] + b[1]:
                    dropped = True
                if not dropped:
                    yield MachineStateRecord(m.machine_id, ts, state, count, rejects)


def _default_machines() -> list[Machine]:
    return [Machine(f"M{i}", "L1", Decimal("60")) for i in (1, 2, 3)]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--no-gaps", action="store_true")
    ap.add_argument("--blackout", help="e.g. M2:20 = M2 silent for 20 min, from minute 10")
    args = ap.parse_args()

    blackouts = {}
    if args.blackout:
        mid, minutes = args.blackout.split(":")
        blackouts[mid] = (600, int(minutes) * 60)

    sim = MachineSimulator(_default_machines(), hours=args.hours, seed=args.seed,
                           allow_gaps=not args.no_gaps, blackouts=blackouts)
    rows: dict = {}
    for r in sim.iter_records():
        info = rows.setdefault(r.machine_id, {"rows": 0, "last_count": 0, "states": {}})
        info["rows"] += 1
        info["last_count"] = r.total_count
        info["states"][r.state.value] = info["states"].get(r.state.value, 0) + 1
    for mid, info in rows.items():
        print(mid, info)