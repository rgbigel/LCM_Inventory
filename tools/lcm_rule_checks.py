#!/usr/bin/env python3
"""
Module: tools/lcm_rule_checks.py
Purpose: CheckRules - mechanical rule checks of the publish gate, each run only when it is relevant (CRP-373); number,
         name and check status of every rule entry come from the rule files (CRP-463).
Path: LCM_Inventory/tools/lcm_rule_checks.py
Authors: Rolf, Claude
Version: 11.0.0
Date: 2026-12-29 18:45:17
Implementation Choices (CRP-462): every rule entry has a check, is covered elsewhere, or states why it has none.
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


def repair_line_endings(repo: Path) -> None:
    """Line endings are repaired silently and never reported or blocking (operator 2026-11-16 and 2026-12-27); the
    policy (which files get LF or CRLF, which are left alone) is that of Repair-LcmLineEndings.py."""
    paths = [str(path) for _, path in repository_files(repo)]
    for start in range(0, len(paths), 100):
        subprocess.run([sys.executable, '-I', str(INVENTORY / 'tools' / 'Repair-LcmLineEndings.py'), '--apply', '--quiet']
                       + paths[start:start + 100], capture_output=True)


def ascii_name(rel, text):
    return [] if rel.isascii() else [rel + ' is not an ASCII file name']


APPROVED_VERBS = set("""add clear close copy enter exit find format get hide join lock move new open optimize pop push redo
remove rename reset resize search select set show skip split step switch undo unlock watch backup checkpoint compare
compress convert convertfrom convertto dismount edit expand export group import initialize limit merge mount out publish
restore save sync unpublish update approve assert build complete confirm deny deploy disable enable install invoke
register request restart resume start stop submit suspend uninstall unregister wait debug measure ping repair resolve
test trace connect disconnect read receive send write block grant protect revoke unblock unprotect use""".split())
MAIN_DOCS = ('docs/architecture.md', 'docs/requirements.md', 'docs/implementation.md')


def approved_verbs(rel, text):
    names = re.findall(r'(?m)^function\s+([A-Za-z]+)-\w+', text)
    bad = sorted({n for n in names if n.lower() not in APPROVED_VERBS})
    return ['{0} uses the unapproved verb(s) {1}'.format(rel, ', '.join(bad))] if bad else []


def script_header(rel, text):
    head = '\n'.join(text.splitlines()[:80])
    missing = [f for f in ('Module', 'Purpose', 'Path', 'Authors', 'Version', 'Date') if not re.search(r'\b' + f + r'\b\s*:', head)]
    return ['{0} header lacks {1}'.format(rel, ', '.join(missing))] if missing else []


def help_switch(rel, text):
    return [] if re.search(r'(?i)\[switch\]\s*\$Help\b', text) else [rel + ' declares no -Help switch']


def doc_header(rel, text):
    head = '\n'.join(text.splitlines()[:20])
    missing = [f for f in ('Module', 'Purpose', 'Path', 'Authors', 'Version', 'Status') if f + ':' not in head]
    if not re.search(r'Date:\s*\**\s*\d{4}-\d\d-\d\d \d\d:\d\d:\d\d', head):
        missing.append('Date with seconds')
    return ['{0} header lacks {1}'.format(rel, ', '.join(missing))] if missing else []


def install_readme(rel, text):
    return [rel + ' : no README.md below install/'] if rel.lower().endswith('install/readme.md') else []


def cmd_ascii(rel, text):
    return [] if text.isascii() else [rel + ' has non-ASCII characters']


def json_ascii_keys(rel, text):
    return [rel + ' has a non-ASCII key'] if re.search(r'"[^"\n]*[^\x00-\x7f][^"\n]*"\s*:', text) else []


def module_size(rel, text):
    count = len(text.splitlines())
    return ['{0} has {1} lines (over 500)'.format(rel, count)] if count > 500 else []


def self_elevation(rel, text):
    if re.search(r'(?i)-Verb\s+RunAs', text) and not re.search(r'(?i)NoElevation|ForceInProcess', text):
        return [rel + ' self-elevates without -NoElevation / -ForceInProcess']
    return []


def flake8(rel, text):
    result = subprocess.run([sys.executable, '-m', 'flake8', '--isolated', '--select=E9,F63,F7,F82,F401,F541,F841,E111,W191',
                             '--stdin-display-name', rel, '-'], input=text.encode('utf-8'), capture_output=True)
    lines = result.stdout.decode('utf-8', errors='replace').splitlines()
    if result.returncode and not lines:
        return ['{0}: flake8 did not run ({1})'.format(rel, result.stderr.decode('utf-8', errors='replace')[:120])]
    return lines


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
    check('ascii-file-names', ['RULE-LANG-003', 'no-non-ascii-identifiers'], 'LanguagePolicy.md', ('',), ascii_name),
    check('approved-verbs', ['RULE-PS-002'], 'PowerShellStandardsPolicy.md', ('.psm1',), approved_verbs),
    check('script-header', ['RULE-PS-008'], 'PowerShellStandardsPolicy.md', PS, script_header, production),
    check('help-switch', ['RULE-PS-010'], 'PowerShellStandardsPolicy.md', ('.ps1',), help_switch,
          lambda rel: rel.startswith('tools/')),
    check('bare-if-argument', ['RULE-PS-012'], 'PowerShellStandardsPolicy.md', PS,
          lines_matching(r'(?<![\$\w@])\(if\s*\(', 'bare (if ...)')),
    check('colon-interpolation', ['RULE-PS-003', 'RULE-PS-015'], 'PowerShellStandardsPolicy.md', PS,
          lines_matching(r'"[^"]*\$\w+:(?![:\\/\w{(])[^"]*"', '"$var:" interpolation')),
    check('no-windows-powershell', ['RULE-PS-019', 'ps7-exclusive'], 'PowerShellStandardsPolicy.md', PS + ('.cmd', '.bat'),
          lines_matching(r'^\s*(&\s*)?[\x27"]?powershell(\.exe)?[\x27"]?\s+-', 'calls Windows PowerShell')),
    check('backslash-escape', ['RULE-PS-022', 'no-posix-backslash-escapes'], 'PowerShellStandardsPolicy.md', PS,
          lines_matching(r'"[^"\x27]*\\\$\w[^"]*"', 'backslash escape in a double-quoted string')),
    check('interpolated-call', ['no-interpolated-calls'], 'PowerShellRules.md', PS,
          lines_matching(r'"[^"]*\$\([^)"]*\.\w+\(', 'method call inside an interpolated string')),
    check('module-size', ['RULE-PS-025'], 'PowerShellStandardsPolicy.md', PS, module_size, production),
    check('no-tabs', ['indent-2'], 'InvariantRules.md', PS + ('.json', '.cmd', '.bat'), lines_matching(r'^\t', 'tab indentation', False)),
    check('python-flake8', ['RULE-PY-001', 'RULE-PY-002', 'RULE-PY-003', 'RULE-PY-006', 'RULE-PY-009'], 'PythonRules.md', ('.py',), flake8),
    check('doc-header', ['RULE-DOC-003', 'RULE-DOC-010'], 'DocumentationStandardsPolicy.md', ('.md',), doc_header,
          lambda rel: rel.lower() in MAIN_DOCS),
    check('install-readme', ['RULE-DOC-004'], 'DocumentationStandardsPolicy.md', ('readme.md',), install_readme),
    check('cmd-ascii', ['ascii-default'], 'CMDRules.md', ('.cmd', '.bat'), cmd_ascii),
    check('json-ascii-keys', ['ascii-default'], 'JsonRules.md', ('.json',), json_ascii_keys),
    check('self-elevation', ['RULE-ELEV-002'], 'ElevationPolicy.md', PS, self_elevation,
          lambda rel: rel.lower().startswith(('src/', 'source/'))),
]
# CRP-464: checks on records and layout. source(repo) -> {name: content}; run(that) -> findings; relevant when the rule
# file or that content changed.
def bundle_folders(repo: Path) -> dict:
    base = repo / 'docs' / 'Proposals'
    folders = [f for f in base.iterdir() if f.is_dir() and f.name != '_blobs'] if base.is_dir() else []
    return {f.name: b'\n'.join([p.name.encode() + p.read_bytes() for p in sorted(f.glob('Specification*.md'))]) for f in folders}


def bundle_layout(items: dict) -> list[str]:
    found = []
    for name, spec in sorted(items.items()):
        if not re.match(r'\d{3,}_(CRP|BUG)-', name):
            found.append(name + ': folder is not <nnn>_<CRP|BUG>-<Slug>')
        elif not spec:
            found.append(name + ': no Specification document')
    return found


def bug_frontmatter(items: dict) -> list[str]:
    found = []
    for name, spec in sorted(items.items()):
        if '_BUG-' in name and spec:
            text = spec.decode('utf-8', errors='replace')
            missing = [k for k in ('CRP-ID', 'Title', 'Scope', 'Baseline-Version', 'Author', 'Date', 'Status', 'Plan-State',
                                 'Progress-State', 'Priority', 'App-ID')
                       if not re.search(r'(?m)^' + k + ':', text)]
            if missing:
                found.append('{0}: frontmatter lacks {1}'.format(name, ', '.join(missing)))
    return found


def macro_scripts(repo: Path) -> dict:
    table = repo / '.agents' / 'rules' / 'macro-definitions.md'
    if repo.name != 'LCM_AI' or not table.is_file():
        return {}
    paths = sorted(set(re.findall(r'LCM_\w+/[\w./-]+\.(?:ps1|py|cmd)', table.read_text(encoding='utf-8'))))
    return {path: b'1' if (repo.parent / path).is_file() else b'0' for path in paths}


def missing_scripts(items: dict) -> list[str]:
    return ['macro-definitions.md names a missing script: ' + path for path, found in sorted(items.items()) if found == b'0']


def analysis_runs(repo: Path) -> dict:
    base = repo / 'data' / 'analysis' / 'history'
    return {p.name: b'' for p in base.rglob('CON-*') if p.is_file()} if base.is_dir() else {}


def run_numbers(items: dict) -> list[str]:
    return [name + ': analysis run without -Rnnn' for name in sorted(items) if not re.search(r'-R\d{3}', name)]


def review_receipts(repo: Path) -> dict:
    base = repo / 'data' / 'reviews'
    return {p.name: p.read_bytes() for p in base.glob('review_*.json')} if base.is_dir() else {}


def receipt_fields(items: dict) -> list[str]:
    found = []
    for name, content in sorted(items.items()):
        try:
            record = json.loads(content.decode('utf-8-sig'))
        except ValueError:
            found.append(name + ': not readable')
            continue
        missing = [k for k in ('Timestamp', 'Reviewer', 'CommitSha', 'ReviewResult', 'Message') if k not in record]
        if missing:
            found.append('{0}: lacks {1}'.format(name, ', '.join(missing)))
    return found


def dot_folders(repo: Path) -> dict:
    master = repo.parent / 'LCM_AI'
    if repo.name == 'LCM_AI' or not master.is_dir():
        return {}
    names = [f.name for f in master.iterdir() if f.is_dir() and f.name.startswith('.') and f.name not in ('.git', '.github')]
    return {n: b'link' if os.path.islink(repo / n) or os.path.isjunction(repo / n) else b'folder'
            for n in names if (repo / n).is_dir()}


def dot_links(items: dict) -> list[str]:
    return [name + ' is a copy, not a link to LCM_AI' for name, kind in sorted(items.items()) if kind != b'link']


def record_check(name, rule_file, source, function):
    return {'name': name, 'rule_file': rule_file, 'source': source, 'run': function}


RECORD_CHECKS = [
    record_check('bundle-layout', 'ProposalReviewFlowPolicy.md', bundle_folders, bundle_layout),
    record_check('bug-frontmatter', 'ProposalReviewFlowPolicy.md', bundle_folders, bug_frontmatter),
    record_check('macro-scripts', 'ProposalReviewFlowPolicy.md', macro_scripts, missing_scripts),
    record_check('analysis-runs', 'AnalysisGovernancePolicy.md', analysis_runs, run_numbers),
    record_check('review-receipts', 'ReviewCommitGovernancePolicy.md', review_receipts, receipt_fields),
    record_check('dot-folder-links', 'ReviewCommitGovernancePolicy.md', dot_folders, dot_links),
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
    return digest(rule_digest(rules / ELEVATION['rule_file']).encode() + json.dumps(policy, sort_keys=True).encode('utf-8'))


def run_elevation() -> list[str]:
    result = subprocess.run([sys.executable, '-I', str(INVENTORY / 'tools' / 'Test-LcmElevationConsistency.py')],
                            capture_output=True, text=True, encoding='utf-8')
    if result.returncode == 0:
        return []
    return [line.strip() for line in result.stdout.splitlines() if line.startswith('  [')] or [result.stderr.strip()]


def run_checks(repo: Path, state: dict, everything: bool = False, checks=None, rules: Path = RULES,
               elevation: bool = True, records: bool = True) -> list[tuple[dict, str, list[str]]]:
    """[(check, 'SKIP' | 'PASS' | 'FAIL', findings)]; updates state for passing checks."""
    checks = CHECKS if checks is None else checks
    stored = state.setdefault(repo.name, {})
    files = list(repository_files(repo))
    contents, results = {}, []
    for item in checks:
        rule_hash = rule_digest(rules / item['rule_file'])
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
    for item in RECORD_CHECKS if records else []:
        content = item['source'](repo)
        if not content:
            continue
        fingerprint = digest(rule_digest(rules / item['rule_file']).encode()
                             + b''.join(k.encode() + b'\0' + v for k, v in sorted(content.items())))
        if not everything and stored.get(item['name'], {}).get('rule') == fingerprint:
            results.append((item, 'SKIP', []))
            continue
        findings = item['run'](content)
        if not findings:
            stored[item['name']] = {'rule': fingerprint}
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


# The rule files are the source of each entry's number and check status (CRP-463):
#   - **RULE-X-001** (name) [check: <name> | enforced: <where> | judgement | unchecked: <why>] text
ENTRY = re.compile(r'(?m)^\s*-\s+\*\*(RULE-[A-Z]+-[\d.]+)\*\*(?:\s+\(([^)]*)\))?(?:\s+\[([^\]]*)\])?\s*(.*)$')


def rule_entries(rules: Path = RULES) -> list[dict]:
    return [{'file': path.name, 'id': m[1], 'name': m[2] or '', 'status': m[3] or '', 'text': m[4]}
            for path in sorted(rules.glob('*.md')) for m in ENTRY.finditer(path.read_text(encoding='utf-8-sig'))]


def rules_of(name: str, rules: Path = RULES) -> list[str]:
    return [e['id'] for e in rule_entries(rules) if e['status'] == 'check: ' + name]


def rule_digest(path: Path) -> str:
    """Hash of a rule file without its status tags and header version lines: editing only those reruns nothing."""
    text = path.read_text(encoding='utf-8-sig').replace('\r\n', '\n')
    text = re.sub(r'(?m)^(Version|Content-Since|Date):.*\n', '', text)
    return digest(re.sub(r' \[(check|enforced|unchecked):[^\]]*\]| \[judgement\]', '', text).encode('utf-8'))


def main(argv) -> int:
    parser = argparse.ArgumentParser(description='CheckRules: relevance-checked rule checks of the publish gate.')
    parser.add_argument('--repo', default='.', help='repository root (default: current folder)')
    parser.add_argument('--all', action='store_true', help='run every check on every file')
    args = parser.parse_args(argv)
    repo = Path(args.repo).resolve()
    state = json.loads(STATE.read_text(encoding='utf-8')) if STATE.is_file() else {}
    blocked = 0
    repair_line_endings(repo)
    for item, status, findings in run_checks(repo, state, args.all):
        if status == 'SKIP':
            print('  [SKIP] {0}: relevant files unchanged since the last pass'.format(item['name']))
            continue
        if status == 'FAIL' and item['name'] not in state[repo.name]:
            status = 'WARN'
        blocked += status == 'FAIL'
        print('  [{0}] {1} ({2}){3}'.format(status, item['name'], ', '.join(rules_of(item['name'])),
                                           ': {0} finding(s)'.format(len(findings)) if findings else ''))
        for finding in findings[:5]:
            print('      ' + finding)
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=1, sort_keys=True) + '\n', encoding='utf-8', newline='\n')
    return 3 if blocked else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
