# --- Task 1: The Book class ---
class Book:
    def __init__(self, title: str, author: str, pages: int) -> None:
        self.title = title
        self.author = author
        self.pages = pages

    def describe(self) -> str:
        return f"'{self.title}' by {self.author} ({self.pages} pages)"

    # --- Stretch: page_time method ---
    def page_time(self, wpm: int = 250) -> float:
        total_words = self.pages * 300
        return total_words / (wpm * 60)


# --- Task 2: Reproduce and fix the classic error ---
class BrokenGreeter:
    def say_hi() -> str:  # type: ignore[misc]
        return 'Hi!'


class FixedGreeter:
    def say_hi(self) -> str:
        return 'Hi!'


if __name__ == '__main__':
    b1 = Book('Fluent Python', 'Ramalho', 792)
    b2 = Book('Clean Code', 'Martin', 464)
    b3 = Book('Designing Data-Intensive Applications', 'Kleppmann', 616)

    print('b1.__dict__ ->', b1.__dict__)
    print('b2.__dict__ ->', b2.__dict__)
    print('b3.__dict__ ->', b3.__dict__)

    # Prove instance independence
    b1.pages = 800
    print('\nAfter updating b1.pages to 800:')
    print('b1.pages:', b1.pages, '| b2.pages:', b2.pages, '| b3.pages:', b3.pages)

    # Call describe() both ways
    dot_call = b1.describe()
    class_call = Book.describe(b1)
    print('\nDot call:  ', dot_call)
    print('Class call:', class_call)
    assert dot_call == class_call
    # Comment: Both `b1.describe()` and `Book.describe(b1)` produce the exact same
    # string because Python translates dot notation into passing the instance as the
    # first positional argument (`self`).

    # Reproduce missing-self TypeError
    broken = BrokenGreeter()
    try:
        broken.say_hi()
    except TypeError as err:
        print('\nCaught expected TypeError:', err)
    # Full TypeError message:
    # TypeError: BrokenGreeter.say_hi() takes 0 positional arguments but 1 was given
    #
    # Explanation:
    # Python automatically passes the instance (`broken`) as the first positional argument
    # whenever a method is called on an instance (`broken.say_hi()`). Because `say_hi()`
    # defined 0 parameters (missing `self`), Python passed 1 argument into a 0-parameter
    # function, triggering the argument-count mismatch.

    fixed = FixedGreeter()
    print('FixedGreeter output:', fixed.say_hi())

    # Stretch test
    print(f'Estimated reading time for {b2.title}: {b2.page_time():.2f} hours')

