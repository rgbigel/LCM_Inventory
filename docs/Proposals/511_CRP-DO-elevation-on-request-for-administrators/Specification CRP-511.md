# Specification: CRP-511

Module: docs/Proposals/511_CRP-DO-elevation-on-request-for-administrators/Specification CRP-511.md  
Purpose: DO elevation on request for administrators  
Path: LCM_Inventory/docs/Proposals/511_CRP-DO-elevation-on-request-for-administrators/Specification CRP-511.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-31 19:45:54

```yaml
CRP-ID: CRP-511
Title: DO elevation on request for administrators
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-31 19:45:54
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-31: when DO lacks the permission to elevate and an administrator is at the screen, DO explains what the
elevation is for and lets the administrator decide, instead of only refusing.
- Review: this Specification (Gate 0). `do` follows its acceptance.

## 2. Gate 0 Contract
### Target State
A refused `-elevated` request by an administrator at the screen leads to: LCM dialog, Windows elevation prompt, for a
catalogued tool the question whether to keep the permission, then the elevated run with its output returned as usual.

### Invariants and Exit Criteria
- Only an accepted Windows prompt grants: the daemon takes the consent from an elevated helper only.
- Refused at any step, or nobody at the screen: nothing runs, exit 1, as today.
- Composite commands stay refused.
- Every grant, one-time or permanent, is logged with command, caller and file version.
- Tests run without Windows prompts; one live test by the operator.

### Explicit Non-Goals
- Hashes for permissions that already exist.
- A hash over imported modules.
- A previous hash kept for reverted scripts (operator 2026-12-31: asking again is enough).
- Changing how already permitted tools elevate.

## 3. Terms
| Term | Meaning |
|:---|:---|
| One-time elevation | The command runs elevated once after the Windows prompt. Nothing is recorded in the permissions; next time the operator is asked again. |
| Permanent permission | An entry in the permission list of a catalogued tool; a new one is bound to the hash of the script file. |
| Catalogued | The script has a row in the tool catalog. |

## 4. Flow
```mermaid
sequenceDiagram
    participant C as Caller
    participant D as DO daemon (elevated)
    participant H as Helper (desktop)
    participant O as Operator
    C->>D: do command -elevated
    D->>D: not permitted, user is administrator, somebody at the screen
    D->>H: start non-elevated helper
    H->>O: LCM dialog (command, caller, purpose, file version)
    O->>H: continue
    H->>O: Windows elevation prompt
    O->>H: accept (helper now elevated)
    H->>O: keep the permission? (catalogued tools only)
    H->>D: consent from the elevated helper
    D->>D: run elevated, record
    D-->>C: output and exit code
```

## 5. Decisions (operator 2026-12-31)
| Gap | Decision |
|:---|:---|
| G1 | DO knows the account; the accepted Windows prompt proves that a person decided. |
| G2 | Output: the elevated daemon runs the command itself and returns the output (existing synchronous run). |
| G3 | Uncatalogued scripts, such as installers: one-time only. A repeated installation asks again. |
| G4 | The hash covers the script only. Modules run elevated with it, so a changed module does not lead to a new question. |
| G5 | Existing permanent permissions need no hash. |
| G6 | Purpose text from the catalog; if it has none, the context where the request occurs is shown (caller, command, the script's own synopsis), marked as not from the catalog. |
| G7 | Permanent permissions are listed in the Tool Explorer, with a remove action. |
| G8 | An agent gets its elevation rights when the operator activates it; they last until the operator deactivates it (section 7). |
| G9 | The prompt step is replaceable in tests; one live test by the operator. |
| G10 | Documents: RULE-ELEV-001, DO contract (App 2) requirements and tests, Implementation, Architecture. |
| G11 | `do` refuses an item whose Gate 0 still holds the template text; fixed within this CRP. |

## 6. Changes and Tests
| Part | Change | Test |
|:---|:---|:---|
| `src/do` daemon (refusal of `-elevated`) | offer the dialog flow; accept consent only from an elevated caller | Go tests with a replaced prompt step |
| `src/do` helper | dialogs and the elevation start | Go tests; live test |
| Tool database and policy export | hash column for new permissions; removal | existing permission tests extended |
| Tool Explorer | list and remove permanent permissions | page data test |
| `lcm_readiness.py` | refuse `do` on a template Gate 0 (G11) | readiness test |
| Activation list | activate, deactivate, documented requisites (section 7) | DO tests per caller kind |
| Rules and documents | G10 | rule health, documentation gate |

## 7. Agent Activation (G8, operator 2026-12-31)
- The operator installs and activates an agent; activation grants, each yes or no: (1) may trigger the elevation
  dialog, (2) may use tools that already have a permanent permission.
- It lasts until the operator deactivates it; deactivating removes both grants.
- An agent or program listed as a documented requisite ("Required and documented") is permitted to run without a
  separate activation.
- Agents started by an agent (subagents, background sessions) get at most the rights of their starter.
- DO recognizes an agent by the programs behind a call. An agent runs under the operator's account and could start
  something outside that chain: activation is a guard rail, the Windows prompt is the boundary.
- Activation concerns agents only. Other tools are not refused by default: they run as today; a tool that needs
  elevation is catalogued and listed when it is tested and reviewed (operator 2026-12-31).
- A requisite permits running without activation; it does not by itself permit the elevation dialog.
- To build: the activation list with activate and deactivate, and the DO check against it. Test: DO tests with an
  activated, a deactivated and an unlisted caller.
