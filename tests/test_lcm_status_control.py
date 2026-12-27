#!/usr/bin/env python3
"""
Module: tests/test_lcm_status_control.py
Purpose: Tests of Status Control (CRP-266): availability with reasons, all-or-nothing cohorts, stale revision, contracts.
Path: LCM_Inventory/tests/test_lcm_status_control.py
Authors: Rolf, Claude
Version: 10.8.0
Date: 2026-12-27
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
        result = control.preview('COH-1', 'bcr', MODEL, ledger('verified', 'in_review'))
        self.assertEqual((result['allowed'], result['changes']), (False, []))
        self.assertEqual([e['identity'] for e in result['errors']], ['CRP-002'])
        result = control.preview('COH-1', 'hold', MODEL, ledger('verified', 'in_review'))
        self.assertEqual([c['to'] for c in result['changes']], ['held', 'held'])

    def test_completion_needs_a_disposition(self):
        actions = control.state('1', MODEL, ledger('in_review'))['actions']
        self.assertEqual([a['available'] for a in actions if a['action'] == 'complete'], [False])
        self.assertTrue(control.preview('1', 'complete', MODEL, ledger('in_review', disposition='Completed'))['allowed'])

    def test_stale_revision_and_unknown_target(self):
        old = control.state('1', MODEL, ledger('verified'))['revision']
        result = control.preview('1', 'hold', MODEL, ledger('in_review'), old)
        self.assertEqual(result['errors'][0]['code'], 'stale_revision')
        with self.assertRaises(control.ControlError):
            control.preview('99', 'hold', MODEL, ledger('verified'))

    def test_responses_hold_the_contract_keys(self):
        with open(os.path.join(ROOT, 'data', 'catalog', 'contracts.json'), encoding='utf-8') as handle:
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
