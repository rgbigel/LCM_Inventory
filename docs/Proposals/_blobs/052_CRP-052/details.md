---
CRP-ID: CRP-052
column_name: details
title: "Bidirectional LCM Lifecycle Chain - Formal Entry-Point Governance and Bottom-Up Cycles"
---
Formalize the LCM lifecycle chain as a directed graph with bidirectional edges and multiple valid entry points - not a strict top-down waterfall. Entry can occur at any node: BUG, CRP, CRM, Implementation Plan, Architecture, Requirements, Implementation, Refactor. Reviews between nodes are proportional to event tier (T0-T3). Bottom-up cycles (USE to Refactor to Requirements to CRP) are first-class and governed equivalently to top-down flows. The CM records the path actually taken. Update ProposalReviewFlowPolicy.md with formal chain diagram and entry-point rules.
