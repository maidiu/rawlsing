"""B132: selective continuing investigation from incumbent inquiry history.

This is a derived planning index, not a new evidence store. Historical
assessments are recollections until the owner reopens and adjudicates them.
"""
from hashlib import sha256
import json


def family(rivals):
    keys=sorted(r['operational_signature'] for r in rivals)
    if not keys or len(set(keys))!=len(keys):
        raise ValueError('nonempty distinct operational family required')
    return sha256(json.dumps(keys,separators=(',',':')).encode()).hexdigest()


def retrospective_row(previous, assessment, cut):
    """Bind a fresh reassessment to its exact predecessor, not a new origin."""
    if assessment is None:
        return None
    if (not previous or not previous['active'] or assessment.get('cut')!=cut
            or [r['id'] for r in previous['active']]!=[r['id'] for r in assessment['rivals']]):
        raise ValueError('unbound retrospective investigation')
    return dict(family=family(previous['active']),origin_record_id=previous['id'],
                assessment=assessment)


def index(history):
    """Conserve every active family; archived assessments reference prior origin."""
    records={};families={}
    for position,record in enumerate(history):
        replays=list(record.get('reopened_investigations',()))
        retro=retrospective_row(records.get(record.get('parent')),record.get('retrospective'),record['cut'])
        if retro is not None:
            replays.append(retro)
        for replay in replays:
            origin=records.get(replay['origin_record_id'])
            if origin is None or family(origin['active'])!=replay['family']:
                raise ValueError('unbound archived investigation origin')
            families[replay['family']]=dict(origin=origin,last=record,
                assessment=replay['assessment'],position=position)
        if record['active']:
            f=family(record['active'])
            families[f]=dict(origin=record,last=record,
                assessment=record['assessment'],position=position)
        records[record['id']]=record
    return families


def connected(focus, panels):
    """Conservative factor-hypergraph connectivity; no causal inference."""
    reach=set(focus)
    changed=True
    while changed:
        size=len(reach)
        for p in panels:
            if reach.intersection(p):reach.update(p)
        changed=len(reach)!=size
    return reach


def planning(history,current,*,exclude=None,budget=2,summary_cap=8,preferred=(),blocked=()):
    if (type(budget) is not int or not 0<=budget<=8 or type(summary_cap) is not int
            or not 0<=summary_cap<=32):
        raise ValueError('bounded scientific reopening required')
    rows=index(history);pending=[];summary=[]
    preferred=tuple(preferred)
    if len(preferred)>512 or len(set(preferred))!=len(preferred) or not set(preferred)<=set(rows):
        raise ValueError('exact deferred solicitation families required')
    priority={f:i for i,f in enumerate(preferred)}
    blocked=set(blocked)
    if not blocked<=set(rows) or blocked.intersection(priority):
        raise ValueError('disjoint exact held solicitation families required')
    panels=tuple((p['id'],tuple(p['axes'])) for p in current['panels'])
    scopes=tuple(p for _,p in panels)
    offers=tuple(map(tuple,current['offers']))
    for f,row in sorted(rows.items(),key=lambda kv:kv[1]['position'],reverse=True):
        if f==exclude:continue
        a=row['assessment'];last=row['last'];origin=row['origin']
        focus=tuple(a.get('focus',()))
        statuses=tuple(r['status'] for r in a.get('rivals',()))
        unresolved=('UNRESOLVED_COMPATIBLE_LAWS' in statuses or any(
            c['status']=='UNRESOLVED_COMPATIBLE_LAWS' for r in a.get('rivals',())
            for c in r.get('claims',())))
        request=tuple(a.get('request') or ())
        unserved=bool(request and request in offers and set(request)<=set(focus)
                      and not any(set(request)<=set(p) for p in scopes))
        prior_offers=set(map(tuple,last.get('offered_scopes',())))
        new_offer=any(q not in prior_offers and set(q)<=set(focus)
            and not any(set(q)<=set(p) for p in scopes) for q in offers)
        reach=connected(focus,scopes)
        new_panel=any(pin not in last.get('source_pin_ids',()) and reach.intersection(p)
                      for pin,p in panels)
        changed_options=last.get('evaluation_options')!=current['evaluation_options']
        from B146_CONCEPTUAL_INQUIRY import archive_reason
        concept_reason=archive_reason(a,last,current)
        reason=('RETAINED_UNFULFILLED_DISCRIMINANT' if unserved else
                concept_reason if concept_reason else
                'NEW_AUTHORIZED_DISCRIMINANT_SCOPE' if new_offer else
                'NEW_CONNECTED_RETAINED_EVIDENCE' if new_panel else
                'CHANGED_EXACT_WORK_LIMITS' if changed_options else None)
        if f in blocked:
            reason=None
        elif f in priority and budget:
            reason='DEFERRED_SEMANTIC_SOLICITATION'
            pending.append((-1,priority[f],f,origin,reason))
        elif (unresolved or unserved or concept_reason) and reason:
            pending.append((0 if unserved or new_offer or concept_reason else 1 if new_panel else 2,
                            -row['position'],f,origin,reason))
        summary.append(dict(family=f,origin_record_id=origin['id'],focus=list(focus),
            rivals=[dict(name=r['name'],account=r['account'][:500],status=status)
                    for r,status in zip(origin['active'],statuses)],
            prior_grade=a.get('grade'),last_cut=last['cut'],
            disposition='SOLICITATION_WAITING_FOR_CHANGED_GROUNDS' if f in blocked else
                'REOPEN_ELIGIBLE' if ((unresolved or unserved or concept_reason) and reason) or (f in priority and budget) else
                'UNRESOLVED_WAITING_FOR_NEW_GROUNDS' if unresolved else
                'HISTORICAL_DISPOSITION_RETAINED',
            prior_equivalence=any(r.get('novel_discriminant_needed')
                    for r in a.get('rival_comparisons',())),
            grade='HISTORICAL_RECOLLECTION_NOT_FRESH_EMPIRICAL_WARRANT'))
    pending.sort(key=lambda v:v[:3])
    selected=[dict(family=f,origin=origin,reason=reason)
              for _,_,f,origin,reason in pending[:budget]]
    return dict(selected=selected,remaining=max(0,len(pending)-budget),
                summary=summary[:summary_cap],families=len(rows),
                summary_remaining=max(0,len(summary)-summary_cap))


def selection(active, reopened, *, retrospective=None):
    """First use live active work, then fresh prior or archived discrimination."""
    if active.get('request'):
        return dict(kind='ACTIVE',request=active['request'])
    if retrospective is not None and retrospective['assessment'].get('request'):
        return dict(kind='RETROSPECTIVE',family=retrospective['family'],
                    request=retrospective['assessment']['request'])
    for row in reopened:
        if row['assessment'].get('request'):
            return dict(kind='REOPENED',family=row['family'],
                        request=row['assessment']['request'])
    from B146_CONCEPTUAL_INQUIRY import selection as select_concept
    return select_concept(active,reopened,retrospective)
