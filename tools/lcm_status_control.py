#!/usr/bin/env python3
"""
Module: tools/lcm_status_control.py
Purpose: Status Control (APP-002, CRP-266): which lifecycle actions a target allows, why not, and what an action would
         change; execute runs it through Invoke-ProposalAction.ps1. Transitions and actions come from the lifecycle tables of proposals.db (CRP-398).
Path: LCM_Inventory/tools/lcm_status_control.py
Authors: Rolf, Claude
Version: 11.0.1
Date: 2027-01-01 10:08:46
Implementation Choices (CRP-266 step 1):
  - Targets: one item (CRP-nnn, BUG-nnn or nnn), one cohort (COH-nnn) or 'workspace' (the flow switches; the
    action names the switch, --value the wanted setting; the breaker is left only by reset-breaker).
  - FIX actions of one item: force (IMMEDIATELY, from in_progress to in_review; a member of an open cohort is only
    accepted and keeps its state) and retire (withdraw with a documented reason).
  - All or nothing: an action is allowed on several items only when every one allows it.
  - Step 5: an item list 'n,m'; proceed (the next step of the state); priority; review cohort membership
    (cohort-create|add|remove|hold|reopen|close, rules of Set-LcmReviewCohort); a review obligation; the override
    switches of the lifecycle script. A cohort gate leaves a member that is already there unchanged (rules of
    Sync-LcmCohortGateState); completion is blocked by unresolved review obligations, not by a missing disposition
    (Complete-Review.ps1 records it).
  - The revision covers what the decision depends on; a preview with an older revision is refused (stale_revision).
  - The state an action leads to is command semantics (ACTION_TARGET), not lifecycle vocabulary.
  - execute (step 2) requires the revision of the state or preview it rests on, never writes the ledger itself and
    passes every value as its own argument; afterwards the states are read again and compared with the preview.
    push is not executable here (publishing is Invoke-LCM_Push.ps1); edit, view and commit move no item.
Usage: lcm_status_control.py state <target> | preview <target> <action> [--revision R] [--value V] |
       execute <target> <action> --revision R [--details T] [--changes T] [--successor N] [-h]
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # RULE-PY-007: sibling helpers also under -I
import lcm_readiness  # noqa: E402

ACTION_TARGET = {'do': 'in_progress', 'verify': 'verified', 'bcr': 'in_review', 'complete': 'completed'}
ACTION_TARGET.update({'publish': 'pushed', 'hold': 'held', 'withdraw': 'withdrawn', 'supersede': 'superseded'})
ACTION_TARGET.update({'reset': 'suggested', 'reinstate': 'suggested', 'reopen': 'in_progress', 'reject': 'rejected'})
UNCHANGED = ('edit', 'view')  # actions that move no item
COHORT_ACTIONS = ('do', 'proceed', 'verify', 'bcr', 'complete', 'publish', 'hold', 'reopen', 'resume', 'withdraw')
NEXT_STATE = {'suggested': 'in_progress', 'in_progress': 'verified', 'verified': 'in_review', 'in_review': 'completed'}
MAIN_PATH = ('suggested', 'in_progress', 'verified', 'in_review', 'completed', 'pushed')
GATES = {'do': 'in_progress', 'proceed': 'in_progress', 'verify': 'verified'}
MEMBERSHIP = ('create', 'add', 'remove', 'hold', 'resume', 'close')
OVERRIDES = {'immediately': '-Immediately', 'minimal-tests': '-MinimalTests'}


ACTION_SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Invoke-ProposalAction.ps1')
NOT_EXECUTABLE = UNCHANGED + ('publish',)
RUN_TIMEOUT = 570  # seconds, below the daemon's 590
FIX_ACTIONS = ('immediately', 'retire')
FORCE_STATES = ('in_progress', 'verified', 'in_review')  # Complete-Review.ps1: main path, not yet completed
ON_OFF = ('active', 'paused')
SWITCHES = {'mode': ('LCM', ON_OFF, '-Mode'), 'testing-mode': ('Testing', ON_OFF, '-TestingMode'),
            'granularity': ('Review granularity', ('coarse', 'tight'), '-TargetExpression'),
            'doit-mode': ('Continuous flow', ON_OFF, '-SwitchState'),
            'minimal-tests': ('Minimal tests', ON_OFF, '-SwitchState')}
OPERATING = {'analyze': 'READ_ONLY_ANALYSIS', 'implement': 'GOVERNED_IMPLEMENTATION',
             'reset-breaker': 'READ_ONLY_ANALYSIS'}
HALT = 'CIRCUIT_BREAKER_HALT'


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
    ledger = lcm_proposal_store.export_document(ledger_path)
    session = os.path.join(os.path.dirname(os.path.dirname(ledger_path)), 'session_state', 'active_session.json')
    if os.path.isfile(session):
        with open(session, encoding='utf-8-sig') as handle:
            ledger['session_state'] = json.load(handle)
    return model, ledger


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
    matches = [re.fullmatch(r'(?:CRP-|BUG-)?(\d+)', part.strip()) for part in text.split(',')]
    if not all(matches) or any(int(m[1]) not in items for m in matches):
        raise ControlError('unknown_target', 'no item or cohort ' + (text or '(empty)'))
    members = [items[i] for i in dict.fromkeys(int(m[1]) for m in matches)]
    if len(members) == 1:
        return 'CRP', identity(members[0]), members
    return 'LIST', ','.join(str(int(p['id'])) for p in members), members


def revision_of(members):
    basis = [[int(p['id']), p.get('state'), p.get('priority')] for p in members]
    return hashlib.sha256(json.dumps(sorted(basis), default=str).encode('utf-8')).hexdigest()[:16]


def switch_values(ledger):
    minimal = ledger.get('minimal_tests') or ledger.get('test_scope') == 'minimal'
    doit = ledger.get('flow_mode') == 'doit' or ledger.get('always_proceed') is True
    return {'mode': str(ledger.get('lcm_mode') or 'active'),
            'testing-mode': str(ledger.get('testing_mode') or 'active'),
            'granularity': str(ledger.get('review_granularity') or 'coarse'),
            'doit-mode': 'active' if doit else 'paused',
            'minimal-tests': 'active' if minimal else 'paused',
            'operating-mode': str((ledger.get('session_state') or {}).get('operating_mode') or 'GOVERNED_IMPLEMENTATION')}


def workspace_revision(values):
    return hashlib.sha256(json.dumps(values, sort_keys=True).encode('utf-8')).hexdigest()[:16]


def workspace_preview(action, value, ledger, expected_revision):
    values = switch_values(ledger)
    revision = workspace_revision(values)
    result = {'target': {'kind': 'WORKSPACE', 'identity': 'workspace'}, 'action': action, 'revision': revision,
              'allowed': False, 'changes': [], 'errors': []}

    def refuse(code, message):
        result['errors'].append({'code': code, 'identity': 'workspace', 'message': message})
        return result

    if expected_revision and expected_revision != revision:
        return refuse('stale_revision', 'the target changed; read its state again')
    if action in SWITCHES:
        if value not in SWITCHES[action][1]:
            return refuse('invalid_value', '{0} takes {1}'.format(action, ' or '.join(SWITCHES[action][1])))
        name, to = action, value
    elif action in OPERATING:
        name, to = 'operating-mode', OPERATING[action]
        if (values[name] == HALT) != (action == 'reset-breaker'):
            return refuse('not_allowed', "'{0}' is not possible in {1}".format(action, values[name]))
    else:
        return refuse('not_allowed', "'{0}' is not a workspace action".format(action))
    result['allowed'] = True
    result['changes'] = [{'identity': name, 'from': values[name], 'to': to}]
    return result


def workspace_state(ledger):
    values = switch_values(ledger)
    actions = []
    offered = [(a, v) for a, s in SWITCHES.items() for v in s[1] if v != values[a]] + [(a, '') for a in OPERATING]
    for action, value in offered:
        outcome = workspace_preview(action, value, ledger, '')
        actions.append({'action': action, 'value': value, 'available': outcome['allowed'],
                        'reasons': [e['message'] for e in outcome['errors']]})
    return {'target': {'kind': 'WORKSPACE', 'identity': 'workspace'}, 'revision': workspace_revision(values),
            'members': [{'identity': k, 'title': SWITCHES[k][0] if k in SWITCHES else 'Operating mode', 'state': v}
                        for k, v in values.items()],
            'actions': actions}


def obligations(ledger, item_id):
    """Unresolved review obligations of one item."""
    entries = (ledger.get('review_obligation_ledger') or {}).get('entries') or []
    return [e for e in entries if int(e.get('proposal_id', 0)) == int(item_id) and e.get('status') != 'completed']


def cohort_change(item, action, model):
    """(to state or None, reason why not) of a gate action on one cohort member; None for other actions."""
    state = str(item.get('state') or '')
    if action in GATES:
        required = GATES[action]
        if state == required:
            return state, ''
        if state in MAIN_PATH and MAIN_PATH.index(state) > MAIN_PATH.index(required):
            return None, "'{0}' is past the gate state '{1}'".format(state, required)
        if required not in model['transitions'].get(state, []):
            return None, "cannot move from '{0}' to '{1}'".format(state, required)
        return required, ''
    if action == 'bcr' and state == 'in_review':
        return state, ''
    return None


def membership_preview(target, action, ledger, expected_revision):
    """Review cohort membership (rules of Set-LcmReviewCohort); changes name the cohort."""
    verb = action.split('-', 1)[1]
    cohorts = ledger.get('review_cohorts') or []
    opened = [c for c in cohorts if c.get('state') == 'open']
    text = str(target or '').strip().upper()
    basis = [[c.get('id'), c.get('state'), c.get('proposal_ids')] for c in cohorts]
    revision = hashlib.sha256(json.dumps(basis).encode('utf-8')).hexdigest()[:16]
    result = {'target': {'kind': 'COH', 'identity': text}, 'action': action, 'revision': revision,
              'allowed': False, 'changes': [], 'errors': []}

    def refuse(code, message):
        result['errors'].append({'code': code, 'identity': text, 'message': message})
        return result

    def change(name, before, after):
        result['allowed'] = True
        result['target']['identity'] = name
        result['changes'] = [{'identity': name, 'from': before, 'to': after}]
        return result

    def listed(ids):
        return ','.join(str(int(i)) for i in ids)

    if expected_revision and expected_revision != revision:
        return refuse('stale_revision', 'the target changed; read its state again')
    if verb not in MEMBERSHIP:
        return refuse('not_allowed', "'{0}' is not a cohort action".format(action))
    if len(opened) > 1:
        return refuse('not_allowed', 'more than one review cohort is open')
    named = text.startswith('COH-')
    ids = [] if named or not text else [int(p['id']) for p in resolve(text, ledger)[2]]
    if verb == 'create':
        if not ids:
            return refuse('empty_target', 'name the prime item first')
        name = 'COH-{0}'.format(ids[0])
        if any(c.get('id') == name for c in cohorts):
            return refuse('not_allowed', name + ' exists')
        return change(name, 'none', 'paused' if opened else 'open')
    if verb == 'resume':
        idle = [c for c in cohorts if c.get('state') in ('held', 'paused') and (not named or c.get('id') == text)]
        if opened or len(idle) != 1:
            return refuse('not_allowed', 'resume needs no open cohort and exactly one held or paused cohort')
        return change(idle[0]['id'], idle[0]['state'], 'open')
    if not opened or (named and opened[0].get('id') != text):
        return refuse('not_allowed', 'the cohort is not the open review cohort')
    cohort = opened[0]
    current = [int(i) for i in cohort.get('proposal_ids', [])]
    if verb in ('close', 'hold'):
        change(cohort['id'], 'open', 'closed' if verb == 'close' else 'held')
        waiting = sorted((c for c in cohorts if c.get('state') == 'paused'), key=lambda c: str(c.get('created_at') or ''))
        if waiting:  # BUG-471: the oldest paused cohort opens by itself
            result['changes'].append({'identity': waiting[0]['id'], 'from': 'paused', 'to': 'open'})
        return result
    if not ids:
        return refuse('empty_target', 'name the member items')
    if verb == 'add':
        if set(ids) & set(current):
            return refuse('not_allowed', 'already a member: ' + listed(sorted(set(ids) & set(current))))
        return change(cohort['id'], listed(current), listed(current + ids))
    if int(cohort.get('prime_proposal_id') or 0) in ids:
        return refuse('not_allowed', 'the prime item cannot be removed; close the cohort')
    return change(cohort['id'], listed(current), listed([i for i in current if i not in ids]))


def fix_change(item, action, model, ledger):
    state = str(item.get('state') or '')
    if action == 'retire':
        to, reason = member_change(item, 'withdraw', model)
        return to, reason.replace("'withdraw'", "'retire'")
    if state not in FORCE_STATES:
        return None, "'immediately' needs an item in {0}".format(', '.join(FORCE_STATES))
    shared = any(c.get('state') == 'open' and len(c.get('proposal_ids', [])) > 1
                 and int(item['id']) in [int(i) for i in c['proposal_ids']] for c in ledger.get('review_cohorts', []))
    return (state if shared else 'completed'), ''


def member_change(item, action, model):
    """(to state or None, reason why not or '') of one action on one item."""
    state = str(item.get('state') or '')
    if action == 'proceed':
        to = (item.get('resume_state') or 'in_progress') if state == 'held' else NEXT_STATE.get(state)
        if not to or to not in model['transitions'].get(state, []):
            return None, "nothing to proceed to from '{0}'".format(state)
        return to, ''
    if action not in model['actions'].get(state, []):
        return None, "'{0}' is not an action of state '{1}'".format(action, state)
    if action in UNCHANGED:
        return state, ''
    to = item.get('resume_state') if action == 'resume' else ACTION_TARGET.get(action)
    if not to or to not in model['transitions'].get(state, []):
        return None, "'{0}' cannot move from '{1}'".format(action, state)
    return to, ''


def preview(target, action, model, ledger, expected_revision='', value='', obligation=''):
    """What the action would change; changes nothing."""
    if str(target or '').strip().lower() == 'workspace':
        return workspace_preview(action, value, ledger, expected_revision)
    if action.startswith('cohort-'):
        return membership_preview(target, action, ledger, expected_revision)
    kind, name, members = resolve(target, ledger)
    revision = revision_of(members)
    result = {'target': {'kind': kind, 'identity': name}, 'action': action, 'revision': revision,
              'allowed': False, 'changes': [], 'errors': []}
    if expected_revision and expected_revision != revision:
        result['errors'].append({'code': 'stale_revision', 'identity': name, 'message': 'the target changed; read its state again'})
        return result
    if obligation:
        if action not in ('bcr', 'complete') or not any(
                e.get('id') == obligation for p in members for e in obligations(ledger, p['id'])):
            result['errors'].append({'code': 'not_allowed', 'identity': name, 'message': 'no unresolved review obligation ' + obligation})
        result['allowed'] = not result['errors']
        return result
    if action == 'priority':
        if kind != 'CRP' or value not in [str(n) for n in range(11)]:
            result['errors'].append({'code': 'invalid_value', 'identity': name, 'message': 'priority takes one item and 0-10'})
            return result
        result.update(allowed=True, changes=[{'identity': name, 'from': str(members[0].get('priority')), 'to': value}])
        return result
    if kind in ('COH', 'LIST') and action not in COHORT_ACTIONS:  # FIX actions are for one item
        result['errors'].append({'code': 'not_a_cohort_action', 'identity': name, 'message': "'{0}' does not apply to a cohort".format(action)})
        return result
    if not members:
        result['errors'].append({'code': 'empty_target', 'identity': name, 'message': 'the cohort has no members'})
    for item in members:
        gate = cohort_change(item, action, model) if kind == 'COH' else None
        if action in FIX_ACTIONS:
            to, reason = fix_change(item, action, model, ledger)
        else:
            to, reason = gate if gate else member_change(item, action, model)
        if not reason and to == 'completed' and obligations(ledger, item['id']):
            to, reason = None, 'unresolved review obligations'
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
    if str(target or '').strip().lower() == 'workspace':
        return workspace_state(ledger)
    kind, name, members = resolve(target, ledger)
    names = []
    for item in members:
        names += [a for a in model['actions'].get(str(item.get('state') or ''), []) if a not in names]
    if kind == 'CRP':
        names += list(FIX_ACTIONS)
    actions = []
    for action in names:
        outcome = preview(name, action, model, ledger)
        actions.append({'action': action, 'available': outcome['allowed'],
                        'reasons': ['{0}: {1}'.format(e['identity'], e['message']) for e in outcome['errors']]})
    return {'target': {'kind': kind, 'identity': name}, 'revision': revision_of(members),
            'members': [{'identity': identity(p), 'title': p.get('title'), 'state': p.get('state')} for p in members],
            'actions': actions}


def run_action(arguments):
    """Runs the lifecycle script in its own process; (exit code, output)."""
    try:
        done = subprocess.run(['pwsh', '-NoProfile', '-NonInteractive', '-File', ACTION_SCRIPT] + arguments,
                              stdin=subprocess.DEVNULL, capture_output=True, encoding='utf-8', errors='replace',
                              timeout=RUN_TIMEOUT, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    except subprocess.TimeoutExpired:
        return 124, 'no result after {0} s; the action was ended'.format(RUN_TIMEOUT)
    return done.returncode, (done.stdout or '') + (done.stderr or '')


def execute(target, action, expected_revision, load=load_model, run=run_action, details='', successor=0, changes='', value='', obligation='', override=''):
    """Runs an allowed action and reports what changed; a refused request runs nothing."""
    model, ledger = load()
    result = preview(target, action, model, ledger, expected_revision, value, obligation)
    result['executed'] = False
    name = result['target']['identity']

    def refuse(code, message):
        result.update(allowed=False, changes=[])
        result['errors'].append({'code': code, 'identity': name, 'message': message})
        return result

    if not expected_revision:
        return refuse('revision_required', 'execute needs the revision of the state or preview it rests on')
    if action in NOT_EXECUTABLE:
        return refuse('not_executable', "'{0}' is not executed by Status Control".format(action))
    if action == 'supersede' and result['allowed'] and (result['target']['kind'] != 'CRP' or int(successor or 0) <= 0):
        return refuse('successor_required', 'supersede needs one item and its successor')
    if action == 'retire' and result['allowed'] and not details.strip():
        return refuse('reason_required', 'retire needs a documented reason')
    if override and override not in OVERRIDES:
        return refuse('invalid_value', 'unknown override ' + override)
    if not result['allowed']:
        return result
    workspace = result['target']['kind'] == 'WORKSPACE'
    kind = result['target']['kind']
    membership = action.startswith('cohort-')
    expression = name if workspace or membership or kind in ('COH', 'LIST') else str(int(name.split('-')[1]))
    arguments = ['-Action', action, '-TargetExpression', expression]
    if workspace:
        arguments = ['-Action', action] + ([SWITCHES[action][2], value] if action in SWITCHES else [])
    elif membership:
        verb = action.split('-', 1)[1]
        arguments = ['-Action', 'cohort', '-CohortAction', verb]
        if verb != 'create':
            arguments += ['-CohortId', name]
        if verb in ('create', 'add', 'remove'):
            arguments += ['-TargetExpression', ','.join(str(int(p['id'])) for p in resolve(target, ledger)[2])]
        if verb in ('create', 'add'):
            arguments += ['-Confirm']
    elif action == 'priority':
        arguments += ['-Priority', value]
    elif action == 'immediately':
        arguments = ['-Action', 'complete', '-TargetExpression', expression, '-Immediately']
    if kind == 'LIST' and action == 'bcr':
        arguments += ['-Confirm']
    if obligation and action == 'bcr':
        arguments += ['-ReviewObligationId', obligation]
    if override:
        arguments += [OVERRIDES[override]]
    if details and not workspace and not membership:
        arguments += ['-Details', details]
    if changes and action == 'reinstate':
        arguments += ['-Changes', changes]
    if action == 'supersede':
        arguments += ['-SuccessorId', str(int(successor))]
    code, output = run(arguments)
    result['executed'] = True
    result['output'] = output[-4000:]
    _, after = load()
    if workspace:
        states = switch_values(after)
        result['revision'] = workspace_revision(states)
    elif membership:
        cohort = next((c for c in after.get('review_cohorts') or [] if c.get('id') == name), {})
        members = ','.join(str(int(i)) for i in cohort.get('proposal_ids', []))
        states = {c.get('id'): c.get('state') for c in after.get('review_cohorts') or []}
        if action in ('cohort-add', 'cohort-remove'):
            states[name] = members
        result['revision'] = membership_preview(name, action, after, '')['revision']
    else:
        _, _, members = resolve(target, after)
        result['revision'] = revision_of(members)
        states = {identity(p): str(p.get('priority')) if action == 'priority' else p.get('state') for p in members}
    differing = [c['identity'] for c in result['changes'] if states.get(c['identity']) != c['to']]
    result['changes'] = [{'identity': c['identity'], 'from': c['from'], 'to': states.get(c['identity'])}
                         for c in result['changes']]
    if code:
        result['errors'].append({'code': 'execution_failed', 'identity': name, 'message': 'exit code {0}'.format(code)})
    for member in differing:
        result['errors'].append({'code': 'result_differs', 'identity': member,
                                 'message': 'the state is not the previewed one'})
    return result


def with_readiness(result, ledger):
    """BUG-467: a preview of a forward change also names missing documents (rule checks run at execution)."""
    order = ('suggested',) + lcm_readiness.FORWARD
    items = {identity(p): p for p in ledger.get('proposals', [])}
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for change in result['changes']:
        before, to = change.get('from'), change.get('to')
        item = items.get(change['identity'])
        if not item or before not in order or to not in order or order.index(to) <= order.index(before):
            continue
        bundle = os.path.join(root, str(item.get('bundle_dir') or ''))
        if item.get('bundle_dir') and os.path.isdir(bundle):
            result['errors'] += [{'code': 'not_ready', 'identity': change['identity'], 'message': m}
                                 for m in lcm_readiness.problems({change['identity']: bundle}, to, rules=False)]
    if result['errors']:
        result.update(allowed=False, changes=[])
    return result


def request(operation, params):
    """One typed request (state | preview); errors are structured, never raised."""
    try:
        model, ledger = load_model()
        if operation == 'state':
            return state(params.get('target'), model, ledger)
        return with_readiness(preview(params.get('target'), params.get('action', ''), model, ledger,
                                      params.get('revision', ''), params.get('value', ''),
                                      params.get('obligation', '')), ledger)
    except ControlError as error:
        return {'errors': [{'code': error.code, 'identity': params.get('target', ''), 'message': str(error)}]}


def main(argv):
    parser = argparse.ArgumentParser(description='Status Control: state, preview and execution of a lifecycle target.')
    parser.add_argument('operation', choices=['state', 'preview', 'execute'])
    parser.add_argument('target')
    parser.add_argument('action', nargs='?', default='')
    parser.add_argument('--revision', default='')
    parser.add_argument('--details', default='')
    parser.add_argument('--value', default='')
    parser.add_argument('--obligation', default='')
    parser.add_argument('--override', default='')
    parser.add_argument('--changes', default='')
    parser.add_argument('--successor', type=int, default=0)
    args = parser.parse_args(argv)
    if args.operation == 'execute':
        try:
            result = execute(args.target, args.action, args.revision, details=args.details, successor=args.successor,
                             changes=args.changes, value=args.value,
                             obligation=args.obligation, override=args.override)
        except ControlError as error:
            result = {'errors': [{'code': error.code, 'identity': args.target, 'message': str(error)}]}
    else:
        result = request(args.operation, {'target': args.target, 'action': args.action, 'revision': args.revision,
                                          'value': args.value, 'obligation': args.obligation})
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 3 if result.get('errors') else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
