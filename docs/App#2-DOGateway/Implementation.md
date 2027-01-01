# App: 2 - DO Gateway Implementation

Module: docs/App#2-DOGateway/Implementation.md  
Purpose: Modules, routines and tests of the DO gateway.  
Path: LCM_Inventory/docs/App#2-DOGateway/Implementation.md  
Authors: Rolf, Claude  
Version: 11.0.2  
Status: Authoritative  
Date: 2027-01-01 09:48:32

---

## Constituent Manifest

| Relative Path | Role | Entrypoints | Test Suite |
|:---|:---|:---|:---|
| src/do/client.go | command line client, daemon start | RunClient | client_test.go, contract_test.go |
| src/do/route.go | local or daemon | routeDecision | route_test.go |
| src/do/daemon.go | `/execute`, execution, log | handleExecute | execute_body_test.go, contract_test.go |
| src/do/elevation.go | elevation decision, explorer-token start | verifyLegalElevation | auth_test.go, unelevated_test.go |
| src/do/consent.go | one-time elevation on request, `do consent` helper | requestConsent, handleConsent, RunConsentHelper | consent_test.go |
| src/do/invocation.go | the script an elevated command runs and its direct start | elevatedInvocation | invocation_test.go |
| src/do/grants.go, tools/lcm_elevation.py, tools/Set-LcmElevationGrant.ps1 | kept permissions, agent activation (an agent may run under several program names, separated by `;`), route /api/elevation/grants | granted, agentRights | grants_test.go, tests/test_lcm_elevation.py |
| src/do/auth.go, src/do/guard.go | daemon key, origin guard | requireCaller, guardMutations | auth_test.go, guard_test.go |
| src/do/timeout.go | operator decision, process tree | awaitOrStop | timeout_test.go |
| src/do/types.go | request and answer | ExecuteRequest, ExecuteResponse | execute_body_test.go |
| tools/build_do.py | build and deploy | build_do.py | (run by hand) |

## Requirements and tests

| Requirement | Tests |
|:---|:---|
| REQ-DO-001 switches | TestContractSwitchesReachTheDaemon |
| REQ-DO-002 exit codes | TestContractExitCodes, TestSendErrorNamesATimeout |
| REQ-DO-003 output | TestKeepWaitingLetsTheCommandFinish |
| REQ-WINV-016 route | TestRouteDecision, TestLocalNeverElevates |
| REQ-DO-004 elevation | TestElevationDecision, TestElevationDecisionCases, TestElevationRefusal, TestOnlyTheRunScriptCounts, TestLiveLaunchersAndAtoms |
| REQ-DO-011 elevation on request | TestConsentGrantedOnce, TestConsentRefusalIsNotAskedAgain, TestConsentRefusedWhenScriptChanges, TestConsentYesNeedsElevatedCaller |
| REQ-DO-012 kept permission | TestGrantFollowsFileContent, test_lcm_elevation.py |
| REQ-DO-013 agents | TestAgentRights, test_lcm_elevation.py |
| REQ-DO-005 who may ask | TestCallerKey, TestGuardMutations, TestNoCORSWildcard |
| REQ-DO-006 daemon start | TestEnsureDaemonStartsOnlyWhenNothingListens, TestDaemonStartCommandIsSymmetrical |
| REQ-DO-007 timeout | TestStopEndsProcessTree, TestKeepWaitingLetsTheCommandFinish, TestWithoutDesktopTheTreeIsEnded |
| REQ-DO-008 request | TestParseExecuteBodyHonoursActionOptions, TestParseExecuteBodyKeepsPlainExecuteRequest, TestParseExecuteBodyRejectsMissingCommand |
| REQ-DO-009 answer | TestContractExitCodes |
| REQ-DO-010 log | TestContractLog |
| REQ-DO-015 confirmed page actions | TestReviewActRunsOnlyAfterConsent |
| REQ-DO-016 confirm for AI callers | TestReviewConfirmAsksOnlyForAgents |
| REQ-DO-017 session ticket | TestTicketReplacesTheQuestion, TestLockEndsTheTicket |
| REQ-DO-014 Tool Explorer actions | TestToolActionRoutesRunTheTool, test_lcm_tool_actions.py |

Elevation details: section 3.19.6 of the root [Implementation](../Implementation.md). The daemon routes that serve the
display pages belong to App 1 (standard displays).

## Route decision and daemon start (formerly 3.7) (CRP-361, `src/do/route.go`, `src/do/client.go`)

Before a call goes to the daemon the client checks the port; when nothing listens it starts the logon task `LCM_DesktopDaemon_<user>`, waits up to 15 s and sends the call once (BUG-496). A client timeout is reported as a timeout, not as unreachable: the daemon has the call, so it is never sent twice. A `-sync` call is not ended by its `-timeout` (BUG-502): each time it passes, a desktop dialog (`timeout.go`) asks whether to stop; no answer keeps waiting, a stop ends the whole process tree through a job object. Without a desktop (session 0) the tree is ended at once. The client of a `-sync` call waits without limit. A sandbox binary uses DO the same way on its own port 8876 and key file; the automatic start is symmetrical too: a sandbox has no logon task, so the client runs its `DoT\lcmsandbox.cmd awake`. By starting the sandbox daemon this way, the call implicitly reaches the same state as an explicit `awake`: this sandbox is marked awake and every other mounted one asleep.

`routeDecision` (pure function, every row unit-tested) chooses the route of a client call; the first matching row wins:

| Condition | Route | Reason shown by `-explain` |
|:---|:---|:---|
| request from a browser page | daemon | request from a browser page |
| `-daemon` given | daemon | -daemon requested |
| command names an elevated atom (policy from the tool catalog, CRP-343) | daemon | the daemon decides elevation |
| `-elevated` given | daemon | the daemon decides elevation; a request it does not elevate is refused (BUG-421) |
| caller runs elevated | daemon | the daemon de-elevates with the explorer token |
| window needed (asynchronous or `-noexit`) and no desktop (session 0) | daemon | caller without a desktop needs a window |
| otherwise | local | same rights as the caller, own desktop or no window needed |

`clientRouteInput` collects the facts (named atoms, caller elevation, `-sync` / `-noexit`, session id);
`runLocal` executes a local route with the caller's own token (CRP-361 T3); `clientCaller` names the caller in the log.
Client usage: `do <command> [-sync] [-elevated] [-noexit] [-timeout <sec>] [-daemon] [-explain]`.

Elevation request (BUG-421; `src/do/elevation.go` `elevationRefusal`, daemon 10.2.19, client 10.2.10): `-elevated`
grants nothing by itself (CRP-343); the daemon elevates only a permitted elevated atom (3.19.6)
(`data/tools/elevation_policy.json`, exported from `tools.db` by `tools/Export-LcmElevationPolicy.py`). When its
verdict for a request with `-elevated` is non-elevated, it runs nothing and answers status `REFUSED`, exit code 1,
with the verdict reason in stderr and in the DO log; the client prints the reason and exits 1 in both modes. A
requested elevation is never run non-elevated. An elevated asynchronous start uses `startDetached`
(`CreateProcess` without redirected standard handles): `os/exec` gave the child the null device as stdin, so an
interactive console (`pwsh -NoExit`, `cmd /k`) read end-of-file and closed at once (RULE-ELEV-005). A console the
daemon starts (`startDetached`, `startUnelevated` without capture) is brought to the foreground in the background
(`foregroundNewConsole` -> `activateProcessWindow` in `winutil.go` 10.2.6: the window found by the pid of the
started program, conhost being the default console host, then `activateWindow` of CRP-354), because the daemon is
no foreground process and Windows left the console behind the launching terminal.

Admin trampolines (BUG-421, CRP-427; `DoT/*.cmd` of tools with admin 1 that list their own action, generated by
`tools/Update-ToolCatalog.ps1`): when `net session` fails (not elevated) the trampoline jumps to the label `:lcm_elevate` after its body and
runs `do.cmd -elevated -noexit -command "<launch of the tool> %*"` (the elevated console stays open,
RULE-ELEV-005), then `exit /b %errorlevel%`. The launch names the tool
itself (the elevated atom; path quoted as `\"...\"` for the do.exe argument parsing, since tool paths may contain
spaces), never the trampoline, so a refused or non-elevated dispatch cannot repeat. The branch sits outside any
parenthesized block: inside one `%errorlevel%` is expanded when the block is parsed, and a bare `exit /b` or
`goto :eof` loses the exit code under `cmd /c`.

Program resolution (`src/do/daemon.go`, BUG-409): a command whose first word resolves to an `.exe` on the PATH runs that program directly with the remaining words as arguments (quotes stripped by `splitCommandLine`, each argument escaped once), in the synchronous and the asynchronous path; shell operators (`| & > <`) and everything else go to `cmd.exe /c` (or `/k`), whose command line is passed raw (`isCmdShell`, `buildCommandLine`): escaping the command as one argument turned its quotes into `\"`, so `notepad++ "<file>"` reached Notepad++ as `"<file>\"`.
