
import time
from datetime import datetime

from simulator.simulator import generate_machine_data
from app.services.stop_detection import StopDetector
from app.services.planned_stop import PlannedStopDetector
from app.services.data_gap import DataGapDetector
from app.services.counter_tracking import CounterTracker
from app.services.shift_aggregation import ShiftAggregator
from app.services.shift_management import is_shift_completed


stop_detector = StopDetector()
planned_stop_detector = PlannedStopDetector()
data_gap_detector = DataGapDetector()
counter_tracker = CounterTracker()
shift_aggregator = ShiftAggregator()

machine_ids = set()
reported_shifts = set()

try:
    while True:

        machine_data = generate_machine_data()

        for reading in machine_data:

            machine_id = reading["machine_id"]
            machine_ids.add(machine_id)

            # Data gap detection and recovery
            closed_gap = data_gap_detector.process_reading(reading)

            if closed_gap:

                # Reset stop detectors after data gap
                stop_detector.reset_after_gap(reading)
                planned_stop_detector.reset_after_gap(reading)

                results = shift_aggregator.add_data_gap(closed_gap)

                print("\nData Gap Closed:")
                print(closed_gap)

                for item in results:
                    print(
                        f"Shift {item['shift']}: "
                        f"Gap Minutes Added = "
                        f"{item['duration_minutes']:.2f}"
                    )

            else:

                # Unexpected stop detection
                completed_stop = stop_detector.process_reading(reading)

                if completed_stop:
                    result = shift_aggregator.add_major_stop(completed_stop)

                    print("\nUnexpected Stop Event:")
                    print(completed_stop)

                    if result:
                        for item in result:
                            print(
                                f"Shift {item['shift']}: "
                                f"Major Stop Minutes Added = "
                                f"{item['duration_minutes']:.2f}"
                            )
                    else:
                        print("Minor stop - not added to major stop minutes")

                # Planned stop detection
                completed_planned_stop = planned_stop_detector.process_reading(
                    reading
                )

                if completed_planned_stop:
                    result = shift_aggregator.add_planned_stop(
                        completed_planned_stop
                    )

                    print("\nPlanned Stop Event:")
                    print(completed_planned_stop)

                    for item in result:
                        print(
                            f"Shift {item['shift']}: "
                            f"Planned Stop Minutes Added = "
                            f"{item['duration_minutes']:.2f}"
                        )

            # Counter tracking
            counter_result = counter_tracker.process_reading(reading)

            # Shift-wise production aggregation
            shift_result = shift_aggregator.process_reading(
                reading,
                counter_result
            )

            if counter_result["production"] > 0:

                print(
                    f"{machine_id}: "
                    f"Production added = {counter_result['production']}, "
                    f"Rejected added = {counter_result['rejected_production']}, "
                    f"Good added = {counter_result['good_production']}"
                )

                print(
                    f"{machine_id}: "
                    f"Shift = {shift_result['shift']}, "
                    f"Total = {shift_result['total_count']}, "
                    f"Rejected = {shift_result['rejected_count']}, "
                    f"Good = {shift_result['good_count']}"
                )

            if counter_result["counter_reset"]:
                print("\nCounter Reset Event:")
                print(counter_result["counter_reset"])

        # Check for missing readings
        current_time = datetime.now()

        for machine_id in machine_ids:

            gap_event = data_gap_detector.check_silence(
                machine_id,
                current_time
            )

            if gap_event:
                print("\nData Gap Event:")
                print(gap_event)

        # Generate OEE reports for completed shifts
        current_time = datetime.now()

        for key, record in shift_aggregator.shift_data.items():

            machine_id, shift_date, shift = key

            if key in reported_shifts:
                continue

            if is_shift_completed(shift_date, shift, current_time):

                if record["total_count"] <= 0:
                    continue

                report = shift_aggregator.calculate_shift_oee(
                    machine_id,
                    shift_date,
                    shift
                )

                print("\n========== COMPLETED SHIFT OEE ==========")
                print(f"Machine ID  : {report['machine_id']}")
                print(f"Date        : {report['shift_date']}")
                print(f"Shift       : {report['shift']}")
                print(f"Availability: {report['availability']}%")
                print(f"Performance : {report['performance']}%")
                print(f"Quality     : {report['quality']}%")
                print(f"OEE         : {report['oee']}%")
                print("=" * 40)

                reported_shifts.add(key)

        time.sleep(1)

except KeyboardInterrupt:
    print("\nSimulator stopped.")
