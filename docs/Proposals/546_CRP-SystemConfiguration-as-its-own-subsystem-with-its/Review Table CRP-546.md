# Review Table CRP-546: facts that describe the PC

Date: 2027-01-01 22:00:00

Line of separation: what describes the PC (the Master Windows installation) moves to
`SystemConfiguration_Inventory`; what describes the method, its repositories and tools stays in `LCM_Inventory`.
Tools stay where they are; this is about the recorded facts.

Dispositions: **M** move - **S** stays - **C** look closer

| # | Fact | Where now | Note | Sugg. | Decision |
| :-- | :-- | :-- | :-- | :-- | :-- |
| 1 | Installed external tools, their paths and versions; VS Code extensions | install/Installation.md | The requirement stays with LCM; what is installed on this PC describes the PC. | C |  |
| 2 | Registered runtimes (paths of Python and Go) | data/tools/tools.db, table runtimes | A PC path, but every launcher depends on it. | S |  |
| 3 | Macrium backup images and mounted baseline drives | bcr_baselines.json, data/macrium_mounts.json | Working state of the review, about this PC's drives. | S |  |
| 4 | Administrator membership of the current user | data/adminmode.json | Gate state for rule changes. | S |  |
| 5 | Wake-on-LAN and mouse wake settings, with their backups | data/logs/lcm (Disable-WakeDevices) | Settings of this PC. | M |  |
| 6 | Listening network ports and the processes owning them | output of Get-SystemPortInventory | Describes this PC. | M |  |
| 7 | Required system settings (services, anti-flicker values) | inside tools/Restore-SystemSettings.ps1 | The values describe this PC; the tool could read them from the new inventory. | C |  |
| 8 | Git_Root variable and PATH entries | machine environment, written by Set-GitRoot | Describes this PC. | M |  |
| 9 | LCM registry entries and the daemon's scheduled task | registry and Task Scheduler | Installation state of LCM itself. | S |  |
| 10 | Other scheduled tasks, URL handlers, FileMenu commands | read live, recorded nowhere | Describes this PC; would be newly recorded. | M |  |
| 11 | Browser extensions (LCM Display Tabs in Zen) | install/Installation.md | Installed state of this PC. | C |  |
| 12 | Repository audit: versions, elevation, dirty state | data/inventory.json, dashboard | Describes repositories, not the PC. | S |  |
| 13 | Sandbox transfer times | data/sandbox_transfers.json | Describes the method's sandbox. | S |  |
