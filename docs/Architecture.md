# Architecture Specification: Workspace Inventory & Configuration Management Control Hub

Module: docs/Architecture.md  
Purpose: Authoritative architectural specification for LCM_Inventory, the central Configuration Management (CM), proposal ledger, and review-gating engine of the Lifecycle Model (LCM).  
Path: LCM_Inventory/docs/Architecture.md  
Authors: Rolf, LCM_AI Engine, Claude  
Version: 10.8.7
Status: Authoritative Architecture  
Date: 2026-12-19 18:52:32

---

## 1.1 Control Hub Daemon Availability

The CM Control Hub dispatches privileged local actions through the loopback
`LcmDesktopDaemon.ps1` REST service on port `9876`. A static
`file:///.../CM_CONTROL_HUB.html` page can detect an unavailable daemon but,
by browser security design, cannot start a Windows Scheduled Task itself.

The registered `LCM_DesktopDaemon_<user>` task is therefore the availability
owner. It starts at interactive logon and uses bounded Task Scheduler
restart-on-failure recovery. It is the single automatic startup owner: the
legacy HKCU Run launcher and a repeating watchdog are intentionally absent, so
a healthy daemon is not probed or duplicated by recurring PowerShell launches.

The task provides client-independent recovery without recurring process
creation. A trusted launcher
may start the task only after the operator explicitly requests it (for example,
`Show-LcmControl.ps1 -StartDaemon`). A normal ShowCM launch must not create a
background daemon session: when the daemon is offline, it opens the rendered
local artifact instead. Browser JavaScript must never attempt to start the task
directly.

When a proposal reaches `completed`, the lifecycle authority re-renders the
Control Hub and sends a completion event to the daemon. Every connected
rendered Control Hub listens to the daemon's `/hub-events` stream and reloads
the backend-rendered page only when that completion event arrives. The open
display therefore reflects completion without client-side ledger reconstruction,
a manual browser refresh, a second hub launch, or timer-based polling. Batch
and cohort completion persist their complete group before rendering and
publishing one event.

Status (CRP-382, 2026-12-19): the paragraphs above describe the retired PowerShell daemon. Today the Go DO daemon
serves the displays, and the Control Hub and the Dates display hold no data of their own: the page is a template that
loads its rows from the daemon, which reads them from a resident data service (views of `proposals.db` and
`tools.db`, started and supervised by the daemon). The open page checks the data revision every 2.5 s and applies a
new one in place; its header shows the time and source of the data. A data change needs no render; only a template
change renders the page again. Since CRP-382 segment 4 the Tool Explorer, Tool Intents, Atoms, Home and Strategy
displays work the same way; the displays whose data lives in files (rules, workspace inventory, readiness, failure
analysis, supervision, HaSSD06 inventory) still render their data into the page.

```mermaid
flowchart LR
    Page["Display page (hub, dates)"] -- "GET /displays/data/<id>, /data/<view>" --> Daemon["DO daemon :9876"]
    Daemon -- "key, read-only views" --> Service["lcm_data_service.py :9877"]
    Service --> P[(proposals.db)]
    Service --> T[(tools.db)]
    Service --> F["documents, activity log, receipts"]
```

---

## 1.2 Original Proposal Intake Records

Each proposal bundle retains its operator-authored intake in
`Original_Proposal.md`. This record is distinct from `Specification.md`,
`Implementation_Plan.md`, and `Walkthrough.md`: it preserves the original
proposal wording, while those lifecycle documents capture subsequently approved
requirements, implementation, and verification. Status (BUG-403, 2026-12-12): ShowCM's **Edit Original CRP** action
was removed by CRP-354 revision 2; `Original_Proposal.md` remains only in a few legacy bundles (read-only history).
Since CRP-354 the single document action is **Show CRP**: it opens the bundle's Specification, Implementation Plan
and Walkthrough as Notepad++ tabs through a direct DO call (the former Show Specification / Plan / Walkthrough /
Diff actions are removed; the rendered preview stays). Control Hub actions that run tools wait synchronously for the
DO daemon (up to 590 s) before the display refreshes (BUG-380 B13).

The three lifecycle documents divide the work: the Specification says what and
why, the Implementation Plan lists the concrete changes, and the Walkthrough
records the path actually taken and the test evidence. The Specification's
Executive Summary tells the reviewer whether the other two need reading
(REQ-WINV-014).

For historical proposals whose original intake was not retained, restoration
must be explicitly identified and limited to the authoritative ledger intake
fields. A reconstructed record is not evidence of wording that was not retained.

---

## 1. System Overview & End-User Perspective

**`LCM_Inventory`** serves as the central operational hub and single source of truth for the entire Lifecycle Model (LCM) multi-repository ecosystem. It governs configuration tracking, change request proposal (CRP) state progression, multi-repository review gating via Beyond Compare 5, drift auditing, and multi-repo remote push orchestration.

From an operator and AI agent perspective, `LCM_Inventory` provides three primary interaction surfaces:
1. **Interactive UI Dashboards**: Fast, single-instance HTML/JS control hubs launched via local loopback web channels (e.g. CM Control Hub, Tool Explorer, Readiness Modal, Table Viewers). `ShowAtoms` shows every atom of the tool store with its elevation, the level of its owning tool, its callers and open consistency conflicts; `ShowToolIntents` shows per intent the tool level and whether its atom runs elevated (CRP-363). A table whose columns do not fit the window scrolls horizontally with the scroll bar in view. `ShowHome` (`http://127.0.0.1:9876/`) is the entry to all standard displays: grouped by subsystem, ordered by significance, with call-up and the display hierarchy; Back on every display leads one level up in that hierarchy (CRP-410).
2. **Deterministic CLI Tooling**: Modular PowerShell 7 automation scripts conforming to Microsoft approved verbs and universal `-h` help banners.
3. **Canonical Data Stores**: Schema-validated JSON ledgers (`proposals.json`, `inventory.json`, `tool_catalog.json`) maintaining immutable audit history and proposal lifecycle states.

```mermaid
graph TB
    subgraph UI_Layer["Presentation & Interaction Layer"]
        CM_HUB["CM Control Hub<br/>Show-CmControlHub.ps1"]
        TOOL_EXP["LCM Tool Explorer<br/>Show-LcmActiveLauncher.ps1"]
        READINESS_UI["Readiness Dashboard<br/>Show-WorkspaceReadiness.ps1"]
        BC_GATE["Macrium BCR<br/>Invoke-MacriumBcrReview.ps1"]
    end

    subgraph Control_Layer["Governance & Orchestration Engine"]
        CM_MOD["WorkspaceCM.psm1<br/>Core CM Module"]
        AUDIT_ENG["Invoke-WorkspaceAudit.ps1<br/>Multi-Repo Drift Scanner"]
        PUSH_ENG["Invoke-WorkspacePush.ps1<br/>Lockstep Git Push Conductor"]
        HEALTH_ENG["Test-LCMRuleHealth.ps1<br/>Link & Policy Auditor"]
    end

    subgraph Persistence_Layer["Canonical Data Stores & Staging"]
        PROP_LEDGER[("proposals.json<br/>Proposals and CRP Ledger")]
        INV_LEDGER[("inventory.json<br/>Workspace Inventory Matrix")]
        REV_RECEIPTS[("data/reviews/<br/>Cryptographic Review Receipts")]
        ARTIFACTS[("data/artifacts/<br/>Transient HTML Viewers")]
    end

    subgraph Governed_Space["Current Governed LCM Roots"]
        REPO_ROOT["Git_Repositories (Root)"]
        REPO_SUBS["LCM_Supervision"]
        REPO_COMPS["LCM_AI, LCM_Inventory, and LCM_Shared"]
    end

    CM_HUB <--> CM_MOD
    TOOL_EXP <--> CM_MOD
    READINESS_UI <--> CM_MOD
    BC_GATE <--> CM_MOD

    CM_MOD <--> PROP_LEDGER
    CM_MOD <--> INV_LEDGER
    CM_MOD --> REV_RECEIPTS
    CM_MOD --> ARTIFACTS

    AUDIT_ENG --> INV_LEDGER
    AUDIT_ENG --> Governed_Space
    PUSH_ENG --> PROP_LEDGER
    PUSH_ENG --> Governed_Space
    HEALTH_ENG --> Governed_Space

```

---

## 2. Proposal Lifecycle & Recovery Progression

All modifications to workspace code, documentation, and configuration operate under a strict, non-bypassable proposal lifecycle:

```mermaid
stateDiagram-v2
    [*] --> suggested: Proposal Created (Submit-Proposal)
    suggested --> approved: Operator Approval / ACCEPT <id>
    approved --> completed: Code Execution & Pester Quality Pass
    completed --> review_gated: BC5 Visual Diff Review Gate (RULE-REV-001)
    review_gated --> accepted: Operator ACCEPT in Beyond Compare
    accepted --> pushed: Lockstep Multi-Repo Push (Invoke-WorkspacePush)
    pushed --> [*]
    
    suggested --> rejected: Superseded / Withdrawn (RULE-LCM-002)
    rejected --> [*]

```

### Proposal State Definitions:
- **`suggested`**: Formal proposal or change request (CRP) registered with structured scope and plan path.
- **`approved`**: Operator has granted explicit permission to proceed with implementation.
- **`completed`**: Code modifications implemented and verified through quality gates and Pester test suites.
- **`review_gated`**: Physical code changes staged in temporary isolation for operator side-by-side verification in Beyond Compare.
- **`accepted`**: Operator review complete; cryptographic review receipt generated in `data/reviews/` and changes committed to Git.
- **`pushed`**: Commits synchronized to remote GitHub repositories via `Invoke-WorkspacePush.ps1`.

### 2.1 Recovery Lifecycle Record

The canonical lifecycle record is a flat `state_reason` pair: `state` is the
current lifecycle value and `state_reason` is the operator or system reason for
that current value. The pair replaces competing lifecycle interpretations from
`progress_state` and `disposition`; retained legacy fields are display-only
compatibility data.

Existing `state_history` entries are immutable evidence. New lifecycle events
are appended only and may carry richer transition metadata (previous state,
reason, actor, timestamp, cohort, review/test scope, and linkage). They do not
rewrite historical records to fit the newer shape.

CRP bundles are temporary active-work specifications, not permanent duplicate
history. On a successful push, their delivered content is absorbed into the
repository baseline documentation and retained ledger/history evidence. If
further work is required, the same identifier reopens in `suggested` with a
new forward-only revision record rather than creating a replacement CRP solely
to revise the prior work.

### 2.2 Cohorts, Specifications, and Review Surfaces

A cohort coordination bundle may group repository and/or cohort work, exact
members, dependencies, semantic specification deltas, and shared verification.
It does not replace member history or permit ambiguous scope.

Baseline tripartite documentation defines durable behavior; an active CRP/BUG
specification defines the temporary delta. A semantic change to an active
specification restarts each affected CRP at `suggested`, records the delta, and
requires delta-only review and testing for the changed semantics. Unaffected
validated evidence remains intact.

Beyond Compare Review (BCR) is the primary visual review surface. `ShowCM` is
both the overview and the requested state-navigation surface: it must expose
state-appropriate accept/reject actions and repository, cohort, and complete
forms without inferring an ambiguous CRP-only scope.

### 2.3 Cohort Coordination Model (CRP-259 Baseline Absorption)

The Control Hub coordinates two different targets. A **CRP** is an individual
proposal or BUG work item; a **COH** is a declared coordination cohort. An
operator action always resolves to one explicit **Item** target: either a
CRP/BUG or a COH. A repository name, a visible row, an active cohort, or a
previous selection is not an implicit substitute for that target.

A COH has the identity `COH-<prime>`. Its prime is the identity of its single
head CRP/BUG, so a COH is valid only while that head is a valid member and is
the sole head. Additional members are optional. A cohort is either active/open
or inactive/closed. At most one active/open COH may exist at a time; closed
cohorts remain historical, immutable coordination evidence and are never
silently reactivated.

An inactive COH may be created while another COH is active. Opening it first
closes the currently active cohort, then opens the selected inactive cohort as
one lifecycle operation; opening cannot produce a second active cohort. When
exactly one active COH exists, an otherwise unqualified add-member action adds
to that COH. Every other cohort action requires a resolved explicit target.
Membership validation is atomic: duplicate members, absent members, a changed
or missing head, invalid state, or a conflicting active COH rejects the entire
operation without partial membership or lifecycle changes.

The hub must make this scope visible in its result/audit surfaces: the resolved
Item target, COH identity and head, member dispositions, synchronization
result, exact BCR scope, and any refusal reason are displayed and recorded.
This baseline absorbs the durable cohort decisions from CRP-259; its proposal
bundle remains the historical delivery record rather than a competing
methodology source.

---

## 3. Macrium BCR Review Gate Architecture

Per `RULE-REV-001` - `008` ([`ReviewCommitGovernancePolicy.md`](../../LCM_AI/.agents/rules/ReviewCommitGovernancePolicy.md)), direct un-reviewed commits are prohibited. The review gating pipeline isolates changes, performs side-by-side verification, and audits all approvals:

```mermaid
sequenceDiagram
    autonumber
    actor Operator as Operator
    participant Agent as Antigravity AI
    participant BCR as Invoke-MacriumBcrReview.ps1
    participant BC5 as Beyond Compare 5 _LCM profile
    participant Receipt as data/reviews/*.json
    participant Git as Git Multi-Repo Engine

    Agent->>BCR: Invoke-MacriumBcrReview -CRP <CRP> -RepositoryName <Repo>
    BCR->>BCR: Prepare or reuse the writable Macrium baseline
    BCR->>BC5: Open the _LCM profile against the live Git root
    Operator->>BC5: Inspect diffs, accept/reject files, close BC5
    BCR->>Receipt: Generate cryptographic review receipt (SHA256)
    BCR->>Git: Commit accepted changes with standard semantic message
    BCR->>Agent: Return success and review receipt path

```

---

## 4. Multi-Repository Governance & Link Topology

Status (BUG-407, 2026-12-14): the canonical physical storage of all 21 authoritative governance policies is `LCM_AI/.agents/rules/`. The workspace root and every other repository link their `.agents` folder to `LCM_AI/.agents` via a single-hop directory symlink with a relative target (`..\LCM_AI\.agents`; formerly NTFS junctions with absolute targets). A mounted Macrium baseline therefore resolves every link inside the image, so BCR compares the baseline rules against the live rules:

```mermaid
graph TD
    classDef hub fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#fff;
    classDef spk fill:#0f172a,stroke:#94a3b8,stroke-width:1px,color:#fff;

    HUB["Canonical Governance Rules Hub<br/>LCM_AI/.agents/rules/<br/>(21 Authoritative Policies)"]:::hub

    ROOT["Git_Repositories/.agents"]:::spk
    WAI["LCM_Inventory/.agents"]:::spk
    WSUP["LCM_Supervision/.agents"]:::spk
    HASS["HaSSD06_Inventory/.agents"]:::spk
    OTHER["All Other Governed Repos/.agents"]:::spk

    HUB ==>|relative symlink| ROOT
    HUB ==>|relative symlink| WAI
    HUB ==>|relative symlink| WSUP
    HUB ==>|relative symlink| HASS
    HUB ==>|relative symlink| OTHER

```

This topology ensures 100% rule discovery whether opening the root workspace container or any isolated child repository folder in IDE sessions.

<!-- FixDocumentation: CRP-196 Architecture -->
## 5. Proposed Documentation Reconciliation Service

`LCM_Inventory` hosts `Fix-Documentation.ps1` as the evidence-bound
documentation reconciliation service. It receives explicit CRP/BUG scopes,
resolves repository-qualified tripartite payloads, records manifests and
receipts, and dispatches per-repository BCompare review without changing
implementation or lifecycle state.
<!-- /FixDocumentation -->

## 6. ADMINMODE Rule-Change Authorization

Rule changes are privileged governance mutations, not ordinary documentation
edits. `ADMINMODE` gates them independently of process elevation:

1. The workspace initializes hidden ADMINMODE state when it opens.
2. The current user is eligible only when their Windows identity belongs to the
   local Administrators group (SID `S-1-5-32-544`).
3. An eligible user starts with ADMINMODE enabled and may use
   `Make-Admin -Mode On|Off`; a non-admin request leaves the state unchanged
   without interactive output.
4. Before review submission commits staged authority-rule paths, the
   governance engine verifies ADMINMODE for the same user SID.
5. Every initialization, enable/disable request, denial, and CRP rule-change
   authorization writes the current user, SID, CRP identifier, and affected
   rule paths to `logs/cm_activity.log`.

ADMINMODE is deliberately absent from standard dashboards and is not an
elevation signal. A non-elevated administrator may be authorized for rule
changes, while an elevated process without eligible Windows group membership is
not.
