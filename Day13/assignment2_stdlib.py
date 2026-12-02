import json
import logging
from datetime import date, datetime, timedelta
from pathlib import Path

from gradebook import grade, parse_line

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger(__name__)


def days_until(deadline_iso: str) -> int:
    remaining: timedelta = date.fromisoformat(deadline_iso) - date.today()
    return remaining.days


def main() -> None:
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)

    scores_file = data_dir / "scores.txt"
    results_file = data_dir / "results.json"

    scores_file.write_text(
        "Alice:92\nBob:55\nCharlie:78\nDiana:84\nEthan:61\n",
        encoding="utf-8",
    )
    lines = scores_file.read_text(encoding="utf-8").splitlines()
    records = [parse_line(line) for line in lines]

    now = datetime.now().replace(microsecond=0)
    payload = {
        "generated": now.isoformat(),
        "count": len(records),
        "records": [
            {"name": name, "score": score, "grade": grade(score)}
            for name, score in records
        ],
    }

    with results_file.open("w", encoding="utf-8") as file:
        json.dump(payload, file, indent=2)

    with results_file.open("r", encoding="utf-8") as file:
        parsed = json.load(file)

    if parsed["count"] != len(parsed["records"]):
        raise ValueError("Record count does not match")

    generated = datetime.strptime(parsed["generated"], "%Y-%m-%dT%H:%M:%S")
    log.info("Generated: %s", generated.strftime("%d %b %Y, %H:%M"))
    log.info("Verified %d records", parsed["count"])

    today = date.today()
    if today.month == 12:
        next_month = date(today.year + 1, 1, 15)
    else:
        next_month = date(today.year, today.month + 1, 15)
    log.info("Days until %s: %d", next_month.isoformat(), days_until(next_month.isoformat()))

    try:
        json.loads('{"name": "Alice",}')
    except json.JSONDecodeError as error:
        log.error("Invalid JSON at position %d", error.pos)


if __name__ == "__main__":
    main()


# REFLECTION: Store ISO 8601 because it is clear and machine-readable. A date such as 29/07/26 can be interpreted differently in different date formats.
