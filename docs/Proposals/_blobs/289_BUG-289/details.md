---
CRP-ID: BUG-289
column_name: details
title: "[BUG] Control Hub governance switch does not reflect or apply backend state"
---
The Control Hub Governance switch presents ON while the authoritative proposal ledger has lcm_mode: paused. The operator cannot tell whether a click reached the daemon, changed governance, or was ignored. Repair backend-confirmed ON/OFF feedback first; define a yellow bounded-recovery indicator only as an explicit, scoped, authorized state that retains Gate 2.
