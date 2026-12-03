from src import detect_data_gaps


def test_detect_data_gaps(tmp_path):

    csv_file = tmp_path / "machine_data.csv"

    csv_file.write_text(
        "machine_id,timestamp,machine_state,part_count\n"
        "M001,2026-12-02 06:00:00,RUN,1\n"
        "M001,2026-12-02 06:00:01,RUN,2\n"
        "M001,2026-12-02 06:00:04,RUN,3\n"
        "M001,2026-12-02 06:00:05,RUN,4\n"
    )

    result = detect_data_gaps(csv_file)

    assert len(result["M001"]) == 1

    assert result["M001"][0]["duration"] == 2
    assert result["M001"][0]["alert"] is False

def test_multiple_data_gaps(tmp_path):

    csv_file = tmp_path / "machine_data.csv"

    csv_file.write_text(
        "machine_id,timestamp,machine_state,part_count\n"
        "M001,2026-12-02 06:00:00,RUN,1\n"
        "M001,2026-12-02 06:00:03,RUN,2\n"
        "M001,2026-12-02 06:00:04,RUN,3\n"
        "M001,2026-12-02 06:00:08,RUN,4\n"
    )

    result = detect_data_gaps(csv_file)

    assert len(result["M001"]) == 2

    assert result["M001"][0]["duration"] == 2
    assert result["M001"][1]["duration"] == 3

    assert result["M001"][0]["alert"] is False
    assert result["M001"][1]["alert"] is False