from functools import total_ordering


# --- Task 1 & Stretch: Money class with rich dunders ---
@total_ordering
class Money:
    def __init__(self, amount: float, currency: str = 'INR') -> None:
        self.amount = float(amount)
        self.currency = currency.upper()

    def __repr__(self) -> str:
        return f'Money({self.amount}, {self.currency!r})'

    def __str__(self) -> str:
        return f'{self.currency} {self.amount:.2f}'

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        return (self.amount, self.currency) == (other.amount, other.currency)

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError(f'Cannot compare different currencies: {self.currency} vs {other.currency}')
        return self.amount < other.amount

    # Stretch: __add__ dunder (invoked by Python for the `+` operator)
    def __add__(self, other: object) -> 'Money':
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError(f'Cannot add different currencies: {self.currency} + {other.currency}')
        return Money(self.amount + other.amount, self.currency)


# --- Task 2: Wallet container class ---
class Wallet:
    def __init__(self) -> None:
        self._notes: list[Money] = []

    def add(self, m: Money) -> None:
        self._notes.append(m)

    def __len__(self) -> int:
        return len(self._notes)

    def __contains__(self, currency: str) -> bool:
        target = currency.upper()
        return any(note.currency == target for note in self._notes)

    def __call__(self, currency: str) -> float:
        target = currency.upper()
        return sum(note.amount for note in self._notes if note.currency == target)

    def __repr__(self) -> str:
        return f'Wallet(notes={self._notes!r})'


if __name__ == '__main__':
    # Task 1 verification
    notes = [Money(250), Money(99.5), Money(1200)]
    print('List of Money (uses __repr__) ->', notes)
    print('Single Money str ->', str(Money(250)))
    print('Sorted[0] ->', repr(sorted(notes)[0]))
    print('Max note  ->', repr(max(notes)))

    try:
        _ = Money(100, 'INR') < Money(50, 'USD')
    except ValueError as err:
        print('Caught expected cross-currency comparison error:', err)

    # Stretch verification (`+` calls `Money.__add__`)
    combined = Money(100) + Money(50)
    print('Money(100) + Money(50) ->', repr(combined))

    # Task 2 verification
    w = Wallet()
    w.add(Money(250, 'INR'))
    w.add(Money(99.5, 'INR'))
    w.add(Money(1200, 'INR'))

    print('\nlen(w) ->', len(w))
    print("'INR' in w ->", 'INR' in w)
    print("'USD' in w ->", 'USD' in w)
    print("w('INR') ->", w('INR'))
