"""Keep git from writing or deleting through junctions into LCM_AI (BUG-395).

Module: LCM_Inventory/tools/lcm_junction_guard.py
Purpose: Apply and check the per-repository junction guard (non-cone sparse-checkout exclusion of
    every junctioned path), check single-branch state, and raise the git hook alarm.
Path: LCM_Inventory/tools/lcm_junction_guard.py
Authors: Rolf, Claude
Version: 10.8.4
Date: 2026-12-09

Implementation Choices (BUG-395):
    - The guard is git's own sparse-checkout in non-cone mode with the patterns '/*' plus one
      '!/<junction>/' per junctioned path. It is local repository configuration
      (.git/info/sparse-checkout), not tracked, so it changes no methodology or tool behaviour.
      Scratch replay of the 2026-12-08 incident: with the guard, branch switch, fast-forward merge,
      reset --hard and stash leave the junction target intact (git refuses the switch or merge
      instead of writing through the junction).
    - Applying refuses a repository that still tracks files under a junctioned path: setting the
      exclusion would make git delete those files from the working tree, i.e. in LCM_AI.
    - Hook mode is an alarm only: it prints warnings and always exits 0, so it never blocks work.
    - --install-hooks writes one marked, idempotent block at the top of post-checkout, post-merge
      and pre-push in each repository's effective hooks folder (core.hooksPath or .git/hooks);
      existing hook content is kept. The block finds the workspace root relative to the
      repository and calls the interpreter registered in tools.db runtimes (RULE-PY-010).

Caveats:
    - Not covered by the guard: an explicit whole-tree restore from an old commit
      ('git restore --source <old> .', 'git checkout <old> -- .') still writes through a junction,
      because the old paths are not in the current index. The hook alarm detects deleted files in
      the LCM_AI junction targets after checkout and merge; git restore runs no hook.
    - Junctions are discovered up to three directory levels below each repository root; the
      workspace root skips its nested child repositories.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

TOOL_VERSION = '10.8.4'
MAX_DEPTH = 3
LCM_AI_TARGETS = ('.agents', '.claude', '.copilot', 'docs', '.github/agents')


def workspace_root() -> Path:
    """Return the workspace root (the folder that holds LCM_Inventory)."""
    return Path(__file__).resolve().parent.parent.parent


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    """Run git in a repository and capture text output."""
    return subprocess.run(['git', '-C', str(repo), *args], capture_output=True, text=True,
                          encoding='utf-8', errors='replace', check=False)


def list_repositories(root: Path) -> list[Path]:
    """Return the workspace root repository and every direct child repository."""
    repos = [root] if (root / '.git').exists() else []
    for child in sorted(root.iterdir(), key=lambda p: p.name.lower()):
        if child.is_dir() and not child.is_junction() and (child / '.git').exists():
            repos.append(child)
    return repos


def find_junctions(repo: Path, child_repos: set[Path]) -> list[str]:
    """Return the junctioned paths of a repository, relative and with forward slashes."""
    found: list[str] = []

    def walk(folder: Path, depth: int) -> None:
        try:
            entries = list(os.scandir(folder))
        except OSError:
            return
        for entry in entries:
            if not entry.is_dir(follow_symlinks=False) and not Path(entry.path).is_junction():
                continue
            path = Path(entry.path)
            if entry.name == '.git':
                continue
            if path.is_junction():
                found.append(path.relative_to(repo).as_posix())
                continue
            if path in child_repos:
                continue
            if depth < MAX_DEPTH:
                walk(path, depth + 1)

    walk(repo, 1)
    return sorted(found)


def guard_patterns(junctions: list[str]) -> list[str]:
    """Return the sparse-checkout patterns that exclude every junctioned path."""
    return ['/*'] + ['!/{0}/'.format(j) for j in junctions]


def current_patterns(repo: Path) -> list[str]:
    """Return the active sparse-checkout patterns, empty when the guard is off."""
    enabled = git(repo, 'config', '--get', 'core.sparseCheckout').stdout.strip().lower()
    if enabled != 'true':
        return []
    return [line.strip() for line in git(repo, 'sparse-checkout', 'list').stdout.splitlines() if line.strip()]


def repo_status(repo: Path, junctions: list[str]) -> list[str]:
    """Return the findings for one repository (empty list = OK)."""
    findings: list[str] = []
    active = current_patterns(repo)
    for pattern in guard_patterns(junctions):
        if pattern not in active:
            findings.append('guard pattern missing: {0}'.format(pattern))
    branch = git(repo, 'branch', '--show-current').stdout.strip()
    if branch != 'main':
        findings.append("current branch is '{0}', not main".format(branch or 'detached HEAD'))
    others = [b for b in git(repo, 'branch', '--format=%(refname:short)').stdout.split() if b != 'main']
    if others:
        findings.append('local branches besides main: {0}'.format(', '.join(others)))
    for junction in junctions:
        tracked = git(repo, 'ls-files', '--', junction + '/').stdout.split('\n')
        count = len([t for t in tracked if t.strip()])
        if count:
            findings.append('{0} files tracked under junction {1}/'.format(count, junction))
    return findings


def lcm_ai_deletions(root: Path) -> list[str]:
    """Return tracked LCM_AI files under junction targets that are missing on disk."""
    lcm_ai = root / 'LCM_AI'
    if not (lcm_ai / '.git').exists():
        return []
    out = git(lcm_ai, 'ls-files', '--deleted', '--', *LCM_AI_TARGETS).stdout
    return [line for line in out.splitlines() if line.strip()]


def inventory(root: Path) -> list[tuple[Path, list[str]]]:
    """Return every repository with its junctioned paths."""
    repos = list_repositories(root)
    children = {r for r in repos if r != root}
    return [(r, find_junctions(r, children if r == root else set())) for r in repos]


def cmd_apply(root: Path) -> int:
    """Set the guard in every repository that has junctions."""
    failures = 0
    for repo, junctions in inventory(root):
        if not junctions:
            continue
        name = repo.name
        tracked = [j for j in junctions if git(repo, 'ls-files', '--', j + '/').stdout.strip()]
        if tracked:
            print('[REFUSED] {0}: still tracks files under {1}; untrack them first.'.format(name, ', '.join(tracked)))
            failures += 1
            continue
        patterns = guard_patterns(junctions)
        result = git(repo, 'sparse-checkout', 'set', '--no-cone', *patterns)
        if result.returncode != 0 or current_patterns(repo) != patterns:
            print('[ERROR] {0}: sparse-checkout set failed: {1}'.format(name, (result.stderr or '').strip()))
            failures += 1
            continue
        print('[OK] {0}: guard set ({1})'.format(name, ' '.join(patterns[1:])))
    return 1 if failures else 0


def cmd_check(root: Path) -> int:
    """Report guard, branch and LCM_AI integrity findings for the workspace."""
    problems = 0
    for repo, junctions in inventory(root):
        if not junctions:
            continue
        findings = repo_status(repo, junctions)
        if findings:
            problems += 1
            for finding in findings:
                print('[WARN] {0}: {1}'.format(repo.name, finding))
    deleted = lcm_ai_deletions(root)
    for path in deleted:
        print('[ALARM] LCM_AI file missing on disk: {0}'.format(path))
    if not problems and not deleted:
        print('[OK] Junction guard active, single branch main, LCM_AI junction targets complete.')
    return 1 if (problems or deleted) else 0


def cmd_hook(root: Path, hook: str) -> int:
    """Alarm for the repository the hook runs in; never blocks (always exit 0)."""
    top = git(Path.cwd(), 'rev-parse', '--show-toplevel').stdout.strip()
    repo = Path(top) if top else Path.cwd()
    repos = list_repositories(root)
    children = {r for r in repos if r != root}
    junctions = find_junctions(repo, children if repo.resolve() == root.resolve() else set())
    lines = ['{0}: {1}'.format(repo.name, f) for f in repo_status(repo, junctions)]
    lines += ['LCM_AI file missing on disk: {0}'.format(p) for p in lcm_ai_deletions(root)]
    if lines:
        bar = '=' * 74
        print(bar, file=sys.stderr)
        print(' LCM JUNCTION GUARD ALARM ({0}, BUG-395)'.format(hook), file=sys.stderr)
        for line in lines:
            print('  ' + line, file=sys.stderr)
        print(' Stop and tell the operator before any further git command.', file=sys.stderr)
        print(bar, file=sys.stderr)
    return 0


HOOK_NAMES = ('post-checkout', 'post-merge', 'pre-push')
BLOCK_BEGIN = '# >>> LCM junction alarm (BUG-395) >>>'
BLOCK_END = '# <<< LCM junction alarm (BUG-395) <<<'


def registered_python(root: Path) -> str:
    """Return the registered interpreter path (tools.db runtimes, RULE-PY-010)."""
    resolver = root / 'LCM_Inventory' / 'tools' / 'Get-LcmRuntime.py'
    result = subprocess.run([sys.executable, '-I', str(resolver), 'get', 'python'], capture_output=True,
                            text=True, check=False)
    path = result.stdout.strip()
    if result.returncode != 0 or not path:
        raise RuntimeError('python runtime not resolvable via Get-LcmRuntime.py')
    return Path(path).as_posix()


def alarm_block(hook: str, python: str) -> str:
    """Return the shell block that runs the alarm; the workspace root is found relative to the repository."""
    return '\n'.join([
        BLOCK_BEGIN,
        '# Alarm only (always continues): junction guard, single branch main, LCM_AI integrity.',
        'lcm_root=$(git rev-parse --show-toplevel 2>/dev/null)',
        'while [ -n "$lcm_root" ] && [ ! -d "$lcm_root/LCM_Inventory" ] && [ "$lcm_root" != "$(dirname "$lcm_root")" ]; do',
        '    lcm_root=$(dirname "$lcm_root")',
        'done',
        'if [ -f "$lcm_root/LCM_Inventory/tools/lcm_junction_guard.py" ] && [ -x "{0}" ]; then'.format(python),
        '    "{0}" -I "$lcm_root/LCM_Inventory/tools/lcm_junction_guard.py" --hook {1} < /dev/null || true'.format(python, hook),
        'fi',
        BLOCK_END,
    ])


def hooks_dir(repo: Path) -> Path:
    """Return the effective hooks folder of a repository."""
    configured = git(repo, 'config', '--get', 'core.hooksPath').stdout.strip()
    if configured:
        path = Path(configured)
        return path if path.is_absolute() else repo / path
    return Path(git(repo, 'rev-parse', '--absolute-git-dir').stdout.strip()) / 'hooks'


def install_hook(path: Path, block: str) -> str:
    """Insert or refresh the alarm block after the shebang line; returns the action taken."""
    if path.exists():
        text = path.read_text(encoding='utf-8')
        newline = '\r\n' if '\r\n' in text else '\n'
        lines = text.replace('\r\n', '\n').split('\n')
        if BLOCK_BEGIN in lines and BLOCK_END in lines:
            start, end = lines.index(BLOCK_BEGIN), lines.index(BLOCK_END)
            lines[start:end + 1] = block.split('\n')
            action = 'refreshed'
        else:
            insert_at = 1 if lines and lines[0].startswith('#!') else 0
            lines[insert_at:insert_at] = block.split('\n')
            action = 'inserted'
        new_text = newline.join(lines)
        if new_text == text:
            return 'unchanged'
        path.write_bytes(new_text.encode('utf-8'))
        return action
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(('#!/bin/sh\n' + block + '\nexit 0\n').encode('utf-8'))
    return 'created'


def cmd_install_hooks(root: Path) -> int:
    """Install the alarm block into post-checkout, post-merge and pre-push of every repository with junctions."""
    python = registered_python(root)
    for repo, junctions in inventory(root):
        if not junctions:
            continue
        folder = hooks_dir(repo)
        actions = ['{0} {1}'.format(h, install_hook(folder / h, alarm_block(h, python))) for h in HOOK_NAMES]
        print('[OK] {0} ({1}): {2}'.format(repo.name, folder.relative_to(repo).as_posix(), ', '.join(actions)))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description='LCM junction guard (BUG-395): keep git from writing through junctions into LCM_AI.')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--apply', action='store_true', help='set the guard in every repository with junctions')
    group.add_argument('--install-hooks', action='store_true',
                       help='install the alarm into post-checkout, post-merge and pre-push of every repository')
    group.add_argument('--check', action='store_true', help='report guard, branch and LCM_AI integrity (exit 1 on findings)')
    group.add_argument('--hook', metavar='NAME', help='git hook alarm for the current repository (always exit 0)')
    parser.add_argument('--root', type=Path, default=workspace_root(), help='workspace root (default: derived from this file)')
    args = parser.parse_args()
    root = args.root.resolve()
    if args.apply:
        return cmd_apply(root)
    if args.install_hooks:
        return cmd_install_hooks(root)
    if args.check:
        return cmd_check(root)
    return cmd_hook(root, args.hook)


if __name__ == '__main__':
    sys.exit(main())
