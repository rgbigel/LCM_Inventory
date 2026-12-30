---
CRP-ID: BUG-491
column_name: details
title: "VolumeInventory installer aborts, stale docs and old copies in the cmd archive"
---
Operator 2026-12-30: fix the defects found while checking VolumeInventory: Install-VolumeInventory.ps1 always aborts (more than one source script, module imports) although README tells to use it; docs/README.md states outdated facts; the old VolumeInventory.ps1 copy in D:\OneDrive\cmd\@Archived_Legacy_Onboarded is deleted. Target: the installer works without copying code that depends on repository modules.
