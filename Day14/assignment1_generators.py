from collections.abc import Iterable, Iterator
from pathlib import Path
import sys
from typing import Generator, TypeVar

DAY13_DIR = Path(__file__).resolve().parent.parent / "Day13"
sys.path.insert(0, str(DAY13_DIR))

from gradebook.parsing import parse_line

T = TypeVar("T")


class Roster:
    def __init__(self, members: list[str]) -> None:
        self.members = members

    def __iter__(self) -> Iterator[str]:
        return iter(self.members)


def read_lines(path: Path, counter: list[int]) -> Generator[str, None, None]:
    with path.open(encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if line:
                counter[0] += 1
                yield line


def parse(lines: Iterable[str]) -> Generator[tuple[str, int], None, None]:
    for line in lines:
        yield parse_line(line)


def top_scorers(
    records: Iterable[tuple[str, int]], mark: int = 75
) -> Iterator[tuple[str, int]]:
    return (record for record in records if record[1] >= mark)


def flatten(*iterables: Iterable[T]) -> Generator[T, None, None]:
    for iterable in iterables:
        yield from iterable


def main() -> None:
    scores = [92, 55, 78]
    iterator = iter(scores)

    try:
        while True:
            print(next(iterator))
    except StopIteration:
        print("StopIteration caught")

    iterator = iter(scores)
    print(list(iterator))
    print(list(iterator))

    roster = Roster(["Alice", "Bob"])
    for name in roster:
        print(name)
    print(list(roster))
    first, second = roster
    print(first, second)

    score_pattern = [50, 80, 60, 75, 40, 90, 72, 85, 95]
    big_file = Path(__file__).resolve().parent / "big.txt"
    big_file.write_text(
        "\n".join(
            f"Student{index + 1}:{score_pattern[index % len(score_pattern)]}"
            for index in range(1000)
        ),
        encoding="utf-8",
    )

    counter = [0]
    line_generator = read_lines(big_file, counter)
    results = top_scorers(parse(line_generator))
    first_five: list[tuple[str, int]] = []

    for record in results:
        first_five.append(record)
        if len(first_five) == 5:
            break

    line_generator.close()
    print("First five top scorers:", first_five)
    print("Lines read before 5 results:", counter[0])
    big_file.unlink(missing_ok=True)

    print(list(flatten([1, 2], [3, 4], [5, 6])))


if __name__ == "__main__":
    main()


# REFLECTION: Streaming is useful for very large files or API pages because it
# processes only the records needed instead of loading everything into memory.
