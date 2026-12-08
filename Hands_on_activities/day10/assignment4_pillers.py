import math


# --- Task 1: Encapsulation + abstraction ---
class Thermostat:
    def __init__(self, initial_target: float = 20.0) -> None:
        self._target: float = 0.0
        self._history: list[float] = []
        self.set_target(initial_target)

    def set_target(self, celsius: float) -> None:
        if not 5.0 <= celsius <= 30.0:
            raise ValueError(f'Target temperature must be between 5 and 30°C, got {celsius}')
        self._target = celsius
        self._history.append(celsius)

    def status(self) -> str:
        return f'Target: {self._target}°C ({len(self._history)} changes recorded)'


# --- Task 2 & Stretch: Polymorphism via duck typing ---
class Circle:
    def __init__(self, radius: float) -> None:
        if radius <= 0:
            raise ValueError(f'radius must be > 0, got {radius}')
        self.radius = radius

    def area(self) -> float:
        return math.pi * (self.radius ** 2)

    def describe(self) -> str:
        return f'Circle(radius={self.radius}) -> area {self.area():.2f}'


class Rectangle:
    def __init__(self, w: float, h: float) -> None:
        if w <= 0 or h <= 0:
            raise ValueError(f'width and height must be > 0, got w={w}, h={h}')
        self.w = w
        self.h = h

    def area(self) -> float:
        return self.w * self.h

    def describe(self) -> str:
        return f'Rectangle({self.w}x{self.h}) -> area {self.area():.2f}'


class Triangle:
    def __init__(self, base: float, height: float) -> None:
        if base <= 0 or height <= 0:
            raise ValueError(f'base and height must be > 0, got base={base}, height={height}')
        self.base = base
        self.height = height

    def area(self) -> float:
        return 0.5 * self.base * self.height

    def describe(self) -> str:
        return f'Triangle(base={self.base}, height={self.height}) -> area {self.area():.2f}'


# Stretch: Square without inheritance
class Square:
    def __init__(self, side: float) -> None:
        if side <= 0:
            raise ValueError(f'side must be > 0, got {side}')
        self.side = side

    def area(self) -> float:
        return self.side ** 2

    def describe(self) -> str:
        return f'Square(side={self.side}) -> area {self.area():.2f}'


def total_area(shapes: list) -> float:  # type: ignore[type-arg]
    return round(sum(shape.area() for shape in shapes), 2)


if __name__ == '__main__':
    # Task 1 test
    t = Thermostat(18.0)
    t.set_target(21.0)
    t.set_target(22.5)
    print(t.status())

    try:
        print(t._history)  # type: ignore[attr-defined]
    except AttributeError as err:
        print('Direct t._history access failed as expected:', err)

    # Locating mangled name via dir(t):
    mangled = [attr for attr in dir(t) if 'history' in attr]
    print('Mangled attribute in dir(t):', mangled)
    # Comment: `dir(t)` reveals `'_Thermostat_history'` (double-underscore mangled to
    # `_Thermostat__history`), proving Python renames it to prevent accidental
    # collisions rather than enforcing hard access security.

    # Task 2 test
    shapes = [Circle(2), Rectangle(3, 4), Triangle(6, 2)]
    print('\n--- Polymorphic Shapes ---')
    for shape in shapes:
        print(shape.describe())
    print('total_area ->', total_area(shapes))

    # Stretch test
    shapes_with_square = [*shapes, Square(4)]
    print('total_area with Square(4) ->', total_area(shapes_with_square))

    # Fail-fast validation test
    try:
        Circle(-3)
    except ValueError as err:
        print('Caught expected validation error:', err)

