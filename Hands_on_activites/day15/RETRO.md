# Sprint 1 Retrospective — Start / Stop / Continue

- **START:** Writing `pytest.raises` failure tests before implementing custom exception classes so error messages and payload attributes are verified upfront.
- **STOP:** Leaving `mypy` type checks until the end of the day, which allows `X | None` errors to accumulate across modules.
- **CONTINUE:** Keeping CLI entry points (`cli.py`) thin and isolating domain validation inside `@dataclass.__post_init__` with small Conventional Commits.

## Sprint 2 Action
Run `mypy` and `pytest` as a mandatory pre-commit check before every commit starting Day 16.