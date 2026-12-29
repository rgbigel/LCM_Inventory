/*
================================================================================
FILE NAME      : version.go
PACKAGE        : main
DESCRIPTION    : The one version constant of do.exe: GET /status, do -v and the PE version resource
                 (tools/build_do.py writes the resource from this constant).
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-24 00:00:00
LAST MODIFIED  : 2026-12-24 00:00:00
VERSION        : 10.2.22
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
CHANGE LOG:
2026-12-24 - 10.2.22: CRP-430 one version constant; /status reported 10.2.21 and do -v 10.2.10 from two literals.
================================================================================
*/

package main

// Version is the source version of do.exe; raise it with every change of src/do (RULE-REV-007).
const Version = "10.2.24"

// ProductName is the product name in the PE version resource and in do -v.
const ProductName = "LCM DO"
