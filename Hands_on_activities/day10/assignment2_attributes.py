# --- Task 1 & Stretch: BankAccount with class attributes and shadowing ---
class BankAccount:
    interest_rate: float = 0.03
    total_accounts: int = 0  # Stretch

    def __init__(self, owner: str, balance: float) -> None:
        self.owner = owner
        self.balance = balance
        BankAccount.total_accounts += 1


# --- Task 2: The mutable class attribute trap and fix ---
class BuggyPlaylist:
    songs: list[str] = []  # BUG: one list shared across every instance

    def __init__(self, name: str) -> None:
        self.name = name


class Playlist:
    def __init__(self, name: str) -> None:
        self.name = name
        self.songs: list[str] = []  # FIX: fresh list created per instance


if __name__ == '__main__':
    # Task 1: Shared state, class update, and instance shadowing
    a = BankAccount('Alice', 1000.0)
    b = BankAccount('Bob', 2500.0)

    BankAccount.interest_rate = 0.04
    print('After class update -> a:', a.interest_rate, '| b:', b.interest_rate)

    # Shadow interest_rate on `a` only
    a.interest_rate = 0.05
    print('a.interest_rate ->', a.interest_rate)
    print('b.interest_rate ->', b.interest_rate)
    print('a.__dict__ ->', a.__dict__)
    # Lookup explanation:
    # When reading `a.interest_rate`, Python checks `a.__dict__` first, finds the
    # instance-level `'interest_rate': 0.05` shadow, and returns it. When reading
    # `b.interest_rate`, `'interest_rate'` is not in `b.__dict__`, so Python falls
    # back to `BankAccount.interest_rate` (`0.04`).

    # Stretch check
    print('BankAccount.total_accounts ->', BankAccount.total_accounts)

    # Task 2: Spring the mutable trap
    p_bug1 = BuggyPlaylist('Workout')
    p_bug2 = BuggyPlaylist('Chill')
    p_bug1.songs.append('Eye of the Tiger')
    print('\nBuggyPlaylist leak -> p_bug2.songs:', p_bug2.songs)
    # Captured leak: p_bug2.songs -> ['Eye of the Tiger']

    # Fixed Playlist
    p1 = Playlist('Workout')
    p2 = Playlist('Chill')
    p1.songs.append('Eye of the Tiger')
    print('Fixed Playlist -> p1.songs:', p1.songs, '| p2.songs:', p2.songs)
    assert p2.songs == []
