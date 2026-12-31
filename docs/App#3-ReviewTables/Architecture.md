# App: 3 - Review Tables Architecture

Module: docs/App#3-ReviewTables/Architecture.md  
Purpose: How decisions travel from a table to the work.  
Path: LCM_Inventory/docs/App#3-ReviewTables/Architecture.md  
Authors: Rolf, Claude  
Version: 11.0.0  
Status: Authoritative  
Date: 2026-12-31 21:40:58

---

A review table lists open questions, one per row. The operator steps through it; the closed table is the instruction
for whoever carries it out (the operator or an AI host).

```mermaid
flowchart LR
  author[AI host or operator writes the table] --> file[(Markdown table)]
  cm[ShowCM Review table] --> preview[preview window]
  stepper <--> file
  operator -->|step ID, answers| chat[AI host] --> stepper
  file -->|closed| work[carried out by the operator or an AI host]
```

Contract with other Apps: the ShowCM action is part of App 1 (standard displays) and reaches the tool only through
the DO gateway (App 2), `/api/action`.
