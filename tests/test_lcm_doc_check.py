"""
Module: tests/test_lcm_doc_check.py
Purpose: Unit tests for tools/lcm_doc_check.py (documentation subjects, audit findings, completion gate).
Path: LCM_Inventory/tests/test_lcm_doc_check.py
Authors: Rolf, Claude
Version: 11.0.0
Date: 2026-12-30 20:13:51
Implementation Choices (BUG-403): stdlib unittest on throw-away git repositories; the module's workspace root and
  proposals folder are redirected to a temporary folder. Run: python -I -m unittest discover -s LCM_Inventory/tests -p "test_*.py"
"""

import contextlib
import importlib.util
import io
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'lcm_doc_check.py')
_spec = importlib.util.spec_from_file_location('lcm_doc_check', TOOL)
doc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(doc)


def run_git(repo, *args):
    subprocess.run(['git', '-C', str(repo)] + list(args), check=True, capture_output=True)


class ClassificationTests(unittest.TestCase):

    def test_functional_code(self):
        self.assertTrue(doc.is_functional_code('tools/Invoke-X.ps1'))
        self.assertTrue(doc.is_functional_code('modules/LcmX.psm1'))
        self.assertTrue(doc.is_functional_code('tools/lcm_x.py'))

    def test_not_documentation_subjects(self):
        for path in ('DoT/BCR.cmd', 'data/x.json', 'logs/a.ps1', 'scratch/t.py', 'tests/x.Tests.ps1', 'src/do/auth_test.go',
                     'tools/test_x.py', 'modules/X.Tests.ps1',
                     'docs/Proposals/401_BUG-x/Walkthrough BUG-401.md'):
            self.assertFalse(doc.is_functional_code(path), path)
        self.assertFalse(doc.is_main_doc('docs/Proposals/403_BUG-x/Specification BUG-403.md'))

    def test_main_documents(self):
        for path in ('docs/Architecture.md', 'docs/Requirements.md', 'docs/Implementation.md', 'README.md',
                     'install/Installation.md', 'docs/DataDesign-Proposals.md', 'docs/App#1-X/Implementation.md'):
            self.assertTrue(doc.is_main_doc(path), path)


class RepositoryTests(unittest.TestCase):

    def setUp(self):
        self.work = Path(tempfile.mkdtemp(prefix='lcm-doc-'))
        self.saved = (doc.WORKSPACE_ROOT, doc.PROPOSALS_DIR)
        doc.WORKSPACE_ROOT = self.work
        doc.PROPOSALS_DIR = self.work / 'LCM_Inventory' / 'docs' / 'Proposals'
        self.repo = self.work / 'RepoX'
        (self.repo / 'tools').mkdir(parents=True)
        (self.repo / 'docs').mkdir()
        (self.repo / 'DoT').mkdir()
        run_git(self.repo, 'init', '-q')
        run_git(self.repo, 'config', 'user.email', 'test@example.invalid')
        run_git(self.repo, 'config', 'user.name', 'test')
        (self.repo / 'tools' / 'Invoke-Alpha.ps1').write_text('# alpha\n', encoding='utf-8')
        (self.repo / 'tools' / 'Invoke-Beta.ps1').write_text('# beta\n', encoding='utf-8')
        (self.repo / 'DoT' / 'Alpha.cmd').write_text('@echo off\r\n', encoding='utf-8')
        (self.repo / 'docs' / 'Implementation.md').write_text('# Impl\n\n`Invoke-Alpha.ps1` does alpha.\n', encoding='utf-8')
        run_git(self.repo, 'add', '-A')
        run_git(self.repo, 'commit', '-q', '-m', 'base')

    def tearDown(self):
        doc.WORKSPACE_ROOT, doc.PROPOSALS_DIR = self.saved
        shutil.rmtree(self.work, ignore_errors=True)

    def gate(self, items=()):
        with contextlib.redirect_stdout(io.StringIO()):
            return doc.gate(['RepoX'], list(items))

    def test_audit_lists_undocumented_code_but_not_runtime(self):
        report = doc.audit('RepoX')
        self.assertEqual(report['functional_code_files'], 2)
        self.assertEqual([u['file'] for u in report['undocumented']], ['tools/Invoke-Beta.ps1'])

    def test_audit_stale_until_description_changes_on_disk(self):
        time.sleep(1.2)  # the code commit must be at least one second later than the documentation commit
        (self.repo / 'tools' / 'Invoke-Alpha.ps1').write_text('# alpha v2\n', encoding='utf-8')
        run_git(self.repo, 'add', '-A')
        run_git(self.repo, 'commit', '-q', '-m', 'code later')
        self.assertEqual([s['file'] for s in doc.audit('RepoX')['stale']], ['tools/Invoke-Alpha.ps1'])
        (self.repo / 'docs' / 'Implementation.md').write_text('# Impl\n\n`Invoke-Alpha.ps1` does alpha v2.\n', encoding='utf-8')
        self.assertEqual(doc.audit('RepoX')['stale'], [])

    def test_gate_passes_without_code_change_and_for_runtime_only(self):
        self.assertEqual(self.gate(), 0)
        (self.repo / 'DoT' / 'Alpha.cmd').write_text('@echo off\r\nrem x\r\n', encoding='utf-8')
        self.assertEqual(self.gate(), 0)

    def test_gate_refuses_code_without_documentation(self):
        (self.repo / 'tools' / 'Invoke-Alpha.ps1').write_text('# alpha changed\n', encoding='utf-8')
        self.assertEqual(self.gate(['BUG-999']), 1)

    def test_gate_passes_code_with_documentation(self):
        (self.repo / 'tools' / 'Invoke-Alpha.ps1').write_text('# alpha changed\n', encoding='utf-8')
        (self.repo / 'docs' / 'Implementation.md').write_text('# Impl\n\n`Invoke-Alpha.ps1` does more.\n', encoding='utf-8')
        self.assertEqual(self.gate(['BUG-999']), 0)

    def test_header_stamp_only_does_not_count_as_documentation(self):
        (self.repo / 'tools' / 'Invoke-Alpha.ps1').write_text('# alpha changed\n', encoding='utf-8')
        (self.repo / 'docs' / 'Implementation.md').write_text('# Impl\nDate: 2026-12-12 10:00:00\n\n`Invoke-Alpha.ps1` does alpha.\n', encoding='utf-8')
        run_git(self.repo, 'add', '-A')
        run_git(self.repo, 'commit', '-q', '-m', 'stamp baseline')
        (self.repo / 'tools' / 'Invoke-Alpha.ps1').write_text('# alpha changed again\n', encoding='utf-8')
        (self.repo / 'docs' / 'Implementation.md').write_text('# Impl\nDate: 2026-12-12 11:00:00\n\n`Invoke-Alpha.ps1` does alpha.\n', encoding='utf-8')
        self.assertEqual(self.gate(['BUG-999']), 1)

    def test_gate_passes_with_bundle_statement(self):
        (self.repo / 'tools' / 'Invoke-Alpha.ps1').write_text('# alpha changed\n', encoding='utf-8')
        bundle = doc.PROPOSALS_DIR / '999_BUG-Test'
        bundle.mkdir(parents=True)
        (bundle / 'Walkthrough BUG-999.md').write_text('Documentation impact: none (comment typo only)\n', encoding='utf-8')
        self.assertEqual(self.gate(['BUG-999']), 0)
        self.assertEqual(self.gate(['BUG-998']), 1)

    def test_bare_statement_without_reason_is_not_accepted(self):
        (self.repo / 'tools' / 'Invoke-Alpha.ps1').write_text('# alpha changed\n', encoding='utf-8')
        bundle = doc.PROPOSALS_DIR / '999_BUG-Test'
        bundle.mkdir(parents=True)
        (bundle / 'Walkthrough BUG-999.md').write_text('Documentation impact: none\n', encoding='utf-8')
        self.assertEqual(self.gate(['BUG-999']), 1)


    def add_app(self, table='| REQ-X-001 alpha | TestAlpha |\n'):
        app = self.repo / 'docs' / 'App#1-Alpha'
        app.mkdir()
        (self.repo / 'src').mkdir()
        (self.repo / 'src' / 'a_test.go').write_text('func TestAlpha() {}\n', encoding='utf-8')
        (app / 'Requirements.md').write_text('# R\n\n- **REQ-X-001**: alpha.\n', encoding='utf-8')
        (app / 'Implementation.md').write_text(
            '# I\n\n## Constituent Manifest\n\n| Path | Role |\n|:--|:--|\n| tools/Invoke-Alpha.ps1 | a |\n\n'
            '## Requirements and tests\n\n| Requirement | Tests |\n|:--|:--|\n' + table, encoding='utf-8')
        run_git(self.repo, 'add', '-A')
        run_git(self.repo, 'commit', '-q', '-m', 'app')
        (self.repo / 'tools' / 'Invoke-Alpha.ps1').write_text('# alpha changed\n', encoding='utf-8')
        return app

    def test_app_file_needs_the_app_documents(self):
        app = self.add_app()
        (self.repo / 'docs' / 'Implementation.md').write_text('# Impl\n\nother text\n', encoding='utf-8')
        self.assertEqual(self.gate(['BUG-999']), 1)
        with (app / 'Implementation.md').open('a', encoding='utf-8') as handle:
            handle.write('\nAlpha now does more.\n')
        self.assertEqual(self.gate(['BUG-999']), 0)

    def test_app_table_must_be_complete_and_name_existing_tests(self):
        app = self.add_app('| REQ-X-001 alpha | TestMissing |\n')
        with (app / 'Implementation.md').open('a', encoding='utf-8') as handle:
            handle.write('\nchanged\n')
        self.assertEqual(self.gate(['BUG-999']), 1)
        self.assertEqual(doc.table_findings('RepoX', app), ['test TestMissing named in the table does not exist'])
        (app / 'Requirements.md').write_text('# R\n\n- **REQ-X-001**: a.\n- **REQ-X-002**: b.\n', encoding='utf-8')
        self.assertIn('REQ-X-002 is not in the requirements-and-tests table', doc.table_findings('RepoX', app))


if __name__ == '__main__':
    unittest.main()
