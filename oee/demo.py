from datetime import date, timedelta
from decimal import Decimal

from app.domain.classify import CATEGORIES
from app.domain.machine import Machine
from app.domain.pareto import pareto
from app.domain.pipeline import OeePipeline
from app.infrastructure.simulator.machine_sim import MachineSimulator


def main():
    machines = [Machine(f"M{i}", "L1", Decimal("60")) for i in (1, 2, 3)]
    sim = MachineSimulator(machines, hours=1, seed=42,
                           blackouts={"M2": (600, 1200)})     # M2 offline 20 min
    pipe = OeePipeline(machines)

    accepted, rejected = pipe.ingest_many(sim.iter_records())
    print(f"accepted={accepted} rejected={rejected}")

    print("\n--- Stops (>= 300 s need a category) ---")
    for s in pipe.stops.stops:
        dur = f"{s.duration_s}s" if s.duration_s is not None else "still open"
        kind = "open" if s.is_open else ("minor" if s.is_minor else "major")
        print(s.machine_id, s.start_ts.time(), dur, kind)

    print("\n--- Gaps and alerts ---")
    for g in pipe.gaps.gaps:
        print("gap", g.machine_id, g.start_ts.time(), f"{g.duration_s:.0f}s")
    for a in pipe.gaps.alerts:
        print("ALERT", a.type, a.machine_id, f"{a.gap_minutes:.1f} min")

    # classify overdue stops so the Pareto has data
    later = sim.end + timedelta(minutes=20)
    for i, s in enumerate(pipe.classifier.unclassified(now=later)):
        pipe.classifier.classify(s.stop_id, CATEGORIES[i % len(CATEGORIES)], "R01", "op1")

    print("\n--- OEE, shift A ---")
    for m in machines:
        print(pipe.calculate_oee(m.machine_id, date(2026, 12, 10), "A").to_dict())

    print("\n--- Pareto ---")
    for row in pareto(pipe.stops.stops, days=7, now=later):
        print(row)


if __name__ == "__main__":
    main()