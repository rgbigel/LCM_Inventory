---
name: SubsystemGovernancePolicy
description: Authoritative governance policy for Disjunct Subsystems, Domain-Specific Inventories, JIT Ephemeral Authentication, and Host Safety Interlocks.
globs: "*"
---
# File: SubsystemGovernancePolicy.md

Module: .agents/rules/SubsystemGovernancePolicy.md  
Purpose: Compact canonical rules of SubsystemGovernancePolicy (CRP-339); rationale: docs/Rules/SubsystemGovernancePolicy.md.  
Path: LCM_AI/.agents/rules/SubsystemGovernancePolicy.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.3  
Content-Since: 10.8.3  
Status: Authoritative  
Date: 2026-12-20 15:45:06

---
- **RULE-SUB-001** A `subsystem` (classified in `data/inventory.json`) implements tripartite docs and `install/Installation.md`; root inventory tracks it at Git level only.
- **RULE-SUB-002** Subsystems keep `data/subsystem_inventory.json` and `docs/SUBSYSTEM_DASHBOARD.md`, reconciled by `tools/Update-<Subsystem>Inventory.ps1`; telemetry runs are auto-accepted (RULE-EFF-001).
- **RULE-SUB-003** Physical disk operations target only disks validated by serial and model declared in the subsystem's `docs/Requirements.md`, run `Assert-DiskTargetSafety` (never Boot/System/PageFile), and need elevation plus explicit operator confirmation.
- **RULE-SUB-004** Read-only auditor credentials in git-ignored `LCM_Inventory/secrets.json`; write access only via JIT ephemeral sessions held in RAM, never on disk or in logs; mutations via the 5-stage pipeline (snapshot -> BC visual payload gate -> atomic API dispatch -> tiered health polling -> rollback on failure).
- **RULE-SUB-005** `cm_activity.log` gets macro milestones only; granular events in `<Subsystem>/logs/subsystem_activity.log` and `api_traffic.log`; regex-redact auth headers, tokens, passwords.
- **RULE-SUB-006** Update engine extracts breaking changes and creates risk-ordered CRPs in `data/proposals/`; accepted CRPs form `data/bundles/BUNDLE-YYYYMMDD.json`; mandatory pre-update backup (abort on failure); execute under JIT auth with tiered polling and rollback.
- **RULE-SUB-007** Subsystem internal registries (e.g. HA `.storage/`) are never mutated from outside; CM tools are read-only observers; corrections only by the operator in the subsystem UI.
- **RULE-SUB-008** Proposals about governed `LCM_*` repos live only in `LCM_Inventory`; no `Proposals/`, `DoT/`, `scratch/` in other `LCM_*` repos; governed list `LCM_AI`, `LCM_Inventory`, `LCM_Shared`, `LCM_Supervision`, `LCM_Supervision_Inventory`, `LCM_Tools`; disjunct subsystems (e.g. `HaSSD06` with `HaSSD06_Inventory`, `SystemConfiguration`) may keep their own stores.
