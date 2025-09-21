import time

def now() -> float:
    """Return current time as UNIX epoch in seconds (float). Isolated for testing."""
    return time.time()