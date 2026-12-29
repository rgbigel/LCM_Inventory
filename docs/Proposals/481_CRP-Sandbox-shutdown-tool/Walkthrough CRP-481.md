# Walkthrough: CRP-481 - Sandbox shutdown tool

Date: 2026-12-29 17:25:37

Run and test results follow.
- 2026-12-29 17:29:37: run on live: F: daemon, data service and IDE stopped, F: dismounted, the sandbox Zen tab closed, G: kept. Unit tests and flake8 pass.
- 2026-12-29 17:44:14: sleep and awake fixed; tests with a real service process started through the DoT\..\.. path; no sandbox is mounted, so not tried on a real one.
