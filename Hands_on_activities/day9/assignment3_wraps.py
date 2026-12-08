from functools import wraps
from typing import Callable, TypeVar, ParamSpec

P = ParamSpec('P')
R = TypeVar('R')


# --- Task 1: Diagnose and fix metadata loss ---
def shout_broken(func: Callable[P, R]) -> Callable[P, R]:
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        res = func(*args, **kwargs)
        return res.upper() if isinstance(res, str) else res  # type: ignore[return-value]
    return wrapper


@shout_broken
def grade_broken(score: int) -> str:
    """Convert a score to a letter grade."""
    return 'pass' if score >= 60 else 'fail'


def shout(func: Callable[P, R]) -> Callable[P, R]:
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        res = func(*args, **kwargs)
        return res.upper() if isinstance(res, str) else res  # type: ignore[return-value]
    return wrapper


@shout
def grade(score: int) -> str:
    """Convert a score to a letter grade."""
    return 'pass' if score >= 60 else 'fail'


# Broken output (without @wraps): wrapper / None
# Fixed output (with @wraps):     grade / Convert a score to a letter grade.
# Real damage: Losing `__name__` breaks web framework routing tables (like Flask
# endpoint collisions where every view registers as 'wrapper') and makes debugging
# stack traces or profiler logs unreadable.


# --- Task 2: The @repeat(times=n) factory ---
def repeat(times: int) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            result: R = None  # type: ignore[assignment]
            for _ in range(times):
                result = func(*args, **kwargs)
            return result
        return wrapper
    return decorator


@repeat(times=3)
def ping() -> None:
    print('ping!')


def require_non_empty(func: Callable[P, R]) -> Callable[P, R]:
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        if args and args[0] == '':
            raise ValueError('First positional argument cannot be an empty string')
        return func(*args, **kwargs)
    return wrapper


# Prediction for stacked order (@require_non_empty on top of @repeat):
# Decorators run top-down at call time. `require_non_empty` runs FIRST, sees '',
# and immediately raises ValueError once—`repeat` and `label` never execute.
@require_non_empty
@repeat(times=2)
def label(text: str) -> str:
    print(f'Labeling: {text}')
    return f'[{text}]'


# --- Stretch: Reversed stacking order ---
# Prediction for reversed order (@repeat on top of @require_non_empty):
# `repeat` runs FIRST at call time, so it enters its loop (`times=2`). On the very
# first iteration (i=0), it calls `require_non_empty`'s wrapper, which immediately
# raises `ValueError` and aborts the loop. Thus, ValueError is still raised before
# `label_reversed` runs, and the check still only executes once before crashing.
@repeat(times=2)
@require_non_empty
def label_reversed(text: str) -> str:
    print(f'Labeling: {text}')
    return f'[{text}]'


if __name__ == '__main__':
    print('Without @wraps:', grade_broken.__name__, '/', grade_broken.__doc__)
    print('With @wraps:   ', grade.__name__, '/', grade.__doc__)

    print('\n--- Testing @repeat(times=3) ---')
    ping()

    print('\n--- Testing stacked decorators ---')
    print(label('OK'))
    try:
        label('')
    except ValueError as err:
        print('Caught expected error from label(""):', err)

    print('\n--- Testing Stretch reversed order ---')
    try:
        label_reversed('')
    except ValueError as err:
        print('Caught expected error from label_reversed(""):', err)

