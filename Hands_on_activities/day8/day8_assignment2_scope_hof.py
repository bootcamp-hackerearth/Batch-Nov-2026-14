"""
Assignment 2 — Scope, LEGB and First-Class Functions
UST ELEVATE · Pre-Onboarding Python Full-Stack Program
Day 8 · Sprint 1, Week 2
"""
from collections.abc import Callable
from functools import lru_cache


# ══════════════════════════════════════════════════════════════════════════════
# TASK 1A — Snippet A: Predict the output WITHOUT running it
# ══════════════════════════════════════════════════════════════════════════════
#
#   x = 'global'
#   def outer():
#       x = 'enclosing'
#       def inner():
#           print(x)        # <-- which x?
#       inner()
#       print(x)            # <-- which x?
#   outer()
#   print(x)                # <-- which x?
#
# PREDICTED OUTPUT (three lines):
#
#   enclosing   <-- inner() reads x from ENCLOSING scope (E in LEGB).
#                   L (inner's local) has no x, so Python moves to E: outer's
#                   local x = 'enclosing'. Found → prints 'enclosing'.
#
#   enclosing   <-- outer() prints x from its own LOCAL scope (L in LEGB).
#                   outer assigned x = 'enclosing', so that's the local value.
#                   Found at L → prints 'enclosing'.
#
#   global      <-- module-level print has no local or enclosing scope here.
#                   Python reaches G: the module-level x = 'global'. Prints 'global'.


def demo_snippet_a() -> None:
    """Run Snippet A and confirm the predicted three-line output."""
    x = 'global'

    def outer() -> None:
        x = 'enclosing'

        def inner() -> None:
            print(x)   # E: 'enclosing'

        inner()
        print(x)       # L (outer): 'enclosing'

    outer()
    print(x)           # G: 'global'


# ══════════════════════════════════════════════════════════════════════════════
# TASK 1B — Snippet B: Explain the error
# ══════════════════════════════════════════════════════════════════════════════
#
#   total = 100
#   def add(n: int) -> None:
#       total = total + n   # <-- UnboundLocalError
#       print(total)
#   add(5)
#
# PRECISE ERROR NAME:
#   UnboundLocalError: local variable 'total' referenced before assignment
#
# WHY (LEGB rule):
#   At compile time, Python sees the assignment `total = total + n` inside add().
#   Any name that appears on the LEFT side of an assignment inside a function is
#   classified as LOCAL to that function — before a single line runs. So Python
#   marks `total` as local to add(). At runtime, when it evaluates the RHS
#   `total + n`, it looks for the LOCAL `total` ... but it hasn't been assigned
#   a value yet. The global `total = 100` is never reached because LEGB stops at
#   L once Python has decided the name is local → UnboundLocalError.


# ══════════════════════════════════════════════════════════════════════════════
# TASK 1C — Snippet C: Two fixes
# ══════════════════════════════════════════════════════════════════════════════

_total: int = 100   # module-level variable for the scope demonstration


# Version 1 — fix using the global keyword
def add_global(n: int) -> None:
    """Add n to the module-level _total using the global keyword.

    Args:
        n: Integer to add to the global total.
    """
    global _total
    _total = _total + n
    print(_total)


# Version 2 — fix by passing current_total as a parameter (PREFERRED)
def add_pure(current_total: int, n: int) -> int:
    """Return current_total + n without touching any global state.

    This is the preferred approach: a pure function with no side effects.
    It is straightforward to test (pass any total, check the return value),
    thread-safe, and idiomatic Python.

    Args:
        current_total: The starting value.
        n: Integer to add.

    Returns:
        The new total.
    """
    return current_total + n


# VERDICT: Version 2 is better practice.
#
#   - Version 1 (global): modifies shared mutable state. Code is harder to
#     test, reason about, and is not thread-safe. In Flask, shared mutable
#     globals across requests cause subtle race conditions.
#   - Version 2 (parameter + return): pure function. Easy to unit-test.
#     The caller owns the state; the function just computes a value.


# ══════════════════════════════════════════════════════════════════════════════
# TASK 2 — First-class functions and dispatch tables
# ══════════════════════════════════════════════════════════════════════════════

def apply(func: Callable[[int], int], values: list[int]) -> list[int]:
    """Apply func to every element in values and return the results.

    Args:
        func: A callable that transforms an int to an int.
        values: List of integers to transform.

    Returns:
        New list with func applied to each element, in order.
    """
    return [func(v) for v in values]


def compose(
    f: Callable[[int], int],
    g: Callable[[int], int],
) -> Callable[[int], int]:
    """Return a new function h where h(x) = f(g(x)).

    g is applied first, then f. No lambda used — the inner function uses def.

    Args:
        f: Outer function, applied second.
        g: Inner function, applied first.

    Returns:
        A composed callable h such that h(x) = f(g(x)).
    """
    def h(x: int) -> int:
        """Apply g then f to x.

        Args:
            x: Input integer.

        Returns:
            f(g(x)).
        """
        return f(g(x))

    return h


def build_pipeline(*funcs: Callable[[int], int]) -> Callable[[int], int]:
    """Chain any number of functions left to right into a single callable.

    The output of each function becomes the input of the next.

    Args:
        *funcs: Variable number of int→int callables to chain.

    Returns:
        A single callable that applies all funcs in sequence.
        Returns identity (no-op) when called with zero funcs.
    """
    def pipeline(x: int) -> int:
        """Apply every chained function to x in order.

        Args:
            x: Starting integer value.

        Returns:
            Result after all functions have been applied in sequence.
        """
        result = x
        for func in funcs:
            result = func(result)
        return result

    return pipeline


# Dispatch table: maps operation names to functions stored WITHOUT calling them
OPERATIONS: dict[str, Callable[[int], int]] = {
    'double': lambda n: n * 2,
    'square': lambda n: n ** 2,
    'negate': lambda n: -n,
    'abs':    abs,
}


def run_operation(name: str, value: int) -> int | None:
    """Look up and call the named operation from the OPERATIONS dispatch table.

    Args:
        name: Key to look up in the OPERATIONS dispatch table.
        value: Integer to pass to the found operation.

    Returns:
        Result of the operation, or None if name is not in OPERATIONS.
    """
    func = OPERATIONS.get(name)
    if func is None:
        return None
    return func(value)


# ★ Stretch: manual memoisation wrapper (decorator-style)
def memoize(func: Callable) -> Callable:
    """Wrap func with a dict-backed cache; return cached values on repeat calls.

    Works for any single-argument hashable function. The cache persists for the
    lifetime of the wrapper closure, unlike @lru_cache which can be sized.

    Args:
        func: Any callable whose single argument is hashable.

    Returns:
        A wrapped version of func that caches results internally.
    """
    cache: dict = {}

    def wrapper(x: object) -> object:
        """Return a cached result or compute and store a new one.

        Args:
            x: Hashable argument forwarded to the wrapped function.

        Returns:
            Cached or freshly computed result of func(x).
        """
        if x not in cache:
            cache[x] = func(x)
        return cache[x]

    return wrapper


def main() -> None:
    """Run all Assignment 2 demonstrations."""
    print('=== Snippet A output ===')
    demo_snippet_a()
    # enclosing
    # enclosing
    # global

    print('\n=== add_global (Version 1) ===')
    global _total
    _total = 100          # reset for demo
    add_global(5)         # 105
    add_global(10)        # 115

    print('\n=== add_pure (Version 2 — preferred) ===')
    result = add_pure(100, 5)
    print(f'returned: {result}')   # 105

    print('\n=== apply ===')
    print(apply(lambda n: n * 2, [1, 2, 3, 4]))   # [2, 4, 6, 8]

    print('\n=== compose ===')
    double_then_add1 = compose(lambda n: n + 1, lambda n: n * 2)
    print(double_then_add1(5))   # (5*2)+1 = 11

    print('\n=== build_pipeline ===')
    pipe = build_pipeline(
        lambda n: n * 2,
        lambda n: n + 10,
        lambda n: n // 3,
    )
    print(pipe(5))   # ((5*2)+10)//3 = 6

    print('\n=== run_operation ===')
    print(run_operation('double',  7))   # 14
    print(run_operation('square',  4))   # 16
    print(run_operation('negate',  9))   # -9
    print(run_operation('abs',    -3))   # 3
    print(run_operation('unknown', 5))   # None

    print('\n=== memoize (stretch) vs lru_cache ===')

    @memoize
    def slow_cube(n: int) -> int:
        """Return n cubed — simulates an expensive computation.

        Args:
            n: Integer to cube.

        Returns:
            n to the power of 3.
        """
        return n ** 3

    @lru_cache(maxsize=256)
    def lru_cube(n: int) -> int:
        """Return n cubed, cached by lru_cache.

        Args:
            n: Integer to cube.

        Returns:
            n to the power of 3.
        """
        return n ** 3

    print(slow_cube(3))   # 27 (computed)
    print(slow_cube(3))   # 27 (cached)
    print(slow_cube(4))   # 64 (computed)

    lru_cube(3)
    lru_cube(3)   # cache hit
    print(lru_cube.cache_info())


if __name__ == '__main__':
    main()
