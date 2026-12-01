---
CRP-ID: BUG-024
column_name: details
title: "Fix .NET Regex String Interpolation Backreference Corruption in CM Control Hub HTML Data Injector"
---
Replace .NET Regex.Replace with byte-exact literal string .Replace in Show-CmControlHub.ps1 to prevent dollar-sign script variables ($) in cached documents from being mangled as regex backreferences and corrupting HTML script injection.
