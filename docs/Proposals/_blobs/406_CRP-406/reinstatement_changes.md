---
CRP-ID: CRP-406
column_name: reinstatement_changes
title: "Governed commits take the disk state; the Git index is never a state of its own"
---
Revision 2: PUBLISH marks an item pushed only when every repository holding its accepted commits is on the remote (repositories waiting for LCM convergence excepted); a narrower -Repositories list widens to those repositories (lockstep).
