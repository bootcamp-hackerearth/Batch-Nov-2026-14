from gradebook.parsing import PASS_MARK


def grade(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= PASS_MARK:
        return "D"
    return "F"


def passing(records: list[tuple[str, int]]) -> list[tuple[str, int]]:
    return [record for record in records if record[1] >= PASS_MARK]


if __name__ == "__main__":
    print(grade(75))

# Runs with: python -m gradebook.grading. Importing it does not run this demo.