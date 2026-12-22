# Specification: BUG-433

Module: docs/Proposals/433_BUG-Daemon-pages-fail-silently-after-a-daemon-restart/Specification BUG-433.md  
Purpose: BUG: Daemon pages fail silently after a daemon restart (stale key, false help success)  
Path: LCM_Inventory/docs/Proposals/433_BUG-Daemon-pages-fail-silently-after-a-daemon-restart/Specification BUG-433.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-22 13:53:32

```yaml
CRP-ID: BUG-433
Title: BUG: Daemon pages fail silently after a daemon restart (stale key, false help success)
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-22 13:44:29
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 7
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-22 (BUG-429 review): Tool Explorer, BCR item, Help shows nothing. Cause: the DO daemon makes a new key at every start (auth.go); a page opened before the restart (BUG-429 redeploy 12:3x) still sends the old key, so POST /execute is refused (DO log 13:40:17: 401 "browser request without a valid daemon key"). openToolHelp reports "Help opened" on any HTTP answer (no check of status), so the refusal is invisible. Target: a page that gets 401 from its daemon tells the operator to reload (or reloads its key); no page action reports success without a confirmed answer. Workaround: reload the page (F5).
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract

### Target State

- A daemon page opened before a daemon restart keeps working: a same-origin request answered 401 makes the page key
  shim read its own page again, take the new key and repeat the request once (all daemon pages, one shim).
- Tool Explorer Help reports success only on an accepted DO answer, else the reason.

### Invariants and Exit Criteria

- The key stays unreadable for foreign pages (daemon pages carry no Access-Control-Allow-Origin); foreign-origin
  requests get no key; at most one renewal and one repeat per request; a refused request ran nothing.
- `gofmt`, `go vet`, `go test` clean; `node --check` of the page and of the shim served by the live daemon; mocked
  renewal test of the live shim.

### Explicit Non-Goals

- No change of the key model (per-start key, key file, LCM_DO_REQUIRE_KEY).
- Pages opened before this fix carry the old shim: they need one reload.
