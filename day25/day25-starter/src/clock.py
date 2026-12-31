"""Given. A pretend clock, so every laptop gets the same timings.

A real service measures time with time.perf_counter(). Our stand-in model does not
really wait, so it moves this clock forward instead. Your tracing code reads it with
now_ms(), exactly as it would read a real clock.
"""
_now_ms = 0


def now_ms() -> int:
    """The current time on the pretend clock, in milliseconds."""
    return _now_ms


def advance(ms: int) -> None:
    """Move the clock forward. Only the stand-in steps call this."""
    global _now_ms
    _now_ms += int(ms)


def reset() -> None:
    global _now_ms
    _now_ms = 0
