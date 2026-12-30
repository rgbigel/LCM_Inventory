# Walkthrough: CRP-487 - Move the remaining tools to the shared logging

Date: 2026-12-30 09:18:07

## Group one (2026-12-30 19:46:40)

- Five tools converted (77 calls); `Logging.psm1` got `-HostStyle` and `PASS`.
- Sample runs: both archive tools (dry run), diagram check on a test file, short-name removal of an unknown name,
  documentation check. All parsed; logs written.
- Differences to before: `PASS` is written as `ACTION`; two tools now write milliseconds in their log timestamp.

## Remaining tools (2026-12-30 19:59:51)

- Operator 2026-12-30: group one is right, convert the rest. 24 further tools converted (29 files in all).
- `Logging.psm1`: styles `Plain`, `Echo`, `Report`, `Marks`; `-ShowDetails`, `-ErrorLine`, `-Color`; `PASS` stays `PASS`.
- Comparison of old function and new call for every level (console text, colour, stream, log line): identical, except two
  levels that `Format-LcmMarkdownDiagrams` does not use. The comparison found three differences first; they are fixed.
- All calls bind; catalog rebuild and documentation check ran; 24 tests passed. The other tools were not run.
- Left as they are (reports, records, ledger lines, per-entry log files): listed in the Implementation document.

## Contract of the logging module (2026-12-30 20:01:46)

- Operator 2026-12-30: add the contract to CRP-487. `REQ-LOG-001..006` (binding) and the style table in LCM_Shared.
- `REQ-LOG-003` was not met by `Initialize-LogContext`; it now switches logging off with a warning.
- Tests added for the styles, levels, line format and the failure case.
