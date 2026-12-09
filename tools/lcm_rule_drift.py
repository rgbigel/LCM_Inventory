#!/usr/bin/env python3
"""
Module: tools/lcm_rule_drift.py
Purpose: Drift check between the canonical rules (LCM_AI/.agents/rules/) and the Claude adapter (LCM_AI/.claude/rules/):
         file inventory and tier, adapter hash table, Source version citation, coverage of the defined rule IDs.
Path: LCM_Inventory/tools/lcm_rule_drift.py
Authors: Rolf, Claude
Version: 10.8.4
Status: Production Engine
Date: 2026-12-09
Implementation Choices (CRP-400, operator 2026-12-09): replaces the lost scratch Test-ClaudeAdapterDrift.ps1 named in the
         RULE-AUTH-001 [Claude] annotation. Run only where drift can arise: Submit-ReviewResult.ps1 calls it for an LCM_AI
         commit whose staged manifest touches .agents/rules/, .claude/rules/ or the hash table; any finding refuses the
         commit. --update-hashes rewrites the hash table after an accepted canonical rule change (no hand edits).
         The tier map mirrors RULE-AUTH-004. Retired together with the adapter copy by CRP-339 (one rule set).
Usage:
  lcm_rule_drift.py [--root ROOT]                  check (exit 0 = no drift, 1 = findings)
  lcm_rule_drift.py --update-hashes [--root ROOT]  rewrite the hash table rows, then check
"""

import argparse
import hashlib
import re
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


def default_root() -> Path:
    # RULE-PY-007: workspace root = two levels above this file (LCM_Inventory/tools/).
    return Path(__file__).resolve().parents[2]


def short_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()[:16]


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
    return findings


def update_hashes(lcm_ai: Path) -> int:
    hash_table = lcm_ai / '.claude' / 'translation' / 'CANONICAL_HASHES.md'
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
    parser.add_argument('--update-hashes', action='store_true', help='rewrite the hash table rows, then check')
    args = parser.parse_args()
    lcm_ai = args.root / 'LCM_AI'
    if args.update_hashes:
        print(f'[INFO] hash table rows updated: {update_hashes(lcm_ai)}')
    findings = check(lcm_ai)
    for finding in findings:
        print('[DRIFT] ' + finding)
    if findings:
        print(f'[FAIL] {len(findings)} drift finding(s) between .agents/rules and .claude/rules.')
        return 1
    print('[OK] No drift between .agents/rules and .claude/rules.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
