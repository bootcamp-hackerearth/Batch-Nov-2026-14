from __future__ import annotations


class GradebookError(Exception):
    """Base exception for all gradebook domain and service errors."""


class RecordFormatError(GradebookError):
    """Raised when a raw input line cannot be parsed into name and score."""


class ScoreRangeError(GradebookError):
    """Raised when a score falls outside the valid 0..100 range."""

    def __init__(self, value: int) -> None:
        self.value = value
        super().__init__(f"score must be 0-100, got {value}")


class StorageError(GradebookError):
    """Raised when gradebook state cannot be read from or written to disk."""
