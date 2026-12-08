from abc import ABC, abstractmethod


# --- Task 1 & Stretch: Notifier ABC with auto-registration ---
class Notifier(ABC):
    registry: list[type['Notifier']] = []  # Stretch

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        # Register concrete subclasses (or all subclasses) automatically
        Notifier.registry.append(cls)

    @abstractmethod
    def send(self, message: str) -> bool:
        ...

    @abstractmethod
    def channel_name(self) -> str:
        ...

    def deliver(self, message: str) -> bool:
        print(f'via {self.channel_name()}')
        return self.send(message)

    def __repr__(self) -> str:
        return f'{type(self).__name__}()'


class EmailNotifier(Notifier):
    def channel_name(self) -> str:
        return 'email'

    def send(self, message: str) -> bool:
        print(f'[EMAIL] {message}')
        return True


class SMSNotifier(Notifier):
    def channel_name(self) -> str:
        return 'sms'

    def send(self, message: str) -> bool:
        print(f'[SMS] {message}')
        return True


# Incomplete subclass missing `send()`
class PushNotifier(Notifier):
    def channel_name(self) -> str:
        return 'push'


# --- Task 2: Polymorphic dispatch typed against the ABC ---
def broadcast(notifiers: list[Notifier], message: str) -> int:
    sent_count = 0
    for notifier in notifiers:
        if notifier.deliver(message):
            sent_count += 1
    return sent_count


if __name__ == '__main__':
    # Task 1: Single delivery and incomplete subclass instantiation error
    email = EmailNotifier()
    print('deliver result ->', email.deliver('Sprint review at 3pm'))

    try:
        push = PushNotifier()  # type: ignore[abstract]
    except TypeError as err:
        print('\nCaught expected TypeError instantiating PushNotifier:', err)
    # Full TypeError message:
    # TypeError: Can't instantiate abstract class PushNotifier without an implementation for abstract method 'send'

    # Task 2: Polymorphic broadcast
    print('\n--- Broadcasting ---')
    channels: list[Notifier] = [EmailNotifier(), SMSNotifier()]
    total_sent = broadcast(channels, 'Deployment succeeded!')
    print('Successful deliveries ->', total_sent)

    # Contrast with Day 10's duck-typed `total_area()`:
    # Day 10's `total_area()` relied on duck typing—it trusted that every object passed
    # in had an `.area()` method, and static type checkers couldn't enforce a common
    # contract without a protocol or base class. Here, typing `notifiers: list[Notifier]`
    # guarantees both statically (via editor/mypy) and at runtime (via ABC instantiation
    # checks) that every element implements `send()`, `channel_name()`, and inherits `deliver()`.

    # Stretch: Print auto-populated subclass registry
    print('\nNotifier.registry ->', Notifier.registry)

