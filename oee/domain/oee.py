
def calculate_oee(
    planned_production_min: float,
    downtime_min: float,
    ideal_cycle_s: float,
    total_count: int,
    good_count: int
) -> dict[str, float]:

    run_min = planned_production_min - downtime_min

    if planned_production_min <= 0:
        raise ValueError("Planned production time must be positive.")

    if run_min <= 0:
        raise ValueError("Running time must be positive.")

    if ideal_cycle_s <= 0:
        raise ValueError("Ideal cycle time must be positive.")

    if total_count <= 0:
        raise ValueError("Total production count must be positive.")

    if good_count < 0 or good_count > total_count:
        raise ValueError("Invalid good production count.")

    availability = run_min / planned_production_min
    performance = (ideal_cycle_s * total_count / 60) / run_min
    quality = good_count / total_count

    oee = availability * performance * quality

    return {
        "run_min": run_min,
        "availability": availability,
        "performance": performance,
        "quality": quality,
        "oee": oee
    }
