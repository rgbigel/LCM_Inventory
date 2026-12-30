# Walkthrough BUG-494

Date: 2026-12-30 12:35:54

- Parse 0 errors. Setup run into a scratch folder: exit 0; the installer launcher started the repository installer (-h).
- Not run: the failure exit of InstallFonts.ps1 (needs administrator rights and installs fonts); the installed launchers in D:\OneDrive\cmd change only at the next installation.
