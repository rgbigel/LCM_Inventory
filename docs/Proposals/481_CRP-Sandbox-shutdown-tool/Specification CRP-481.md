# Specification: CRP-481 - Sandbox shutdown tool


```yaml
CRP-ID: CRP-481
Title: Sandbox shutdown tool
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: rgbig, Claude
Date: 2026-12-29 17:24:39
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

Date: 2026-12-29 17:25:37

Operator 2026-12-29: shut down the sandbox without further changes; shutdown also frees the drive it resides on; unmount unused baselines (keep only the newest); close the Zen pages on the sandbox ports; build a sandbox shutdown tool.

## Ending the sandbox ports 8876 and 8877

- `shutdown` leaves nothing listening on 8876 (sandbox DO daemon) or 8877 (sandbox data service).
- It ends those processes as `sleep` does (`stop_daemon`), but unlike `sleep` it writes nothing into the sandbox (the state file keeps its awake flag).
- It then ends every other process still running from the sandbox drive or naming its tree; a data service started through `lcmdataservice.cmd` is only found by this second step.
- Live ports 9876 and 9877 are not touched.

## sleep and awake (operator 2026-12-29)

- `sleep` ends every daemon and data service process of its tree, however the command line names the script.
- `awake` leaves exactly one data service: it waits for the one the daemon starts and starts its own only when none comes up (do.exe of an older image).
- `awake` starts nothing while 8876 or 8877 is held by a process of another tree.
