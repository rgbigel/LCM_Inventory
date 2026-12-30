# Walkthrough: CRP-428 - Tool Explorer audience model: Internal as a stored audience value

Date: 2026-12-22 12:01:50

- Page script filters on the stored audience only; `Int.` button and its functions removed; `ToolsExplorer -Audience` accepts `Internal`.
- `Update-ToolCatalog.ps1`: `Resolve-LcmToolAudience` holds the approved rules. `LCM_Supervision_Inventory` counts as LCM, and the carried-over gateway rows follow the rules too.
- Stored operator edits of three internal LCM helpers and three repair tools changed from `Developer` to `Internal`.
- Catalog rebuilt: User 67, Internal 170, Developer 125; admin tools unchanged (70); the counts held over a second rebuild before the last three gaps were closed.
- Tool tests: 20 passed. Not checked: the page itself in a browser.
