
from datetime import datetime
from app.services.shift_management import get_shift_info, is_shift_completed

def test_shift_a():

    result = get_shift_info(datetime(2026, 12, 12, 10, 0))

    assert result["shift"] == "A"
    assert str(result["shift_date"]) == "2026-12-12"


def test_shift_b():

    result = get_shift_info(datetime(2026, 12, 12, 16, 0))

    assert result["shift"] == "B"
    assert str(result["shift_date"]) == "2026-12-12"


def test_shift_c_after_10pm():

    result = get_shift_info(datetime(2026, 12, 12, 23, 0))

    assert result["shift"] == "C"
    assert str(result["shift_date"]) == "2026-12-12"


def test_shift_c_before_6am():

    result = get_shift_info(datetime(2026, 12, 12, 2, 0))

    assert result["shift"] == "C"
    assert str(result["shift_date"]) == "2026-12-11"



def test_shift_a_completion():
    shift_date = datetime(2026, 12, 10).date()

    assert is_shift_completed(
        shift_date, "A", datetime(2026, 12, 10, 13, 59)
    ) is False

    assert is_shift_completed(
        shift_date, "A", datetime(2026, 12, 10, 14, 0)
    ) is True


def test_shift_b_completion():
    shift_date = datetime(2026, 12, 10).date()

    assert is_shift_completed(
        shift_date, "B", datetime(2026, 12, 10, 22, 0)
    ) is True


def test_shift_c_completion():
    shift_date = datetime(2026, 12, 10).date()

    assert is_shift_completed(
        shift_date, "C", datetime(2026, 12, 11, 5, 59)
    ) is False

    assert is_shift_completed(
        shift_date, "C", datetime(2026, 12, 11, 6, 0)
    ) is True

    