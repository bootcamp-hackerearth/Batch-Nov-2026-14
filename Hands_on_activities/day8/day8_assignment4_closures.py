"""
Assignment 4 — Closures and Factory Functions
UST ELEVATE · Pre-Onboarding Python Full-Stack Program
Day 8 · Sprint 1, Week 2
"""
from collections.abc import Callable


def make_multiplier(factor: int) -> Callable[[int], int]:
    """Return a closure that multiplies any integer by the captured factor.

    Each call to make_multiplier() creates an independent closure with its own
    captured value of factor — double and triple never share state.

    Args:
        factor: The multiplier to capture in the closure.

    Returns:
        A callable that takes an int and returns int * factor.
    """
    def multiply(n: int) -> int:
        """Multiply n by the enclosing factor.

        Args:
            n: Integer to multiply.

        Returns:
            n * factor (factor read from ENCLOSING scope via LEGB).
        """
        return n * factor   # 'factor' lives in the enclosing scope

    return multiply   # return the function OBJECT, not its result


def make_validator(
    min_val: int,
    max_val: int,
    field: str = 'value',
) -> Callable[[int], str]:
    """Return a closure that checks whether an integer lies in [min_val, max_val].

    nonlocal is NOT needed here. The inner function only READS min_val, max_val,
    and field — it never reassigns them. The LEGB rule lets a closure read
    enclosing-scope variables without any special keyword; nonlocal is only
    required when you need to WRITE (assign) to an enclosing variable.

    Args:
        min_val: Minimum acceptable value (inclusive).
        max_val: Maximum acceptable value (inclusive).
        field: Name used in the error message. Defaults to 'value'.

    Returns:
        A callable that takes an int and returns 'valid' or an error string.
    """
    def validate(value: int) -> str:
        """Check value against the captured [min_val, max_val] range.

        Args:
            value: Integer to validate.

        Returns:
            'valid' if min_val <= value <= max_val, otherwise an error message.
        """
        if min_val <= value <= max_val:
            return 'valid'
        return f'{field} must be between {min_val} and {max_val}'

    return validate


def make_accumulator(initial: int = 0) -> Callable[[int], int]:
    """Return a closure that maintains a persistent running total.

    nonlocal IS required here because the inner function reassigns `total`
    (via total += n, which expands to total = total + n). Without nonlocal,
    Python treats `total` as local to `accumulate` (LEGB rule: any assignment
    inside a function makes the name local). Reading the local `total` on the
    RHS before the assignment completes raises UnboundLocalError. nonlocal tells
    Python to look in the enclosing scope (make_accumulator's frame) instead.

    Args:
        initial: Starting value for the accumulator. Defaults to 0.

    Returns:
        A callable that adds its argument to the running total and returns it.
    """
    total = initial   # captured in the closure; modified via nonlocal

    def accumulate(n: int) -> int:
        """Add n to the running total and return the new total.

        Args:
            n: Integer to add to the total.

        Returns:
            The updated running total after adding n.
        """
        nonlocal total      # reach into make_accumulator's scope to modify total
        total += n
        return total

    return accumulate


def make_logger(
    prefix: str,
    *,
    uppercase: bool = False,
) -> Callable[[str], None]:
    """Return a closure that prints messages with a fixed prefix.

    uppercase is keyword-only, enforced by the bare * before it.

    Args:
        prefix: Text prepended to every log message.
        uppercase: Keyword-only. If True, message is printed in uppercase.
                   Defaults to False.

    Returns:
        A callable that takes a message string and prints the formatted log line.
    """
    def log(message: str) -> None:
        """Print a formatted log line using the captured prefix and uppercase flag.

        Args:
            message: The message body to log.
        """
        text = message.upper() if uppercase else message
        print(f'{prefix}: {text}')   # 'prefix' and 'uppercase' from enclosing scope

    return log


# ★ Stretch: general-purpose memoisation closure
def memoised(func: Callable) -> Callable:
    """Wrap func with a dict-backed cache; print a message on every cache hit.

    Unlike @lru_cache, this closure has no size limit and announces hits so you
    can observe caching behaviour. Works for any single-argument hashable function.

    Args:
        func: Any callable whose single argument is hashable.

    Returns:
        A wrapped version of func that caches results and logs cache hits.
    """
    cache: dict = {}

    def wrapper(x: object) -> object:
        """Return a cached result or compute and store a new one.

        Args:
            x: Hashable argument forwarded to the wrapped function.

        Returns:
            Cached or freshly computed result of func(x).
        """
        if x in cache:
            print(f'  [cache hit]  {func.__name__}({x!r}) → {cache[x]!r}')
            return cache[x]
        result = func(x)
        cache[x] = result
        return result

    return wrapper


def main() -> None:
    """Run all Assignment 4 demonstrations."""

    print('=== make_multiplier ===')
    double = make_multiplier(2)
    triple = make_multiplier(3)
    print(double(5))           # 10
    print(triple(5))           # 15
    print(double(triple(4)))   # 24   -- triple(4)=12, double(12)=24
    # Both closures are independent: changing one does not affect the other.

    print('\n=== make_validator ===')
    validate_score = make_validator(0, 100, 'score')
    validate_age   = make_validator(18, 65, 'age')
    print(validate_score(85))    # valid
    print(validate_score(105))   # score must be between 0 and 100
    print(validate_score(-1))    # score must be between 0 and 100
    print(validate_age(30))      # valid
    print(validate_age(17))      # age must be between 18 and 65

    print('\n=== make_accumulator ===')
    acc = make_accumulator()
    print(acc(10))   # 10
    print(acc(5))    # 15
    print(acc(20))   # 35

    # Independent accumulator — does NOT share state with acc
    acc2 = make_accumulator(100)
    print(acc2(1))   # 101
    print(acc(1))    # 36  (acc is unaffected by acc2)

    print('\n=== make_logger ===')
    info  = make_logger('[INFO]')
    error = make_logger('[ERROR]', uppercase=True)
    debug = make_logger('[DEBUG]')

    info('server started')       # [INFO]: server started
    error('connection lost')     # [ERROR]: CONNECTION LOST
    debug('handler called')      # [DEBUG]: handler called
    error('disk full')           # [ERROR]: DISK FULL
    info('request complete')     # [INFO]: request complete

    print('\n=== memoised (stretch) ===')

    @memoised
    def slow_square(n: int) -> int:
        """Return n squared — simulates an expensive computation.

        Args:
            n: Integer to square.

        Returns:
            n squared.
        """
        return n * n

    print(slow_square(4))    # 16   (computed)
    print(slow_square(4))    # 16   (cache hit — message printed)
    print(slow_square(7))    # 49   (computed)
    print(slow_square(7))    # 49   (cache hit)
    print(slow_square(4))    # 16   (cache hit again)


# REFLECTION: Why is nonlocal needed in make_accumulator()?
#
#   Inside accumulate(), the line `total += n` desugars to `total = total + n`.
#   Python's compiler sees the assignment `total =` and classifies `total` as
#   LOCAL to accumulate() at compile time (LEGB rule: assignment → local).
#   At runtime, when it evaluates the RHS `total + n`, it searches the LOCAL
#   scope for `total` — but no local value exists yet → UnboundLocalError.
#
#   `nonlocal total` tells the compiler: "this `total` lives in the enclosing
#   function's scope (make_accumulator), not in my local scope." Python then
#   reads and writes make_accumulator's `total` directly, which persists across
#   calls because the closure keeps the frame alive.
#
#   This is exactly the same mechanism that causes UnboundLocalError in the
#   global-scope version (Snippet B, Assignment 2), just one LEGB level deeper:
#   there it was L vs G; here it is L vs E (enclosing).


if __name__ == '__main__':
    main()
