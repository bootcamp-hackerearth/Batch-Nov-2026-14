
import pytest

from src import calculate_total_production


def test_calculate_total_production(tmp_path):
    csv_file = tmp_path / "machine_data.csv"

    csv_file.write_text(
        "machine_id,timestamp,machine_state,part_count\n"
        "M001,2026-12-02 06:00:00,RUN,1\n"
        "M001,2026-12-02 06:00:01,RUN,2\n"
        "M001,2026-12-02 06:00:02,RUN,3\n"
        "M001,2026-12-02 06:00:03,RUN,4\n"
        "M002,2026-12-02 06:00:00,RUN,1\n"
        "M002,2026-12-02 06:00:01,RUN,2\n"
        "M002,2026-12-02 06:00:02,RUN,0\n"
        "M002,2026-12-02 06:00:03,RUN,1\n"
    )

    result = calculate_total_production(csv_file)

    assert result == {
        "M001": 3,
        "M002": 2
    }

def test_multiple_counter_resets(tmp_path):

    csv_file = tmp_path / "machine_data.csv"

    csv_file.write_text(
        "machine_id,timestamp,machine_state,part_count\n"
        "M001,2026-12-02 06:00:00,RUN,100\n"
        "M001,2026-12-02 06:00:01,RUN,105\n"
        "M001,2026-12-02 06:00:02,RUN,110\n"
        "M001,2026-12-02 06:00:03,RUN,0\n"
        "M001,2026-12-02 06:00:04,RUN,3\n"
        "M001,2026-12-02 06:00:05,RUN,0\n"
        "M001,2026-12-02 06:00:06,RUN,4\n"
    )

    result = calculate_total_production(csv_file)

    assert result["M001"] == 17

def test_empty_csv(tmp_path):

    csv_file = tmp_path / "machine_data.csv"

    csv_file.write_text(
        "machine_id,timestamp,machine_state,part_count\n"
    )

    result = calculate_total_production(csv_file)

    assert result == {}

def test_file_not_found():
    with pytest.raises(FileNotFoundError):
        calculate_total_production("invalid_file.csv")