
import pytest

from oee.domain.oee import calculate_oee


@pytest.mark.parametrize(
    "planned, downtime, ideal_cycle, total, good, expected",
    [
        (480, 15, 30, 100, 95, 0.09895833),   # M001
        (480, 40, 30, 80, 76, 0.07916667),    # M002
        (480, 20, 25, 150, 145, 0.12586806),  # M003
        (480, 10, 35, 120, 110, 0.13368056),  # M004
        (480, 30, 20, 200, 195, 0.13541667)   # M005
    ]
)
def test_calculate_oee(
    planned, downtime, ideal_cycle, total, good, expected
):
    # Arrange
    # Test values are provided by parametrize.

    # Act
    result = calculate_oee(
        planned, downtime, ideal_cycle, total, good
    )

    # Assert
    assert result["run_min"] == planned - downtime
    assert result["oee"] == pytest.approx(expected)


def test_zero_planned_production_raises_error():
    with pytest.raises(ValueError):
        calculate_oee(0, 15, 30, 100, 95)
