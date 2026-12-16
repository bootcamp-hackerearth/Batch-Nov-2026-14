
def calculate_oee(
    shift_minutes,
    planned_stop_minutes,
    major_stop_minutes,
    ideal_cycle_s,
    total_count,
    good_count,
    gap_minutes=0
):
    # Validate shift duration
    if shift_minutes <= 0:
        raise ValueError("Shift duration must be positive")

    # Validate stop and gap durations
    if planned_stop_minutes < 0:
        raise ValueError("Planned stop minutes cannot be negative")

    if major_stop_minutes < 0:
        raise ValueError("Major stop minutes cannot be negative")

    if gap_minutes < 0:
        raise ValueError("Gap minutes cannot be negative")

    # Validate ideal cycle time
    if ideal_cycle_s <= 0:
        raise ValueError("Ideal cycle time must be positive")

    # Validate production counts
    if total_count <= 0:
        raise ValueError("Total count must be positive")

    if good_count < 0 or good_count > total_count:
        raise ValueError("Invalid good count")

    # Calculate planned production time
    planned_production_time = (
        shift_minutes - planned_stop_minutes - gap_minutes
    )

    if planned_production_time <= 0:
        raise ValueError(
            "Planned production time must be positive"
        )

    # Calculate run time
    run_time = planned_production_time - major_stop_minutes

    if run_time <= 0:
        raise ValueError("Run time must be positive")

    # OEE calculations
    availability = run_time / planned_production_time

    performance = (
        (ideal_cycle_s * total_count / 60) / run_time
    )

    quality = good_count / total_count

    oee = availability * performance * quality

    return {
        "planned_production_time": planned_production_time,
        "run_time": run_time,
        "availability": round(availability * 100, 1),
        "performance": round(performance * 100, 1),
        "quality": round(quality * 100, 1),
        "oee": round(oee * 100, 1)
    }
