"""S0 dry carrier layout and independent, synthetic source-isolation challenge."""

import math
from random import Random
from statistics import median

from .phantom_signal import HZ, SITES, delay, fixture, tone_uv

RADII = (84, 100, 104)
ANGLES = (-47, 10, 49)
FREQUENCIES = (7, 10, 17)
# (pilot leakage, held-out leakage, held-out phase, witness path available)
PATHS = {
    "Isolated": (0, 0, 0, True),
    "Persistent leak": (0.5, 0.5, 0, True),
    "Phase reversal": (0.5, 0.5, math.pi, True),
    "Late leak": (0, 0.5, 0, True),
    "Transient leak": (0, 0.5, 0, True),
    "Disconnected": (0, 0, 0, False),
}


def layout(radii=RADII):
    """Match the SCAD site transforms at the nominal phantom surface."""
    if len(radii) != 3 or not all(
        math.isfinite(v) and lo <= v <= 150 for v, lo in zip(radii, (75, 90, 95))
    ):
        raise ValueError("outside phantom envelope")
    rx, ry, rz = radii
    a = math.radians(25)
    sites = []
    for deg in ANGLES:
        b = math.radians(deg)
        for side in (-1, 1):
            xyz = [
                side * rx * math.sin(a),
                -ry * math.cos(a) * math.sin(b),
                rz * math.cos(a) * math.cos(b),
            ]
            sites.append(dict(label=SITES[len(sites)], xyz_mm=xyz))
    spacing = min(
        math.dist(p["xyz_mm"], q["xyz_mm"])
        for i, p in enumerate(sites)
        for q in sites[:i]
    )
    return dict(radii_mm=radii, sites=sites, min_spacing_mm=spacing)


def probe(seed, leakage, connected, frequency, *, source, vibration, stage, phase=0):
    """Paired random draws. Source and shell share frequency but vary in phase."""
    rng = Random(f"{stage}/{seed}/{frequency}")
    offset = rng.uniform(-math.pi, math.pi)
    raw, witness = [], []
    for i in range(HZ):
        t = math.tau * frequency * i / HZ
        target = 12 * math.sin(t) if source else 0
        spray = 4 * math.sin(t + offset) if vibration else 0
        cross = 12 * leakage * math.sin(t + phase) if source else 0
        raw.append(target + spray + rng.gauss(0, 1))
        witness.append((spray + cross if connected else 0) + rng.gauss(0, 1))
    return raw, witness


def qualify(checks):
    """Only controlled fixture measurements enter the decision."""
    if set(checks) != set(FREQUENCIES):
        return ["incomplete sweep"]
    flags = []
    for hz in FREQUENCIES:
        values = checks[hz]
        if set(values) != {"quiet", "source", "vibration", "drive"} or any(
            not math.isfinite(v) or v < 0 for v in values.values()
        ):
            return ["invalid sweep"]
        if values["quiet"] > 1:
            flags.append("noisy baseline")
        if not 10 <= values["drive"] <= 14:
            flags.append("missing drive")
        if values["source"] > 1:
            flags.append("source in witness")
        if not 3 <= values["vibration"] <= 5:
            flags.append("witness response")
    return sorted(set(flags))


def sweep(seed, before, connected, stage):
    checks = {}
    for hz in FREQUENCIES:

        def pilot(source, vibration):
            return probe(
                seed,
                before,
                connected,
                hz,
                source=source,
                vibration=vibration,
                stage=stage,
            )

        _, quiet = pilot(False, False)
        drive, source = pilot(True, False)
        _, vib = pilot(False, True)
        checks[hz] = dict(
            quiet=tone_uv(quiet, hz),
            source=tone_uv(source, hz),
            vibration=tone_uv(vib, hz),
            drive=tone_uv(drive, hz),
        )
    return checks


def challenge(path, seed):
    before, after, phase, connected = PATHS[path]
    checks = sweep(seed, before, connected, "qualification")
    flags = qualify(checks)
    # Fresh combined excitation, independent of qualification and gain fitting.
    raw, witness = probe(
        seed,
        after,
        connected,
        10,
        source=True,
        vibration=True,
        stage="evaluation",
        phase=phase,
    )
    lag, gain = fixture(seed, 0)
    fitted = [r - gain * w for r, w in zip(raw, delay(witness, lag))]
    end = 0 if path == "Transient leak" else after
    post = sweep(seed, end, connected, "post")
    post_flags = qualify(post)
    return dict(
        seed=seed,
        checks=checks,
        post=post,
        post_flags=post_flags,
        flags=flags,
        raw_uv=tone_uv(raw),
        diagnostic_uv=tone_uv(fitted),
        released_uv=None if flags else tone_uv(fitted),
    )


def study(seed, repeats):
    if not 1 <= repeats <= 100:
        raise ValueError("invalid trial count")
    results = {}
    for name in PATHS:
        trials = [challenge(name, seed + i) for i in range(repeats)]
        kept = [t for t in trials if not t["flags"]]
        errors = [abs(t["released_uv"] - 12) for t in kept]
        audited = [t for t in kept if not t["post_flags"]]
        results[name] = dict(
            audited=len(audited),
            missed_audited=sum(abs(t["released_uv"] - 12) > 1 for t in audited),
            trials=trials,
            retained=len(kept),
            total=repeats,
            raw_error=median(abs(t["raw_uv"] - 12) for t in trials),
            diagnostic_error=median(abs(t["diagnostic_uv"] - 12) for t in trials),
            retained_error=median(errors) if errors else None,
            missed=sum(v > 1 for v in errors),
        )
    return dict(layout=layout(), paths=results)
