import math
import unittest

from neuroshield import liner


class LinerTests(unittest.TestCase):
    def test_symmetry_and_surface(self):
        for dims in (liner.RADII, (75, 90, 95), (94, 106, 112)):
            model = liner.layout(dims)
            self.assertGreater(model["min_spacing_mm"], 24)
            self.assertEqual(len(model["sites"]), 6)
            for site in model["sites"]:
                x, y, z = site["xyz_mm"]
                self.assertAlmostEqual(
                    sum((u / v) ** 2 for u, v in zip((x, y, z), dims)), 1
                )
                self.assertEqual(x < 0, site["label"].endswith("L"))
                self.assertEqual(y > 0, site["label"].startswith("F"))
        with self.assertRaises(ValueError):
            liner.layout([0, 90, 95])

    def test_path_decisions(self):
        rows = liner.study(42, 5)["paths"]
        for name, before, both, missed in [
            ("Isolated", 5, 5, 0),
            ("Persistent leak", 0, 0, 0),
            ("Phase reversal", 0, 0, 0),
            ("Disconnected", 0, 0, 0),
            ("Late leak", 5, 0, 0),
            ("Transient leak", 5, 5, 5),
        ]:
            row = rows[name]
            self.assertEqual(
                (row["retained"], row["audited"], row["missed_audited"]),
                (before, both, missed),
                name,
            )
            if not before:
                self.assertIsNone(row["retained_error"])
                self.assertIsNone(row["trials"][0]["released_uv"])

    def test_blind_interval_and_matched_noise(self):
        clean = liner.challenge("Isolated", 11)
        leak = liner.challenge("Transient leak", 11)
        for key in ("checks", "post", "raw_uv"):
            self.assertEqual(clean[key], leak[key])
        self.assertNotEqual(clean["checks"], clean["post"])
        self.assertGreater(clean["diagnostic_uv"] - leak["diagnostic_uv"], 5)

    def test_fail_closed(self):
        self.assertTrue(liner.qualify({}))
        for key, v in [
            ("drive", 0),
            ("quiet", 2),
            ("source", math.nan),
            ("vibration", 0),
        ]:
            checks = liner.sweep(42, 0, True, "test")
            self.assertFalse(liner.qualify(checks))
            checks[10][key] = v
            self.assertTrue(liner.qualify(checks))

    def test_replay(self):
        self.assertEqual(liner.study(0, 2), liner.study(0, 2))
        self.assertRaises(ValueError, liner.study, 1, 0)
