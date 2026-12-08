"""Assignment 3 - Strings, Name Formatter, and Report Builder.

Demonstrates string processing, validation, formatting, and join().
"""


def format_name(raw: str) -> str:
    """Strip surrounding whitespace and convert a name to title case.

    Args:
        raw: Raw name string.

    Returns:
        Cleaned title-case name.
    """
    return raw.strip().title()


def is_valid_email(email: str) -> bool:
    """Check the basic email rules specified in the assignment.

    Args:
        email: Email address to validate.

    Returns:
        True if it has exactly one @, text before @, and a dot after @.
    """
    if email.count("@") != 1:
        return False

    local_part, domain = email.split("@")
    return bool(local_part and "." in domain and domain.index(".") > 0)


def truncate(text: str, max_len: int, suffix: str = "...") -> str:
    """Truncate text to max_len, adding a suffix when required.

    Args:
        text: Text to truncate.
        max_len: Maximum output length.
        suffix: Suffix to append when truncating.

    Returns:
        Original or truncated text.

    Raises:
        ValueError: If max_len is not greater than suffix length.
    """
    if max_len <= len(suffix):
        raise ValueError("max_len must be greater than suffix length")

    if len(text) <= max_len:
        return text

    return text[: max_len - len(suffix)] + suffix


def extract_domain(email: str) -> str:
    """Return the part of an email address after the @ symbol.

    Args:
        email: Email address.

    Returns:
        Domain portion of the email.
    """
    return email.split("@", 1)[1] if "@" in email else ""


def build_trainee_table(
    names: list[str],
    emails: list[str],
    scores: list[int],
    sort_by: str | None = None,
) -> str:
    """Build a formatted trainee table using a list and join().

    Args:
        names: Trainee names.
        emails: Trainee email addresses.
        scores: Trainee scores.
        sort_by: Optional sort field: 'name', 'score', or None.

    Returns:
        Formatted table as a string.

    Raises:
        ValueError: If list lengths differ or sort_by is unsupported.
    """
    if not (len(names) == len(emails) == len(scores)):
        raise ValueError("names, emails, and scores must have equal lengths")

    rows = list(zip(names, emails, scores))

    if sort_by == "name":
        rows = sorted(rows, key=lambda row: row[0].lower())
    elif sort_by == "score":
        rows = sorted(rows, key=lambda row: row[2], reverse=True)
    elif sort_by is not None:
        raise ValueError("sort_by must be 'name', 'score', or None")

    lines = [
        f"{'Rank':>4} {'Name':<18} {'Email':<25} {'Score':>4}",
        f"{'-' * 4} {'-' * 18} {'-' * 25} {'-' * 4}",
    ]

    for rank, (name, email, score) in enumerate(rows, start=1):
        lines.append(
            f"{rank:>4} {name:<18} {email:<25} {score:>4}"
        )

    # join() combines all lines at once; no += loop is used.
    return "\n".join(lines)


def main() -> None:
    """Run all Assignment 3 examples.

    Returns:
        None.
    """
    print("=== Name Formatting ===")
    print(format_name("ALICE SMITH"))
    print(format_name(" bob jones "))
    print(format_name("CHARLIE"))

    print("\n=== Email Validation ===")
    print(is_valid_email("a@b.com"))
    print(is_valid_email("noatsign"))
    print(is_valid_email("@nodomain"))

    print("\n=== Truncation ===")
    print(truncate("Hello World", 8))
    print(truncate("Hi", 10))

    print("\n=== Email Domain ===")
    print(extract_domain("a@ust.com"))

    print("\n=== Trainee Table ===")
    names = ["Alice Smith", "Bob Jones"]
    emails = ["alice@ust.com", "bob@gmail.com"]
    scores = [92, 55]

    print(build_trainee_table(names, emails, scores))

    print("\n=== Optional Stretch: Sort by Score ===")
    print(build_trainee_table(names, emails, scores, sort_by="score"))


if __name__ == "__main__":
    main()
