"""Shared synthetic source and calibration helpers for the cap and dry liner."""

import math
from random import Random

HZ = 250
SITES = ("F-L", "F-R", "P-L", "P-R", "O-L", "O-R")


def tone_uv(samples, hz=10):
    """Peak amplitude at an integer frequency in a one-second block."""
    return (
        2
        * abs(
            sum(
                v * complex(math.cos(a), math.sin(a))
                for i, v in enumerate(samples)
                for a in [math.tau * hz * i / HZ]
            )
        )
        / HZ
    )


def delay(values, lag):
    """Causal shift with a silent prefix, never wrap the end into the start."""
    if not 0 <= lag < len(values):
        raise ValueError("invalid lag")
    return [0.0] * lag + values[: len(values) - lag]


def calibrate(pilot, measured):
    """Fit a single path using a separate source-off broadband fixture run."""
    if (
        len(pilot) != HZ
        or len(measured) != HZ
        or not all(map(math.isfinite, pilot + measured))
    ):
        raise ValueError("invalid calibration")
    errors = []
    for lag in range(9):
        x = delay(pilot, lag)
        energy = sum(v * v for v in x)
        if energy <= 0:
            raise ValueError("missing excitation")
        gain = sum(a * b for a, b in zip(x, measured)) / energy
        errors.append(
            (sum((a * gain - b) ** 2 for a, b in zip(x, measured)), lag, gain)
        )
    _, lag, gain = min(errors)
    return lag, gain


def fixture(seed, lag):
    rng = Random(f"pilot/{seed}")
    pilot = [rng.gauss(0, 6) for _ in range(HZ)]
    measured = [v + rng.gauss(0, 2) for v in delay(pilot, lag)]
    return calibrate(pilot, measured)
