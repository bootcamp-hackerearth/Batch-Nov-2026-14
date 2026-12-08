# --- Task 2(b): Free function (works on a plain number, needs no cart state) ---
def format_currency(amount: float) -> str:
    return f'{amount:,.2f}'


# --- Task 1, Task 2(a), Task 2(c), and Stretch: ShoppingCart ---
class ShoppingCart:
    def __init__(self) -> None:
        self._items: list[tuple[str, float]] = []

    def add(self, name: str, price: float) -> None:
        # Stretch: reject non-positive prices
        if price <= 0:
            raise ValueError(f'Price must be positive, got {price}')
        self._items.append((name, price))

    def remove(self, name: str) -> bool:
        for index, (item_name, _) in enumerate(self._items):
            if item_name == name:
                self._items.pop(index)
                return True
        return False

    def total(self) -> float:
        return sum(price for _, price in self._items)

    def receipt(self) -> str:
        # Composes via self.total() and format_currency()
        return f'Items: {len(self._items)} | Total: {format_currency(self.total())}'

    # Task 2(a): Method on ShoppingCart (mutates internal per-object item prices)
    def apply_discount(self, percent: float) -> None:
        if not 0 <= percent <= 100:
            raise ValueError(f'Discount percent must be 0-100, got {percent}')
        factor = 1 - (percent / 100)
        self._items = [(name, round(price * factor, 2)) for name, price in self._items]

    # Task 2(c): Method on ShoppingCart (inspects the object's own _items state)
    def is_empty(self) -> bool:
        return len(self._items) == 0


# Placement justifications (Section 3 guideline: needs per-object state -> method):
# (a) apply_discount: Method on ShoppingCart because it directly reads and mutates
#     `self._items` (per-object state).
# (b) format_currency: Free function because it operates on a plain `float` value and
#     requires zero per-object cart state.
# (c) is_empty: Method on ShoppingCart because it queries the instance's own `self._items`
#     collection to report object state.

# Stretch justification for different error strategies:
# `add()` raises `ValueError` on `price <= 0` because a negative or zero price is an
# invalid invariant/programmer error that would corrupt `total()` calculations.
# `remove()` returns `False` for missing items because attempting to remove an item that
# isn't in the cart is a normal runtime outcome (handled cleanly by callers via boolean
# branching) rather than corrupt state.


if __name__ == '__main__':
    cart = ShoppingCart()
    print('Initially empty?', cart.is_empty())

    cart.add('Mechanical Keyboard', 750.00)
    cart.add('Wireless Mouse', 400.00)
    cart.add('USB-C Cable', 150.00)

    removed = cart.remove('USB-C Cable')
    print('Removed USB-C Cable:', removed)
    print('Removed Non-Existent Item:', cart.remove('Webcam'))
    print(cart.receipt())

    cart.apply_discount(10)
    print('After 10% discount ->', cart.receipt())

    try:
        cart.add('Broken Item', -50.0)
    except ValueError as err:
        print('Caught expected error in add():', err)

