"""Day 6 Assignment 4: FIFO queues and sliding windows with deque."""

from collections import deque


class BatchQueue:
    """A first-in, first-out queue for batch-processing jobs."""

    def __init__(self) -> None:
        """Initialize an empty task queue."""
        self._tasks: deque[str] = deque()

    def enqueue(self, task: str) -> None:
        """Add a task to the back of the queue.

        Args:
            task: Batch name or task description to add.
        """
        self._tasks.append(task)

    def dequeue(self) -> str:
        """Remove and return the task at the front of the queue.

        Returns:
            The oldest queued task.

        Raises:
            IndexError: If the queue is empty.
        """
        if not self._tasks:
            raise IndexError("Cannot dequeue from an empty queue")
        return self._tasks.popleft()

    def peek(self) -> str:
        """Return the next task without removing it.

        Returns:
            The task at the front of the queue.

        Raises:
            IndexError: If the queue is empty.
        """
        if not self._tasks:
            raise IndexError("Cannot peek at an empty queue")
        return self._tasks[0]

    def is_empty(self) -> bool:
        """Return whether the queue contains no tasks."""
        return not self._tasks

    def size(self) -> int:
        """Return the number of queued tasks."""
        return len(self._tasks)


def rolling_average(scores: list[int], window: int) -> list[float]:
    """Calculate rolling averages using a fixed-size deque.

    The first results use however many scores are available so far.

    Args:
        scores: Stream of scores.
        window: Maximum number of recent scores in each average.

    Returns:
        Rolling averages rounded to one decimal place.

    Raises:
        ValueError: If window is less than one.
    """
    if window < 1:
        raise ValueError("window must be at least 1")

    recent_scores: deque[int] = deque(maxlen=window)
    averages: list[float] = []

    for score in scores:
        recent_scores.append(score)
        average = sum(recent_scores) / len(recent_scores)
        averages.append(round(average, 1))

    return averages


class UndoStack:
    """A simple undo/redo manager backed by two deques."""

    def __init__(self) -> None:
        """Initialize empty undo and redo stacks."""
        self._undo: deque[str] = deque()
        self._redo: deque[str] = deque()

    def push(self, action: str) -> None:
        """Record a new action and clear the redo history.

        Args:
            action: Description of the action just performed.
        """
        self._undo.append(action)
        self._redo.clear()

    def undo(self) -> str:
        """Move the latest action to the redo stack and return it.

        Returns:
            Description of the undone action.

        Raises:
            IndexError: If there is no action to undo.
        """
        if not self._undo:
            raise IndexError("Nothing to undo")
        action = self._undo.pop()
        self._redo.append(action)
        return action

    def redo(self) -> str:
        """Move the latest undone action back to the undo stack.

        Returns:
            Description of the redone action.

        Raises:
            IndexError: If there is no action to redo.
        """
        if not self._redo:
            raise IndexError("Nothing to redo")
        action = self._redo.pop()
        self._undo.append(action)
        return action


def main() -> None:
    """Run queue, rolling-average, and stretch demonstrations."""
    queue = BatchQueue()
    for batch in ["Batch-A", "Batch-B", "Batch-C", "Batch-D", "Batch-E"]:
        queue.enqueue(batch)

    print("Next batch:", queue.peek())
    print("Queue size:", queue.size())

    while not queue.is_empty():
        print("Processing:", queue.dequeue())

    print("Queue empty:", queue.is_empty())

    scores = [80, 90, 70, 85, 95, 60, 75]
    print("Rolling averages:", rolling_average(scores, 3))

    # Stretch task: undo/redo demonstration.
    history = UndoStack()
    history.push("Created project")
    history.push("Added README")
    print("Undo:", history.undo())
    print("Redo:", history.redo())


if __name__ == "__main__":
    main()


# Reflection:
# deque is preferred for queues because popleft() is O(1). A list's pop(0)
# shifts every remaining element, which is O(n). This becomes measurable in
# high-volume queues, such as a server processing thousands of jobs where
# repeated front removals cause many elements to be shifted.
