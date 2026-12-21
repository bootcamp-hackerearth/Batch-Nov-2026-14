from datetime import datetime, timezone, tzinfo, timedelta
from database_models import StopEvent
CATEGORIES = {
    "Equipment": [
        "MOTOR_FAILURE",
        "SENSOR_FAILURE",
        "MACHINE_BREAKDOWN"
    ],
    "Material":[
        "MATERIAL_SHORTAGE",
        "MATERIAL_DELAY",
        "MACHINE_BREAKDOWN"
    ],
    "Changeover": [
        "TOOL_CHANGE",
        "PRODUCT_CHANGE",
        "SETUP_CHANGE"
    ],
    "Operator": [
        "OPERATOR_UNAVAILABLE",
        "OPERATOR_ERROR"
    ],
    "Quality": [
        "QUALITY_REJECTION",
        "QUALITY_CHECK"
    ],
    "Other": [
        "OTHER_REASON"
    ]
}

class StopNotFoundError(Exception):
    pass
class MinorStopError(Exception):
    pass
class AlreadyClassifiedError(Exception):
    pass
class InvalidCategoryError(Exception):
    pass
class InvalidReasonCodeError(Exception):
    pass
class InvalidOperatorError(Exception):
    pass
def classify_stop(db, stop_id, category, reason_code, operator_id):
    stop = db.query(StopEvent).filter_by(stop_id = stop_id).first()
    if stop is None:
        raise StopNotFoundError("Stop record not found")
    # minor stops must not be classified
    if stop.is_minor or stop.duration_s < 15:
        raise MinorStopError("Minor stops need not be classified")
    if stop.category is not None:
        raise AlreadyClassifiedError("Stop is already classified")
    if category not in CATEGORIES:
        raise InvalidCategoryError("Invalid category")
    if reason_code not in CATEGORIES[category]:
        raise InvalidReasonCodeError("Invalid reason code for selected category")
    if not isinstance(operator_id, str) or not operator_id.strip():
        raise InvalidReasonCodeError("Operator ID is required")
    # database timestamps are stored as naive UTC
    end_time = stop.end_ts
    if end_time.tzinfo is not None:
        end_time = end_time.astimezone(timezone.utc).replace(tzinfo=None)
    current_time = datetime.now(timezone.utc).replace(tzinfo=None)
    deadline = end_time + timedelta(minutes=15)
    if current_time > deadline:
        classification_status = "CLASSIFIED_LATE"
    else:
        classification_status = "CLASSIFIED_ON_TIME"
    stop.category = category
    stop.reason_code = reason_code
    stop.classified_by = operator_id.strip()
    stop.classification_status = classification_status

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    return {
        "stop_id": stop.stop_id,
        "machine_id": stop.machine_id,
        "category": stop.category,
        "reason_code": stop.reason_code,
        "classified_by": stop.classified_by,
        "classification_status": stop.classification_status
    }