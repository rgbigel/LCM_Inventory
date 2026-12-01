---
CRP-ID: BUG-137
column_name: details
title: "Desktop Daemon Foreground Focus Inversion on Target Launch"
---
Desktop daemon OpenTarget endpoint actively activates 'LCM Tool Explorer' when title is empty, pulling the browser window in front of newly launched external processes (e.g. Notepad) and burying them in the background.
