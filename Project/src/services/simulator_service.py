
import time
from datetime import timedelta

from src.config import MAX_SAMPLE_SLIP_SECONDS, plant_now
from src.models.machine_event import MachineEvent
from src.models.machine_reading import MachineReading


class SimulatorService:
    def __init__(self, machine_service):
        self.machine_service = machine_service
        self.part_counts = {}
        self.good_counts = {}
        self._run_seconds = {}
        self.integrity_alerts = []

    def collect_readings(
        self,
        duration_seconds=10,
        *,
        virtual_start=None,
        assume_running=False
    ):
        if duration_seconds < 1:
            raise ValueError("Collection duration must be at least one second")

        readings = []
        self.integrity_alerts = []

        for machine_id in self.machine_service.machines:
            self.part_counts.setdefault(machine_id, 0)
            self.good_counts.setdefault(machine_id, 0)
            self._run_seconds.setdefault(machine_id, 0)

        if virtual_start is None:
            print("\nStarting machine data collection...")
        else:
            print("\nGenerating virtual presentation data...")

        previous_sample_at = None
        next_sample_at = time.monotonic()
        for second in range(duration_seconds):
            sample_started_at = time.monotonic()
            if previous_sample_at is not None:
                interval = sample_started_at - previous_sample_at
                if interval > MAX_SAMPLE_SLIP_SECONDS:
                    self.integrity_alerts.append(
                        MachineEvent(
                            event="sampling_slip",
                            timestamp=plant_now(),
                            details=(
                                f"Sampling interval was {interval:.2f} seconds"
                            )
                        )
                    )

            timestamp = (
                plant_now()
                if virtual_start is None
                else virtual_start + timedelta(seconds=second)
            )
            for machine_id, machine in self.machine_service.machines.items():
                state = "RUN" if assume_running else machine.status

                if state == "RUN":
                    self._run_seconds[machine_id] += 1
                    cycle_time = max(1, round(machine.ideal_cycle_s))
                    if self._run_seconds[machine_id] % cycle_time == 0:
                        self.part_counts[machine_id] += 1
                        if self.part_counts[machine_id] % 10 != 0:
                            self.good_counts[machine_id] += 1

                reading = MachineReading(
                    machine_id=machine_id,
                    state=state,
                    part_count=self.part_counts[machine_id],
                    timestamp=timestamp,
                    good_count=self.good_counts[machine_id]
                )

                readings.append(reading)

                if (
                    second == 0
                    or second == duration_seconds - 1
                    or (
                        virtual_start is None
                        and second % 60 == 0
                    )
                ):
                    rejected = (
                        self.part_counts[machine_id]
                        - self.good_counts[machine_id]
                    )

                    print(
                        f"{machine_id} | {state} | "
                        f"Total: {self.part_counts[machine_id]} | "
                        f"Good: {self.good_counts[machine_id]} | "
                        f"Rejected: {rejected}"
                    )

            previous_sample_at = sample_started_at
            next_sample_at += 1
            if virtual_start is None:
                time.sleep(max(0, next_sample_at - time.monotonic()))

        if virtual_start is None:
            print("\nData collection completed!")
        else:
            print("\nVirtual demo data generated.")
        return readings
