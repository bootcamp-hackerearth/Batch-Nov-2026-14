# --- Task 2: Mixin (no __init__) ---
class TagMixin:
    def add_tag(self, tag: str) -> None:
        if not hasattr(self, '_tags'):
            self._tags: list[str] = []
        self._tags.append(tag)

    def tags(self) -> list[str]:
        return list(getattr(self, '_tags', []))

    def __repr__(self) -> str:
        return f'TagMixin(tags={self.tags()!r})'


# --- Task 1: Vehicle Hierarchy ---
class Vehicle:
    def __init__(self, make: str, model: str) -> None:
        self.make = make
        self.model = model

    def describe(self) -> str:
        return f'{self.make} {self.model}'

    def __repr__(self) -> str:
        return f'Vehicle(make={self.make!r}, model={self.model!r})'


class ElectricVehicle(TagMixin, Vehicle):
    def __init__(self, make: str, model: str, battery_kwh: int) -> None:
        super().__init__(make, model)
        self.battery_kwh = battery_kwh

    def describe(self) -> str:
        return f'{super().describe()} | {self.battery_kwh} kWh battery'

    def __repr__(self) -> str:
        return (
            f'ElectricVehicle(make={self.make!r}, model={self.model!r}, '
            f'battery_kwh={self.battery_kwh})'
        )


class ElectricScooter(ElectricVehicle):
    def __init__(self, make: str, model: str, battery_kwh: int, max_speed: int) -> None:
        super().__init__(make, model, battery_kwh)
        self.max_speed = max_speed

    def describe(self) -> str:
        return f'{super().describe()} | max {self.max_speed} km/h'

    def __repr__(self) -> str:
        return (
            f'ElectricScooter(make={self.make!r}, model={self.model!r}, '
            f'battery_kwh={self.battery_kwh}, max_speed={self.max_speed})'
        )


# --- Stretch: Deliberately broken subclass skipping super().__init__ ---
class BrokenElectricVehicle(Vehicle):
    def __init__(self, make: str, model: str, battery_kwh: int) -> None:
        # Deliberately omitted: super().__init__(make, model)
        self.battery_kwh = battery_kwh

    def describe(self) -> str:
        return f'{super().describe()} | {self.battery_kwh} kWh battery'

    def __repr__(self) -> str:
        return f'BrokenElectricVehicle(battery_kwh={self.battery_kwh})'


if __name__ == '__main__':
    # Task 1 verification
    scooter = ElectricScooter('Ather', '450X', 3, 90)
    print('Scooter describe ->', scooter.describe())
    print('isinstance ElectricScooter:', isinstance(scooter, ElectricScooter))
    print('isinstance ElectricVehicle:', isinstance(scooter, ElectricVehicle))
    print('isinstance Vehicle:        ', isinstance(scooter, Vehicle))
    print('ElectricScooter.__mro__ ->', ElectricScooter.__mro__)

    # Task 2 verification
    ev = ElectricVehicle('Tata', 'Nexon EV', 40)
    ev.add_tag('zero-emission')
    ev.add_tag('fast-charge')
    print('\nEV tags ->', ev.tags())
    print('ElectricVehicle.__mro__ ->', ElectricVehicle.__mro__)
    # MRO Lookup explanation for `ev.add_tag(...)`:
    # ElectricVehicle.__mro__ is (ElectricVehicle, TagMixin, Vehicle, object).
    # Python checks `ElectricVehicle` first (not found), moves left-to-right to
    # `TagMixin` (found!), and executes `TagMixin.add_tag` without ever needing
    # to check `Vehicle` or `object`.

    plain_car = Vehicle('Maruti', 'Swift')
    print('Plain Vehicle has add_tag?', hasattr(plain_car, 'add_tag'))

    # Stretch verification
    broken_ev = BrokenElectricVehicle('MG', 'ZS EV', 50)
    try:
        print(broken_ev.describe())
    except AttributeError as err:
        print('\nCaught expected AttributeError from Stretch:', err)
