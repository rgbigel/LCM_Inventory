# Walkthrough: BUG-433 - Daemon pages fail silently after a daemon restart (stale key, false help success)

Date: 2026-12-22 13:53:32

## Cause

DO log 2026-12-22 13:40:17: `POST /execute` from the Tool Explorer, key presented, 401 "browser request without a
valid daemon key": the page was opened before the BUG-429 redeploy (new key at daemon start). Help showed nothing
and reported no error.

## Mechanical Tests

| Check | Result |
|:--|:--|
| `gofmt -l .`, `go vet ./...` | clean |
| `go test ./...` | `ok lcm/do` (new TestKeyShimRenewsAfter401) |
| `node --check assets/lcm-tool-explorer.js` | exit 0 |
| Pester ToolExplorerVersion | passed |
| Redeploy | logon task restart, `/status` ONLINE 10.2.21 |
| Shim served by the live daemon (`GET /tools`), `node --check` | exit 0 |
| Mocked renewal (`shim_test.js`: 401 with old key, page with new key, 200 with new key) | calls: request (old key) -> own page -> request (new key); PASS; foreign origin gets no key: PASS |

## Operator Live Test (Gate 2)

1. Reload the Tool Explorer once (it still carries the old shim), then Help on BCR: Notepad++ opens with the help text.
2. Restart test (optional): after the next daemon restart, an open Tool Explorer runs Help or a tool without reload.
