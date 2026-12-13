"""Scoped projections over the existing CEI source loader; no selection or graph master."""
from collections import defaultdict
from copy import deepcopy
import hashlib
import json
import re

SEAMS = 'CURRENT_SEAM_STATES.jsonl'
INDEX = 'INDEX.jsonl'
AGENDA = 'REMAINING_REAL_PYAT_WORK.md'
AGENDA_BLOB = '72908b794f849ab140303a337ac482777151c91a'
EDITABLE_TEXT = frozenset(('g4_first_reader', 'g4_missing_task', 'g4_next_action',
                           'smallest_next_work', 'smallest_missing_task'))
ROUTE = 'https://github.com/maidiu/rawlsing/pull/1446'


def select(seams, index, identity):
    """No label-to-native-ID inference. Exact sections are not descendant closures."""
    if identity in seams:
        return 'EDGE', [(identity, seams[identity])]
    if identity not in index:
        raise ValueError('UNKNOWN_NATIVE_SCOPE:' + identity)
    matches = []
    for ident, row in seams.items():
        e = row[1]['original_G2']
        if identity in (e.get('from'), e.get('to'), e.get('from_section'), e.get('to_section')):
            matches.append((ident, row))
    return 'EXACT_NATIVE_ENDPOINT_OR_SECTION', matches


def relation(ident, row, identity, lock, blob, expand=False):
    raw, r = row
    e = r['original_G2']
    source, target = e['from'], e['to']
    left = identity in (source, e.get('from_section'))
    right = identity in (target, e.get('to_section'))
    direction = 'SELF_OR_WITHIN_SCOPE' if left and right else 'OUTGOING' if left else 'INCOMING' if right else 'FOCAL_EDGE'
    requirement = r['original_requiredness']
    actual = r['actual']
    result = dict(id=ident, direction=direction,
                  source_occurrence=dict(lock=lock, row_blob=blob(raw)),
                  participants=[dict(role='producer_endpoint', native_or_literal=source, section=e.get('from_section')),
                                dict(role='receiver_endpoint', native_or_literal=target, section=e.get('to_section'))],
                  relation_kind=requirement, predicate=r['original_predicate'],
                  predicate_evaluation='NOT_EVALUATED', required_output=r['required_output'],
                  required_input=r['required_input'],
                  actual_recorded=dict(producer=actual.get('producer_or_boundary'),
                                       reader=actual.get('first_import_call_or_absence'),
                                       grade=r.get('current', {}).get('status'),
                                       proof_grade=r.get('current', {}).get('proof_grade'),
                                       original_native=actual.get('original35_native_transport')),
                  actual_operation_verified_by_view=False,
                  downstream_effect='POTENTIAL_ONLY__NOT_INFERRED_FROM_REACHABILITY',
                  retained_negative=r.get('retained_negative'))
    if expand:
        result['raw_record'] = r
    return result


def requirement_groups(seams, selected, lock, blob):
    """One conjunction per exact ASTRA destination, not arbitrary pairwise paths."""
    targets = {row[1]['original_G2']['to'] for _, row in selected}
    groups = []
    for target in sorted(targets):
        participants = []
        for ident, (raw, r) in seams.items():
            e = r['original_G2']
            if r['original_requiredness'] == 'MUST' and e['to'] == target:
                participants.append(dict(edge=ident, producer=e['from'], receiver=target,
                                         predicate=r['original_predicate'], row_blob=blob(raw),
                                         recorded_grade=r['current']['status']))
        if participants:
            groups.append(dict(destination=target, relation='ALL_REQUIRED_WITHIN_SELECTED_TARGET_SCOPE',
                               members=participants, source_lock=lock,
                               satisfaction='NOT_ESTABLISHED__NO_CROSS_CUT_OR_GRADE_PROMOTION'))
    return groups


def page(items, offset, limit):
    if type(offset) is not int or type(limit) is not int or offset < 0 or not 1 <= limit <= 100:
        raise ValueError('INVALID_PAGE')
    return dict(total=len(items), offset=offset, limit=limit,
                next_offset=offset+limit if offset+limit < len(items) else None,
                items=items[offset:offset+limit])


def impact(seams, index, identity, lock, blob, offset=0, limit=10, expand=False):
    kind, matches = select(seams, index, identity)
    items = [relation(i, r, identity, lock, blob, expand) for i, r in matches]
    counts = {d:sum(x['direction']==d for x in items) for d in ('INCOMING','OUTGOING','SELF_OR_WITHIN_SCOPE','FOCAL_EDGE')}
    return dict(view='IMPACT', scope=identity, scope_kind=kind, source_lock=lock,
                exact_direct_relation_counts=counts, relations=page(items, offset, limit),
                required_groups=requirement_groups(seams, matches, lock, blob),
                assessment='DIRECT_DECLARED_AND_RECORDED_RELATIONS_ONLY__TRANSITIVE_EFFECTS_UNASSESSED',
                execution_authorized=False, production_certified=False)


def frontier(seams, index, identity, lock, blob, agenda_raw, base, offset=0, limit=10):
    if blob(agenda_raw) != AGENDA_BLOB:
        raise ValueError('WRONG_DESIGNATED_AGENDA_BLOB')
    agenda = agenda_raw.decode('utf-8')
    start, sep, _ = agenda.partition('### Work-item card')
    if not sep or '## START HERE' not in start:
        raise ValueError('AGENDA_PLANNING_FRONT_UNRESOLVED')
    marker='**UNFILLED — NO NEW PRIORITIES SELECTED BY THIS REPAIR**'
    kind, matches = select(seams, index, identity)
    # Exact shared *source occurrences* and exact residual text only. A common path
    # with a different head/blob is not a common implementation or a task.
    pins, residuals = defaultdict(list), defaultdict(list)
    entries=[]
    for ident, (raw, r) in matches:
        s=r.get('functional_succession_r3',{})
        remaining=s.get('remaining',[r['smallest_next_work']])
        for item in s.get('frontier',[]):
            if all(isinstance(item.get(k),str) and item[k] for k in ('head','path','blob')):
                pins[(item['head'],item['path'],item['blob'])].append(ident)
        for text in remaining:
            if isinstance(text,str):residuals[text].append(ident)
        entries.append(dict(id=ident,row_blob=blob(raw),requiredness=r['original_requiredness'],
                            predicate=r['original_predicate'],native_grade=r['current']['status'],
                            candidate_qualification=s.get('qualification'),recorded_target=s.get('observed_target'),
                            recorded_work_disposition=s.get('current_work_disposition'),
                            remaining=remaining,next_action=r.get('g4_next_action',r['smallest_next_work']),
                            retained_negative=r.get('retained_negative')))
    def groups(mapping):
        return [(k,list(dict.fromkeys(v))) for k,v in mapping.items() if len(set(v))>1]
    return dict(view='FRONTIER', scope=identity, scope_kind=kind, source_lock=lock,
                agenda=dict(cut=base,path='PYAT_CONTROL_ROOM/PROGRAMMA_PYAT/05_ROADMAP/'+AGENDA,blob=AGENDA_BLOB,
                            planning_front='UNFILLED_AT_EXACT_DESIGNATED_CUT' if marker in start else 'OWNER_READ_REQUIRED',
                            selection='NO_PRODUCT_WORK_SELECTED_BY_CEI'),
                residuals=page(entries,offset,limit),
                shared_exact_frontier_occurrences=[dict(head=k[0],path=k[1],blob=k[2],edges=v) for k,v in groups(pins)],
                shared_exact_residual_text=[dict(text=k,edges=v) for k,v in groups(residuals)],
                interpretation='OVERLAP_CANDIDATES_FOR_OWNER_REUSE__NOT_DISCHARGED_OR_ORDERED_TASKS',
                execution_authorized=False,production_certified=False)


def receive_preview(rows, proposal, lock, blob, same_value):
    """Expected-preimage preview only, adapted from NM's guarded delta contract.

    Restrict this first slice to existing documentary text fields. Never write
    source, issue authority or convert a receipt into acceptance.
    """
    required={'id','source_lock','expected_row_blob','field','expected_before','proposed_after','evidence','justification','adverse'}
    if type(proposal) is not dict or set(proposal)!=required:
        raise ValueError('EXACT_PROPOSAL_FIELDS_REQUIRED')
    if not same_value(proposal['source_lock'],lock):raise ValueError('STALE_OR_CROSS_CUT_SOURCE_LOCK')
    ident=proposal['id'];field=proposal['field']
    if ident not in rows:raise ValueError('UNKNOWN_NATIVE_ID')
    raw,row=rows[ident]
    if proposal['expected_row_blob']!=blob(raw):raise ValueError('STALE_ROW_PREIMAGE')
    if field not in EDITABLE_TEXT or field not in row:raise ValueError('FIELD_NOT_EXISTING_DOCUMENTARY_TEXT')
    before,after=proposal['expected_before'],proposal['proposed_after']
    if type(before) is not str or not same_value(row[field],before):raise ValueError('STALE_FIELD_PREIMAGE')
    # The initial proposal form is additive: the old evidence cannot disappear.
    if type(after) is not str or not after.startswith(before+'\n') or not after[len(before):].strip():
        raise ValueError('HISTORICAL_TEXT_NOT_CONSERVED')
    for k in ('justification','adverse'):
        if type(proposal[k]) is not str or not proposal[k].strip():raise ValueError('JUSTIFICATION_AND_ADVERSE_REQUIRED')
    ev=proposal['evidence']
    if type(ev) is not list or not ev:raise ValueError('EXACT_EVIDENCE_LOCATORS_REQUIRED')
    for item in ev:
        if type(item) is not dict or set(item)!={'commit','path','blob','grade'} or not all(type(v) is str and v for v in item.values()) or not all(re.fullmatch('[0-9a-f]{40}',item[k]) for k in ('commit','blob')):
            raise ValueError('INVALID_EVIDENCE_LOCATOR')
    changed=deepcopy(row);changed[field]=after
    encoded=json.dumps(changed,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
    return dict(view='RECEIVE',id=ident,source_lock=lock,expected_row_blob=blob(raw),
                field_delta=dict(field=field,old=before,new=after),
                preview_semantic_sha256=hashlib.sha256(encoded).hexdigest(),
                evidence=ev,evidence_verification='LOCATORS_SHAPE_CHECKED__QUALIFICATION_NOT_PROMOTED',
                justification=proposal['justification'],adverse=proposal['adverse'],
                disposition='PREVIEW_ONLY__NO_NATIVE_WRITE_OR_RECEIPT',
                competent_route=ROUTE,paired_progress='COMPETENT_OWNER_ONLY__NO_CHANGE_BY_QUERY',
                execution_authorized=False,production_certified=False)
