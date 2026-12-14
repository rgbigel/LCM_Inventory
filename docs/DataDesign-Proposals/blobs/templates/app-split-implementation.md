---
template_id: app-split-implementation
kind: Implementation
---
# {{FullTitle}} Implementation

## 1. Constituent Manifest Table
| Relative Path | Role / Layer | Primary Cmdlets / Entrypoints | Pester Test Suite |
|:---|:---|:---|:---|
| `modules/{{ModuleName}}.psm1` | Core Logic | `Get-{{ModuleName}}` | `tests/{{ModuleName}}.Tests.ps1` |

## 2. Exported Interfaces & Public Contracts
- Cmdlet / API contracts registered in the App catalog (table `app_contracts`, LCM_Inventory `proposals.db`).

