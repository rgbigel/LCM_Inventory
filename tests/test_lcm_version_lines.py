"""Module: tests/test_lcm_version_lines.py
Purpose: Tests of tools/lcm_version_lines.py (BUG-526).
Path: LCM_Inventory/tests/test_lcm_version_lines.py
Authors: Rolf, Claude (Anthropic)
Version: 11.0.0
Date: 2027-01-01 08:40:00
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import lcm_version_lines as tool  # noqa: E402

SESSION = "- **LCM Version**: 10.8 (`.agents/version.json`)\r\n- history: LCM 10.8\r\n"
CONTEXT = (
    "**Governance Framework:** Lifecycle Model (LCM V10.8, `.agents/version.json`)\n"
    "    WAI -->|\"LCM Release Baseline (V10.8)\"| WI\n"
    "   * authoritative LCM standard (currently `V10.8`, x)\n"
)


class VersionLinesTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.agents = Path(self.temp.name) / "LCM_AI" / ".agents"
        self.agents.mkdir(parents=True)
        (self.agents / "version.json").write_text('{"version": "11.0"}', encoding="utf-8")
        (self.agents / "ACTIVE_SESSION.md").write_bytes(SESSION.encode("utf-8"))
        (self.agents / "ACTIVE_CONTEXT.md").write_bytes(CONTEXT.encode("utf-8"))

    def tearDown(self):
        self.temp.cleanup()

    def read(self, name):
        return (self.agents / name).read_bytes().decode("utf-8")

    def test_check_reports_and_changes_nothing(self):
        self.assertEqual(tool.run(self.temp.name, False), 1)
        self.assertEqual(self.read("ACTIVE_SESSION.md"), SESSION)

    def test_apply_corrects_statements_and_keeps_history_and_line_endings(self):
        self.assertEqual(tool.run(self.temp.name, True), 0)
        self.assertEqual(self.read("ACTIVE_SESSION.md"), SESSION.replace("10.8 (", "11.0 ("))
        self.assertEqual(self.read("ACTIVE_CONTEXT.md"), CONTEXT.replace("10.8", "11.0"))
        self.assertEqual(tool.run(self.temp.name, False), 0)

    def test_missing_version_file_fails(self):
        (self.agents / "version.json").unlink()
        self.assertEqual(tool.run(self.temp.name, True), 2)


if __name__ == "__main__":
    unittest.main()
