# Walkthrough CRP-493

Date: 2026-12-30 12:29:34

- Parse 0 errors. Pester: LCM_Shared 25 passed before the reinstall case, Install.Tests 5 passed with it; VolumeInventory 11 passed.
- LCM mode on this PC: trampoline found, machine path already holds DoT; nothing copied.
- Standalone package built under J:\Archiv-CMD\DoT (-NoPath); its script ran without Git_Root, not elevated, exit 0.
- Found and fixed: the script crashed without Git_Root; a second installation nested the source folder.
- Not run: the UAC start of the standalone launcher (needs an operator), and adding a path entry.
- 2026-12-30 12:34:09 Sandbox (operator): a sandbox installer would have changed the live machine path and written D:\OneDrive\DoT (found by reading). Now no path change and packages inside the tree only; Install.Tests 6 passed. Not tested in a real sandbox (needs a new image).

## Sandbox test 2026-12-30 13:43:14

- Sandbox on F: from the image of 2026-12-30 09:23:13; the files changed since were copied in with the sandbox rewrite rules.
- Install and VolumeInventory tests: 17 passed, 0 failed.
- Installer: LCM mode with Sandbox_Root set, no path change; without it a standalone package below F:\Git_Repositories\LCM_Inventory\scratch\DoT, which runs (exit 0).
- Add-LcmPathEntry and a target outside the tree are refused; machine path unchanged.
- Not run: UAC start of the standalone launcher.
