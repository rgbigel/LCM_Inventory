# Walkthrough CRP-493

Date: 2026-12-30 12:29:34

- Parse 0 errors. Pester: LCM_Shared 25 passed before the reinstall case, Install.Tests 5 passed with it; VolumeInventory 11 passed.
- LCM mode on this PC: trampoline found, machine path already holds DoT; nothing copied.
- Standalone package built under J:\Archiv-CMD\DoT (-NoPath); its script ran without Git_Root, not elevated, exit 0.
- Found and fixed: the script crashed without Git_Root; a second installation nested the source folder.
- Not run: the UAC start of the standalone launcher (needs an operator), and adding a path entry.
- 2026-12-30 12:34:09 Sandbox (operator): a sandbox installer would have changed the live machine path and written D:\OneDrive\DoT (found by reading). Now no path change and packages inside the tree only; Install.Tests 6 passed. Not tested in a real sandbox (needs a new image).
