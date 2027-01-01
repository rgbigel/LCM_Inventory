#!/usr/bin/env python3
"""
Module: tests/test_lcm_status_control.py
Purpose: Tests of Status Control (CRP-266): availability with reasons, all-or-nothing cohorts, stale revision, execution, contracts.
Path: LCM_Inventory/tests/test_lcm_status_control.py
Authors: Rolf, Claude
Version: 11.0.0
Date: 2026-12-29 18:45:17
"""

import json
import os
import sys
import unittest

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import lcm_status_control as control  # noqa: E402

MODEL = {'actions': {'verified': ['bcr', 'hold'], 'in_review': ['complete', 'hold']},
         'transitions': {'verified': ['in_review', 'held'], 'in_review': ['completed', 'held']}}


def ledger(*states, disposition=None):
    items = [{'id': n, 'crp_id': 'CRP-%d' % n, 'title': 't', 'state': s, 'bcr_disposition': disposition}
             for n, s in enumerate(states, 1)]
    return {'proposals': items, 'review_cohorts': [{'id': 'COH-1', 'proposal_ids': [p['id'] for p in items]}]}


class StatusControlTests(unittest.TestCase):
    def test_cohort_is_all_or_nothing(self):
        result = control.preview('COH-1', 'complete', MODEL, ledger('verified', 'in_review'))
        self.assertEqual((result['allowed'], result['changes']), (False, []))
        self.assertEqual([e['identity'] for e in result['errors']], ['CRP-001'])
        result = control.preview('COH-1', 'hold', MODEL, ledger('verified', 'in_review'))
        self.assertEqual([c['to'] for c in result['changes']], ['held', 'held'])

    def test_completion_is_blocked_by_review_obligations_only(self):
        data = ledger('in_review')
        self.assertTrue(control.preview('1', 'complete', MODEL, data)['allowed'])
        data['review_obligation_ledger'] = {'entries': [{'id': 'O1', 'proposal_id': 1, 'status': 'open'}]}
        self.assertFalse(control.preview('1', 'complete', MODEL, data)['allowed'])
        self.assertTrue(control.preview('1', 'bcr', MODEL, data, obligation='O1')['allowed'])

    def test_cohort_gate_proceed_list_and_priority(self):
        model = {'actions': {}, 'transitions': {'suggested': ['in_progress'], 'in_progress': ['verified']}}
        data = ledger('suggested', 'in_progress')
        self.assertEqual([c['to'] for c in control.preview('COH-1', 'do', model, data)['changes']], ['in_progress'] * 2)
        self.assertEqual([c['to'] for c in control.preview('1,2', 'proceed', model, data)['changes']], ['in_progress', 'verified'])
        self.assertEqual(control.preview('1', 'priority', model, data, value='11')['errors'][0]['code'], 'invalid_value')

    def test_cohort_membership(self):
        data = ledger('verified', 'verified', 'verified')
        data['review_cohorts'] = [{'id': 'COH-1', 'state': 'open', 'prime_proposal_id': 1, 'proposal_ids': [1, 2]}]
        check = lambda target, action: control.preview(target, action, MODEL, data)
        self.assertEqual(check('3', 'cohort-add')['changes'][0]['to'], '1,2,3')
        self.assertEqual(check('3', 'cohort-create')['changes'][0]['to'], 'paused')
        self.assertFalse(check('1', 'cohort-remove')['allowed'])
        self.assertEqual(check('COH-1', 'cohort-close')['changes'][0]['to'], 'closed')
        data['review_cohorts'].append({'id': 'COH-3', 'state': 'paused', 'proposal_ids': [3], 'created_at': '1'})
        self.assertEqual(check('COH-1', 'cohort-hold')['changes'][1], {'identity': 'COH-3', 'from': 'paused', 'to': 'open'})
        data['review_cohorts'].pop()
        calls = []
        revision = check('3', 'cohort-add')['revision']
        control.execute('3', 'cohort-add', revision, lambda: (MODEL, data), lambda a: (calls.append(a), (0, ''))[1])
        self.assertEqual(calls, [['-Action', 'cohort', '-CohortAction', 'add', '-CohortId', 'COH-1',
                                  '-TargetExpression', '3', '-Confirm']])

    def test_stale_revision_and_unknown_target(self):
        old = control.state('1', MODEL, ledger('verified'))['revision']
        result = control.preview('1', 'hold', MODEL, ledger('in_review'), old)
        self.assertEqual(result['errors'][0]['code'], 'stale_revision')
        with self.assertRaises(control.ControlError):
            control.preview('99', 'hold', MODEL, ledger('verified'))

    def test_execute_runs_only_allowed_current_requests(self):
        calls, states = [], ['verified']

        def load():
            return MODEL, ledger(*states)

        def run(arguments):
            calls.append(arguments)
            states[0] = 'held'
            return 0, 'done'

        revision = control.state('1', MODEL, ledger('verified'))['revision']
        for action, given in (('hold', ''), ('hold', 'old'), ('complete', revision)):
            self.assertFalse(control.execute('1', action, given, load, run)['executed'])
        self.assertEqual(calls, [])
        result = control.execute('1', 'hold', revision, load, run, details='why; not now')
        self.assertEqual(calls, [['-Action', 'hold', '-TargetExpression', '1', '-Details', 'why; not now']])
        self.assertEqual((result['errors'], result['changes'][0]['to']), ([], 'held'))
        with open(os.path.join(ROOT, 'config', 'contracts.json'), encoding='utf-8') as handle:
            required = json.load(handle)['contracts']['control_execute']['response']['required']
        self.assertEqual(sorted(required + ['output']), sorted(result))

    def test_execute_reports_a_result_that_differs(self):
        revision = control.state('1', MODEL, ledger('verified'))['revision']
        result = control.execute('1', 'hold', revision, lambda: (MODEL, ledger('verified')), lambda a: (1, 'boom'))
        self.assertEqual([e['code'] for e in result['errors']], ['execution_failed', 'result_differs'])

    def test_workspace_switches(self):
        data = ledger('verified')
        self.assertEqual(control.preview('workspace', 'granularity', MODEL, data, value='tight')['changes'],
                         [{'identity': 'granularity', 'from': 'coarse', 'to': 'tight'}])
        self.assertEqual(control.preview('workspace', 'mode', MODEL, data, value='x')['errors'][0]['code'], 'invalid_value')
        data['session_state'] = {'operating_mode': control.HALT}
        self.assertFalse(control.preview('workspace', 'implement', MODEL, data)['allowed'])
        self.assertTrue(control.preview('workspace', 'reset-breaker', MODEL, data)['allowed'])
        calls = []
        revision = control.state('workspace', MODEL, ledger('verified'))['revision']
        control.execute('workspace', 'doit-mode', revision, lambda: (MODEL, ledger('verified')),
                        lambda a: (calls.append(a), (0, ''))[1], value='active')
        self.assertEqual(calls, [['-Action', 'doit-mode', '-SwitchState', 'active']])

    def test_fix_actions(self):
        data = ledger('verified', 'verified')
        self.assertEqual(control.preview('1', 'immediately', MODEL, data)['changes'][0]['to'], 'completed')
        data['review_cohorts'][0]['state'] = 'open'
        self.assertEqual(control.preview('1', 'immediately', MODEL, data)['changes'][0]['to'], 'verified')
        self.assertEqual(control.preview('COH-1', 'immediately', MODEL, data)['errors'][0]['code'], 'not_a_cohort_action')
        model = {'actions': {'verified': ['withdraw']}, 'transitions': {'verified': ['withdrawn']}}
        revision = control.state('1', model, ledger('verified'))['revision']
        result = control.execute('1', 'retire', revision, lambda: (model, ledger('verified')), lambda a: self.fail())
        self.assertEqual(result['errors'][0]['code'], 'reason_required')

    def test_responses_hold_the_contract_keys(self):
        with open(os.path.join(ROOT, 'config', 'contracts.json'), encoding='utf-8') as handle:
            contracts = json.load(handle)['contracts']
        data = ledger('verified')
        for name, response in (('control_state', control.state('1', MODEL, data)),
                               ('control_preview', control.preview('1', 'bcr', MODEL, data))):
            self.assertEqual(sorted(contracts[name]['response']['required']), sorted(response))

    def test_live_model_allows_the_review_of_a_verified_item(self):
        model, _ = control.load_model()
        self.assertTrue(control.preview('1', 'bcr', model, ledger('verified'))['allowed'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
