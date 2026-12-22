---
CRP-ID: CRP-434
column_name: bcr_disposition_notes
title: "SystemConfiguration: scripted machine installation and repair procedures (npm, Mermaid CLI, external tool paths)"
---
CRP-434: SystemConfiguration machine procedures as scripts (SystemConfiguration 10.2.6): Repair-NodeNpm.ps1 (P1 mixed npm: load test, verified official archive, old folder kept), Install-MermaidCli.ps1 (P2 mmdc with Edge, VS Code extension, self-test; npm install scripts not needed), Repair-ExternalToolPaths.ps1 (P3/P4 version siblings, SetGitRoot through DO, Test-ExternalTools); catalog values admin 1, Developer, Machine Setup. LCM_Inventory: Set-GitRoot 10.8.2 removes dead version siblings of external tool folders from the Machine PATH (ripgrep-15.2.0 removed), help names DoT; completion gates find subsystem bundles (lcm_live_review 10.8.7, lcm_open_items 10.8.5, lcm_doc_check 10.8.7); Implementation 10.8.25 (3.6, 3.8). Operator COMPLETE 434 (2026-12-22).
