
class MachineNotFoundError(Exception):
    """Raised when a machine ID does not exist."""
    pass


class MachineAlreadyRunningError(Exception):
    """Raised when trying to start an already running machine."""
    pass


class MachineNotRunningError(Exception):
    """Raised when trying to stop a machine that is not running."""
    pass
