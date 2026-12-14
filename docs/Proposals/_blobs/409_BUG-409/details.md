---
CRP-ID: BUG-409
column_name: details
title: "BUG: DO Daemon Mangles Quoted Arguments Of Asynchronous cmd Dispatch"
---
Found in the CRP-371 Gate 2 live test (operator 2026-12-14): ShowRules "Edit" sends notepad++ "<file>" to the DO daemon; executeAsynchronous resolves only first words ending in .exe directly, otherwise it runs cmd.exe /c <command> and escapes the whole command as one argument (syscall.EscapeArg) -> cmd.exe /c "notepad++ \"<file>\"" -> Notepad++ receives "<file>\" (a folder; through the .agents link it offered to open 737937 files). Fix: a first word that resolves to an .exe runs directly (as the synchronous path does); a cmd.exe /c|/k command line is passed raw, not escaped.
