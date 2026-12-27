#!/usr/bin/env python3
"""
Module: tools/lcm_rule_checks.py
Purpose: CheckRules - mechanical rule checks of the publish gate, each run only when it is relevant (CRP-373), and the
         rule-to-check table (docs/RuleChecks.md).
Path: LCM_Inventory/tools/lcm_rule_checks.py
Authors: Rolf, Claude
Version: 10.8.0
Date: 2026-12-27
Implementation Choices (CRP-373, operator 2026-12-27):
  - A file check is relevant when its rule file, or a file the rule applies to, changed on disk since its last passing
    run (content hashes, no Git state, RULE-REV-015); only the changed files are checked, after a rule change all.
  - CheckElevation is enforced at run time by the DO daemon, so only the rule file and the elevation permissions make
    it relevant.
  - A failed run stores nothing. A check blocks in a repository once it has passed there; before that its findings are
    warnings (existing violations do not stop a publish, new ones after a pass do).
  - State: data/readiness/rule_checks_state.json (mechanical bookkeeping, RULE-EFF-001).
Usage:
  lcm_rule_checks.py [--repo PATH] [--all] [-h]   run the relevant checks of one repository (--all: every check, every
                                                  file); exit 0 = no blocking finding, 3 = blocking findings
  lcm_rule_checks.py --table                      write docs/RuleChecks.md
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

INVENTORY = Path(__file__).resolve().parents[1]
ROOT = INVENTORY.parent
RULES = ROOT / 'LCM_AI' / '.agents' / 'rules'
STATE = INVENTORY / 'data' / 'readiness' / 'rule_checks_state.json'
SKIP = {'.git', '.venv', 'scratch', 'node_modules', 'logs', 'data', 'Proposals', '__pycache__'}
PS = ('.ps1', '.psm1')


def lines_matching(pattern, message, skip_comments=True):
    """Check function: one finding per source line that matches the pattern."""
    expression = re.compile(pattern, re.IGNORECASE)

    def run(rel, text):
        found, in_block = [], False
        for number, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            if skip_comments and (in_block or stripped.startswith('<#')):
                in_block = '#>' not in stripped
                continue
            if skip_comments and stripped.startswith('#'):
                continue
            if expression.search(line):
                found.append('{0}:{1} {2}'.format(rel, number, message))
        return found
    return run


def strict_mode(rel, text):
    missing = [name for name, mark in (('Set-StrictMode', 'set-strictmode'), ("ErrorActionPreference = 'Stop'", 'erroractionpreference'))
               if mark not in text.lower()]
    return ['{0} lacks {1}'.format(rel, ' and '.join(missing))] if missing else []


def utf8_stdout(rel, text):
    if '__main__' in text and 'reconfigure(encoding=' not in text:
        return [rel + ' does not set UTF-8 standard output']
    return []


def echo_off(rel, text):
    first = next((line.strip().lower() for line in text.splitlines() if line.strip()), '')
    return [] if first.startswith('@echo off') else [rel + ' does not start with @echo off']


def lf_only(rel, text):
    return [rel + ' has CRLF line endings'] if '\r\n' in text else []


def ascii_name(rel, text):
    return [] if rel.isascii() else [rel + ' is not an ASCII file name']


def production(rel):
    return rel.startswith(('tools/', 'modules/')) and not rel.endswith('.Tests.ps1')


def check(name, rules, rule_file, extensions, function, only=None):
    return {'name': name, 'rules': rules, 'rule_file': rule_file, 'ext': extensions, 'run': function,
            'only': only}


CHECKS = [
    check('pester-assertions', ['RULE-PS-004'], 'PowerShellStandardsPolicy.md', ('.tests.ps1',),
          lines_matching(r'\|\s*Should\s+(Be|BeTrue|BeFalse|Match|Throw|Contain|BeNullOrEmpty|Exist|Not)\b', 'Pester v4 assertion')),
    check('strict-mode', ['RULE-PS-005'], 'PowerShellStandardsPolicy.md', PS, strict_mode, production),
    check('import-literalpath', ['RULE-PS-013'], 'PowerShellStandardsPolicy.md', PS,
          lines_matching(r'^\s*Import-Module\b[^|;#]*\s-LiteralPath\b', 'Import-Module -LiteralPath')),
    check('null-on-left', ['RULE-PS-023'], 'PowerShellStandardsPolicy.md', PS,
          lines_matching(r'\$(?!null\b)[\w:.]+\s+-(eq|ne)\s+\$null\b', '$null on the right')),
    check('no-should-process', ['RULE-PS-024'], 'PowerShellStandardsPolicy.md', PS,
          lines_matching(r'\[CmdletBinding\([^)]*(SupportsShouldProcess|ConfirmImpact)', 'SupportsShouldProcess / ConfirmImpact')),
    check('no-backtick-continuation', ['no-backtick-line-continuations', 'no-backticks'], 'InvariantRules.md', PS,
          lines_matching(r'\s`\s*$', 'backtick line continuation')),
    check('python-utf8-stdout', ['RULE-PY-005'], 'PythonRules.md', ('.py',), utf8_stdout, production),
    check('cmd-echo-off', ['echo-control'], 'CMDRules.md', ('.cmd', '.bat'), echo_off),
    check('line-endings', ['newline-lf'], 'InvariantRules.md', ('.ps1', '.psm1', '.py', '.md', '.json', '.go', '.js', '.css', '.html'),
          lf_only),
    check('ascii-file-names', ['RULE-LANG-003', 'no-non-ascii-identifiers'], 'LanguagePolicy.md', ('',), ascii_name),
]
ELEVATION = {'name': 'CheckElevation', 'rules': ['RULE-ELEV-001', 'RULE-ELEV-007'],
             'rule_file': 'ElevationPolicy.md', 'repository': 'LCM_Inventory'}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


def repository_files(repo: Path):
    """(relative path, full path) of the repository's own files: no links, excluded folders or nested repositories."""
    for folder, subfolders, files in os.walk(repo):
        subfolders[:] = [s for s in subfolders if s not in SKIP and not os.path.islink(os.path.join(folder, s))
                         and not os.path.isjunction(os.path.join(folder, s)) and not os.path.exists(os.path.join(folder, s, '.git'))]
        for name in files:
            path = Path(folder) / name
            if not path.is_symlink():
                yield path.relative_to(repo).as_posix(), path


def elevation_fingerprint(rules: Path, inventory: Path) -> str:
    policy = json.loads((inventory / 'data' / 'tools' / 'elevation_policy.json').read_text(encoding='utf-8'))
    policy.pop('generated_at', None)
    return digest((rules / ELEVATION['rule_file']).read_bytes() + json.dumps(policy, sort_keys=True).encode('utf-8'))


def run_elevation() -> list[str]:
    result = subprocess.run([sys.executable, '-I', str(INVENTORY / 'tools' / 'Test-LcmElevationConsistency.py')],
                            capture_output=True, text=True, encoding='utf-8')
    if result.returncode == 0:
        return []
    return [line.strip() for line in result.stdout.splitlines() if line.startswith('  [')] or [result.stderr.strip()]


def run_checks(repo: Path, state: dict, everything: bool = False, checks=None, rules: Path = RULES,
               elevation: bool = True) -> list[tuple[dict, str, list[str]]]:
    """[(check, 'SKIP' | 'PASS' | 'FAIL', findings)]; updates state for passing checks."""
    checks = CHECKS if checks is None else checks
    stored = state.setdefault(repo.name, {})
    files = list(repository_files(repo))
    contents, results = {}, []
    for item in checks:
        rule_hash = digest((rules / item['rule_file']).read_bytes())
        previous = stored.get(item['name'], {})
        same_rule = previous.get('rule') == rule_hash
        hashes, pending = {}, []
        for rel, path in files:
            if not rel.lower().endswith(item['ext']) or (item['only'] and not item['only'](rel)):
                continue
            if rel not in contents:
                contents[rel] = path.read_bytes()
            hashes[rel] = digest(contents[rel])
            if everything or not same_rule or previous.get('files', {}).get(rel) != hashes[rel]:
                pending.append(rel)
        if not pending and same_rule:
            results.append((item, 'SKIP', []))
            continue
        findings = [f for rel in pending for f in item['run'](rel, contents[rel].decode('utf-8-sig', errors='replace'))]
        if not findings:
            stored[item['name']] = {'rule': rule_hash, 'files': hashes}
        results.append((item, 'FAIL' if findings else 'PASS', findings))
    if elevation and repo.name == ELEVATION['repository']:
        fingerprint = elevation_fingerprint(rules, INVENTORY)
        if not everything and stored.get(ELEVATION['name'], {}).get('rule') == fingerprint:
            results.append((ELEVATION, 'SKIP', []))
        else:
            findings = run_elevation()
            if not findings:
                stored[ELEVATION['name']] = {'rule': fingerprint}
            results.append((ELEVATION, 'FAIL' if findings else 'PASS', findings))
    return results


# Table: rules that are covered elsewhere or need judgement. A rule in none of these and in no check is "no check yet".
EXISTING = {
    'utf8-without-bom': 'publish gate 2', 'RULE-PS-021': 'publish gate 3 (PowerShell parser)',
    'mandatory-pre-handoff-syntax-gate': 'publish gates 3 and 4 (PowerShell, Python)',
    'RULE-DOC-001': 'Test-RepoReadiness gate 2 (LCM_Inventory)', 'RULE-DOC-011': 'completion documentation gate (lcm_doc_check.py)',
    'RULE-SUB-008': 'publish gate 7', 'RULE-LCM-034': 'publish gate 7', 'RULE-AUTH-004': 'lcm_rule_drift.py (GoodMorning)',
    'RULE-ELEV-006': 'run time: DO daemon', 'RULE-ELEV-003': 'run time: DO daemon; AGENTS.md audit',
    'RULE-REV-001': 'run time: commit hook and completion', 'RULE-REV-007': 'version gate at commit',
    'RULE-REV-011': 'run time: ADMINMODE at commit', 'RULE-LCM-007': 'run time: lifecycle tables (lcm_lifecycle_tables.py)',
    'RULE-LCM-013': 'run time: Invoke-LCM_Push.ps1', 'RULE-PY-010': 'run time: registered interpreter',
}
JUDGEMENT_PREFIXES = ('RULE-ANA-', 'RULE-GOAL-', 'RULE-CTX-', 'RULE-DEC-', 'RULE-LCM-', 'RULE-EFF-', 'RULE-REV-')
JUDGEMENT = {
    'question-response-invariant', 'boundary-ambiguity-alternatives-invariant', 'determinism', 'no-assumptions',
    'zero-assumption-testing', 'no-verbosity-and-zero-padding', 'explicit-reasoning', 'structure', 'timestamp-header-rule',
    'comment-preservation', 'deterministic-output', 'RULE-DOC-002', 'RULE-DOC-008', 'RULE-DOC-009', 'RULE-AUTH-001',
    'RULE-AUTH-002', 'RULE-AUTH-003', 'RULE-LANG-002', 'RULE-SUB-003', 'RULE-SUB-007',
}


def rule_ids(rules: Path = RULES) -> list[tuple[str, str]]:
    found = []
    for path in sorted(rules.glob('*.md')):
        for match in re.finditer(r'(?m)^\s*-\s+\*\*([A-Za-z][\w.-]*)\*\*', path.read_text(encoding='utf-8')):
            found.append((path.name, match.group(1)))
    return found


def coverage(rule: str) -> str:
    for item in CHECKS + [ELEVATION]:
        if rule in item['rules']:
            return 'check `{0}`'.format(item['name'])
    if rule in EXISTING:
        return EXISTING[rule]
    if rule in JUDGEMENT or rule.startswith(JUDGEMENT_PREFIXES):
        return 'not mechanizable (judgement or process)'
    return 'no check yet'


def table() -> str:
    rows = [(rule_file, rule, coverage(rule)) for rule_file, rule in rule_ids()]
    open_count = sum(1 for r in rows if r[2] == 'no check yet')
    out = ['# Rule-to-Check Table', '', 'Module: docs/RuleChecks.md  ', 'Purpose: every canonical rule ID with its mechanical check (CRP-373); generated by `tools/lcm_rule_checks.py --table`.  ',
           'Path: LCM_Inventory/docs/RuleChecks.md  ', 'Authors: Rolf, Claude  ', 'Version: 10.8.0  ', 'Status: Generated  ', 'Date: 2026-12-27', '',
           '{0} rule entries; {1} without a check yet.'.format(len(rows), open_count), '', '| Rule file | Rule | Check |', '|---|---|---|']
    out += ['| {0} | {1} | {2} |'.format(f[:-3], r, c) for f, r, c in rows]
    return '\n'.join(out) + '\n'


def main(argv) -> int:
    parser = argparse.ArgumentParser(description='CheckRules: relevance-checked rule checks of the publish gate.')
    parser.add_argument('--repo', default='.', help='repository root (default: current folder)')
    parser.add_argument('--all', action='store_true', help='run every check on every file')
    parser.add_argument('--table', action='store_true', help='write docs/RuleChecks.md')
    args = parser.parse_args(argv)
    if args.table:
        (INVENTORY / 'docs' / 'RuleChecks.md').write_text(table(), encoding='utf-8', newline='\n')
        print('Wrote docs/RuleChecks.md')
        return 0
    repo = Path(args.repo).resolve()
    state = json.loads(STATE.read_text(encoding='utf-8')) if STATE.is_file() else {}
    blocked = 0
    for item, status, findings in run_checks(repo, state, args.all):
        if status == 'SKIP':
            print('  [SKIP] {0}: relevant files unchanged since the last pass'.format(item['name']))
            continue
        if status == 'FAIL' and item['name'] not in state[repo.name]:
            status = 'WARN'
        blocked += status == 'FAIL'
        print('  [{0}] {1} ({2}){3}'.format(status, item['name'], ', '.join(item['rules']),
                                           ': {0} finding(s)'.format(len(findings)) if findings else ''))
        for finding in findings[:5]:
            print('      ' + finding)
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=1, sort_keys=True) + '\n', encoding='utf-8', newline='\n')
    return 3 if blocked else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
