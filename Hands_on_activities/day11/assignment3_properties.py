# --- Task 1, Task 2 & Stretch: Thermometer with properties, classmethod & staticmethod ---
class Thermometer:
    def __init__(self, celsius: float = 0.0) -> None:
        self._celsius: float = 0.0
        self.celsius = celsius  # Routes through @celsius.setter for validation

    @property
    def celsius(self) -> float:
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        if value < -273.15:
            raise ValueError(f'Temperature below absolute zero (-273.15°C): got {value}')
        self._celsius = float(value)

    # Stretch: deleter resets reading to 0.0 and logs message
    @celsius.deleter
    def celsius(self) -> None:
        print('reading cleared')
        self._celsius = 0.0

    @property
    def fahrenheit(self) -> float:
        return round((self._celsius * 9 / 5) + 32, 2)

    @classmethod
    def from_fahrenheit(cls, value: float) -> 'Thermometer':
        celsius_val = (value - 32) * 5 / 9
        return cls(celsius_val)

    @staticmethod
    def is_freezing(celsius: float) -> bool:
        return celsius <= 0.0

    def __repr__(self) -> str:
        return f'{type(self).__name__}(celsius={self._celsius:.2f})'


class LabThermometer(Thermometer):
    def __init__(self, celsius: float = 0.0, lab_id: str = 'LAB-01') -> None:
        super().__init__(celsius)
        self.lab_id = lab_id

    def __repr__(self) -> str:
        return f'LabThermometer(celsius={self._celsius:.2f}, lab_id={self.lab_id!r})'


if __name__ == '__main__':
    # Task 1: Caller uses plain attribute syntax seamlessly
    t = Thermometer(37.0)
    print('Initial celsius ->', t.celsius)
    print('Computed fahrenheit ->', t.fahrenheit)

    # Reject below absolute zero
    try:
        t.celsius = -300
    except ValueError as err:
        print('Caught expected ValueError:', err)

    # Read-only fahrenheit rejects assignment
    try:
        t.fahrenheit = 100.0  # type: ignore[misc]
    except AttributeError as err:
        print('Caught expected AttributeError on read-only fahrenheit:', err)

    # Task 2: classmethod and staticmethod
    print('\nThermometer.is_freezing(0) ->', Thermometer.is_freezing(0.0))
    print('t.is_freezing(25)          ->', t.is_freezing(25.0))

    lab_t = LabThermometer.from_fahrenheit(212)
    print('LabThermometer.from_fahrenheit(212) ->', repr(lab_t))
    print('type(lab_t) ->', type(lab_t))

    # Stretch: deleter in action
    print('\nTesting deleter on t.celsius:')
    del t.celsius
    print('After del t.celsius ->', t.celsius)

