# Specification: CRP-477

Module: docs/Proposals/477_CRP-Sandbox-follow-up-live-trials-and-unbuilt-items-of/Specification CRP-477.md  
Purpose: Sandbox follow-up: live trials and unbuilt items of CRP-253  
Path: LCM_Inventory/docs/Proposals/477_CRP-Sandbox-follow-up-live-trials-and-unbuilt-items-of/Specification CRP-477.md  
Authors: rgbig, Claude  
Version: 10.8  
Status: Suggested  
Date: 2026-12-28 18:00:55

```yaml
CRP-ID: CRP-477
Title: Sandbox follow-up: live trials and unbuilt items of CRP-253
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: rgbig, Claude
Date: 2026-12-28 18:00:55
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent
Carried from CRP-253 (accepted 2026-12-28) so that nothing stays only in its bundle.

Live trials on a real drive: relative links and git commit inside an image; the image commit hooks that start live D: tools during the first commit of init; new, init, relocate, transfer to J:, pull; the D: hook with the sandbox IDE; sandbox DO daemon on 8876/8877; exit criteria 1 and 2.

Not built: converting absolute links of older images; other live tools refusing a copied sandbox tree; a later GoodMorning in the sandbox reporting image date and memory; trampolines, tool catalog, macro-definitions, Architecture and Requirements; registering the CRP at pull; live-side enforcement that Sandbox_Root is not written.

Open points: Copilot and Antigravity memory; PATH and user-level Git settings pointing into D:; whether a dismounted image loses changes; ledger title of CRP-253; J:\Git_Repositories holds junctions into live D: (delete links as links first); junction guard gap on whole-tree restore (BUG-395); onboarding lcm_junction_guard.py --apply and --install-hooks (BUG-395); root authority for launchers on multi-boot and fresh machines (D-45).
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Define the observable completed state this proposal will achieve.

### Invariants and Exit Criteria
Define the evidence that proves the target state while preserving applicable governance safeguards.

### Explicit Non-Goals
Define work intentionally excluded from this proposal. When this is ordinary,
evidently scoped work, the default Non-Goal applies: Cause no havoc; ask rather
than invent or infer, and avoid unnecessary complexity.
