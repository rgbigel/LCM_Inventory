# Walkthrough: BUG-459 - Python tool launchers lose the exit code

Date: 2026-12-27 11:21:45

Generator: the Python launcher ends with `exit /b %errorlevel%`; launchers rebuilt. Test: `CheckElevation` returned 3.

Documentation impact: none (launcher defect; documented behaviour unchanged).
