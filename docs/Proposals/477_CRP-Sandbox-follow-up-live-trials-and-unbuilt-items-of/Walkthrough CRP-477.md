# Walkthrough: CRP-477 - Sandbox follow-up: live trials and unbuilt items of CRP-253

Date: 2026-12-28 18:00:55

- Decided without the operator: `D:\\Tools` is open to the sandbox AI, which can therefore also write there; the sandbox IDE is started from D:; the CRP stays `in_progress` because live trials and unbuilt items remain.
- Not done: Copilot has no D: guard (only default approvals); the Python extension message was not examined further. Carried to CRP-479.
- Evidence 2026-12-28: `python -m unittest tests.test_lcm_sandbox` 20 of 20; flake8 clean; PowerShell parser 0 errors on the three changed scripts.
- Not tested: the CRP-477 changes on a real image; the mount and registry fixes (need a backup and mount run); the GoodMorning branch.
- 2026-12-29 00:00:00 (operator): Architecture.md section 8 'Working in a sandbox' added.
- 2026-12-29 00:00:00 (operator): the sandbox IDE opens Sandbox.code-workspace; on H: the file and sandbox.cmd were changed by hand.
- 2026-12-29 00:00:00 (operator): sandbox scratch folder kept in the sandbox (project setting and launcher; set by hand on H:), GoodMorning announces the sandbox, the rule check reads rewritten rule text as live text.
- 2026-12-29 00:00:00 (operator): the mount tool records the image per drive (data/macrium_mounts.json) and init reads it; on F: set by hand. The mount-tool part has not run.
- 2026-12-29 00:00:00 (operator): Copilot D: guard (.github/hooks/lcm-sandbox-guard.json), tried only by unit test; live Copilot test waits for the tests with other engines. Built-in AI stays on (it may matter to Antigravity and others). Python interpreter of the sandbox set to D:\Tools.
- 2026-12-29 00:00:00 (operator): CLAUDE_CODE_TMPDIR removed from the user's Claude settings (it overrode the sandbox value; the Windows user variable keeps live unchanged); init warns if it returns. Retest on F: pending.
- 2026-12-29 14:1x, F: after restart (operator): CLAUDE_CODE_TMPDIR is F:\Git_Repositories\LCM_Inventory\scratch, new scratch folders are on F:, other paths checked by the operator. The D: seen before was from the run before the restart.
- 2026-12-29 00:00:00 (operator): sandbox window light pink (init and F:). J:\Git_Repositories emptied on operator order, links removed first.
- 2026-12-29 00:00:00 (operator): src/do fixed: a process that is not elevated starts its children with its own token (any doubt counts as elevated); a daemon that is not elevated grants no elevation. go vet and go test pass; do.exe rebuilt for F: only, live do.exe not rebuilt. On F: /proposals and a plain command work, -elevated is refused. do.exe is left out of transfer and pull.
- 2026-12-29 (operator): live do.exe rebuilt and deployed (10.2.23). Test set run twice, against the elevated and the non-elevated live daemon, both passed: elevation consistency 71 elevated atoms, 362 tools, 0 violations; go vet and go test; Pester 8 of 8; Python 41 of 41. Elevated daemon: unlisted command with -elevated refused, listed atom (help only) elevated. Non-elevated daemon: the same atom with -elevated refused (this daemon is not elevated), without the flag run non-elevated. Elevated daemon restored.
- One earlier combined Python run had a single error (test_scan_records_real_calls_only), not reproduced in later runs; cause not captured.
- Accepted by operator condition "accept 477 only if all passes"; open items carried to CRP-479.
