# Change Request Proposal: CRP-283

```yaml
CRP-ID: CRP-283
Title: Machine-Registry-Only CMD Launcher Authority
Scope: LCM_Inventory
Baseline-Version: 10.2.0
Author: rgbig
Date: 2026-10-16 20:49:31
Status: Superseded
Plan-State: superseded
Progress-State: deferred
Priority: High
App-ID: None
```

---

## 1. Goal
Make the machine `Git_Root` registry value the sole workspace-root authority
for active CMD launchers and Git-root configuration.

## 2. Scope
- Replace active inherited `%Git_Root%`, `%~dp0` root discovery, and hard-coded
  `D:\Git_Repositories` recovery authority in LCM_Inventory CMD launchers.
- Establish one shared registry-query preamble with explicit unavailable/invalid
  registry diagnostics.
- Align Set-GitRoot so User and Process values are not runtime authority.
- Preserve explicit tool-specific paths where they are not workspace-root
  discovery.

## 3. Success Conditions
- Every active launcher resolves `Git_Root` from the machine registry only.
- Invalid/missing authority fails explicitly and does not silently substitute a
  workspace path.
- Wrapper tests cover registry resolution, invalid authority, and command
  target resolution.

## 4. Disposition (operator 2026-12-01 17:16:35)
- Dropped on purpose. The ledger marked this CRP superseded by BUG-313
  (2026-11-10 15:41:31), but BUG-313 did not take over its goal, and the
  2026-11-08 00:00:00 conflict C (registry-only launchers vs multi-boot portability)
  was never decided.
- Decision: the `%~dp0`-relative launchers (`DoT\*.cmd`) stay as they are;
  no registry-only launcher authority. The registry-authority goal
  (CRP-250 -> CRP-283) is retired here.
- The subject of workspace-root authority returns with sandboxing in CRP-253
  (held; section 5.1 configurable `Git_Root`, open question 13).
