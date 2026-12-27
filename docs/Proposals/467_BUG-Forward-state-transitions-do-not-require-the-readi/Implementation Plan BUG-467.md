# Implementation Plan: BUG-467 - Forward state transitions must require the readiness checks

Date: 2026-12-27 16:38:48

- `tools/lcm_readiness.py`: Specification, Plan and Walkthrough (from verified on), documentation gate, rule checks.
- `modules/ProposalManager.psm1`: `Assert-LcmReadiness`, called by `Move-LcmProposalLifecycleState` on forward moves.
- `tools/Complete-Review.ps1`: the same check before any change. `tools/lcm_status_control.py`: preview names missing
  documents.
