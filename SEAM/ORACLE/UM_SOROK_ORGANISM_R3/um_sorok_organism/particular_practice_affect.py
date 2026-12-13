"""Distinct lived valuation of an actually exercised interpersonal/practice relation.

The expectation affect remains owned by its expectation. The new lived affect
has its own occurrence, identity and ordinary-practice scope. No new means.
"""
from .types import copy, digest, stable_id, GRADE
from .particular_interactivity import KIND, EXERCISE, stands, _exercise, _row, _before

SOURCE = 'EXERCISED_PARTICULAR_PRACTICE_RELATION'
SCOPE = 'particular_practice_scope'


def _one(rows):
    return rows[0] if len(rows) == 1 else None


def _cooffered_exercise(owner, record, path):
    b = record['basis']; row = path.get(EXERCISE)
    if not isinstance(row, dict) or row.get('particular_current_kind') != 'CO_OFFERED':return None
    left, right = row.get('selected_option_ref'), row.get('deferred_option_ref')
    if not all(isinstance(x, str) and x for x in (left, right)) or left == right:return None
    if row != {**_row(record, left, right), 'particular_current_kind':'CO_OFFERED'}:return None
    side = 'deferred' if b['selected_operation'] == 'SPEAK' else 'selected'
    if not _before(owner, b['origin_event'], path.get('event')):return None
    receipt = _exercise(owner, path, b[side+'_project'], b[side+'_operation'], row[side+'_option_ref'], None, b['location'])
    if not receipt or receipt['clock'] <= b['current_allocation']['receipt']['clock']:return None
    return receipt


def sources(owner, receipt, expected=None):
    """Exact old independent practice + later elected relation in actual practice.

    Reuse the formed-course and interactivity readers. A frozen expected source
    is requalified by its own refs, not by a mutable newest-offer roster.
    """
    from .historical_formation import historical_form_standing, exercised_formation_source_rows
    p, e = receipt; row = p.get(EXERCISE)
    if not isinstance(row, dict) or row.get('course_relation_kind') != KIND:return []
    pairs = [(q, r) for q in owner.get('projects', []) for r in q.get('interactivity_relations', []) if r.get('id') == row.get('relation_ref')]
    pair = _one(pairs)
    if not pair:return []
    project, relation = pair; b = relation.get('basis', {})
    if not stands(owner, relation, project['id']):return []
    if e.get('location') != b['location'] or e.get('event_ref') != p.get('event') or e.get('experience_ref') != p.get('experience_ref'):return []
    side = 'deferred' if b['selected_operation'] == 'SPEAK' else 'selected'
    other = 'selected' if side == 'deferred' else 'deferred'
    pid, op = b[side+'_project'], b[side+'_operation']
    # Deliberately bounded first entrance: actual rest or solo song practice.
    if op not in ('REST','SING'):return []
    if row.get('particular_current_kind') == 'CO_OFFERED':
        current = _cooffered_exercise(owner, relation, p); earlier = None
    elif row.get('particular_current_kind') == 'ORDINARY_AFTERLIFE':
        earlier = row.get('prior_exercised_relation')
        if not isinstance(earlier, dict):return []
        old = _one([q for q in owner.get('evidence_paths', []) if q.get('event') == earlier.get('event')])
        if not old or _cooffered_exercise(owner, relation, old) != earlier or not _before(owner, old['event'], p['event']):return []
        oid = row.get(side+'_option_ref')
        if not isinstance(oid, str) or not oid or row.get(other+'_option_ref') is not None:return []
        exact = _row(relation, oid if side == 'selected' else None, oid if side == 'deferred' else None)
        exact.update(particular_current_kind='ORDINARY_AFTERLIFE', prior_exercised_relation=earlier, not_current_interpersonal_opportunity=True)
        if row != exact:return []
        current = _exercise(owner, p, pid, op, oid, None, b['location'])
        if not current or current['clock'] <= earlier['clock']:return []
    else:return []
    if not current or current['episode_ref'] != e.get('id') or current['clock'] != e.get('clock'):return []
    first_clock = b['earlier_reverse_allocation']['receipt']['clock']
    out = []
    for fid in sorted(set(p.get('pre_event_affective_recruitment_analytic_only', []))):
        if expected is not None and fid != expected.get('practice_form_ref'):continue
        f = owner.get('forms', {}).get(fid, {})
        if f.get('id') != fid or f.get('lived_affect') or not f.get('historical_formation') or op not in f.get('enables', []):continue
        if not historical_form_standing(owner, f):continue
        before = exercised_formation_source_rows(owner, f, e['location'], first_clock)
        before = [q for q in before if q.get('project_ref') == pid and q.get('operation') == op and _before(owner, q.get('event_ref'), b['earlier_reverse_allocation']['receipt']['event'])]
        if expected is not None:before = [q for q in before if q == expected.get('prior_independent_practice')]
        if not before:continue
        now = [q for q in exercised_formation_source_rows(owner, f, e['location'], e['clock']+1, [e['id']]) if q.get('event_ref') == p['event'] and q.get('project_ref') == pid and q.get('operation') == op and current['own_sign_ref'] in q.get('received_sign_refs', [])]
        use = _one(now)
        if not use:continue
        source = {'actor':owner['id'], 'relation_ref':relation['id'], 'relation_digest':digest(relation),
                  'practice_form_ref':fid, 'practice_formation_digest':digest(f['historical_formation']),
                  'project_ref':pid, 'operation':op, 'location':e['location'],
                  'prior_independent_practice':copy(before[0]), 'current_practice':copy(use),
                  'current_relation_exercise':current, 'prior_cooffered_exercise':copy(earlier),
                  'relation_current_digest':digest(row), 'not_same_affect_or_proved_motive_or_new_means':True, 'grade':GRADE}
        source = {'id':stable_id('particular_practice_affect_source', source), **source}
        if expected is None or source == expected:out.append(source)
        if expected is None and len(out) >= 4:break
    return out


def scope(source):
    return {k:source[k] for k in ('practice_form_ref','project_ref','operation','location')}


def scope_available(value, location, seed_projects, seed_forms):
    """A bounded psychological solicitation, never an operation grant."""
    return (value.get('location') == location and value.get('practice_form_ref') in seed_forms
            and any(p.get('id') == value.get('project_ref') and value.get('operation') in p.get('means', []) for p in seed_projects))


def motif_target_allowed(form, target_ref):
    value = (form.get('lived_affect') or {}).get('basis', {}).get(SCOPE)
    return value is None or value.get('practice_form_ref') == target_ref
