"""S0 shower-cap phantom. Offline synthetic data only, no instrument control."""
import argparse
import json
import math
from pathlib import Path
from random import Random
from statistics import correlation

HZ = 250
SITES = ("F-L", "F-R", "P-L", "P-R", "O-L", "O-R")
# spray scale, motion scale, bridge fraction, open site, seal alarm, target on
CASES = {
    "Dry": (0, 0, 0, False, False, True),
    "Mist": (1, .15, 0, False, False, True),
    "Direct jets": (4, .3, 0, False, False, True),
    "Head turn": (1, 2, 0, False, False, True),
    "Bridge": (1, .1, .99, False, False, True),
    "Lift": (1, .1, 0, True, False, True),
    "Ingress": (1, .1, 0, False, True, True),
    "Silent phantom": (1, .15, 0, False, False, False),
}


def tone_uv(samples, hz=10):
    """Peak amplitude at an integer frequency in a one-second block."""
    return 2 * abs(sum(v * complex(math.cos(a), math.sin(a))
                       for i, v in enumerate(samples)
                       for a in [math.tau * hz * i / HZ])) / HZ


def screen(traces, kohm, motion, alarm):
    """Model quality policy only. Does not consult scenario or source truth."""
    if alarm:
        return ["seal alarm"]
    if (len(traces) != len(SITES) or len(kohm) != len(SITES)
            or not math.isfinite(motion) or motion < 0
            or any(len(x) != HZ or not all(map(math.isfinite, x)) for x in traces)):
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
    elif correlation(*traces[-2:]) > .995:
        flags.append("possible bridge")
    return flags


def simulate(case, seed=42):
    spray, turn, bridge, lift, leak, active = CASES[case]
    rng = Random(seed)
    time = [math.tau * i / HZ for i in range(HZ)]
    witness = [spray * (rng.gauss(0, 6) + 3 * math.sin(10*t)) for t in time]
    motion = [turn * math.sin(2*t) for t in time]
    traces = []
    for k, amplitude in enumerate((2, 3, 6, 7, 12, 12)):
        traces.append([active * amplitude * math.sin(10*t + .5*k)
                       + 4 * math.cos((15+k)*t) + rng.gauss(0, 2)
                       + (.5 + .1*k) * w + (12+k)*m
                       for t, w, m in zip(time, witness, motion)])
    traces[-1] = [(1-bridge)*r + bridge*l for l, r in zip(*traces[-2:])]
    kohm = [30]*5 + [250 if lift else 30]
    if lift:
        traces[-1] = [0.] * HZ
    peak = max(map(abs, motion))
    flags = screen(traces, kohm, peak, leak)
    # Fixed nominal coupling, deliberately imperfect. Never fit on test truth.
    corrected = [r - .85*w for r, w in zip(traces[-1], witness)]
    return dict(case=case, seed=seed, flags=flags, contact_kohm=kohm,
                motion_peak_g=peak, seal_alarm=leak, traces_uv=traces,
                witness_uv=witness, motion_g=motion, truth_uv=12 if active else 0,
                raw_uv=tone_uv(traces[-1]), residual_uv=corrected,
                accepted_uv=None if flags else tone_uv(corrected))


def experiment(seed):
    return dict(tier="S0", synthetic=True, sample_hz=HZ, sites=SITES,
                blocks=[simulate(case, seed) for case in CASES])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", required=True, type=Path, help="New .html or .json file")
    args = parser.parse_args()
    if args.out.suffix not in {".json", ".html"}:
        parser.error("choose .json or .html")
    data = json.dumps(experiment(args.seed), allow_nan=False)
    if args.out.suffix == ".html":
        template = Path(__file__).with_name("web") / "shower.html"
        data = template.read_text(encoding="utf8").replace("/*BLOCKS*/null", data)
    with args.out.open("x", encoding="utf8") as output:
        output.write(data)


if __name__ == "__main__":
    main()
