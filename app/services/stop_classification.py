
from datetime import timedelta


ALLOWED_CATEGORIES = [
    "equipment",
    "material",
    "changeover",
    "operator",
    "quality",
    "other"
]


def classify_stop(
    stop_event,
    category,
    reason_code,
    operator_id,
    classified_at
):

    # Minor stops cannot be classified
    if stop_event["duration_s"] < 300:
        raise ValueError("Minor stops do not require classification")
    
    # Prevent duplicate classification
    if stop_event.get("category") and stop_event.get("reason_code"):
        raise ValueError("Stop is already classified")

    # Validate category
    if category not in ALLOWED_CATEGORIES:
        raise ValueError("Invalid stop category")

    # Validate reason code
    if not reason_code or not reason_code.strip():
        raise ValueError("Reason code is required")

    # Classification deadline: 15 minutes after stop ends
    deadline = stop_event["end_ts"] + timedelta(minutes=15)

    if classified_at > deadline:
        raise ValueError("Classification deadline has expired")

    # Update existing stop event
    stop_event["category"] = category
    stop_event["reason_code"] = reason_code
    stop_event["classified_by"] = operator_id

    return stop_event


def get_unclassified_stops(stop_events, current_time):

    unclassified = []

    for stop in stop_events:

        # Ignore minor stops
        if stop["duration_s"] < 300:
            continue

        # Ignore stops that are already classified
        if stop.get("category") and stop.get("reason_code"):
            continue

        # Check 15-minute deadline
        deadline = stop["end_ts"] + timedelta(minutes=15)

        if current_time > deadline:
            unclassified.append(stop)

    return unclassified
