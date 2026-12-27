#!/usr/bin/env python3
"""
Module: tools/lcm_status_control.py
Purpose: Status Control (APP-002, CRP-266): which lifecycle actions a target allows, why not, and what an action would
         change. Read-only; transitions and actions come from the lifecycle tables of proposals.db (CRP-398).
Path: LCM_Inventory/tools/lcm_status_control.py
Authors: Rolf, Claude
Version: 10.8.0
Date: 2026-12-27
Implementation Choices (CRP-266 step 1):
  - Targets: one item (CRP-nnn, BUG-nnn or nnn) or one cohort (COH-nnn); the workspace target (flow switches, FIX) is
    a later step.
  - All or nothing: an action is allowed on a cohort only when every member allows it.
  - The revision covers what the decision depends on; a preview with an older revision is refused (stale_revision).
  - The state an action leads to is command semantics (ACTION_TARGET), not lifecycle vocabulary.
Usage: lcm_status_control.py state <target> | preview <target> <action> [--revision R] [-h]
"""

import argparse
import hashlib
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # RULE-PY-007: sibling helpers also under -I

ACTION_TARGET = {'do': 'in_progress', 'verify': 'verified', 'bcr': 'in_review', 'complete': 'completed'}
ACTION_TARGET.update({'push': 'pushed', 'hold': 'held', 'withdraw': 'withdrawn', 'supersede': 'superseded'})
ACTION_TARGET.update({'reset': 'suggested', 'reinstate': 'suggested', 'reopen': 'in_progress', 'reject': 'rejected'})
UNCHANGED = ('edit', 'view', 'commit')  # actions that move no item
COHORT_ACTIONS = ('do', 'verify', 'bcr', 'complete', 'push', 'hold', 'reopen', 'withdraw')


class ControlError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def load_model():
    """(lifecycle model, ledger document) from the live databases."""
    import lcm_lifecycle_tables
    import lcm_proposal_store
    import sqlite3
    ledger_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'proposals', 'proposals.db')
    conn = sqlite3.connect('file:' + ledger_path.replace('\\', '/') + '?mode=ro', uri=True, timeout=5)
    try:
        tables = lcm_lifecycle_tables.table_model(conn)
        # each transition comes with the file that states it
        model = {'actions': tables['actions'],
                 'transitions': {k: [t[0] for t in v] for k, v in tables['transitions'].items()}}
    finally:
        conn.close()
    return model, lcm_proposal_store.export_document(ledger_path)


def identity(item):
    kind = 'BUG' if str(item.get('cr_id') or item.get('crp_id') or '').upper().startswith('BUG') else 'CRP'
    return '{0}-{1:03d}'.format(kind, int(item['id']))


def resolve(target, ledger):
    """(kind, identity, member items) of a target."""
    items = {int(p['id']): p for p in ledger.get('proposals', [])}
    text = str(target or '').strip().upper()
    if text.startswith('COH-'):
        cohort = next((c for c in ledger.get('review_cohorts', []) if str(c.get('id', '')).upper() == text), None)
        if cohort is None:
            raise ControlError('unknown_target', 'no review cohort ' + text)
        return 'COH', text, [items[int(i)] for i in cohort.get('proposal_ids', []) if int(i) in items]
    match = re.fullmatch(r'(?:CRP-|BUG-)?(\d+)', text)
    if not match or int(match[1]) not in items:
        raise ControlError('unknown_target', 'no item or cohort ' + (text or '(empty)'))
    item = items[int(match[1])]
    return 'CRP', identity(item), [item]


def revision_of(members):
    basis = [[int(p['id']), p.get('state'), p.get('bcr_disposition'), bool(p.get('bcr_bypass_authorized'))] for p in members]
    return hashlib.sha256(json.dumps(sorted(basis), default=str).encode('utf-8')).hexdigest()[:16]


def member_change(item, action, model):
    """(to state or None, reason why not or '') of one action on one item."""
    state = str(item.get('state') or '')
    if action not in model['actions'].get(state, []):
        return None, "'{0}' is not an action of state '{1}'".format(action, state)
    if action in UNCHANGED:
        return state, ''
    to = item.get('resume_state') if action == 'continue' else ACTION_TARGET.get(action)
    if not to or to not in model['transitions'].get(state, []):
        return None, "'{0}' cannot move from '{1}'".format(action, state)
    if action == 'complete' and not (item.get('bcr_disposition') or item.get('bcr_bypass_authorized')):
        return None, 'no recorded review disposition and no authorized bypass'
    return to, ''


def preview(target, action, model, ledger, expected_revision=''):
    """What the action would change; changes nothing."""
    kind, name, members = resolve(target, ledger)
    revision = revision_of(members)
    result = {'target': {'kind': kind, 'identity': name}, 'action': action, 'revision': revision,
              'allowed': False, 'changes': [], 'errors': []}
    if expected_revision and expected_revision != revision:
        result['errors'].append({'code': 'stale_revision', 'identity': name, 'message': 'the target changed; read its state again'})
        return result
    if kind == 'COH' and action not in COHORT_ACTIONS:
        result['errors'].append({'code': 'not_a_cohort_action', 'identity': name, 'message': "'{0}' does not apply to a cohort".format(action)})
        return result
    if not members:
        result['errors'].append({'code': 'empty_target', 'identity': name, 'message': 'the cohort has no members'})
    for item in members:
        to, reason = member_change(item, action, model)
        if reason:
            result['errors'].append({'code': 'not_allowed', 'identity': identity(item), 'message': reason})
        else:
            result['changes'].append({'identity': identity(item), 'from': item.get('state'), 'to': to})
    result['allowed'] = not result['errors']
    if not result['allowed']:
        result['changes'] = []
    return result


def state(target, model, ledger):
    """The target's members, revision and every action of the members with its availability."""
    kind, name, members = resolve(target, ledger)
    names = []
    for item in members:
        names += [a for a in model['actions'].get(str(item.get('state') or ''), []) if a not in names]
    actions = []
    for action in names:
        outcome = preview(name, action, model, ledger)
        actions.append({'action': action, 'available': outcome['allowed'],
                        'reasons': ['{0}: {1}'.format(e['identity'], e['message']) for e in outcome['errors']]})
    return {'target': {'kind': kind, 'identity': name}, 'revision': revision_of(members),
            'members': [{'identity': identity(p), 'title': p.get('title'), 'state': p.get('state')} for p in members],
            'actions': actions}


def request(operation, params):
    """One typed request (state | preview); errors are structured, never raised."""
    try:
        model, ledger = load_model()
        if operation == 'state':
            return state(params.get('target'), model, ledger)
        return preview(params.get('target'), params.get('action', ''), model, ledger, params.get('revision', ''))
    except ControlError as error:
        return {'errors': [{'code': error.code, 'identity': params.get('target', ''), 'message': str(error)}]}


def main(argv):
    parser = argparse.ArgumentParser(description='Status Control: state and preview of a lifecycle target (read-only).')
    parser.add_argument('operation', choices=['state', 'preview'])
    parser.add_argument('target')
    parser.add_argument('action', nargs='?', default='')
    parser.add_argument('--revision', default='')
    args = parser.parse_args(argv)
    result = request(args.operation, {'target': args.target, 'action': args.action, 'revision': args.revision})
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 3 if result.get('errors') else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
