"""
Assignment 3 — defaultdict and Counter
UST ELEVATE · Pre-Onboarding Python Full-Stack Program
Day 7 · Sprint 1, Week 2
"""
from collections import Counter, defaultdict

EVENTS: list[tuple[str, str, str]] = [
    ("Alice", "Python", "pass"),
    ("Bob", "Git", "fail"),
    ("Charlie", "Python", "pass"),
    ("Alice", "Git", "pass"),
    ("Bob", "Python", "fail"),
    ("Diana", "Python", "pass"),
    ("Charlie", "Git", "pass"),
    ("Diana", "Git", "fail"),
    ("Eve", "Python", "fail"),
    ("Eve", "Git", "fail"),
]


def trainee_modules(events: list) -> dict[str, list[str]]:
    """Return {trainee_name: [modules attempted]} in order of first appearance.

    Uses defaultdict(list) to avoid manual key-existence checks.

    Args:
        events: List of (name, module, outcome) tuples.

    Returns:
        Dict mapping each trainee name to their ordered list of attempted modules.
    """
    # Verbose version WITHOUT defaultdict (kept as comment for comparison):
    # result = {}
    # for name, module, _ in events:
    #     if name not in result:       # <-- manual init every time
    #         result[name] = []
    #     result[name].append(module)
    # return result

    result: dict[str, list[str]] = defaultdict(list)
    for name, module, _ in events:
        result[name].append(module)   # auto-creates [] on first access
    return dict(result)


def pass_by_module(events: list) -> dict[str, set[str]]:
    """Return {module_name: {set of trainees who passed that module}}.

    Uses defaultdict(set) to accumulate passing trainees without init checks.

    Args:
        events: List of (name, module, outcome) tuples.

    Returns:
        Dict mapping each module to its set of passing trainees.
    """
    result: dict[str, set[str]] = defaultdict(set)
    for name, module, outcome in events:
        if outcome == "pass":
            result[module].add(name)
    return dict(result)


def outcome_counts(events: list) -> dict[str, Counter]:
    """Return {module_name: Counter of outcomes} for each module.

    Uses defaultdict(Counter) so outcomes are tallied without manual init.

    Args:
        events: List of (name, module, outcome) tuples.

    Returns:
        Dict mapping each module name to a Counter of its outcomes.

    Example:
        {'Python': Counter({'pass': 3, 'fail': 2}), ...}
    """
    result: dict[str, Counter] = defaultdict(Counter)
    for _, module, outcome in events:
        result[module][outcome] += 1
    return dict(result)


def top_modules(events: list, n: int = 3) -> list[tuple[str, int]]:
    """Return the top n modules ranked by total attempt count.

    Args:
        events: List of (name, module, outcome) tuples.
        n: Number of top modules to return. Defaults to 3.

    Returns:
        List of (module_name, attempt_count) tuples, highest first.
    """
    module_counter = Counter(module for _, module, _ in events)
    return module_counter.most_common(n)


# ★ Stretch: Counter arithmetic across two documents
def counter_word_analysis(doc_a: str, doc_b: str) -> None:
    """Compare word frequencies between two documents using Counter arithmetic.

    Prints words unique to doc_a, words unique to doc_b, and shared words.

    Args:
        doc_a: First document as a plain string.
        doc_b: Second document as a plain string.
    """
    freq_a = Counter(doc_a.lower().split())
    freq_b = Counter(doc_b.lower().split())

    only_in_a = freq_a - freq_b          # words in A but not B
    only_in_b = freq_b - freq_a          # words in B but not A
    in_both = freq_a & freq_b            # min count in both (intersection)

    print("  Only in A:", dict(only_in_a))
    print("  Only in B:", dict(only_in_b))
    print("  In both  :", dict(in_both))


def main() -> None:
    """Run all Assignment 3 demonstrations."""
    print("=== trainee_modules ===")
    for name, modules in trainee_modules(EVENTS).items():
        print(f"  {name}: {modules}")

    print("\n=== pass_by_module ===")
    for module, trainees in pass_by_module(EVENTS).items():
        print(f"  {module}: {trainees}")
    # Python: {'Alice', 'Charlie', 'Diana'}
    # Git:    {'Alice', 'Charlie'}

    print("\n=== outcome_counts ===")
    for module, counts in outcome_counts(EVENTS).items():
        print(f"  {module}: {counts}")
    # Python: Counter({'pass': 3, 'fail': 2})
    # Git:    Counter({'fail': 3, 'pass': 2})

    print("\n=== top_modules (n=2) ===")
    print(top_modules(EVENTS, n=2))

    print("\n=== counter_word_analysis (stretch) ===")
    doc_a = "the quick brown fox jumps over the lazy dog"
    doc_b = "the fox ran over the hill and the dog followed"
    counter_word_analysis(doc_a, doc_b)


if __name__ == "__main__":
    main()
