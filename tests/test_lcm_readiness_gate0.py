"""Tests of the empty Gate 0 refusal in tools/lcm_readiness.py (CRP-511 G11)."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import lcm_readiness  # noqa: E402


class GateZeroTests(unittest.TestCase):
    def test_template_gate0_refuses_start(self):
        with tempfile.TemporaryDirectory() as bundle:
            spec = Path(bundle) / 'Specification CRP-007.md'
            spec.write_text(lcm_readiness.GATE0_TEMPLATE, encoding='utf-8')
            self.assertEqual(1, len(lcm_readiness.bundle_problems('CRP-007', bundle, 'in_progress')))
            spec.write_text('Target: x', encoding='utf-8')
            self.assertEqual([], lcm_readiness.bundle_problems('CRP-007', bundle, 'in_progress'))


if __name__ == '__main__':
    unittest.main()
