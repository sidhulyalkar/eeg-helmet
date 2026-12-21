import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from neuroshield import shower as s


class ShowerTest(unittest.TestCase):
    def test_known_tone(self):
        for hz, expected in [(10, 12), (11, 0)]:
            trace = [12*math.sin(math.tau*hz*i/s.HZ+.21) for i in range(s.HZ)]
            self.assertAlmostEqual(s.tone_uv(trace), expected)

    def test_policy(self):
        for case, reason in [('Lift', 'contact'), ('Bridge', 'possible bridge'),
                             ('Direct jets', 'excursion'), ('Head turn', 'motion'),
                             ('Ingress', 'seal alarm')]:
            block = s.simulate(case)
            self.assertIn(reason, block['flags'])
            self.assertIsNone(block['accepted_uv'])

    def test_invalid(self):
        x = s.simulate('Dry')
        for invalid in [float('nan'), float('inf')]:
            x['traces_uv'][0][0] = invalid
            self.assertEqual(s.screen(x['traces_uv'], [30]*6, 0, False), ['invalid block'])
        self.assertTrue(s.screen([], [], 0, False))

    def test_reference_and_false_peak(self):
        for seed in range(20):
            null = s.simulate('Silent phantom', seed)
            self.assertGreater(null['raw_uv'], 1)
            self.assertLess(null['accepted_uv'], null['raw_uv'])
            dry = s.simulate('Dry', seed)
            self.assertEqual(dry['raw_uv'], dry['accepted_uv'])
            self.assertAlmostEqual(dry['raw_uv'], 12, delta=1)

    def test_replay(self):
        self.assertEqual(s.experiment(8), s.experiment(8))
        self.assertNotEqual(s.simulate('Mist', 1), s.simulate('Mist', 2))
        self.assertEqual(s.experiment(8)['tier'], 'S0')

    def test_report(self):
        with tempfile.TemporaryDirectory() as d:
            report = Path(d)/'demo.html'
            with patch('sys.argv', ['shower', '--out', str(report)]):
                s.main()
                self.assertNotIn('/*BLOCKS*/null', report.read_text(encoding='utf8'))
                with self.assertRaises(FileExistsError):
                    s.main()
