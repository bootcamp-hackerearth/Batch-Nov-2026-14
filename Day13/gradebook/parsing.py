class RecordFormatError(ValueError):
    pass


PASS_MARK = 60


def parse_line(raw: str) -> tuple[str, int]:
    parts = raw.split(":")

    if len(parts) != 2:
        raise RecordFormatError("Expected name:score")

    name = parts[0].strip().title()

    if not name:
        raise RecordFormatError("Name cannot be empty")

    try:
        score = int(parts[1].strip())
    except ValueError as error:
        raise RecordFormatError("Score must be an integer") from error

    return name, score


if __name__ == "__main__":
    print(parse_line("Demo:75"))

# python -m gradebook.parsing -> demo runs
# import gradebook.parsing -> demo stays silent