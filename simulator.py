import random
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import requests

from api import create_app
from api.models.machine_state_ts import MachineStateTS


API_URL = "http://127.0.0.1:5000/api/v1/ingest/states"

BATCH_SECONDS = 100

SHIFT_DURATION_HOURS = 8
SHIFT_START_HOUR = 6

MISSING_SAMPLE_RATE = 0.01

BLACKOUT_MACHINE = "M-003"
BLACKOUT_START_SECOND = 2 * 60 * 60
BLACKOUT_DURATION_SECONDS = 11 * 60

RESET_MACHINE = "M-002"
RESET_SECOND = 4 * 60 * 60

MACHINE_CONFIGS = [
    {"machine_id": "M-001", "ideal_cycle_s": 60},
    {"machine_id": "M-002", "ideal_cycle_s": 60},
    {"machine_id": "M-003", "ideal_cycle_s": 60},
]


class MachineSimulator:
    def __init__(
        self,
        machine_id,
        ideal_cycle_s,
        seed,
        total_count=0,
        good_count=0,
    ):
        self.machine_id = machine_id
        self.ideal_cycle_s = ideal_cycle_s

        self.rng = random.Random(seed)
        self.missing_rng = random.Random(seed + 1000)

        self.state = "RUN"
        self.remaining_seconds = 0

        self.running_seconds = 0
        self.total_count = total_count
        self.good_count = good_count

    def reset_counters(self):
        self.total_count = 0
        self.good_count = 0
        self.running_seconds = 0

    def generate_reading(self, timestamp):

        # Continue an existing stop.
        if self.remaining_seconds > 0:
            self.remaining_seconds -= 1

        else:
            self.state = "RUN"

            chance = self.rng.randint(1, 3600)

            if 1 <= chance <= 3:
                # Minor stop: 30 to 120 seconds.
                self.state = "STOP"
                self.remaining_seconds = self.rng.randint(30, 120) - 1

            elif chance == 4:
                # Major stop: 300 to 420 seconds.
                self.state = "STOP"
                self.remaining_seconds = self.rng.randint(300, 420) - 1

            elif chance == 5:
                # Planned stop: 300 seconds.
                self.state = "PLANNED_STOP"
                self.remaining_seconds = 299

        # Generate production only while running.
        if self.state == "RUN":
            self.running_seconds += 1

            if self.running_seconds >= self.ideal_cycle_s:
                self.running_seconds = 0
                self.total_count += 1

                # Every 20th part is rejected.
                if self.total_count % 20 != 0:
                    self.good_count += 1

        return {
            "machine_id": self.machine_id,
            "ts": timestamp.isoformat(),
            "state": self.state,
            "total_count": self.total_count,
            "good_count": self.good_count,
        }

    def should_skip_reading(self):
        return self.missing_rng.random() < MISSING_SAMPLE_RATE


def get_next_start_time():
    app = create_app()

    ist = ZoneInfo("Asia/Kolkata")
    today = datetime.now(ist).date()

    with app.app_context():

        # Find the most recent completed Shift A without readings.
        for days_back in range(1, 61):

            shift_date = today - timedelta(days=days_back)

            start_ist = datetime(
                shift_date.year,
                shift_date.month,
                shift_date.day,
                SHIFT_START_HOUR,
                0,
                tzinfo=ist,
            )

            end_ist = start_ist + timedelta(hours=SHIFT_DURATION_HOURS)

            start_utc = start_ist.astimezone(timezone.utc).replace(tzinfo=None)
            end_utc = end_ist.astimezone(timezone.utc).replace(tzinfo=None)

            existing_reading = (
                MachineStateTS.query
                .filter(
                    MachineStateTS.ts >= start_utc,
                    MachineStateTS.ts < end_utc,
                )
                .first()
            )

            if existing_reading is None:
                return start_utc.replace(tzinfo=timezone.utc)

    raise RuntimeError(
        "Could not find an empty Shift A window in the last 60 days."
    )


def get_latest_counts(start_time):
    app = create_app()
    latest_counts = {}

    start_time_utc = start_time.astimezone(timezone.utc).replace(tzinfo=None)

    with app.app_context():

        for config in MACHINE_CONFIGS:

            machine_id = config["machine_id"]

            latest_reading = (
                MachineStateTS.query
                .filter(
                    MachineStateTS.machine_id == machine_id,
                    MachineStateTS.ts < start_time_utc,
                )
                .order_by(MachineStateTS.ts.desc())
                .first()
            )

            if latest_reading:
                latest_counts[machine_id] = {
                    "total_count": latest_reading.total_count,
                    "good_count": latest_reading.good_count,
                }
            else:
                latest_counts[machine_id] = {
                    "total_count": 0,
                    "good_count": 0,
                }

    return latest_counts


def send_batch(batch):

    response = requests.post(
        API_URL,
        json=batch,
        timeout=120,
    )

    if not response.ok:
        raise RuntimeError(
            f"Ingestion failed: HTTP {response.status_code} - {response.text}"
        )

    return response.json()


def run_simulation():

    duration_seconds = SHIFT_DURATION_HOURS * 60 * 60

    # Select an empty historical Shift A.
    start_time = get_next_start_time()

    # Load existing counters before the selected shift.
    latest_counts = get_latest_counts(start_time)

    machines = [
        MachineSimulator(
            machine_id=config["machine_id"],
            ideal_cycle_s=config["ideal_cycle_s"],
            seed=42 + index,
            total_count=latest_counts[config["machine_id"]]["total_count"],
            good_count=latest_counts[config["machine_id"]]["good_count"],
        )
        for index, config in enumerate(MACHINE_CONFIGS)
    ]

    ist = ZoneInfo("Asia/Kolkata")

    end_time = start_time + timedelta(hours=SHIFT_DURATION_HOURS)

    print("\n========== SIMULATION DETAILS ==========")
    print(f"Shift: A")
    print(f"Start: {start_time.astimezone(ist)}")
    print(f"End:   {end_time.astimezone(ist)}")
    print(f"Duration: {SHIFT_DURATION_HOURS} hours")
    print(f"Machines: {len(machines)}")
    print(f"Expected readings before missing samples: "
          f"{duration_seconds * len(machines)}")

    print("\nInitial machine counters:")

    for machine_id, counts in latest_counts.items():
        print(
            f"{machine_id}: "
            f"Total = {counts['total_count']}, "
            f"Good = {counts['good_count']}"
        )

    print("\n========== SIMULATION STARTED ==========\n")

    accepted_total = 0
    batch = []

    reset_applied = False

    blackout_end = (
        BLACKOUT_START_SECOND + BLACKOUT_DURATION_SECONDS
    )

    for second in range(duration_seconds):

        timestamp = start_time + timedelta(seconds=second)

        for machine in machines:

            # Introduce one counter reset for M-002.
            if (
                machine.machine_id == RESET_MACHINE
                and second == RESET_SECOND
                and not reset_applied
            ):
                machine.reset_counters()
                reset_applied = True

                print(
                    f"\nCounter reset introduced for "
                    f"{RESET_MACHINE} at {timestamp.isoformat()}\n"
                )

            # Generate the machine reading.
            reading = machine.generate_reading(timestamp)

            # Simulate an 11-minute communication blackout.
            if (
                machine.machine_id == BLACKOUT_MACHINE
                and BLACKOUT_START_SECOND <= second < blackout_end
            ):
                continue

            # Randomly omit approximately 1% of readings.
            if machine.should_skip_reading():
                continue

            batch.append(reading)

        # Send readings in batches.
        if (
            (second + 1) % BATCH_SECONDS == 0
            or second == duration_seconds - 1
        ):

            if batch:
                result = send_batch(batch)
                accepted_total += result.get("accepted", 0)

                batch = []

        # Display progress once every hour.
        if (
            (second + 1) % 3600 == 0
            or second == duration_seconds - 1
        ):
            print(
                f"Progress: {(second + 1) // 3600} / "
                f"{SHIFT_DURATION_HOURS} hours | "
                f"Accepted: {accepted_total}"
            )

    print("\n========== SIMULATION COMPLETED ==========")

    print(f"Total readings accepted: {accepted_total}")

    print("\nFinal machine counters:")

    for machine in machines:
        print(
            f"{machine.machine_id}: "
            f"Total = {machine.total_count}, "
            f"Good = {machine.good_count}"
        )


def main():

    try:
        run_simulation()

    except requests.RequestException as error:
        print(f"\nCould not connect to Flask API: {error}")

    except RuntimeError as error:
        print(f"\n{error}")


if __name__ == "__main__":
    main()