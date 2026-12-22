
import pytest

from app.services.oee_calculation import calculate_oee


def test_oee_calculation():

    # Arrange
    data = {
        "shift_minutes": 480,
        "planned_stop_minutes": 30,
        "major_stop_minutes": 50,
        "ideal_cycle_s": 60,
        "total_count": 360,
        "good_count": 340
    }

    # Act
    result = calculate_oee(**data)

    # Assert
    assert result["planned_production_time"] == 450
    assert result["run_time"] == 400
    assert result["availability"] == 88.9
    assert result["performance"] == 90.0
    assert result["quality"] == 94.4
    assert result["oee"] == 75.6


def test_oee_with_data_gap():

    result = calculate_oee(
        shift_minutes=480,
        planned_stop_minutes=30,
        major_stop_minutes=50,
        ideal_cycle_s=60,
        total_count=360,
        good_count=340,
        gap_minutes=10
    )

    assert result["planned_production_time"] == 440
    assert result["run_time"] == 390


def test_invalid_good_count():

    with pytest.raises(ValueError):
        calculate_oee(
            shift_minutes=480,
            planned_stop_minutes=30,
            major_stop_minutes=50,
            ideal_cycle_s=60,
            total_count=100,
            good_count=120
        )


def test_negative_planned_stop():

    with pytest.raises(ValueError):
        calculate_oee(480, -10, 50, 60, 360, 340)


def test_negative_major_stop():

    with pytest.raises(ValueError):
        calculate_oee(480, 30, -10, 60, 360, 340)


def test_negative_gap():

    with pytest.raises(ValueError):
        calculate_oee(480, 30, 50, 60, 360, 340, -10)


def test_invalid_ideal_cycle():

    with pytest.raises(ValueError):
        calculate_oee(480, 30, 50, 0, 360, 340)


def test_invalid_shift_duration():

    with pytest.raises(ValueError):
        calculate_oee(0, 30, 50, 60, 360, 340)


def test_planned_time_cannot_be_zero():

    with pytest.raises(ValueError):
        calculate_oee(480, 300, 50, 60, 360, 340, 180)


def test_run_time_cannot_be_zero():

    with pytest.raises(ValueError):
        calculate_oee(
            shift_minutes=480,
            planned_stop_minutes=30,
            major_stop_minutes=450,
            ideal_cycle_s=60,
            total_count=360,
            good_count=340
        )
