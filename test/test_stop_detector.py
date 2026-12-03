from src import detect_stops


def test_detect_stops(tmp_path):

    csv_file = tmp_path / "machine_data.csv"

    csv_file.write_text(
        "machine_id,timestamp,machine_state,part_count\n"
        "M001,2026-12-02 06:00:00,RUN,1\n"
        "M001,2026-12-02 06:00:01,STOP,1\n"
        "M001,2026-12-02 06:00:03,RUN,2\n"
        "M001,2026-12-02 06:00:04,RUN,3\n"
        "M001,2026-12-02 06:00:05,STOP,3\n"
        "M001,2026-12-02 06:00:09,RUN,4\n"
    )

    result = detect_stops(csv_file)

    assert len(result["M001"]) == 2

    assert result["M001"][0]["duration"] == 2
    assert result["M001"][0]["type"] == "Major Stop"

    assert result["M001"][1]["duration"] == 4
    assert result["M001"][1]["type"] == "Major Stop"

def test_empty_csv(tmp_path):

    csv_file = tmp_path / "machine_data.csv"

    csv_file.write_text(
        "machine_id,timestamp,machine_state,part_count\n"
    )

    result = detect_stops(csv_file)

    assert result == {}