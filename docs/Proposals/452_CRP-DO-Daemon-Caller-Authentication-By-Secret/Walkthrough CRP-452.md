# Walkthrough: CRP-452 - DO Daemon Caller Authentication By Secret

Date: 2026-12-29 17:51:46

- 2026-12-29 17:51:46: go vet and go test pass, edited scripts parse; live daemon 10.2.24 deployed twice (the second stop was accepted by the refusing daemon). POST /execute without key: HTTP 401. do.exe, LcmDoClient and Invoke-LcmDo.ps1 run commands; /hub-refresh accepted; the only DENIED log entry is the test request.
- The mounted-image path check is covered by a unit test only; no sandbox is mounted.
- Seen, not caused here: POST /progress/update answers 405 (the Go daemon has no such write route).
- Documentation impact: none (outside LCM_Inventory the change is only the added key header in one script of General_Tools and one of SystemConfiguration; the other SystemConfiguration changes are the time fill of BUG-480 header lines).
