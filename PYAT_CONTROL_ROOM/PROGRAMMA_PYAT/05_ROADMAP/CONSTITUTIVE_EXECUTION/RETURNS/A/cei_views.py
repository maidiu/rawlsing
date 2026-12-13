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
                                       emitted_contract_or_artifact=actual.get('emitted_contract_or_artifact'),
                                       compatibility_and_scope=actual.get('compatibility_and_scope'),
                                       recorded_version_cut=r.get('current', {}).get('version_cut'),
                                       recorded_this_worker_tests=r.get('current', {}).get('this_worker_tests'),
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


def source_specific(row, source):
    """Same source record projection as STATE/BUILD; absence is not denial."""
    selected = row.get('operational_currentness_r1', {}).get('source_specific', {}).get(source)
    return dict(source=source,
                grade='RECORDED_SOURCE_SPECIFIC_NOT_LIVE_SELECTION' if selected is not None else 'NO_RECORD_AT_THIS_CUT_NOT_DENIAL',
                record={k: selected[k] for k in ('candidate_runner', 'rights', 'holds_by_mode', 'physical')
                        if k in selected} if selected is not None else None)


def frontier(seams, index, identity, lock, blob, agenda_raw, base, offset=0, limit=10, source=None):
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
        if source is not None:
            entries[-1]['source_specific'] = source_specific(r, source)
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


def receive_preview(rows, proposal, lock, blob, same_value, evidence_reader=None):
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
    verification='LOCATORS_SHAPE_CHECKED__QUALIFICATION_NOT_PROMOTED'
    if evidence_reader is not None:
        seen=set()
        for item in ev:
            locator=(item['commit'],item['path'])
            path=item['path']
            if (path.startswith('/') or any(part in ('','.','..') for part in path.split('/'))
                    or '\\' in path or ':' in path or any(ord(c)<32 for c in path)):
                raise ValueError('INVALID_EVIDENCE_PATH')
            if locator in seen:
                raise ValueError('DUPLICATE_EVIDENCE_LOCATOR')
            seen.add(locator)
            try:
                material=evidence_reader(*locator)
            except Exception as exc:
                raise ValueError('EVIDENCE_BYTES_UNAVAILABLE:'+':'.join(locator)) from exc
            if type(material) is not bytes or blob(material)!=item['blob']:
                raise ValueError('WRONG_EVIDENCE_BLOB:'+':'.join(locator))
        verification='EXACT_LOCATOR_BYTES_CHECKED__QUALIFICATION_NOT_PROMOTED'
    changed=deepcopy(row);changed[field]=after
    encoded=json.dumps(changed,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
    return dict(view='RECEIVE',id=ident,source_lock=lock,expected_row_blob=blob(raw),
                field_delta=dict(field=field,old=before,new=after),
                preview_semantic_sha256=hashlib.sha256(encoded).hexdigest(),
                evidence=ev,evidence_verification=verification,
                justification=proposal['justification'],adverse=proposal['adverse'],
                disposition='PREVIEW_ONLY__NO_NATIVE_WRITE_OR_RECEIPT',
                competent_route=ROUTE,paired_progress='COMPETENT_OWNER_ONLY__NO_CHANGE_BY_QUERY',
                execution_authorized=False,production_certified=False)


def exact_field(row, pointer, lock, blob):
    """Expand one exact RFC6901 pointer on one authenticated native occurrence.

    Never infer names, fall back to another cut, or treat an absent member as null.
    RAW remains the exact byte-level reconstruction route.
    """
    if type(pointer) is not str or (pointer and not pointer.startswith('/')):
        raise ValueError('INVALID_FIELD_POINTER')
    raw, record = row
    value = record
    for token in pointer.split('/')[1:]:
        if re.search(r'~(?![01])', token):
            raise ValueError('INVALID_FIELD_POINTER_ESCAPE')
        token = token.replace('~1', '/').replace('~0', '~')
        if type(value) is dict and token in value:
            value = value[token]
        elif type(value) is list and re.fullmatch(r'0|[1-9][0-9]*', token) and int(token) < len(value):
            value = value[int(token)]
        else:
            raise ValueError('UNKNOWN_FIELD_AT_EXACT_CUT:' + pointer)
    return dict(view='FIELD', source_lock=lock, row_blob=blob(raw), pointer=pointer,
                value=value, authority='NATIVE_RECORD_CONTENT_ONLY__NO_NEW_SELECTION',
                execution_authorized=False, production_certified=False)


def brief_build(row, lock, blob, source=None, mode=None, baseline=None,
                baseline_lock=None, resolver=None):
    """First-contact builder projection; all detail remains expandable at its cut.

    No synthesized plan or selection. Keep scoped refusal, predicates, actual
    producer/reader, historical baseline and candidate status separate. This
    is deliberately not a semantic compression or a hard output-size cap.
    """
    raw, r = row
    s = r.get('functional_succession_r3', {})
    cur = r['current']
    act = r['actual']
    current = {k: cur[k] for k in ('status','proof_grade','version_cut','original_source_native',
                                 'independent_acceptance','this_worker_tests') if k in cur}
    source_view = source_specific(r, source) if source is not None else None
    source_record = source_view['record'] if source_view is not None else None
    scope = None
    if source is not None:
        scope = dict(source=source, mode=mode, grade=source_view['grade'])
        if source_record is None:
            scope['grade'] = 'NO_RECORD_AT_THIS_CUT_NOT_DENIAL'
        else:
            modes = source_record.get('holds_by_mode', {})
            rights = source_record.get('rights', {})
            if mode is not None:
                scope.update(holds=modes.get(mode), rights=rights.get(mode),
                             other_modes=[k for k in modes if k != mode],
                             mode_record='PRESENT' if mode in modes else 'NO_MODE_RECORD_AT_THIS_CUT_NOT_PERMISSION')
            else:
                scope.update(holds_by_mode=modes, rights=rights)
    r4 = s.get('r4_successor') or {}
    fa = s.get('field_authority_input_disposition') or {}
    g = s.get('golddust')
    result = dict(view='BUILD', format='BRIEF_EXACT_EXPANDABLE', id=r['edge_id'],
                  source_lock=lock, row_blob=blob(raw),
                  demand=dict(requiredness=r['original_requiredness'], predicate=r['original_predicate'],
                              output=r['required_output'], input=r['required_input']),
                  actual_recorded={k:act.get(k) for k in ('producer_or_boundary','first_import_call_or_absence',
                                                         'emitted_contract_or_artifact','compatibility_and_scope','original35_native_transport')},
                  native_grade=current, candidate=dict(scope=s.get('scope'), qualification=s.get('qualification'),
                      selection=s.get('selection_status'), target=s.get('observed_target'),
                      protected_baseline=s.get('protected_baseline'),
                      r4={k:r4[k] for k in ('head','status','hold') if k in r4},
                      work_disposition=s.get('current_work_disposition'),
                      field_authority={k:fa[k] for k in ('status','hold','operational_selection','original_workload_issuance') if k in fa}),
                  source_specific=scope, retained_negative=r.get('retained_negative'),
                  next_recorded_action=r['smallest_next_work'] if 'g4_next_action' not in r else r['g4_next_action'],
                  remaining=s.get('remaining',[r['smallest_next_work']]),
                  expansion=dict(cut_policy=lock['policy'], raw='RAW (same --id/--cut/--table)', full='BUILD without --brief (same --id/--cut/--source)',
                                 field='FIELD --field <pointer> (same --id/--cut/--table)',
                                 frontier='/functional_succession_r3/frontier' if 'frontier' in s else None,
                                 receipts='/functional_succession_r3/receipts' if 'receipts' in s else None,
                                 source_record=('/operational_currentness_r1/source_specific/'+source.replace('~','~0').replace('/','~1')) if source_record is not None else None),
                  resolver=resolver if resolver is not None else {'status':'NOT_RUN'},
                  execution_authorized=False, production_certified=False,
                  authority='SOURCE_DERIVED_ONLY__NO_NEW_SELECTION_OR_NATIVE_RECEIVING')
    if g is not None:
        result['candidate']['golddust'] = dict(priority=g.get('priority'), paused=g.get('paused'),
                              common_executor_selection='NOT_ESTABLISHED_BY_THIS_VIEW',
                              expansion='/functional_succession_r3/golddust')
    if baseline is not None:
        br, b = baseline
        result['baseline'] = dict(source_lock=baseline_lock,row_blob=blob(br),
                                  recorded_grade=b.get('current',{}).get('status'),
                                  expansion='BUILD --cut base; DIFF (same --id)',
                                  semantic_conservation='NOT_ADJUDICATED')
    return result
