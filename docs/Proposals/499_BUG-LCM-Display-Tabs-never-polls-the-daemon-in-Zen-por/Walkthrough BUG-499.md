# Walkthrough: BUG-499 - LCM Display Tabs never polls the daemon in Zen: port in match patterns

Date: 2026-12-30 13:45:03

- Match patterns without port, port checked in `background.js`; both manifests 11.0.1 (the Chromium one was still 10.8.0).
- Edge integration test: failed once ("tab not found"), then passed with the same script, as did the previous script; cause of the one failure not found.
- Operator restarted Zen: status version 11.0.1, connected true.
- Live activation in Zen: {"home": {"active": true, "extension": true, "found": true, "title": "LCM Home (LCM-Show: v10.8.3)"}}
