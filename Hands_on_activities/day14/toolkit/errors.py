class RecordFormatError(ValueError):
    """Raised when a gradebook line is malformed."""


class ScoreRangeError(ValueError):
    """Raised when a score is outside 0..100."""

    def __init__(self, value: int) -> None:
        self.value = value
        super().__init__(f"score must be between 0 and 100, got {value}")
