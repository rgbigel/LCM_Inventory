# Implementation Plan: CRP-453 - Gate Names CDR And AR And Retired Proposals JSON

Date: 2026-12-26 15:59:21

Changes as carried out (completed 2026-12-26 00:00:00 without review, operator IMMEDIATELY).

| Where | Change |
|:---|:---|
| `LCM_AI/.agents/rules/` | Gate 1 -> CDR, Gate 2 -> AR, Gate 2A -> AR-A, Gate 2B -> AR-BC; `AR-BC` named wherever a flow stops at the Beyond Compare review. RULE-LCM-001: `proposals.json` is retired and MUST NOT exist. RULE-AUTH-001: `LCM_AI` dot-folders appear elsewhere only as links. |
| `LCM_AI/.agents/` (hosts, context, learned advice), root `AGENTS.md`, `LCM_AI/docs/` | same names; `proposals.json` references replaced or removed; dot-folder sentence in the cross-reference and quick reference |
| `LCM_Inventory/docs/`, `README.md`, `install/Installation.md` | same names in documents and the three lifecycle flow diagrams; `proposals.json` references corrected |
| `modules/ProposalManager.psm1`, `tools/Invoke-ProposalAction.ps1`, `tools/Invoke-LcmMajorCleanup.ps1`, `assets/CM_CONTROL_HUB.html` | gate names in texts and messages |
| `tests/ProposalLifecycle.Tests.ps1` | expected message texts |
| `LCM_Supervision/docs/` | same names; the pending-rename note in the Use Case Overview removed |

Unchanged on purpose: Gate 0, the numbered readiness checks, identifiers, parameters and ledger columns, proposal bundles, history documents, generated rule exports.
