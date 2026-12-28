# Implementation Plan: CRP-477 - Sandbox follow-up: live trials and unbuilt items of CRP-253

Date: 2026-12-28 18:00:55

- `tools/lcm_sandbox.py`: D:\\Tools not rewritten; hook pattern; resumable `init`; sandbox VS Code profile and launcher; `transfer` leaves the profile out.
- `tools/Invoke-LCM_GoodMorning.ps1`: no logon task in a sandbox.
- `tools/Mount-MacriumLatestBaseline.ps1`, `tools/Start-MacriumDailyBackup.ps1`: the two faults that stopped `new`.
- `tests/test_lcm_sandbox.py`, `docs/Implementation.md`.
