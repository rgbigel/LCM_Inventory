---
CRP-ID: BUG-327
column_name: details
title: "[BUG] BCR and Macrium Baseline Admin Flag Alignment and Headless Elevation Hang Remediation"
---
Remediates Admin: false misclassification on Invoke-MacriumDailyBcrBaseline.ps1 and Invoke-MacriumBcrReview.ps1, regenerates DoT trampolines with elevation wrappers, and routes elevated worker execution through Port 9876 Desktop Daemon to eliminate headless UAC hangs.
