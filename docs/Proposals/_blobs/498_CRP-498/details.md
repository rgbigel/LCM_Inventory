---
CRP-ID: CRP-498
column_name: details
title: "Claude advisor setup (sonnet with opus advisor), tested outside LCM, with LEV"
---
Operator 2026-12-30: set up the Claude advisor (claude --model sonnet --advisor opus; setting advisorModel) on this PC and find a way to test it, LEV use included, without endangering the current LCM.
Test method (nothing in LCM or the user settings changes):
1. Work in C:\Temp\advisor-test, outside the git root: no CLAUDE.md, rules or hooks of LCM apply.
2. Give the advisor per call (--advisor), never in settings.json, with --tools "" --strict-mcp-config --no-session-persistence --output-format json.
3. Evidence: modelUsage lists the advisor model; the hash of the user settings is unchanged.
4. LEV: call LCM_Inventory/tools/Invoke-LcmSystemOneClient.ps1 -PayloadText with -DeciderUrl for that call only; no machine or user variable; never for rule checking.
First run 2026-12-30: exit 0; claude-opus and claude-sonnet both used; about 0.06 USD for one trivial question; settings unchanged.
Open: LEV is not configured here (LCM_DECIDER_URL is empty everywhere), so only its fallback can be tested until a service address is given.
Adoption (only after the tests and the operator's decision): advisorModel in the user settings.
