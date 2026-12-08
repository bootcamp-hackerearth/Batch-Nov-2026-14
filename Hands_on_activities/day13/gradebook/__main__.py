from gradebook import grade, parse_line, passing

# Stretch: Running `python -m gradebook` executes this `__main__.py` file inside the package.
if __name__ == "__main__":
    sample_lines = ["alice: 92", "bob: 55", "charlie: 78"]
    parsed = [parse_line(line) for line in sample_lines]
    summary = " | ".join(f"{name}: {score} ({grade(score)})" for name, score in parsed)
    print(summary)
    print("Passing records:", passing(parsed))