import json
import time
from datetime import timedelta

from src.config import MAX_SAMPLE_SLIP_SECONDS, plant_now
from src.models.machine_event import MachineEvent
from src.services.data_service import DataService
from src.services.machine_service import MachineService
from src.services.oee_service import OEEService
from src.services.simulator_service import SimulatorService
from src.services.stop_service import StopService
from src.utils.exceptions import (
    MachineAlreadyRunningError,
    MachineNotFoundError,
    MachineNotRunningError
)


def _read_stop_classifications(data_service):
    classifications = {}
    for event in data_service.load_events():
        if event.event != "stop_classified":
            continue
        details = json.loads(event.details)
        classifications[details["stop_id"]] = details
    return classifications


def _get_stops(readings, stop_service, classifications):
    stops = stop_service.calculate_downtime(readings)
    for stop in stops:
        classification = classifications.get(stop["stop_id"])
        if classification:
            stop.update({
                "category": classification["category"],
                "reason_code": classification["reason_code"],
                "classified_by": classification["classified_by"]
            })
    return stops


def _display_oee(
    machine_service,
    readings,
    oee_service,
    data_service
):
    machine_id = input("Enter Machine ID: ").strip()
    machine = machine_service.get_machine(machine_id)
    machine_readings = [
        reading for reading in readings
        if reading.machine_id == machine_id
    ]
    if not machine_readings:
        print("No readings available for this machine.")
        return

    timestamp = max(reading.timestamp for reading in machine_readings)
    print("First reading:", min(
            r.timestamp for r in machine_readings
        ))

    print("Last reading:", max(
            r.timestamp for r in machine_readings
        ))

    print("Number of readings:", len(machine_readings))

    print("Ideal cycle time:", machine.ideal_cycle_s)
    result = oee_service.calculate_oee_from_readings(
        readings=readings,
        machine_id=machine_id,
        timestamp=timestamp,
        ideal_cycle_time=machine.ideal_cycle_s
    )
    print(f"\nOEE for {machine.machine_name} ({machine_id})")
    for key in ("availability", "performance", "quality", "oee"):
        print(f"{key.title()}: {result[key]:.2f}%")
    print(
        f"Shift {result['shift']} | run time: "
        f"{result['run_time']:.1f} min | output: "
        f"{result['total_count']} total, {result['good_count']} good"
    )
    if result["reset_events"]:
        data_service.save_events(result["reset_events"])
        print(f"Counter reset events: {len(result['reset_events'])}")
    

def _display_stops(readings, stop_service, classifications):
    stops = _get_stops(readings, stop_service, classifications)
    if not stops:
        print("No stops found.")
        return

    for index, stop in enumerate(stops, start=1):
        state = (
            "gap-limited"
            if stop.get("data_gap_after")
            else ("ongoing" if stop.get("ongoing") else "closed")
        )
        category = stop.get("category") or "unclassified"
        print(
            f"{index}. {stop['machine_id']} | {state} | "
            f"{stop['type']} | {stop['duration_seconds']:.0f}s | "
            f"{category} | {stop.get('reason_code') or '-'}"
        )


def _classify_stop(
    readings,
    stop_service,
    data_service,
    classifications
):
    stops = _get_stops(readings, stop_service, classifications)
    candidates = [
        stop for stop in stops
        if stop["duration_seconds"] >= stop_service.MINOR_STOP_LIMIT
        and stop.get("end_time") is not None
        and not stop.get("data_gap_after")
        and not stop.get("category")
    ]
    if not candidates:
        print("No completed, unclassified major stops are available.")
        return

    for index, stop in enumerate(candidates, start=1):
        print(
            f"{index}. {stop['machine_id']} | "
            f"{stop['duration_seconds']:.0f}s | "
            f"ended {stop['end_time'].isoformat()}"
        )

    selected = int(input("Select stop number: ").strip()) - 1
    if selected < 0 or selected >= len(candidates):
        raise ValueError("Invalid stop number")

    category = input(
        "Category (equipment/material/changeover/operator/quality/other): "
    ).strip().lower()
    reason_code = input("Reason code: ").strip()
    classified_by = input("Classified by: ").strip()
    stop = stop_service.classify_stop(
        stop=candidates[selected],
        category=category,
        reason_code=reason_code,
        classified_by=classified_by,
        classified_at=plant_now()
    )

    details = {
        "stop_id": stop["stop_id"],
        "category": stop["category"],
        "reason_code": stop["reason_code"],
        "classified_by": stop["classified_by"]
    }
    data_service.save_events([
        MachineEvent(
            event="stop_classified",
            machine_id=stop["machine_id"],
            timestamp=plant_now(),
            details=json.dumps(details)
        )
    ])
    classifications[stop["stop_id"]] = details
    print("Stop classification saved.")


def _display_data_gaps(readings, oee_service, data_service):
    gaps = oee_service.detect_data_gaps(readings)
    if not gaps:
        print("No data gaps detected.")
        return

    data_service.save_events([
        MachineEvent(
            event="data_gap",
            machine_id=gap["machine_id"],
            timestamp=gap["end_time"],
            details=json.dumps({
                "start_time": gap["start_time"].isoformat(),
                "duration_seconds": gap["duration_seconds"],
                "status": gap["status"]
            })
        )
        for gap in gaps
    ])
    for gap in gaps:
        print(
            f"ALERT | {gap['machine_id']} | "
            f"{gap['start_time'].isoformat()} - "
            f"{gap['end_time'].isoformat()} | "
            f"{gap['duration_seconds']:.0f}s | {gap['status']}"
        )


def _display_dashboard(
    machine_service,
    readings,
    oee_service,
    stop_service,
    classifications
):
    latest_by_machine = {}
    for reading in readings:
        current = latest_by_machine.get(reading.machine_id)
        if current is None or reading.timestamp > current:
            latest_by_machine[reading.machine_id] = reading.timestamp

    if not latest_by_machine:
        print("No readings available for the dashboard.")
        return

    print("\nLatest shift OEE")
    for machine_id, timestamp in sorted(latest_by_machine.items()):
        machine = machine_service.get_machine(machine_id)
        try:
            result = oee_service.calculate_oee_from_readings(
                readings,
                machine_id,
                timestamp,
                machine.ideal_cycle_s
            )
        except ValueError as error:
            print(f"{machine_id}: unavailable ({error})")
            continue
        print(
            f"{machine_id} | Shift {result['shift']} | "
            f"OEE {result['oee']:.2f}% | "
            f"A {result['availability']:.2f}% | "
            f"P {result['performance']:.2f}% | "
            f"Q {result['quality']:.2f}% | "
            f"Output: {result['total_count']} total, "
            f"{result['good_count']} good"
        )

    cutoff = plant_now() - timedelta(days=7)
    stops = _get_stops(readings, stop_service, classifications)
    pareto = stop_service.calculate_pareto(stops, cutoff)

    print("\nStop-time Pareto (last 7 days)")
    if not pareto:
        print("No classified stops in the last 7 days.")
    else:
        for category, duration in sorted(
            pareto.items(),
            key=lambda item: item[1],
            reverse=True
        ):
            print(f"{category}: {duration / 60:.1f} min")


def _collect_machine_data(
    simulator,
    collected_readings,
    data_service,
    oee_service
):
    now = plant_now()
    shift_start = _next_shift_start(now, oee_service)

    wait_seconds = max(0, (shift_start - now).total_seconds())
    if wait_seconds:
        print(
            "Waiting for the next shift to begin at "
            f"{shift_start.isoformat()}."
        )
        time.sleep(wait_seconds)

    duration_seconds = oee_service.SHIFT_DURATION_MINUTES * 60
    print("Collecting readings for the full 8-hour shift.")
    readings = simulator.collect_readings(duration_seconds)
    collected_readings.extend(readings)
    data_service.save_readings(collected_readings)
    print("Shift readings saved.")
    if simulator.integrity_alerts:
        data_service.save_events(simulator.integrity_alerts)
        print(
            "Sampling integrity alerts recorded: "
            f"{len(simulator.integrity_alerts)}"
        )


def _next_shift_start(now, oee_service):
    current_shift = oee_service.get_shift_window(now)
    shift_start = current_shift["start"]
    if (now - shift_start).total_seconds() > MAX_SAMPLE_SLIP_SECONDS:
        return current_shift["end"]
    return shift_start


def _display_demo_shift(machine_service, oee_service):
    if not machine_service.machines:
        print("Register a machine before generating demo data.")
        return

    demo_start = _next_shift_start(plant_now(), oee_service)
    demo_simulator = SimulatorService(machine_service)
    readings = demo_simulator.collect_readings(
        oee_service.SHIFT_DURATION_MINUTES * 60,
        virtual_start=demo_start,
        assume_running=True
    )
    timestamp = readings[-1].timestamp

    print(
        "\nDEMO SHIFT OEE "
        "(simulated; machines assumed RUN; not saved)"
    )
    for machine_id, machine in machine_service.machines.items():
        result = oee_service.calculate_oee_from_readings(
            readings=readings,
            machine_id=machine_id,
            timestamp=timestamp,
            ideal_cycle_time=machine.ideal_cycle_s
        )
        print(f"\n{machine.machine_name} ({machine_id})")
        for key in ("availability", "performance", "quality", "oee"):
            print(f"{key.title()}: {result[key]:.2f}%")
        print(
            f"Output: {result['total_count']} total, "
            f"{result['good_count']} good"
        )


def _register_machine(machine_service):
    machine_name = input("Machine name: ").strip()
    line_id = input("Line ID [LINE-01]: ").strip() or "LINE-01"
    cycle_input = input("Ideal cycle seconds [60]: ").strip()
    ideal_cycle_s = float(cycle_input) if cycle_input else 60.0
    opc_endpoint = input("OPC UA endpoint (optional): ").strip()
    machine_id = machine_service.register_machine(
        machine_name,
        line_id=line_id,
        ideal_cycle_s=ideal_cycle_s,
        opc_endpoint=opc_endpoint
    )
    print(f"Machine ID: {machine_id}")


def main():
    machine_service = MachineService()
    data_service = DataService()
    oee_service = OEEService()
    stop_service = StopService()
    collected_readings = data_service.load_readings()

    saved_machines = data_service.load_data()
    if saved_machines:
        machine_service.restore_machines(saved_machines)
    else:
        machine_service.register_machine("Cutting Machine")
        machine_service.register_machine("Drilling Machine")
        machine_service.register_machine("Welding Machine")
    simulator = SimulatorService(machine_service)
    classifications = _read_stop_classifications(data_service)

    actions = {
        "1": lambda: machine_service.display_all_machines(),
        "2": lambda: machine_service.start_machine(
            input("Enter Machine ID: ").strip()
        ),
        "3": lambda: machine_service.stop_machine(
            input("Enter Machine ID: ").strip()
        ),
        "4": lambda: _collect_machine_data(
            simulator,
            collected_readings,
            data_service,
            oee_service
        ),
        "5": lambda: _save_project_data(
            data_service,
            machine_service,
            collected_readings
        ),
        "6": lambda: _display_oee(
            machine_service,
            collected_readings,
            oee_service,
            data_service
        ),
        "7": lambda: _display_stops(
            collected_readings,
            stop_service,
            classifications
        ),
        "8": lambda: _classify_stop(
            collected_readings,
            stop_service,
            data_service,
            classifications
        ),
        "9": lambda: _display_data_gaps(
            collected_readings,
            oee_service,
            data_service
        ),
        "10": lambda: _display_dashboard(
            machine_service,
            collected_readings,
            oee_service,
            stop_service,
            classifications
        ),
        "11": lambda: _register_machine(machine_service),
        "12": lambda: _display_demo_shift(
            machine_service,
            oee_service
        )
    }

    while True:
        print("\n========== MACHINE MONITORING SYSTEM ==========")
        print("1. Display All Machines")
        print("2. Start Machine")
        print("3. Stop Machine")
        print("4. Collect Machine Data (next full 8-hour shift)")
        print("5. Save Machine Data")
        print("6. Calculate Shift OEE")
        print("7. List Stops")
        print("8. Classify a Major Stop")
        print("9. List Data Gaps")
        print("10. Dashboard (OEE and 7-day Stop Pareto)")
        print("11. Register Machine")
        print("12. Generate Demo Shift OEE (instant, not saved)")
        print("0. Exit")

        choice = input("\nSelect an option: ").strip()
        if choice == "0":
            print("Exiting Machine Monitoring System...")
            break
        action = actions.get(choice)
        if action is None:
            print("Invalid choice. Try again.")
            continue

        try:
            action()
        except (
            MachineAlreadyRunningError,
            MachineNotFoundError,
            MachineNotRunningError,
            ValueError
        ) as error:
            print(f"Error: {error}")


def _save_project_data(data_service, machine_service, readings):
    machine_data = data_service.serialize_machines(
        machine_service.machines
    )
    data_service.save_data(machine_data)
    data_service.save_readings(readings)
    print("Machine data and readings saved successfully.")


if __name__ == "__main__":
    main()
