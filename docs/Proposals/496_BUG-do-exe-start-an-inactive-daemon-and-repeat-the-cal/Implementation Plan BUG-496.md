# Implementation Plan: BUG-496 - do.exe: start an inactive daemon and repeat the call; report a timeout as timeout, not unreachable

Date: 2026-12-30 13:20:13

1. src/do/client.go: ensureDaemon (start through the logon task when nothing listens), sendError (timeout is not 'unreachable'), version in -h.
2. src/do/client_test.go: both cases.
3. src/do/version.go 11.0.1; tools/build_do.py --deploy.
