# Walkthrough: BUG-502 - do: a timeout pauses and asks the operator; a timed-out sync call leaves no orphan processes

Date: 2026-12-30 15:39:34

- `src/do/timeout.go` (job object, dialog, wait loop); `daemon.go`, `elevation.go`, `route.go`, `client.go` use it; version 11.0.2.
- go vet, go test (three new tests: stop ends grandchildren, keep waiting finishes, no desktop) and go build passed; deployed, /status 11.0.2.
- Live 2026-12-30: `do "cmd.exe /c ping -n 8 127.0.0.1" -daemon -sync -timeout 3` ran to its end (7 s, exit 0).
- Operator 2026-12-30: saw the dialog of that call. Not pressed live: the Yes button (covered by the unit test with a replaced dialog).
- The documentation gate refused the start of BUG-502 while the `-Relabel` change of CRP-492 had no document; General_Tools Implementation.md was updated first.
