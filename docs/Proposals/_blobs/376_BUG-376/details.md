---
CRP-ID: BUG-376
column_name: details
title: "Specification Header Status Not Synced With Lifecycle"
---
The lifecycle sync (ProposalSpecificationState) updates the YAML block of a Specification (Status, Plan-State, Progress-State) but not the DOX header line Status:, which keeps the intake value (e.g. BUG-370: header Suggested, YAML In Review). Found by the operator during the Gate 2 review 2026-11-19. Fix: header Status follows the YAML on every sync; one-time alignment of existing bundles.
