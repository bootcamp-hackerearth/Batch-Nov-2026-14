
import pytest

from oee.domain.oee import calculate_oee


def test_calculate_oee():
    # Arrange
    planned = 480
    downtime = 15
    ideal_cycle = 30
    total = 100
    good = 95

    # Act
    result = calculate_oee(
        planned, downtime, ideal_cycle, total, good
    )

    # Assert
    assert result["run_min"] == 465
    assert result["availability"] == pytest.approx(0.96875)
    assert result["performance"] == pytest.approx(0.10752688)
    assert result["quality"] == pytest.approx(0.95)
    assert result["oee"] == pytest.approx(0.09895833)


def test_zero_planned_production_raises_error():
    with pytest.raises(ValueError):
        calculate_oee(0, 15, 30, 100, 95)
