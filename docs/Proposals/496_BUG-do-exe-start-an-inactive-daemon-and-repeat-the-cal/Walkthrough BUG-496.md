# Walkthrough: BUG-496 - do.exe: start an inactive daemon and repeat the call; report a timeout as timeout, not unreachable

Date: 2026-12-30 13:20:13

## 2026-12-30 13:43:14 implementation and test

- src/do/client.go: ensureDaemon starts the logon task when nothing listens, then sends the call once; sendError reports a client timeout as timeout; -h prints the version constant. do.exe 11.0.1 deployed.
- go vet / go test passed (client_test.go added).
- Live: daemon task stopped, do whoami -sync -daemon started it and ran once, exit 0.
- docs/Implementation.md: client start-and-timeout behaviour.

- 2026-12-30 15:29:18 Operator: the sandbox daemon starts automatically too (symmetry). The client runs the sandbox's DoT\lcmsandbox.cmd awake; go vet and go test pass; do.exe rebuilt (v11.0.1). Not tested in a sandbox: the one on F: holds older code.
