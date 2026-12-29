# Walkthrough: CRP-414 - Bring an already open display tab to the front through a browser extension

Date: 2026-12-20 14:41:38

## Facts Checked Before Design (2026-12-20 14:41:38, read-only)

- Default browser: ProgId `FirefoxURL-F6B5E1A08FC97406` -> `"D:\Tools\Zen Browser\zen.exe" -osint -url "%1"` (Zen).
- Zen 1.27b (`MOZ_APP_VERSION`), channel release; `modules/AppConstants.sys.mjs` in `omni.ja`:
  `MOZ_REQUIRE_SIGNING: false` -> unsigned extensions install once `xpinstall.signatures.required` is false.
- Enterprise policies: `modules/EnterprisePolicies*.sys.mjs` present, so `distribution/policies.json` in the
  install folder is read by the policy engine; `D:\Tools\Zen Browser\distribution` does not exist yet. Whether
  Zen applies it is verified only by a Zen restart (operator's browser).
- No `HKLM\SOFTWARE\Policies` entry for Mozilla / Zen.
- How displays open today: the DO daemon runs `cmd /c start "" <url>` (default browser, new tab);
  `Open-LcmStandardDisplay` first asks `/foreground` by window title, which cannot see background tabs.

## Operator Decisions (2026-12-20 14:49:57)

- Daemon endpoint (as in the Gate 0), not an extension-only variant (that one would have covered Home's Open links
  too, with a brief flash of a new tab): Home's Open links open a new tab, as before.
- Zen policy file approved: `D:\Tools\Zen Browser\distribution\policies.json` written by
  `lcm_browser_extension.py install --confirm`; the extension stays unsigned (Zen 1.27b allows it).

## Path Taken

- Channel: the extension uses only GET with its own header `X-LCM-Ext` (long-poll), so the daemon's browser guard
  (BUG-347) and key check (CRP-343) stay without exception. Decision without the operator.
- Manifest V2 with a persistent background page: Firefox suspends Manifest V3 event pages after idle time, which
  would cut the long-poll. Chromium browsers would need Manifest V3; they are documented with "Load unpacked" and
  the new-tab fallback.
- The extension alone cannot raise the browser window over Windows' focus guard; it reports the tab title and the
  daemon raises the window by that title (existing `WaitForWindowForeground`).
- Daemon deployment: no build tool exists; built with `go build` into the scratchpad, the running `do.exe`
  renamed aside, the new one copied to `DoT\do.exe`, restarted through `Register-LcmDesktopDaemon.ps1 -Stop` /
  `-Start`; `/status` answers 10.2.18, the data service came back.

## Test Evidence (2026-12-20 14:49:57)

- `go vet`: clean; `go test ./...`: ok (new: activate without extension answers at once, foreign URL refused,
  poll without header refused and not counted, round trip through the poll, timeout removes the request).
- `node --check` background.js, `ConvertFrom-Json` manifest.json, `py_compile` / flake8 gate set
  lcm_browser_extension.py, `Parser::ParseFile` LcmStandardDisplay.psm1 and Invoke-LCM_GoodMorning.ps1: clean.
- `lcm_browser_extension.py browser`: Zen, firefox-based, `require_signing` false, policy engine present;
  `status --quiet` before the restart: ATTENTION (not installed), exit 1 (expected).
- `install --confirm`: xpi built, policy file written (content checked).

## Operator Addition (2026-12-20 14:53:37): Edge

- Operator: "if the default browser or the active browser is Edge, check if the analogous extension is available, and
  if not, construct something that works the same way in Edge".
- Built: the same background script runs as a Manifest V3 service worker in Chromium (`manifest.chromium.json`,
  alarm keep-alive); `status` checks Edge when it is the default or owns a visible window ("active" read as an
  open window, since Edge's startup boost keeps background processes running); `install --browser edge` builds
  the folder and prints the Load-unpacked steps (Edge allows off-store extensions by policy only on managed
  machines).
- Evidence: `status --quiet` now reports the operator's open Edge window without the extension (expected);
  `tests/lcm_display_tabs_edge.integration.mjs`: RESULT PASS (`found: true`, title `LCM Tool Explorer ...`,
  pages `/tools?Audience=User` and `/home` only; not-open display `found: false`). On the way, the harness was
  refused by the daemon (node fetch carries browser markers; correct CRP-343 behaviour) and now sends the key like a
  local tool.

## Operator Live Test (2026-12-20 15:27:42)

- Operator: "all checks for 414 and 416 ok" (BCR review and the live test list of the chat 2026-12-20 00:00:00).
