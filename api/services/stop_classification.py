from api.extensions import db

def classify_stop(stop, category, reason_code, operator_id):

    # A stop must be completed before classification
    if stop.end_ts is None:
        return "Cannot classify an active stop", 409

    # Minor stops do not require classification
    if stop.is_minor:
        return "Minor stops do not require classification", 409

    # Prevent overwriting an existing classification
    if stop.category is not None:
        return "Stop is already classified", 409

    stop.category = category
    stop.reason_code = reason_code
    stop.classified_by = operator_id

    db.session.commit()

    return None, None