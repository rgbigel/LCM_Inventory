# Walkthrough: CRP-477 - Sandbox follow-up: live trials and unbuilt items of CRP-253

Date: 2026-12-28 18:00:55

- Decided without the operator: `D:\\Tools` is open to the sandbox AI, which can therefore also write there; the sandbox IDE is started from D:; the CRP stays `in_progress` because live trials and unbuilt items remain.
- Not done: Copilot has no D: guard (only default approvals); the Python extension message was not examined further.
- Evidence 2026-12-28: `python -m unittest tests.test_lcm_sandbox` 20 of 20; flake8 clean; PowerShell parser 0 errors on the three changed scripts.
- Not tested: the CRP-477 changes on a real image; the mount and registry fixes (need a backup and mount run); the GoodMorning branch.
