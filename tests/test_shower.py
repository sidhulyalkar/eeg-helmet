import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from neuroshield import shower as s


class ShowerTest(unittest.TestCase):
    def test_known_tone(self):
        for hz, expected in [(10, 12), (11, 0)]:
            trace = [
                12 * math.sin(math.tau * hz * i / s.HZ + 0.21) for i in range(s.HZ)
            ]
            self.assertAlmostEqual(s.tone_uv(trace), expected)

    def test_policy(self):
        for case, reason in [
            ("Lift", "contact"),
            ("Bridge", "possible bridge"),
            ("Direct jets", "excursion"),
            ("Head turn", "motion"),
            ("Ingress", "seal alarm"),
        ]:
            block = s.simulate(case)
            self.assertIn(reason, block["flags"])
            self.assertIsNone(block["accepted_uv"])

    def test_invalid(self):
        x = s.simulate("Dry")
        for invalid in [float("nan"), float("inf")]:
            x["traces_uv"][0][0] = invalid
            self.assertEqual(
                s.screen(x["traces_uv"], [30] * 6, 0, False), ["invalid block"]
            )
        self.assertTrue(s.screen([], [], 0, False))

    def test_reference_and_false_peak(self):
        for seed in range(20):
            null = s.simulate("Silent phantom", seed)
            self.assertGreater(null["raw_uv"], 1)
            self.assertLess(null["accepted_uv"], null["raw_uv"])
            dry = s.simulate("Dry", seed)
            self.assertEqual(dry["raw_uv"], dry["accepted_uv"])
            self.assertAlmostEqual(dry["raw_uv"], 12, delta=1)

    def test_replay(self):
        self.assertEqual(s.experiment(8), s.experiment(8))
        self.assertNotEqual(s.simulate("Mist", 1), s.simulate("Mist", 2))
        self.assertEqual(s.experiment(8)["tier"], "S0")

    def test_report(self):
        with tempfile.TemporaryDirectory() as d:
            report = Path(d) / "demo.html"
            with patch("sys.argv", ["shower", "--out", str(report)]):
                s.main()
                self.assertNotIn("/*BLOCKS*/null", report.read_text(encoding="utf8"))
                with self.assertRaises(FileExistsError):
                    s.main()

    def test_calibration_recovers_path_without_wraparound(self):
        pulse = [1.0] + [0.0] * (s.HZ - 1)
        measured = [0.0] * 6 + [1.7] + [0.0] * (s.HZ - 7)
        self.assertEqual(s.calibrate(pulse, measured), (6, 1.7))
        self.assertEqual(s.delay([1, 2, 3], 1), [0, 1, 2])
        with self.assertRaises(ValueError):
            s.calibrate([0.0] * s.HZ, measured)
        with self.assertRaises(ValueError):
            s.calibrate(pulse, [float("nan")] * s.HZ)

    def test_no_source_fitting(self):
        keys = ("pilot_lag_samples", "pilot_gain")
        blocks = [s.simulate(c) for c in ("Silent phantom", "Mist", "Target leakage")]
        self.assertEqual(len({tuple(b[k] for k in keys) for b in blocks}), 1)
        self.assertEqual(blocks[1]["traces_uv"], blocks[2]["traces_uv"])
        self.assertGreater(abs(blocks[2]["fitted_uv"] - 12), 5)
        self.assertFalse(blocks[2]["flags"])  # Document an actual blind spot.

    def test_review_and_missing_witness(self):
        self.assertIn(
            "low posterior difference", s.simulate("Partial bridge")["review"]
        )
        self.assertIn("residual tracks witness", s.simulate("Gain drift")["review"])
        self.assertIsNone(s.simulate("Witness loss")["fitted_uv"])
        self.assertFalse(s.simulate("Dry")["review"])

    def test_ingress_persists_until_next_session(self):
        result = s.replay(["Dry", "Ingress", "Dry"], 42)
        self.assertEqual(result["retained"], 1)
        self.assertIsNone(result["seconds"][2]["fitted_uv"])
        self.assertIn("ingress latched", result["seconds"][2]["flags"])
        self.assertFalse(s.replay(["Dry"], 42)["latched"])

    def test_empty_group_and_denominators(self):
        bad = s.simulate("Lift")
        self.assertIsNone(s.summarize([bad])["error_uv"]["fitted_uv"])
        good = s.simulate("Dry")
        paired = s.summarize([bad, good])
        self.assertEqual((paired["retained"], paired["total"]), (1, 2))
        self.assertEqual(paired["error_uv"]["raw_uv"]["p95"], abs(good["raw_uv"] - 12))
        for n in (0, 101):
            with self.assertRaises(ValueError):
                s.experiment(42, n)

    def test_delay_stress_over_matched_trials(self):
        trials = [s.simulate("Delayed spray", i) for i in range(42, 66)]
        summary = s.summarize(trials)
        self.assertEqual(summary["retained"], 24)
        errors = summary["error_uv"]
        self.assertLess(errors["fitted_uv"]["median"], 0.25)
        self.assertGreater(errors["accepted_uv"]["median"], 0.6)

    def test_frozen_pilot_does_not_follow_spray_delay(self):
        session = s.replay(["Delayed spray"] * 10, 42)
        self.assertEqual(session["pilot_lag_samples"], 0)
        rejected = [r for r in session["seconds"] if r["flags"]]
        self.assertEqual(len(rejected), 9)
        self.assertTrue(all(r["flags"] == ["residual tracks witness"] for r in rejected))
        self.assertEqual(session["retained"], 1)
        self.assertGreater(session["above_one_uv"], 0)
        contaminated = s.replay(["Target leakage"] * 5, 42)
        self.assertEqual(contaminated["above_one_uv"], 5)
