"""Module: tests/test_lcm_resume_host.py
Purpose: Tests of tools/lcm_resume_host.py (CRP-451).
Path: LCM_Inventory/tests/test_lcm_resume_host.py
Authors: Rolf, Claude (Anthropic)
Version: 11.0.0
Date: 2026-12-29 18:45:17
"""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import lcm_resume_host as tool  # noqa: E402

SESSION = ("## 1. Workspace State\r\n\r\n- **GoodNight Timestamp**: 2026-12-25 17:22:10\r\n\r\n"
           "### Host: Claude Code\r\n- **Status**: Active\r\n")


class ResumeHostTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "LCM_AI" / ".agents" / "ACTIVE_SESSION.md"
        self.path.parent.mkdir(parents=True)
        self.path.write_bytes(SESSION.encode("utf-8"))

    def run_tool(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = tool.main([*args, "--root", self.temp.name])
        return code, out.getvalue()

    def test_any_host_may_resume_while_none_is_recorded(self):
        self.assertEqual(0, self.run_tool("check", "antigravity")[0])

    def test_recorded_host_resumes_and_other_host_is_refused(self):
        self.run_tool("set", "claude")
        self.assertEqual(0, self.run_tool("check", "claude")[0])
        code, text = self.run_tool("check", "copilot")
        self.assertEqual(4, code)
        self.assertIn("Claude Code", text)
        self.assertIn("set copilot", text)

    def test_switch_moves_the_record_and_warns_about_an_active_source(self):
        self.run_tool("set", "claude")
        code, text = self.run_tool("set", "gemini")
        self.assertEqual(0, code)
        self.assertIn("still Active", text)
        self.assertEqual(0, self.run_tool("check", "antigravity")[0])
        self.assertEqual(4, self.run_tool("check", "claude")[0])

    def test_field_is_inserted_once_with_the_file_line_endings(self):
        self.run_tool("set", "claude")
        self.run_tool("set", "copilot")
        data = self.path.read_bytes()
        self.assertEqual(1, data.count(b"**Resume Host**"))
        self.assertIn(b"17:22:10\r\n- **Resume Host**: Copilot (VS Code)\r\n", data)
        self.assertNotIn(b"\n", data.replace(b"\r\n", b""))

    def test_unknown_host_changes_nothing(self):
        self.assertEqual(1, self.run_tool("set", "cursor")[0])
        self.assertEqual(SESSION.encode("utf-8"), self.path.read_bytes())

    def test_detection_only_knows_claude_code(self):
        self.assertEqual("Claude Code", tool.resolve_host(None, {"CLAUDECODE": "1"}))
        self.assertIsNone(tool.resolve_host(None, {}))


if __name__ == "__main__":
    unittest.main()
