"""
Assignment 1 — Function Basics and All Parameter Kinds
UST ELEVATE · Pre-Onboarding Python Full-Stack Program
Day 8 · Sprint 1, Week 2
"""
from collections.abc import Callable


def greet(name: str, greeting: str = 'Hello', *, punctuation: str = '!') -> str:
    """Return a greeting string for the given name.

    punctuation is keyword-only (declared after the bare *), so it can only
    ever be passed by name, never by position.

    Args:
        name: The person to greet.
        greeting: The greeting word. Defaults to 'Hello'.
        punctuation: Keyword-only. End character(s). Defaults to '!'.

    Returns:
        A greeting string in the form '{greeting}, {name}{punctuation}'.
    """
    return f'{greeting}, {name}{punctuation}'


def summarise(*values: float, label: str = 'Values', precision: int = 2) -> str:
    """Format a one-line statistical summary for any number of numeric values.

    All parameters after *values are keyword-only.

    Args:
        *values: Variable number of float scores to summarise.
        label: Keyword-only. Label prefix for the output. Defaults to 'Values'.
        precision: Keyword-only. Decimal places in the output. Defaults to 2.

    Returns:
        A string such as 'Values: count=4, avg=77.50, min=55.00, max=92.00'.

    Raises:
        ValueError: If called with no values.
    """
    if not values:
        raise ValueError('summarise() requires at least one value.')
    count = len(values)
    avg = sum(values) / count
    p = precision
    return (
        f'{label}: count={count}, '
        f'avg={avg:.{p}f}, '
        f'min={min(values):.{p}f}, '
        f'max={max(values):.{p}f}'
    )


def build_record(name: str, **fields: object) -> dict[str, object]:
    """Create a record dict with 'name' as the first key plus any extra fields.

    Args:
        name: Primary identifier for the record. Always stored first.
        **fields: Any additional key-value metadata to include.

    Returns:
        A dict with 'name' first, followed by every key in fields.
    """
    return {'name': name, **fields}


def call_all(*funcs: object, value: int) -> list[object]:
    """Call each callable in funcs with value and collect the results.

    value is keyword-only because it appears after *funcs.

    Args:
        *funcs: Variable number of callables, each called with value.
        value: Keyword-only integer passed to every callable.

    Returns:
        List of results in the same order as funcs.
    """
    return [func(value) for func in funcs]  # type: ignore[operator]


# ★ Stretch
def forward(**kwargs: object) -> None:
    """Print keyword arguments as 'key=value' lines, sorted alphabetically.

    Args:
        **kwargs: Any number of keyword arguments to display.
    """
    for key in sorted(kwargs):
        print(f'{key}={kwargs[key]}')


def call_with_extras(label: str, count: int, **caller_kwargs: object) -> None:
    """Call forward with own arguments plus three fixed extras using ** unpacking.

    Demonstrates merging caller-supplied kwargs with a fixed dict before
    forwarding. The fixed values always win on key conflicts via | ordering.

    Args:
        label: A label string.
        count: An integer count.
        **caller_kwargs: Any additional keyword arguments from the caller.
    """
    fixed_extras: dict[str, object] = {
        'source':  'call_with_extras',
        'version': '1.0',
        'active':  True,
    }
    # Build merged dict: fixed extras win on conflicts (right side of | wins)
    merged = {'label': label, 'count': count} | caller_kwargs | fixed_extras
    forward(**merged)


def main() -> None:
    """Run all Assignment 1 demonstrations."""
    print('=== greet ===')
    print(greet('Alice'))                       # Hello, Alice!
    print(greet('Bob', 'Hi'))                   # Hi, Bob!
    print(greet('Charlie', punctuation='.'))    # Hello, Charlie.
    print(greet('Diana', 'Hey', punctuation='~'))  # Hey, Diana~

    print('\n=== summarise ===')
    print(summarise(85, 92, 55, 78))
    # Values: count=4, avg=77.50, min=55.00, max=92.00
    print(summarise(60, 70, label='Scores'))
    # Scores: count=2, avg=65.00, min=60.00, max=70.00
    print(summarise(100.0, label='Totals', precision=0))
    # Totals: count=1, avg=100, min=100, max=100
    try:
        summarise()
    except ValueError as e:
        print(f'ValueError: {e}')

    print('\n=== build_record ===')
    rec = build_record('Alice', score=92, city='Chennai', grade='A')
    print(rec)
    # {'name': 'Alice', 'score': 92, 'city': 'Chennai', 'grade': 'A'}
    print(list(rec.keys())[0] == 'name')   # True — name is always first

    print('\n=== call_all ===')
    print(call_all(str, float, bool, value=1))   # ['1', 1.0, True]
    print(call_all(abs, value=-42))              # [42]

    print('\n=== forward (stretch) ===')
    forward(z=99, a=1, m=42)   # a=1  m=42  z=99  (sorted)

    print('\n=== call_with_extras (stretch) ===')
    call_with_extras('demo', 3, region='IN')


if __name__ == '__main__':
    main()
