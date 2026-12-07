from __future__ import annotations

from datetime import date, datetime, timedelta
import json
import logging
from pathlib import Path

from gradebook import grade, parse_line

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
)
log = logging.getLogger(__name__)


def run_results_pipeline(data_dir: Path) -> Path:
    """Write scores.txt, parse via gradebook, export results.json, and verify round-trip."""
    data_dir.mkdir(exist_ok=True)
    scores_path = data_dir / "scores.txt"
    results_path = data_dir / "results.json"

    raw_scores = "\n".join(
        [
            "alice: 92",
            "bob: 55",
            "charlie: 78",
            "diana: 88",
            "evan: 61",
        ]
    )
    scores_path.write_text(raw_scores + "\n", encoding="utf-8")

    lines = scores_path.read_text(encoding="utf-8").splitlines()
    parsed_tuples = [parse_line(line) for line in lines if line.strip()]

    now_iso = datetime.now().isoformat(timespec="seconds")
    payload = {
        "generated": now_iso,
        "count": len(parsed_tuples),
        "records": [
            {"name": name, "score": score, "grade": grade(score)}
            for name, score in parsed_tuples
        ],
    }

    with results_path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    with results_path.open("r", encoding="utf-8") as f:
        reloaded = json.load(f)

    assert reloaded["count"] == len(reloaded["records"]), "Record count mismatch!"

    generated_dt = datetime.strptime(reloaded["generated"], "%Y-%m-%dT%H:%M:%S")
    human_timestamp = generated_dt.strftime("%d %b %Y, %H:%M")
    log.info(
        "Verified %d records in %s (generated: %s)",
        reloaded["count"],
        results_path,
        human_timestamp,
    )
    return results_path


def days_until(deadline_iso: str) -> int:
    """Return number of days from today until the given ISO date string (YYYY-MM-DD)."""
    target = date.fromisoformat(deadline_iso)
    delta: timedelta = target - date.today()
    return delta.days


def demonstrate_bad_json() -> None:
    """Attempt to parse malformed JSON and log exact position metadata."""
    broken_json = '{"name": "Alice", "score": }'
    try:
        json.loads(broken_json)
    except json.JSONDecodeError as exc:
        log.error(
            "Failed to decode JSON at line %d, column %d (char pos %d): %s",
            exc.lineno,
            exc.colno,
            exc.pos,
            exc.msg,
        )


def scan_json_files(data_dir: Path) -> None:
    """Stretch: Glob all *.json files under data/ and log their 'generated' timestamps."""
    corrupt_file = data_dir / "corrupt.json"
    corrupt_file.write_text("{invalid json", encoding="utf-8")

    for json_file in sorted(data_dir.glob("*.json")):
        try:
            content = json.loads(json_file.read_text(encoding="utf-8"))
            log.info(
                "Scanned %s -> generated=%s",
                json_file.name,
                content.get("generated", "N/A"),
            )
        except json.JSONDecodeError as exc:
            log.warning("Skipping unreadable JSON file %s: %s", json_file.name, exc.msg)


if __name__ == "__main__":
    data_folder = Path("data")
    run_results_pipeline(data_folder)

    next_month_date = (date.today().replace(day=1) + timedelta(days=32)).replace(day=15)
    log.info(
        "Days until %s: %d days",
        next_month_date.isoformat(),
        days_until(next_month_date.isoformat()),
    )

    demonstrate_bad_json()
    scan_json_files(data_folder)
