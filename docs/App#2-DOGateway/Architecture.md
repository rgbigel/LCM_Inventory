# App: 2 - DO Gateway Architecture

Module: docs/App#2-DOGateway/Architecture.md  
Purpose: How a call travels through the DO gateway.  
Path: LCM_Inventory/docs/App#2-DOGateway/Architecture.md  
Authors: Rolf, Claude  
Version: 11.0.0  
Status: Authoritative  
Date: 2026-12-30 20:11:02

---

`do.exe` is one program in two roles: the client that a tool, page or person calls, and the daemon on `127.0.0.1:9876` that
runs in the operator's desktop session with the rights needed to elevate and to open windows.

```mermaid
flowchart LR
  caller[Tool, page or person] --> client[do.exe client]
  client -->|same rights are enough| local[run locally]
  client -->|elevation, de-elevation, window| daemon[daemon :9876]
  caller -->|page with key| daemon
  daemon -->|elevated atom, admin user| elevated[run elevated]
  daemon -->|otherwise| plain[run with the explorer token]
  daemon -->|timeout passed| operator[ask the operator]
  daemon --> log[(do_activity.log)]
```

Contract with other Apps: App 1 (standard displays) is served by the same daemon; it reaches execution only through
`/execute` (REQ-DO-005, -008, -009).
