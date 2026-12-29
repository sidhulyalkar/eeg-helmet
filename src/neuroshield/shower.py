"""S0 shower-cap phantom. Offline synthetic data only, no instrument control."""

import argparse
import json
import math
from pathlib import Path
from random import Random
from statistics import correlation, median, stdev

HZ = 250
SITES = ("F-L", "F-R", "P-L", "P-R", "O-L", "O-R")
# spray scale, motion scale, bridge fraction, open site, seal alarm, target on
CASES = {
    "Dry": (0, 0, 0, False, False, True),
    "Mist": (1, 0.15, 0, False, False, True),
    "Direct jets": (4, 0.3, 0, False, False, True),
    "Head turn": (1, 2, 0, False, False, True),
    "Bridge": (1, 0.1, 0.99, False, False, True),
    "Lift": (1, 0.1, 0, True, False, True),
    "Ingress": (1, 0.1, 0, False, True, True),
    "Partial bridge": (1, 0.1, 0.65, False, False, True),
    "Delayed spray": (1, 0.15, 0, False, False, True),
    "Gain drift": (1, 0.15, 0, False, False, True),
    "Target leakage": (1, 0.15, 0, False, False, True),
    "Witness loss": (1, 0.15, 0, False, False, True),
    "Silent phantom": (1, 0.15, 0, False, False, False),
}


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


def screen(traces, kohm, motion, alarm):
    """Model quality policy only. Does not consult scenario or source truth."""
    if alarm:
        return ["seal alarm"]
    if (
        len(traces) != len(SITES)
        or len(kohm) != len(SITES)
        or not math.isfinite(motion)
        or motion < 0
        or any(len(x) != HZ or not all(map(math.isfinite, x)) for x in traces)
    ):
        return ["invalid block"]
    flags = []
    if any(not 0 < z <= 100 for z in kohm):
        flags.append("contact")
    if motion > 1:
        flags.append("motion")
    if any(max(x) - min(x) > 100 for x in traces):
        flags.append("excursion")
    if any(max(x) == min(x) for x in traces):
        flags.append("flat")
    elif correlation(*traces[-2:]) > 0.995:
        flags.append("possible bridge")
    return flags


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


def differences(trace):
    return [b - a for a, b in zip(trace, trace[1:])]


def simulate(case, seed=42, *, calibration=None):
    spray, turn, bridge, lift, leak, active = CASES[case]
    rng = Random(seed)
    time = [math.tau * i / HZ for i in range(HZ)]
    witness = [spray * (rng.gauss(0, 6) + 3 * math.sin(10 * t)) for t in time]
    lag = 6 if case == "Delayed spray" else 0
    gain = 1.8 if case == "Gain drift" else 1.0
    coupled = [gain * w for w in delay(witness, lag)]
    if case == "Target leakage":
        witness = [w + 6 * math.sin(10 * t + 2.5) for w, t in zip(witness, time)]
    if case == "Witness loss":
        witness = [0.0] * HZ
    motion = [turn * math.sin(2 * t) for t in time]
    traces = []
    for k, amplitude in enumerate((2, 3, 6, 7, 12, 12)):
        traces.append(
            [
                active * amplitude * math.sin(10 * t + 0.5 * k)
                + 4 * math.cos((15 + k) * t)
                + rng.gauss(0, 2)
                + (0.5 + 0.1 * k) * w
                + (12 + k) * m
                for t, w, m in zip(time, coupled, motion)
            ]
        )
    traces[-1] = [(1 - bridge) * r + bridge * l for l, r in zip(*traces[-2:])]
    kohm = [30] * 5 + [250 if lift else 30]
    if lift:
        traces[-1] = [0.0] * HZ
    peak = max(map(abs, motion))
    flags = screen(traces, kohm, peak, leak)
    if max(witness) == min(witness) and peak > 0.05:
        flags.append("flat witness during motion")
    fitted_lag, fitted_gain = fixture(seed, lag) if calibration is None else calibration
    fitted = [
        r - fitted_gain * w for r, w in zip(traces[-1], delay(witness, fitted_lag))
    ]
    # Exploratory diagnostics, kept separate from the original comparison gate.
    review = []
    if not flags:
        left, right = traces[-2:]
        if stdev(differences([l - r for l, r in zip(left, right)])) < 2.5:
            review.append("low posterior difference")
        x, y = differences(delay(witness, fitted_lag)), differences(fitted)
        if max(x) != min(x) and max(y) != min(y) and abs(correlation(x, y)) > 0.65:
            review.append("residual tracks witness")
    # Fixed nominal coupling, deliberately imperfect. Never fit on test truth.
    corrected = [r - 0.85 * w for r, w in zip(traces[-1], witness)]
    return dict(
        case=case,
        seed=seed,
        flags=flags,
        review=review,
        contact_kohm=kohm,
        motion_peak_g=peak,
        seal_alarm=leak,
        traces_uv=traces,
        witness_uv=witness,
        motion_g=motion,
        truth_uv=12 if active else 0,
        pilot_lag_samples=fitted_lag,
        pilot_gain=fitted_gain,
        fitted_trace_uv=fitted,
        fitted_uv=None if flags else tone_uv(fitted),
        raw_uv=tone_uv(traces[-1]),
        residual_uv=corrected,
        accepted_uv=None if flags else tone_uv(corrected),
    )


def summarize(blocks):
    """The evaluator alone uses truth. Empty groups stay explicit."""
    kept = [b for b in blocks if not b["flags"]]
    metrics = {}
    for key in ("raw_uv", "accepted_uv", "fitted_uv"):
        errors = sorted(abs(b[key] - b["truth_uv"]) for b in kept)
        metrics[key] = (
            dict(
                median=median(errors),
                p95=errors[math.ceil(0.95 * len(errors)) - 1],
                worst=errors[-1],
            )
            if errors
            else None
        )
    return dict(
        total=len(blocks),
        retained=len(kept),
        error_uv=metrics,
        review_count=sum(bool(b["review"]) for b in kept),
    )


def replay(cases, seed):
    """An ingress alarm latches until this independent session ends."""
    frozen = fixture(seed, 0)
    latched = False
    rows = []
    for second, case in enumerate(cases):
        block = simulate(case, seed + second, calibration=frozen)
        flags = block["flags"] + block["review"]
        if latched:
            flags.append("ingress latched")
        latched |= block["seal_alarm"]
        rows.append(
            dict(
                second=second,
                case=case,
                flags=flags,
                error_uv=None if flags else abs(block["fitted_uv"] - block["truth_uv"]),
                fitted_uv=None if flags else block["fitted_uv"],
            )
        )
    return dict(
        seconds=rows,
        pilot_lag_samples=frozen[0],
        pilot_gain=frozen[1],
        above_one_uv=sum(r["error_uv"] is not None and r["error_uv"] > 1 for r in rows),
        retained=sum(not r["flags"] for r in rows),
        latched=latched,
    )


def experiment(seed, repeats=24):
    if not 1 <= repeats <= 100:
        raise ValueError("repeats must be in 1..100")
    blocks = [simulate(case, seed) for case in CASES]
    benchmark = {
        case: summarize([simulate(case, seed + i) for i in range(repeats)])
        for case in CASES
    }
    routine = (
        ["Mist"] * 30
        + ["Head turn"] * 5
        + ["Direct jets"] * 10
        + ["Delayed spray"] * 10
        + ["Lift"] * 5
    ) * 3
    leak = routine.copy()
    leak[53] = "Ingress"
    contamination = ["Mist"] * 60 + ["Target leakage"] * 60 + ["Mist"] * 60
    sessions = {
        "Dry baseline": replay(["Dry"] * 180, seed),
        "Spray routine": replay(routine, seed),
        "Leak at 53 s": replay(leak, seed),
        "Target in witness": replay(contamination, seed),
    }
    return dict(
        schema="shower.phantom.v2",
        tier="S0",
        synthetic=True,
        sample_hz=HZ,
        sites=SITES,
        blocks=blocks,
        benchmark=benchmark,
        sessions=sessions,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--repeats", type=int, default=24, help="Trials per case (1–100)"
    )
    parser.add_argument(
        "--out", required=True, type=Path, help="New .html or .json file"
    )
    args = parser.parse_args()
    if args.out.suffix not in {".json", ".html"}:
        parser.error("choose .json or .html")
    data = json.dumps(experiment(args.seed, args.repeats), allow_nan=False)
    if args.out.suffix == ".html":
        template = Path(__file__).with_name("web") / "shower.html"
        data = template.read_text(encoding="utf8").replace("/*BLOCKS*/null", data)
    with args.out.open("x", encoding="utf8") as output:
        output.write(data)


if __name__ == "__main__":
    main()
