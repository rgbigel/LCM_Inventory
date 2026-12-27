# Implementation Plan: BUG-472 - Control Hub bulk push calls a script that does not exist

Date: 2026-12-27 17:32:54

- `assets/CM_CONTROL_HUB.html`: `publishCommand` runs `Invoke-LCM_Push.ps1` for bulk push and Push ITEM; the
  single-item commit uses its command again.
