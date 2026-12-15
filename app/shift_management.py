
from datetime import datetime, timedelta


def get_shift_info(timestamp):

    current_time = timestamp.time()

    if 6 <= current_time.hour < 14:
        shift = "A"
        shift_date = timestamp.date()

    elif 14 <= current_time.hour < 22:
        shift = "B"
        shift_date = timestamp.date()

    else:
        shift = "C"

        if current_time.hour < 6:
            shift_date = timestamp.date() - timedelta(days=1)
        else:
            shift_date = timestamp.date()

    return {
        "shift": shift,
        "shift_date": shift_date
    }


def is_shift_completed(shift_date, shift, current_time):

    if shift == "A":
        shift_end = datetime.combine(
            shift_date, datetime.min.time()
        ).replace(hour=14)

    elif shift == "B":
        shift_end = datetime.combine(
            shift_date, datetime.min.time()
        ).replace(hour=22)

    elif shift == "C":
        shift_end = datetime.combine(
            shift_date + timedelta(days=1),
            datetime.min.time()
        ).replace(hour=6)

    else:
        raise ValueError("Invalid shift")

    return current_time >= shift_end
