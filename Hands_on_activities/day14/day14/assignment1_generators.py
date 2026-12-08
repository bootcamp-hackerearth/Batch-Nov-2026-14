"""Assignment 1: iterators, iterable classes, lazy generators."""
from pathlib import Path
from contextlib import contextmanager
from time import perf_counter
from typing import Iterable, Iterator
from toolkit.gradebook import parse_line


def read_lines(path: str | Path, counter: list[int] | None = None) -> Iterator[str]:
    """Yield stripped, non-empty lines; counter records lines actually read."""
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if counter is not None:
                counter[0] += 1
            cleaned = line.strip()
            if cleaned:
                yield cleaned


def parse(lines: Iterable[str]) -> Iterator[tuple[str, int]]:
    for line in lines:
        yield parse_line(line)


def top_scorers(records: Iterable[tuple[str, int]], mark: int = 75) -> Iterator[tuple[str, int]]:
    return (record for record in records if record[1] >= mark)


def flatten(*iterables: Iterable[int]) -> Iterator[int]:
    for iterable in iterables:
        yield from iterable


class Roster:
    def __init__(self, members: list[str]) -> None:
        self.members = members

    def __iter__(self) -> Iterator[str]:
        return iter(self.members)


def manual_iteration_demo() -> list[str]:
    iterator = iter([10, 20, 30])
    output: list[str] = []
    try:
        while True:
            output.append(str(next(iterator)))
    except StopIteration:
        output.append("StopIteration caught")
    # A for loop performs iter() once, repeatedly calls next(), and catches StopIteration.
    return output


@contextmanager
def stopwatch():
    # BEFORE-YIELD: setup and start timing.
    started = perf_counter()
    try:
        # PAUSED: the with-block runs while this generator is suspended.
        yield
    finally:
        # AFTER-YIELD: execution resumes here for teardown/reporting.
        print(f"STOPWATCH ELAPSED: {perf_counter() - started:.6f}s")


def main() -> None:
    print("MANUAL ITERATION:", manual_iteration_demo())
    iterator = iter([1, 2, 3])
    print("EXHAUSTION:", list(iterator), "then", list(iterator))
    roster = Roster(["Asha", "Binu", "Chitra"])
    print("FOR:", [name for name in roster])
    print("LIST:", list(roster))
    first, second, third = roster
    print("UNPACK:", first, second, third)

    sample = Path(__file__).with_name("scores_1000.txt")
    sample.write_text("".join(f"trainee{i}:{80 if i % 2 == 0 else 50}\n" for i in range(1000)), encoding="utf-8")
    count = [0]
    pipeline = top_scorers(parse(read_lines(sample, count)), mark=75)
    first_five = [next(pipeline) for _ in range(5)]
    print("FIRST FIVE:", first_five)
    print("LINES READ FOR FIVE RESULTS:", count[0], "(out of 1000)")
    print("FLATTEN:", list(flatten([1, 2], [3, 4], [5, 6])))
    with stopwatch():
        _ = sum(range(1000))


if __name__ == "__main__":
    main()
