"""Particular interpersonal history in the incumbent interactivity relation owner.

A distinct actual practice can acquire significance in relation to another
historically invested course. No inferred foregone outcome or new means.
"""
from .types import copy,digest,stable_id,GRADE
from .particular_expectation import KEY,particular_affect_stands

KIND='PARTICULAR_PERSON_USE_TIME'
EXERCISE='particular_interactivity_exercise_analytic_only'
ORDINARY=frozenset(('WORK','REST','SING','PRACTICE','PLAY','EAT','BUY_FOOD','CONTRIBUTE_FOOD_COMMONS'))


def _one(rows):
    return rows[0] if len(rows)==1 else None


def _text(x):
    return type(x) is str and bool(x)


def _course(option):
    req=option.get('world_request') or {}
    op=option.get('operation');other=req.get('addressed_party_ref')
    if not _text(option.get('project_id')) or not _text(option.get('option_id')):return None
    if req!={'operation':op,'addressed_party_ref':other,'material_object_ref':None}:return None
    if op=='SPEAK' and _text(other) and option.get('binding_status')=='EXACT_CURRENT_VOLUNTARY_SPEECH_ADDRESS':
        if not _text(option.get('speech_address_presence_ref')):return None
    elif op not in ORDINARY or other is not None or option.get('binding_status')!='NO_ADDRESSED_PARTY':
        return None
    return {'project':option['project_id'],'operation':op,'other':other,'option_ref':option['option_id']}


def pair_extra(selected,deferred,location):
    a,b=_course(selected),_course(deferred)
    if not a or not b or a['project']==b['project'] or a['option_ref']==b['option_ref']:return None
    if (a['operation']=='SPEAK')==(b['operation']=='SPEAK'):return None
    talk=a if a['operation']=='SPEAK' else b
    option=selected if talk is a else deferred
    refs=[]
    for aff in option.get('particular_address_affective_organizations',[]):
        ctx=aff.get('basis',{}).get(KEY) or {}
        if (ctx.get('recipient_ref')!=talk['other'] or ctx.get('project_ref')!=talk['project']
                or aff.get('project_ref')!=talk['project'] or aff.get('basis',{}).get('location')!=location
                or not _text(aff.get('id'))):continue
        refs.append({'affect_ref':aff['id'],'affect_digest':digest(aff)})
    if not refs or len(refs)>8 or len({q['affect_ref'] for q in refs})!=len(refs):return None
    return {'course_relation_kind':KIND,'selected_addressed_party_ref':a['other'],
            'deferred_addressed_party_ref':b['other'],'particular_affect_sources':refs}


def _shape(choice):
    try:
        a,b=(choice[k+'_operation'] for k in ('selected','deferred'))
        if (choice.get('course_relation_kind')!=KIND or (a=='SPEAK')==(b=='SPEAK')
                or choice['selected_project']==choice['deferred_project']
                or choice['selected_option_ref']==choice['deferred_option_ref']
                or choice.get('not_a_performed_alternative_or_abandoned_motive') is not True
                or not all(_text(choice[k]) for k in ('selected_project','deferred_project','selected_option_ref','deferred_option_ref','location'))):return False
        for k,op in (('selected',a),('deferred',b)):
            other=choice[k+'_addressed_party_ref']
            if not (_text(other) if op=='SPEAK' else op in ORDINARY and other is None):return False
        refs=choice['particular_affect_sources']
        return bool(type(refs) is list and 1<=len(refs)<=8
                    and all(set(q)=={'affect_ref','affect_digest'} and _text(q['affect_ref']) and _text(q['affect_digest']) for q in refs)
                    and len({q['affect_ref'] for q in refs})==len(refs))
    except (KeyError,TypeError):return False


def _path(owner,event):
    return _one([p for p in owner.get('evidence_paths',[]) if p.get('event')==event])


def _before(owner,first,second):
    paths=owner.get('evidence_paths',[])
    a,b=_path(owner,first),_path(owner,second)
    return a is not None and b is not None and paths.index(a)<paths.index(b)


def _exercise(owner,path,project,operation,option_ref,other,site):
    from .expectation_afterlife import _affect_receiving_episode
    aid=owner.get('id');ev=path.get('event')
    ep=_affect_receiving_episode(owner,ev,path.get('experience_ref'))
    p=_one([p for p in owner.get('projects',[]) if p.get('id')==project])
    if (not ep or not p or ep.get('location')!=site or type(ep.get('clock')) is not int
            or ep.get('selected_project_refs')!=[project] or ep.get('actor_felt_attempt')!=operation
            or ep.get('selected_practical_option_ref')!=option_ref or ep.get('selected_addressed_party_ref')!=other
            or path.get('purpose_status')!='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
            or path.get('selected_project_refs')!=[project] or path.get('own_action')!=operation
            or path.get('practical_option_ref')!=option_ref):return None
    h=_one([h for h in p.get('operational_history',[]) if h.get('event')==ev])
    if (not h or h.get('project')!=project or h.get('operation')!=operation
            or h.get('performed_status')!='PERFORMED' or h.get('selected_at_actor_attempt') is not True):return None
    sign=_one([s['cue_ref'] for s in ep.get('personally_perceived_sign_sources',[])
               if s.get('source_actor')==aid and s.get('kind')=='performed_'+operation.lower()
               and s.get('cue_ref') in ep.get('received_sign_refs',[]) and s.get('cue_ref') in path.get('received_cue_refs',[])])
    if not sign:return None
    return {'event':ev,'experience_ref':path['experience_ref'],'episode_ref':ep['id'],
            'episode_digest':digest(ep),'clock':ep['clock'],'own_sign_ref':sign}


def _allocation(owner,event,choice):
    if not _shape(choice):return None
    path=_path(owner,event)
    if not path or path.get('interactivity_deferral')!=choice:return None
    aid=owner.get('id')
    talk='selected' if choice['selected_operation']=='SPEAK' else 'deferred'
    other=choice[talk+'_addressed_party_ref'];project=choice[talk+'_project']
    if other==aid:return None
    for ref in choice['particular_affect_sources']:
        pair=_one([(e,a) for e in owner.get('expectations',[]) for a in e.get('affective_organizations',[]) if a.get('id')==ref['affect_ref']])
        if not pair:return None
        exp,aff=pair;ctx=exp.get(KEY) or {}
        if (ctx.get('recipient_ref')!=other or ctx.get('project_ref')!=project
                or aff.get('basis',{}).get('location')!=choice['location']
                or digest(aff)!=ref['affect_digest'] or not _before(owner,aff.get('origin_event_ref'),event)
                or not particular_affect_stands(owner,exp,aff)):return None
    receipt=_exercise(owner,path,choice['selected_project'],choice['selected_operation'],
                      choice['selected_option_ref'],choice['selected_addressed_party_ref'],choice['location'])
    if not receipt:return None
    return {'deferral':copy(choice),'receipt':receipt}


def _reverse(a,b):
    return (a['location']==b['location'] and all(
        a['selected_'+k]==b['deferred_'+k] and a['deferred_'+k]==b['selected_'+k]
        for k in ('project','operation','addressed_party_ref')))


def basis_for(owner,choice,event,experience,earlier_event=None):
    now=_allocation(owner,event,choice)
    if not now or now['receipt']['experience_ref']!=experience:return None
    previous=[]
    for p in owner.get('evidence_paths',[]):
        ev=p.get('event');b=p.get('interactivity_deferral') or {}
        if earlier_event is not None and ev!=earlier_event:continue
        if not _shape(b) or not _before(owner,ev,event) or not _reverse(choice,b):continue
        old=_allocation(owner,ev,b)
        if old and old['receipt']['clock']<now['receipt']['clock']:previous.append(old)
    if not previous:return None
    old=max(previous,key=lambda a:a['receipt']['clock'])
    return {**copy(choice),'actor':owner['id'],'origin_event':event,'experience_ref':experience,
            'received_own_sign_ref':now['receipt']['own_sign_ref'],'earlier_reverse_allocation':old,
            'current_allocation':now,'not_proof_of_foregone_outcome_or_fixed_priority':True,'grade':GRADE}


def stands(owner,record,project):
    b=record.get('basis',{})
    if (record.get('status')!='ACTIVE' or b.get('course_relation_kind')!=KIND
            or record.get('id')!=stable_id('interactivity_relation',b)
            or b.get('actor')!=owner.get('id') or b.get('selected_project')!=project
            or not _text(record.get('personal_sense'))):return False
    choice=(b.get('current_allocation') or {}).get('deferral')
    old=(b.get('earlier_reverse_allocation') or {}).get('receipt',{}).get('event')
    return bool(isinstance(choice,dict) and _text(old)
                and basis_for(owner,choice,b.get('origin_event'),b.get('experience_ref'),old)==b)


def _matches(option,b,side):
    c=_course(option)
    return bool(c and all(c[k]==b[side+'_'+v] for k,v in
        (('project','project'),('operation','operation'),('other','addressed_party_ref'))))


def _row(record,left,right):
    b=record['basis']
    return {'relation_ref':record['id'],'course_relation_kind':KIND,
            'selected_project':b['selected_project'],'deferred_project':b['deferred_project'],
            'selected_option_ref':left,'deferred_option_ref':right,'personal_sense':record['personal_sense'],
            'selected_addressed_party_ref':b['selected_addressed_party_ref'],
            'deferred_addressed_party_ref':b['deferred_addressed_party_ref'],
            'not_an_automatic_deferral':True,'grade':GRADE}


def _ordinary_exercise(owner,record):
    """An earlier actually elected and performed ordinary use of the relation."""
    b=record['basis'];side='deferred' if b['selected_operation']=='SPEAK' else 'selected'
    for path in reversed(owner.get('evidence_paths',[])):
        row=path.get(EXERCISE)
        if not isinstance(row,dict) or row.get('particular_current_kind')!='CO_OFFERED':continue
        left,right=row.get('selected_option_ref'),row.get('deferred_option_ref')
        if not all(_text(x) for x in (left,right)) or left==right:continue
        if row!={**_row(record,left,right),'particular_current_kind':'CO_OFFERED'}:continue
        ev=path.get('event')
        if not _before(owner,b['origin_event'],ev):continue
        receipt=_exercise(owner,path,b[side+'_project'],b[side+'_operation'],row[side+'_option_ref'],None,b['location'])
        if receipt and receipt['clock']>b['current_allocation']['receipt']['clock']:return receipt
    return None


def annotate(owner,alternatives,location):
    """Rejoin after exact addressed refinement; no extra offered operation.

    After an actual ordinary use of the relation, that practice may retain its
    acquired significance when the interpersonal alternative is not offered.
    """
    for alt in alternatives:
        if 'interactivity_currents' in alt:
            alt['interactivity_currents']=[r for r in alt['interactivity_currents'] if r.get('course_relation_kind')!=KIND]
    for project in owner.get('projects',[])[-128:]:
        for rec in project.get('interactivity_relations',[])[-16:]:
            b=rec.get('basis',{})
            if b.get('location')!=location or not stands(owner,rec,project.get('id')):continue
            # Runtime passes unique issued alternatives (one roster, not its copies).
            left=[q for q in alternatives if _matches(q,b,'selected')]
            right=[q for q in alternatives if _matches(q,b,'deferred')]
            if len(left)==len(right)==1:
                row={**_row(rec,left[0]['option_id'],right[0]['option_id']),'particular_current_kind':'CO_OFFERED'}
                for q in left+right:q.setdefault('interactivity_currents',[]).append(copy(row))
                continue
            ordinary='deferred' if b['selected_operation']=='SPEAK' else 'selected'
            local,other=(right,left) if ordinary=='deferred' else (left,right)
            if len(local)!=1 or other:continue
            receipt=_ordinary_exercise(owner,rec)
            if not receipt:continue
            row=_row(rec,local[0]['option_id'] if ordinary=='selected' else None,
                         local[0]['option_id'] if ordinary=='deferred' else None)
            row.update(particular_current_kind='ORDINARY_AFTERLIFE',prior_exercised_relation=receipt,
                       not_current_interpersonal_opportunity=True)
            local[0].setdefault('interactivity_currents',[]).append(row)
