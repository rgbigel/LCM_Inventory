---
CRP-ID: CRP-359
column_name: details
title: "Bundle Document File Names Carry The Item ID"
---
Operator 2026-11-18 after the CRP-354 live test: "show crp button works, but shows a design problem: the documents opened are not easily identified in the tabs headers! We need to append the CRP number to the file name (\"Specification BUG-344\")". Bundle documents get the item ID in their file names (Specification, Implementation Plan, Walkthrough), so editor tabs identify the item. Affects the scaffold (New-LCM_Proposal), every tool that resolves bundle documents by name, the Control Hub document cache and Show CRP, tests, and RULE-LCM-009 (rule text change).
