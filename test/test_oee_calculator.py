from src.oee_calculator import calculate_oee


def test_calculate_oee():

    machine_data = {
        "M001": {
            "ppt": 100,
            "runtime": 80,
            "ideal_cycle_time": 1,
            "total_count": 70,
            "good_count": 60
        }
    }

    result = calculate_oee(machine_data)

    assert result["M001"]["availability"] == 80.0
    assert result["M001"]["performance"] == 87.5
    assert result["M001"]["quality"] == 85.71
    assert result["M001"]["oee"] == 60.0

def test_calculate_oee_with_zero_values():

    machine_data = {
        "M001": {
            "ppt": 0,
            "runtime": 0,
            "ideal_cycle_time": 1,
            "total_count": 0,
            "good_count": 0
        }
    }

    result = calculate_oee(machine_data)

    assert result["M001"]["availability"] == 0
    assert result["M001"]["performance"] == 0
    assert result["M001"]["quality"] == 0
    assert result["M001"]["oee"] == 0