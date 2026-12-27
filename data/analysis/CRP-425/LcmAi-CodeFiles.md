# LCM_AI Code Files: Moved Or Left Over

Module: data/analysis/CRP-425/LcmAi-CodeFiles.md
Purpose: Where the code files found below LCM_AI are, and whether they exist elsewhere.
Path: LCM_Inventory/data/analysis/CRP-425/LcmAi-CodeFiles.md
Authors: Rolf, Claude
Version: 10.8.0
Status: Evidence
Date: 2026-12-27

---

## 1. Virtual environment `LCM_AI/.venv` (third-party packages)

- 58 packages; 18 are installed with the same version in `D:/Tools/Python314`; differing: absl_py 2.5.0 (system 2.5.1); anyio 4.14.2 (system 4.16.0); certifi 2026.7.22 (system 2026.11.20); charset_normalizer 3.5.1 (system 3.5.3); click 8.4.2 (system 8.5.1); cryptography 50.0.0 (system 51.0.1); flake8 7.3.0 (system 7.5.0); google_antigravity 0.1.16 (system 0.1.24); google_auth 2.56.3 (system 2.63.7); google_genai 2.22.0 (system 3.12.0); httpcore2 2.10.0 (system 2.18.2); httpx 0.28.1 (system 0.29.0); httpx2 2.10.0 (system 2.18.2); idna 3.18 (system 3.22); markdown 3.10.3 (system 3.11.5); mcp 2.1.1 (system 2.4.1); mcp_types 2.1.1 (system 2.4.1); opentelemetry_api 1.44.0 (system 1.46.2); packaging 26.3 (system 26.4); pip 26.2.1 (system 26.3.1); protobuf 7.35.1 (system 7.37.1); pyasn1 0.6.4 (system 0.6.5); pycodestyle 2.14.0 (system 2.15.0); pycparser 3.0 (system 3.12); pydantic 2.13.5 (system 2.14.4); pydantic_core 2.46.5 (system 2.50.5); pyflakes 3.4.0 (system 4.1.0); pyjwt 2.13.0 (system 2.15.1); pymdown_extensions 11.0.1 (system 14.0.1); python_multipart 0.0.32 (system 0.0.37); pyyaml 6.0.3 (system 6.0.5); rpds_py 2026.6.3 (system 2026.12.2); setuptools 84.0.0 (system 84.2.1); sse_starlette 3.4.11 (system 4.0.1); starlette 1.6.0 (system 1.11.2); truststore 0.10.4 (system 0.10.5); typing_inspection 0.4.4 (system 0.4.5); urllib3 2.7.0 (system 2.8.1); uvicorn 0.52.3 (system 0.58.0); websockets 16.1.1 (system 17.4).
- `.venv` at the git root is a link to it (BUG-407). Registered as runtime `python-venv` (tools.db) for the
  google-antigravity SDK; no script importing it or calling that runtime was found. Named as interpreter in
  `.vscode/settings.json`.

| Package | Version |
|:---|:---|
| absl_py | 2.5.0 |
| annotated_types | 0.8.0 |
| anyio | 4.14.2 |
| attrs | 26.1.0 |
| certifi | 2026.7.22 |
| cffi | 2.1.1 |
| charset_normalizer | 3.5.1 |
| click | 8.4.2 |
| colorama | 0.4.6 |
| cryptography | 50.0.0 |
| distro | 1.9.0 |
| flake8 | 7.3.0 |
| google_antigravity | 0.1.16 |
| google_auth | 2.56.3 |
| google_genai | 2.22.0 |
| h11 | 0.16.0 |
| httpcore | 1.0.9 |
| httpcore2 | 2.10.0 |
| httpx | 0.28.1 |
| httpx2 | 2.10.0 |
| idna | 3.18 |
| jsonschema | 4.26.0 |
| jsonschema_specifications | 2025.9.1 |
| markdown | 3.10.3 |
| mccabe | 0.7.0 |
| mcp | 2.1.1 |
| mcp_types | 2.1.1 |
| opentelemetry_api | 1.44.0 |
| packaging | 26.3 |
| pip | 26.2.1 |
| protobuf | 7.35.1 |
| pyasn1 | 0.6.4 |
| pyasn1_modules | 0.4.2 |
| pycodestyle | 2.14.0 |
| pycparser | 3.0 |
| pydantic | 2.13.5 |
| pydantic_core | 2.46.5 |
| pyflakes | 3.4.0 |
| pyjwt | 2.13.0 |
| pymdown_extensions | 11.0.1 |
| python_multipart | 0.0.32 |
| pywin32 | 312 |
| pyyaml | 6.0.3 |
| referencing | 0.37.0 |
| requests | 2.34.2 |
| rpds_py | 2026.6.3 |
| setuptools | 84.0.0 |
| sniffio | 1.3.1 |
| sse_starlette | 3.4.11 |
| starlette | 1.6.0 |
| tenacity | 9.1.4 |
| truststore | 0.10.4 |
| typing_extensions | 4.16.0 |
| typing_inspection | 0.4.4 |
| urllib3 | 2.7.0 |
| uvicorn | 0.52.3 |
| websockets | 16.1.1 |
| wheel | 0.48.0 |

## 2. Other code files below `LCM_AI`

| File | Elsewhere | Where |
|:---|:---|:---|
| `.claude/hooks/invoke_claude_eol_hook.py` | only here |  |
| `.claude/hooks/invoke_claude_session_title_hook.py` | only here |  |
| `.claude/tools/ConvertTo-LcmTranscript.ps1` | only here |  |
| `.githooks/lcm-preflight.ps1` | only here |  |
| `.vscode/Invoke-LcmTask.ps1` | only here |  |
| `data/gemini_baseline/config/node_modules/sidecar_sdk/esm_resolver.js` | only here |  |
| `data/gemini_baseline/config/node_modules/sidecar_sdk/preload.js` | only here |  |
| `data/gemini_baseline/config/node_modules/sidecar_sdk/register_loader.js` | only here |  |
| `tests/Test-LcmDecisionCascade.Tests.ps1` | only here |  |
