---
CRP-ID: BUG-299
column_name: details
title: "[BUG] Macrium Browse Image dialog detection times out while the dialog is visible"
---
Observed during the 2026-10-20 BCR baseline mount attempt: the elevated Macrium worker threw "Macrium Browse Image dialog did not become ready within 30 seconds" even though the Browse Image dialog was visibly displayed. The actual cause is unconfirmed. The reported possibilities are an insufficient readiness timeout and UI Automation detection that depends on a fixed dialog location/position. Intake only: no implementation or root-cause conclusion is authorized by this registration.
