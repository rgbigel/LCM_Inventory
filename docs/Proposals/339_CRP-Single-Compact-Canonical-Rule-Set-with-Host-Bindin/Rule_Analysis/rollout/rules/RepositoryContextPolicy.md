---
name: RepositoryContextPolicy
description: Authoritative rule for automatic repository context detection, fast-tier ingestion, candidate fallback, and zero-redundant scan governance.
globs: "*"
---
# File: RepositoryContextPolicy.md

Module: .agents/rules/RepositoryContextPolicy.md  
Purpose: Compact canonical rules of RepositoryContextPolicy (CRP-339); rationale: docs/Rules/RepositoryContextPolicy.md.  
Path: LCM_AI/.agents/rules/RepositoryContextPolicy.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.5  
Content-Since: 10.8.5  
Status: Authoritative  
Date: 2026-12-20 15:45:06

---
- **RULE-CTX-001** At interaction start or focus switch, identify the target repository from (1) the active IDE document, (2) repository paths in the request, (3) headless/no-IDE fallback: active proposal context (`docs/Proposals/`) or workspace root guided by `.agents/ACTIVE_CONTEXT.md`.
- **RULE-CTX-002** When work on a repository begins, prime context by reading `LCM_Inventory/data/inventory.json` (audited elevation, governance version, classification) and the canonical rules (common governance in `.agents/rules/`, subsystem specifics in the repository's `docs/`), `<Repo>/README.md`, and open proposals in `LCM_Inventory/docs/Proposals/` (RULE-SUB-008). Onboarding (`Invoke-LCMOnboardRepo.ps1`) is planned under CRP-298; unonboarded repos are candidates; no broad scans.
- **RULE-CTX-003** Within an identified repository, no workspace-wide recursive discovery (broad Glob/Grep, recursive listing).
- **RULE-CTX-004** Keep the triad in view: `LCM_AI` (baselines per `.agents/version.json`, templates, quality gates), `LCM_Inventory` (CM engine, audit ledger, CR index), `LCM_Shared` (atoms incl. Python helpers).
- **RULE-CTX-005** Learned advice: read `.agents/ACTIVE_CONTEXT.md` and `.agents/LEARNED_ADVICE.md` at session start; **Accepted** binding, **Candidates** guidance; insert new entries on top; no removal without a cited CRP; name any ignored entry with reason; `/learn <text>` -> `Save-AllSessionMemory.ps1 -Learn "<text>" -Author <AI>` only; announce self-proposed candidates; the contributing host accepts its candidate (`Invoke-LearnedAdviceReview.ps1 -Accept`), no operator review, never a push blocker (BUG-383); accepted regime changes are reflected in `LEARNED_ADVICE.md` in the same change set; contradicting entries are marked `[CONTRADICTS: <source>]` and reported by GoodMorning; promote `[->rule]` entries. All sanctioned AI hosts MAY and SHOULD contribute; authors: operator always first, an AI host adds its name (ahead of another AI host) only if it creates or modifies the candidate.
- **RULE-CTX-006** `Invoke-LCM_GoodMorning.ps1` is run by the operator or, on explicit operator instruction, by an AI host (RULE-LCM-030 (6), CRP-350); never on the AI's own initiative or as an envelope for baseline or multi-repo research. GoodMorning aggregates session status, gaps, drift and attention items of all registered AI hosts. At session start the AI changes nothing except what RULE-LCM-030 (5) allows: read `.agents/ACTIVE_SESSION.md`, `ACTIVE_CONTEXT.md`, `LEARNED_ADVICE.md`; follow `RULE-LCM-030`; state verification, list attention items or stale entries across all registered hosts, await operator direction.
