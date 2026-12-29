# Walkthrough: BUG-417 - ShowSupervision and ShowHaInventoryApp open their page from disk instead of through the daemon

Date: 2026-12-19 15:33:33

## Evidence (2026-12-19 00:00:00, DOIT)

- Cause: `Show-Supervision.ps1` ended with `Start-Process <artifact file>`; `Show-HaInventoryApp.ps1` handed the
  artifact file path to `Invoke-InteractiveDesktop.ps1`. Both pages opened as files, not served. The daemon serves
  both (`/supervision` 200, `/ha_inventory` 200) and LCM Home links them ("Open /supervision", "Open /ha_inventory",
  checked in headless Edge).
- Change: without `-NoLaunch` both open through `Open-LcmStandardDisplay` (`-DisplayId supervision`,
  `-DisplayId ha_inventory -Pane:$Pane`); the daemon's own re-render passes `-NoLaunch`
  (`Invoke-LcmDisplayRender.ps1`), so no loop. Show-Supervision 10.8.2, Show-HaInventoryApp 12.0.3; main docs
  LCM_Supervision Implementation 10.8.5, HaSSD06_Inventory Implementation 12.0.4.
- Checks: Parser 0 errors (both); `-NoLaunch` renders of both ok, no `scratch/`; `POST /displays/refresh/supervision`
  and `/ha_inventory` state Current; `Test-GeneralReadiness.ps1` LCM_Supervision and HaSSD06_Inventory all gates
  passed; UTF-8 without BOM, LF.
- Live test (operator): run ShowSupervision and ShowHaInventoryApp; the page opens from `127.0.0.1:9876`.
