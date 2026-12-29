# Specification: CRP-414

Module: docs/Proposals/414_CRP-Bring-an-already-open-display-tab-to-the-front-thr/Specification CRP-414.md  
Purpose: Bring an already open display tab to the front through a browser extension  
Path: LCM_Inventory/docs/Proposals/414_CRP-Bring-an-already-open-display-tab-to-the-front-thr/Specification CRP-414.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Pushed  
Date: 2026-12-20 14:49:57

```yaml
CRP-ID: CRP-414
Title: Bring an already open display tab to the front through a browser extension
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-19 15:03:15
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
A second open of a standard display brings the already open tab (also a background tab) to the front instead of opening a new one; a browser extension (own code) lists and activates tabs and answers the DO daemon. Carried over from CRP-410 live test 2026-12-19 00:00:00 (window reuse via window titles cannot see background tabs in Zen). Operator 2026-12-19: the extension is a documented prerequisite or auto-installed; behaviour for Chrome / Edge as default browser defined; signing question solved. Order: after CRP-410 and CRP-363.
- Review: this Specification and the Walkthrough (operator decisions 2026-12-20 00:00:00; channel design; daemon deployment).

## 2. Gate 0 Contract
### Target State
- Opening a standard display that is already open in a browser tab (also a background tab) switches to that tab and
  brings its window to the front; no second tab opens. Without a reachable extension the behaviour is the current one
  (new tab), never an error.
- The extension (own code, no third-party add-on) lists, activates and observes tabs of `http://127.0.0.1:9876/`
  and answers the DO daemon; the daemon offers one small endpoint for "activate display X" (answer: found / not found
  within a short timeout).
- Prerequisite handling (operator 2026-12-19 00:00:00): the extension is installed automatically where the browser allows it;
  where it does not, `install/Installation.md` and `docs/Requirements.md` of LCM_Inventory name it as a prerequisite
  with the exact one-time steps, and GoodMorning reports a missing extension as an attention item.
- Browser matrix (default browser decides): Zen / Firefox, Edge, Chrome; for each: install path, signing, fallback.

### Invariants and Exit Criteria
- Live test on the operator's desktop: second open of ShowTools, ShowHome and one more display in Zen with the display
  in a background tab -> that tab is in front, no new tab; same with the extension removed -> new tab as today.
- Facts checked before design (recorded in the Walkthrough): Zen 1.27b has `MOZ_REQUIRE_SIGNING = false`
  (`xpinstall.signatures.required` is honoured, default true); Edge / Chrome rules for off-store extensions on a
  machine that is not domain-joined; Firefox enterprise policy support in Zen (`distribution/policies.json`).
- No change to the operator's browser profile without the operator's consent.

### Explicit Non-Goals
- No control of browser tabs other than the LCM display tabs.
- No publication of the extension in a public store unless the operator decides so.

## 3. Origin and Order
- Carried over from CRP-410 (live test 2026-12-19 00:00:00, item "a second open brings the existing window to the front").
- Operator 2026-12-19: after CRP-410 and CRP-363.

## 4. Operator Decisions
- 2026-12-19: Mozilla signing (unlisted, `web-ext sign`, operator's Mozilla account) is acceptable; target for Zen:
  signed extension plus auto-install through `distribution/policies.json` (whether Zen honours the policy file is
  checked first). Details decided when this CRP starts.
- 2026-12-20: daemon endpoint (not extension-only); Zen policy file approved; unsigned extension (Zen allows it).
- 2026-12-19: until then (development, first live tests) Zen with `xpinstall.signatures.required = false` is
  acceptable; the profile setting is made only when work on this CRP starts.

## 5. Carried-over Open Items
- From CRP-410 (accepted 2026-12-19 00:00:00): live test "HaSSD06 Subsystem Inventory scrolls with the keys (Up / Down / Page /
  Home / End) and shows a working scroll bar" (CRP-410 live-test correction O12); the operator could not test it yet
  (HaSSD06 not saved yet). Test it in the live test of this CRP; a failure is fixed here. -- DONE 2026-12-20 00:00:00 (operator: all checks ok).