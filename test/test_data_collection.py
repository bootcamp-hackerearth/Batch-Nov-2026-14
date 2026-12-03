from src import collect_machine_data


def test_collect_machine_data(tmp_path):

    csv_file = tmp_path / "machine_data.csv"

    csv_file.write_text(
        "machine_id,timestamp,machine_state,part_count\n"
        "M001,2026-12-02 06:00:00,RUN,1\n"
        "M001,2026-12-02 06:00:01,RUN,2\n"
        "M001,2026-12-02 06:00:02,RUN,3\n"
        "M001,2026-12-02 06:00:03,RUN,4\n"
    )

    result = collect_machine_data(csv_file, duration_seconds=4)

    assert result["M001"]["ppt"] == 4
    assert result["M001"]["runtime"] == 4
    assert result["M001"]["total_count"] == 3
    assert result["M001"]["good_count"] == 2
    assert result["M001"]["ideal_cycle_time"] == 1