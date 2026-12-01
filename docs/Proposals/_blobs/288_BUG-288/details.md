---
CRP-ID: BUG-288
column_name: details
title: "[BUG] Priority action advances held proposal lifecycle state"
---
Setting the priority of held BUG-287 through Invoke-ProposalAction -Action priority -Priority L unexpectedly changed its lifecycle state from held to in_progress. Priority changes must not advance a held proposal lifecycle state. Recorded for operator review; implementation is held.
