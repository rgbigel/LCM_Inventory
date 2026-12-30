# Walkthrough: CRP-506 - DO gateway contract

Date: 2026-12-30 20:08:34

- Operator 2026-12-30: App folders (choice B). DO is App 2; App 1 (standard displays) is indexed, its text moves with its own item.
- `docs/App#2-DOGateway/`: ten requirements and REQ-WINV-016, manifest, requirement-to-test table; the route section and
  REQ-WINV-016 moved there verbatim, pointers left.
- `src/do/contract_test.go`: switches, exit codes, log. No behaviour changed.
- Seen while writing: the default wait is 30 s for `do` and 60 s for a `/execute` request without a time; stated, not changed.

## Gate for App folders (2026-12-30 20:13:51)

- Operator 2026-12-30: add the check. `lcm_doc_check.py` checks App manifests and the requirement-to-test table; two tests.
- RULE-DOC-011 (6), with the `AGENTS.md` quick reference and the cross reference.
