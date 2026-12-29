#!/usr/bin/env python3
"""
Module: tools/lcm_rule_drift.py
Purpose: Drift check between the canonical rules (LCM_AI/.agents/rules/) and the Claude adapter (LCM_AI/.claude/rules/):
         file inventory and tier, adapter hash table, Source version citation, coverage of the defined rule IDs.
Path: LCM_Inventory/tools/lcm_rule_drift.py
Authors: Rolf, Claude
Version: 11.0.0
Status: Production Engine
Date: 2026-12-29 18:45:17
Implementation Choices (CRP-477): in a sandbox the rule text is read back as live text, so init's rewrite is no drift.
Implementation Choices (CRP-400, operator 2026-12-09): replaces the lost scratch Test-ClaudeAdapterDrift.ps1 named in the
         RULE-AUTH-001 [Claude] annotation. Run only where drift can arise: Submit-ReviewResult.ps1 calls it for an LCM_AI
         commit whose staged manifest touches .agents/rules/, .claude/rules/ or the hash table; any finding refuses the
         commit. --update-hashes rewrites the hash table after an accepted canonical rule change (no hand edits).
         The tier map mirrors RULE-AUTH-004. Retired together with the adapter copy by CRP-339 (one rule set).
Implementation Choices (CRP-339): when LCM_AI/.claude/rules is the relative symlink to ../.agents/rules (one rule set for
         every host), there is no adapter: the check verifies that the link resolves to the canonical folder, the
         hash table is not used (no copy to keep in step), and Content-Since stays maintained for the canonical files.
Implementation Choices (CRP-412, RULE-DOC-003): every canonical rule file and adapter projection carries
         `Content-Since: <M.m.p>` after `Version:`: the version since which its rule text (the file without frontmatter
         and header) is unchanged. The check compares the rule text with the accepted state of the previous version
         (BUG-446; HEAD only when the history holds no other version): changed text -> Content-Since must be
         the file's Version; header-only change -> Content-Since must stay. --update-hashes sets it that way before
         hashing; --fill-content-since sets it once from the file history (git log --follow): the Version of the
         oldest revision with the same rule text; text unchanged back to the first tracked revision ->
         `<= <version> (history before the move not traced)`. Header layouts of older revisions (HTML comment
         blocks, no separator line) are skipped before comparing.
Implementation Choices (BUG-446, RULE-REV-015): the reference is no longer HEAD. A checkpoint commit (pre-push sync,
         GoodNight) may carry rule text that is not yet reviewed under the old Version; against HEAD the check then
         refused the correct Content-Since. A version raise happens only at a review acceptance, so the oldest
         revision carrying the previous Version is its accepted text; Git is read as a record only.
Usage:
  lcm_rule_drift.py [--root ROOT]                        check (exit 0 = no drift, 1 = findings)
  lcm_rule_drift.py --update-hashes [--root ROOT]        set Content-Since, rewrite the hash table rows, then check
  lcm_rule_drift.py --fill-content-since [--root ROOT]   first fill of Content-Since from the history, then check
"""

import argparse
import hashlib
import importlib.util
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

# RULE-AUTH-004 tri-tier architecture (canonical file stem -> adapter tier folder).
TIERS = {
    'process': ('RuleAuthority', 'GoalFirstDesignPolicy', 'ProposalReviewFlowPolicy', 'ReviewCommitGovernancePolicy',
                'AnalysisGovernancePolicy', 'DecisionCascadeGovernancePolicy', 'RepositoryContextPolicy',
                'ElevationPolicy', 'SubsystemGovernancePolicy', 'macro-definitions'),
    'quality': ('InvariantRules', 'LanguagePolicy', 'DocumentationStandardsPolicy', 'MethodEfficiencyPolicy'),
    'lang': ('PowerShellStandardsPolicy', 'PowerShellRules', 'PythonRules', 'GoRules', 'CMDRules', 'JsonRules',
             'DisplayStandardsPolicy'),
}
RULE_ID = re.compile(r'RULE-[A-Z]+-\d{3}(?:\.\d+)?')
DEFINING_LINE = re.compile(r'^\s*(?:#{2,6}\s.*?|[-*]\s+[*`]*|\*\*|\|\s*[*`]*)RULE-[A-Z]+-\d{3}')
HASH_ROW = re.compile(r'^\| (\S+\.md) \| ([0-9A-F]{16}) \|$')
VERSION_LINE = re.compile(r'(?m)^Version:\s*(\d+\.\d+\.\d+)')
CONTENT_SINCE = re.compile(r'(?m)^Content-Since:[ \t]*(.*?)[ \t]*$')
HEADER_FIELD = re.compile(r'^(Module|Purpose|Path|Source|Authors|Version|Content-Since|Status|Date)\s*:')
NOT_TRACED = ' (history before the move not traced)'
# CRP-477: set in a sandbox, where init rewrote ports, root variable and drive in the rule files.
TO_LIVE = None


def sandbox_translation(root: Path):
    """Function that turns sandbox text back into live text; None outside a sandbox."""
    if not (root / 'sandbox-state.json').is_file():
        return None
    spec = importlib.util.spec_from_file_location('lcm_sandbox', Path(__file__).with_name('lcm_sandbox.py'))
    box = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(box)
    marker = box.read_marker(root)
    drives = marker.get('drives', [marker['drive']])
    return lambda text: box.to_live('', text, drives)


def default_root() -> Path:
    # RULE-PY-007: workspace root = two levels above this file (LCM_Inventory/tools/).
    return Path(__file__).resolve().parents[2]


def short_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()[:16]


def rule_body(text: str) -> str:
    """The rule text of a rule file: without YAML frontmatter, the title line, comment lines before it and the header
    fields (up to the separator line `---`, or up to the last header field in older layouts); lines right-trimmed."""
    if TO_LIVE:
        text = TO_LIVE(text)
    lines = text.replace('\r\n', '\n').split('\n')
    i = 0
    if lines and lines[0].strip() == '---':
        i = next((k + 1 for k in range(1, len(lines)) if lines[k].strip() == '---'), 0)
    title = next((k for k in range(i, min(len(lines), i + 20)) if lines[k].startswith('# ')), None)
    if title is not None:
        end = next((k for k in range(title + 1, min(len(lines), title + 30)) if lines[k].strip() == '---'), None)
        if end is not None:
            i = end + 1
        else:
            i = title + 1
            while i < len(lines) and (not lines[i].strip() or HEADER_FIELD.match(lines[i])):
                i += 1
    body = [ln.rstrip() for ln in lines[i:]]
    return '\n'.join(body).strip('\n')


def git(repo: Path, *args: str) -> str | None:
    """Output of a read-only git command in repo, None when it fails."""
    result = subprocess.run(['git', '-C', str(repo)] + list(args), capture_output=True, encoding='utf-8',
                            errors='replace')
    return result.stdout if result.returncode == 0 else None


def version_of(text: str | None) -> str | None:
    match = VERSION_LINE.search(text or '')
    return match.group(1) if match else None


def content_since_of(text: str | None) -> str | None:
    match = CONTENT_SINCE.search(text or '')
    return match.group(1) if match else None


def set_content_since(text: str, value: str) -> str:
    """Write `Content-Since: value` after the Version line (same trailing line break style), or replace it."""
    if CONTENT_SINCE.search(text):
        return CONTENT_SINCE.sub(lambda m: m.group(0).replace(m.group(1), value, 1) if m.group(1) else
                                 'Content-Since: ' + value, text, count=1)
    match = re.search(r'(?m)^Version:[^\n]*?( *)$', text)
    if match is None:
        return text
    line = 'Content-Since: ' + value + match.group(1)
    return text[:match.end()] + '\n' + line + text[match.end():]


def content_since_history(repo: Path, rel: str) -> tuple[str, str]:
    """(Content-Since, evidence) from the file history: the Version of the oldest revision whose rule text equals the
    current one; unchanged back to the first tracked revision -> '<= v (history before the move not traced)'."""
    current = (repo / rel).read_text(encoding='utf-8')
    body = rule_body(current)
    log = git(repo, 'log', '--follow', '--name-only', '--format=%x00%H %cs', '--', rel) or ''
    entries = []
    for chunk in log.split('\x00')[1:]:
        head, _, names = chunk.partition('\n')
        name = next((n.strip() for n in names.splitlines() if n.strip()), rel)
        entries.append((head.split(' ')[0], head.split(' ')[1] if ' ' in head else '', name))
    since, evidence, reached_end = None, 'working tree (text changed since HEAD)', True
    for commit, day, name in entries:
        old = git(repo, 'show', commit + ':' + name)
        if old is None or rule_body(old) != body:
            reached_end = False
            break
        since = version_of(old) or since
        evidence = '{0} {1} {2}'.format(commit[:7], day, name)
    if since is None:
        return version_of(current) or '?', evidence
    if reached_end:
        return '<= ' + since + NOT_TRACED, evidence
    return since, evidence


def adapter_is_link(lcm_ai: Path) -> bool:
    """CRP-339: .claude/rules is a link (one rule set, no adapter copy)."""
    return (lcm_ai / '.claude' / 'rules').is_symlink()


def rule_files(lcm_ai: Path) -> list[str]:
    """Repository-relative paths of the canonical rule files and (before CRP-339) the adapter projections."""
    files = sorted((lcm_ai / '.agents' / 'rules').glob('*.md'))
    if not adapter_is_link(lcm_ai):
        files += sorted((lcm_ai / '.claude' / 'rules').rglob('*.md'))
    return [p.relative_to(lcm_ai).as_posix() for p in files]


def file_revisions(repo: Path, rel: str) -> list[tuple[str, str]]:
    """(commit, path at that commit) of every revision of rel, newest first (git log --follow, read only)."""
    log = git(repo, 'log', '--follow', '--name-only', '--format=%x00%H', '--', rel) or ''
    revisions = []
    for chunk in log.split('\x00')[1:]:
        head, _, names = chunk.partition('\n')
        revisions.append((head.strip(), next((n.strip() for n in names.splitlines() if n.strip()), rel)))
    return revisions


def accepted_reference(repo: Path, rel: str, version: str | None) -> tuple[str, str] | None:
    """(text, version) of the accepted state of the previous version: the oldest revision carrying the newest recorded
    Version other than the file's own. A version raise happens only at a review acceptance, so that revision is the
    accepted text; checkpoint commits that carry unreviewed text under the old Version come later and are skipped
    (BUG-446, RULE-REV-015). None when the history holds no other version."""
    previous, reference = None, None
    for commit, name in file_revisions(repo, rel):
        old = git(repo, 'show', commit + ':' + name)
        old_version = version_of(old)
        if previous is None:
            if old is None or old_version is None or old_version == version:
                continue
            previous = old_version
        elif old_version != previous:
            break
        reference = old
    return (reference, previous) if reference is not None else None


def expected_content_since(lcm_ai: Path, rel: str, text: str) -> tuple[str | None, str]:
    """(Content-Since the file must carry, basis of the comparison); Content-Since None when only the first fill can
    tell. Reference: the accepted state of the previous version (accepted_reference); changed rule text -> the file's
    Version, unchanged -> the Content-Since of that state. Without another version in the history: HEAD."""
    reference = accepted_reference(lcm_ai, rel, version_of(text))
    if reference is not None:
        ref_text, ref_version = reference
        basis = 'against the accepted ' + ref_version
        if rule_body(ref_text) != rule_body(text):
            return version_of(text), basis
        since = content_since_of(ref_text)
        if since is not None:
            return since, basis
    head = git(lcm_ai, 'show', 'HEAD:' + rel)
    if head is None or rule_body(head) != rule_body(text):
        return version_of(text), 'against HEAD'
    return content_since_of(head), 'against HEAD'


def content_since_findings(lcm_ai: Path) -> list[str]:
    findings = []
    for rel in rule_files(lcm_ai):
        text = (lcm_ai / rel).read_text(encoding='utf-8')
        actual = content_since_of(text)
        if actual is None:
            head = git(lcm_ai, 'show', 'HEAD:' + rel)
            if head is None or content_since_of(head) is not None:  # new file, or the line was removed
                findings.append(f'{rel}: no Content-Since line (RULE-DOC-003)')
            continue  # not filled yet (before the first fill, --fill-content-since)
        expected, basis = expected_content_since(lcm_ai, rel, text)
        if expected is not None and actual != expected:
            findings.append(f'{rel}: Content-Since {actual}, expected {expected} (rule text '
                            + ('changed' if expected == version_of(text) else 'unchanged') + ' ' + basis + ')')
    return findings


def update_content_since(lcm_ai: Path) -> int:
    changed = 0
    for rel in rule_files(lcm_ai):
        path = lcm_ai / rel
        text = path.read_text(encoding='utf-8')
        expected, _ = expected_content_since(lcm_ai, rel, text)
        if expected is not None and content_since_of(text) != expected:
            path.write_text(set_content_since(text, expected), encoding='utf-8', newline='\n')
            changed += 1
    return changed


def fill_content_since(lcm_ai: Path) -> list[tuple[str, str, str]]:
    report = []
    for rel in rule_files(lcm_ai):
        value, evidence = content_since_history(lcm_ai, rel)
        path = lcm_ai / rel
        text = path.read_text(encoding='utf-8')
        if content_since_of(text) != value:
            path.write_text(set_content_since(text, value), encoding='utf-8', newline='\n')
        report.append((rel, value, evidence))
    return report


def defined_ids(text: str) -> set[str]:
    """Rule IDs a canonical file defines (heading containing the ID, or list item / table row starting with it)."""
    found: set[str] = set()
    for line in text.splitlines():
        if DEFINING_LINE.match(line):
            match = RULE_ID.search(line)
            if match:
                found.add(match.group(0))
    return found


def check(lcm_ai: Path) -> list[str]:
    canonical_dir = lcm_ai / '.agents' / 'rules'
    adapter_dir = lcm_ai / '.claude' / 'rules'
    hash_table = lcm_ai / '.claude' / 'translation' / 'CANONICAL_HASHES.md'
    findings: list[str] = []
    if adapter_is_link(lcm_ai):  # CRP-339: one rule set; the link must lead to the canonical folder
        if adapter_dir.resolve() != canonical_dir.resolve():
            findings.append(f'.claude/rules links to {adapter_dir.resolve()}, not to {canonical_dir.resolve()}')
        if not any(canonical_dir.glob('*.md')):
            findings.append('no canonical rule files in .agents/rules')
        findings.extend(content_since_findings(lcm_ai))
        return findings

    canonical = {p.name: p for p in sorted(canonical_dir.glob('*.md'))}
    adapter: dict[str, list[Path]] = {}
    for path in sorted(adapter_dir.rglob('*.md')):
        adapter.setdefault(path.name, []).append(path)
    tier_of = {stem + '.md': tier for tier, stems in TIERS.items() for stem in stems}

    # 1. inventory and tier
    for name in canonical:
        if name not in tier_of:
            findings.append(f'{name}: canonical rule file without a tier in RULE-AUTH-004')
        copies = adapter.get(name, [])
        if len(copies) != 1:
            findings.append(f'{name}: {len(copies)} adapter files (expected 1)')
        elif name in tier_of and copies[0].parent.name != tier_of[name]:
            findings.append(f'{name}: adapter tier {copies[0].parent.name}, RULE-AUTH-004 says {tier_of[name]}')
    for name in adapter:
        if name not in canonical:
            findings.append(f'{name}: adapter file without a canonical rule file')

    # 2. hash table
    rows: dict[str, str] = {}
    if hash_table.is_file():
        for line in hash_table.read_text(encoding='utf-8').splitlines():
            match = HASH_ROW.match(line)
            if match:
                rows[match.group(1)] = match.group(2)
    else:
        findings.append(f'hash table missing: {hash_table}')
    for name, path in canonical.items():
        if name not in rows:
            findings.append(f'{name}: no row in the hash table')
        elif rows[name] != short_hash(path):
            findings.append(f'{name}: hash table {rows[name]}, canonical {short_hash(path)} (adapter not re-synced)')

    # 3. Source version citation and 4. rule ID coverage
    for name, path in canonical.items():
        copies = adapter.get(name, [])
        if len(copies) != 1:
            continue
        canonical_text = path.read_text(encoding='utf-8')
        adapter_text = copies[0].read_text(encoding='utf-8')
        version = VERSION_LINE.search(canonical_text)
        source = re.search(r'(?m)^Source:\s*\.agents/rules/' + re.escape(name) + r'\s+v(\d+\.\d+\.\d+)', adapter_text)
        if version is None:
            findings.append(f'{name}: canonical file has no Version line')
        elif source is None:
            findings.append(f'{name}: adapter has no Source citation of .agents/rules/{name}')
        elif source.group(1) != version.group(1):
            findings.append(f'{name}: adapter cites v{source.group(1)}, canonical is v{version.group(1)}')
        missing = sorted(defined_ids(canonical_text) - set(RULE_ID.findall(adapter_text)))
        if missing:
            findings.append(f'{name}: rule IDs missing in the adapter: {", ".join(missing)}')

    # 4b. every rule ID mentioned anywhere in the canonical rules exists in the adapter (base ID, sub-clauses folded)
    def base(rule_id: str) -> str:
        return rule_id.split('.')[0]
    adapter_ids = {base(i) for paths in adapter.values() for p in paths for i in RULE_ID.findall(p.read_text(encoding='utf-8'))}
    mentioned = {base(i) for p in canonical.values() for i in RULE_ID.findall(p.read_text(encoding='utf-8'))}
    for rule_id in sorted(mentioned - adapter_ids):
        findings.append(f'{rule_id}: mentioned in the canonical rules, absent from the whole adapter')

    # 5. Content-Since of every rule file (CRP-412, RULE-DOC-003)
    findings.extend(content_since_findings(lcm_ai))
    return findings


def update_hashes(lcm_ai: Path) -> int:
    hash_table = lcm_ai / '.claude' / 'translation' / 'CANONICAL_HASHES.md'
    if adapter_is_link(lcm_ai) or not hash_table.is_file():
        return 0  # CRP-339: no adapter copy, no hash table
    canonical_dir = lcm_ai / '.agents' / 'rules'
    lines = hash_table.read_text(encoding='utf-8').splitlines()
    changed = 0
    for index, line in enumerate(lines):
        match = HASH_ROW.match(line)
        if match and (canonical_dir / match.group(1)).is_file():
            actual = short_hash(canonical_dir / match.group(1))
            if actual != match.group(2):
                lines[index] = f'| {match.group(1)} | {actual} |'
                changed += 1
    if changed:
        stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        lines = [re.sub(r'^Date: .*$', 'Date: ' + stamp, ln) if ln.startswith('Date: ') else ln for ln in lines]
        hash_table.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description='Rule drift check: canonical rules vs Claude adapter (CRP-400).')
    parser.add_argument('--root', type=Path, default=default_root(), help='workspace root (default: from this file)')
    parser.add_argument('--update-hashes', action='store_true',
                        help='set Content-Since by the change against HEAD, rewrite the hash table rows, then check')
    parser.add_argument('--fill-content-since', action='store_true',
                        help='first fill of Content-Since from the file history, then check')
    args = parser.parse_args()
    global TO_LIVE
    TO_LIVE = sandbox_translation(args.root)
    lcm_ai = args.root / 'LCM_AI'
    if args.fill_content_since:
        for rel, value, evidence in fill_content_since(lcm_ai):
            print(f'[FILL] {rel} | Content-Since: {value} | {evidence}')
    if args.update_hashes or args.fill_content_since:
        print(f'[INFO] Content-Since lines set: {update_content_since(lcm_ai)}')
        print(f'[INFO] hash table rows updated: {update_hashes(lcm_ai)}')
    findings = check(lcm_ai)
    for finding in findings:
        print('[DRIFT] ' + finding)
    if findings:
        print(f'[FAIL] {len(findings)} drift finding(s) between .agents/rules and .claude/rules.')
        return 1
    if adapter_is_link(lcm_ai):
        print('[OK] .claude/rules is the link to .agents/rules (one rule set); Content-Since consistent.')
        return 0
    print('[OK] No drift between .agents/rules and .claude/rules.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
