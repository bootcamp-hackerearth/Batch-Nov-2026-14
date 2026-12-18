from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from app import create_app
from crud import MachineRepo
from app.domain.machine_state import MachineState, MachineStateRecord
from services.ingest_service import IngestService
from services.oee_service import OeeService

START = datetime(2026, 12, 10, 0, 30, tzinfo=timezone.utc)      # 06:00 IST, start of shift A
# 480 min = 400 run + 50 stop + 30 planned stop
SEGMENTS = [("RUN", 3600), ("STOP", 3000), ("RUN", 7200), ("PLANNED_STOP", 1800), ("RUN", 13200)]
TOTAL_PARTS, RUN_SECONDS, REJECTS = 360, 24000, 20               # good = 340


def build() -> list[MachineStateRecord]:
    records, t, run_s, count, rejects_left = [], 0, 0, 0, REJECTS
    for state, seconds in SEGMENTS:
        for _ in range(seconds):
            rejects = 0
            if state == "RUN":
                run_s += 1
                new_count = run_s * TOTAL_PARTS // RUN_SECONDS
                if new_count > count:
                    count = new_count
                    if rejects_left > 0:
                        rejects, rejects_left = 1, rejects_left - 1
            records.append(MachineStateRecord("T01", START + timedelta(seconds=t),
                                              MachineState(state), count, rejects))
            t += 1
    return records


def main():
    with create_app().app_context():
        if MachineRepo().get("T01") is None:
            MachineRepo().create(machine_id="T01", line_id="L1", ideal_cycle_s=Decimal("60"))
        print(IngestService().ingest_records(build()))
        print(OeeService().calculate("T01", date(2026, 12, 10), "A").to_dict())
        print("expected: planned 450, run 400, availability 0.8889, performance 0.9, "
              "quality 0.9444, oee_pct 75.6")


if __name__ == "__main__":
    main()