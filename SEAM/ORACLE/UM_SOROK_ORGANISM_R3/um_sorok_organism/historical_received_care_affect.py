"""Personally undergone bodily care as an optional particular lived affect.
No new psychological owner, adult self-account or automatic attachment.
Anonymous contact retains its existing separate received-sign route.
"""
from .types import stable_id,digest

def _one(rows):
    return rows[0] if len(rows)==1 else None

def received_care_affect_source(owner,path,ep,sign):
    """Join existing high-resolution care, participation and lived episode.
    No compressed care period, third-party witness or current presence alone.
    """
    a=owner if isinstance(owner,dict) else vars(owner)
    aid=a.get('id',a.get('actor'))
    ev=ep.get('event_ref');ex=ep.get('experience_ref');clock=ep.get('clock')
    op=path.get('own_action')
    kind={'RECEIVED_CARE':'performed_care','RECEIVED_FEEDING':'performed_feed'}.get(op)
    if (kind is None or type(sign) is not str or not sign or type(clock) is not int
            or ep.get('actor')!=aid or path.get('event')!=ev or path.get('experience_ref')!=ex
            or ep.get('actor_felt_attempt') is not None or ep.get('selection_source')!='NO_OWN_SELECTED_ATTEMPT'
            or path.get('purpose_status')!='NO_ACTOR_AUTHORED_ATTEMPT'
            or sign not in path.get('received_cue_refs',[]) or sign not in ep.get('received_sign_refs',[])):
        return None
    cue=_one([q for q in path.get('lived_affect_signs_analytic_only',[]) if q.get('ref')==sign])
    if not cue or cue.get('kind')!=kind:return None
    other=cue.get('source_actor')
    if type(other) is not str or not other or other==aid:return None
    if {'cue_ref':sign,'kind':kind,'source_actor':other} not in ep.get('personally_perceived_sign_sources',[]):return None
    row=_one([q for q in a.get('experienced_care_events',[]) if q.get('event_ref')==ev and q.get('experience_ref')==ex and q.get('received_cue_ref')==sign])
    if (not row or row.get('actor')!=aid or row.get('giver_ref')!=other
            or row.get('clock')!=clock or row.get('location')!=ep.get('location')
            or row.get('source_care_event_type')!='RECEIVED_UNSOLICITED_CARE'
            or row.get('id')!=stable_id('personally_experienced_care',{'actor':aid,'event':ev,'care_cue':sign})):return None
    part=_one([q for q in a.get('participation_history',[]) if q.get('actor')==aid and q.get('event_ref')==ev and q.get('experience_ref')==ex])
    if (not part or part.get('experienced_clock')!=clock or part.get('own_attempted_operation') is not None
            or part.get('own_status')!='OBSERVED' or part.get('felt_effect_grade')!='SOMATIC_CARE_CANDIDATE'
            or part.get('joint_participation_perceived') or sign not in part.get('received_cue_refs',[])):return None
    relief={}
    for axis in ('comfort','nutrition'):
        delta=_one([q for q in part.get('bodily_differences_objective_analytic_not_actor_beliefs',[])
                    if q.get('feature')==axis and q.get('source')=='ACTUAL_ACTOR_BODY_DELTA'])
        if not delta:continue
        before,after=delta.get('prior'),delta.get('after')
        if type(before) not in (float,int) or type(after) not in (float,int) or not 0<=before<after<=1:continue
        gain=round(after-before,5)
        if gain>=.025 and ep.get('received_relief',{}).get(axis)==gain and row.get('actual_felt_body_change_model',{}).get(axis)==gain:
            relief[axis]=gain
    if not relief:return None
    return {'care_event_ref':row['id'],'care_event_digest':digest(row),'participation_ref':part['id'],
            'participation_digest':digest(part),'giver_ref':other,'received_sign_ref':sign,
            'location':ep['location'],'relief_axes':sorted(relief),
            'not_cause_love_consent_or_future_availability':True}

def care_affect_available(form,access):
    basis=(form.get('lived_affect') or {}).get('basis',{})
    scope=basis.get('received_care_affect_scope')
    own=basis.get('own_care_response_scope')
    if own is not None:
        if type(own) is not dict or own.get('location')!=access.location or not any(
                q.get('kind')=='coactor_present' and q.get('source_actor')==own.get('recipient_ref') for q in access.cues):return False
    if scope is None:return True
    return (type(scope) is dict and scope.get('location')==access.location
            and any(q.get('kind')=='coactor_present' and q.get('source_actor')==scope.get('giver_ref')
                    for q in access.cues))

def _selected_particular_call_parent(owner,path,ep,parent):
    """The exact recruited affect on the selected particular call."""
    a=owner if isinstance(owner,dict) else vars(owner)
    aid=a.get('id',a.get('actor'));f=a.get('forms',{}).get(parent,{})
    aff=f.get('lived_affect') or {};b=aff.get('basis') or {}
    scope=b.get('received_care_affect_scope')
    annotation=path.get('selected_particular_care_affective_currents_analytic_only')
    if (not scope or scope.get('location')!=ep.get('location') or not isinstance(annotation,dict)
            or annotation.get('giver_ref')!=scope.get('giver_ref') or annotation.get('location')!=scope['location']
            or parent not in path.get('pre_event_affective_recruitment_analytic_only',[])
            or ep.get('selected_addressed_party_ref')!=scope['giver_ref']):return None
    witnessed=_one([q for q in annotation.get('currents',[]) if q.get('form_ref')==parent
                    and q.get('affect_digest')==digest(aff) and q.get('orientation')==aff.get('course_orientation')])
    if not witnessed:return None
    return a,scope,annotation,aff


def _particular_aggregate_call_origin(owner,orientation):
    """Keep the exact personally received origin of an aggregate-based call.

    The material origin is independently checked by the projected world
    view. A child's actual, named earlier nutrition receipt is necessary
    for the provisioning entrance; another unselected care event cannot
    silently complete this particular orientation's ancestry.
    """
    from .co_regulation_history import qualified_aggregate_regulation_origin
    a=owner if isinstance(owner,dict) else vars(owner)
    o=orientation
    if not o.get('source_care_period_refs'):return []
    origin_path=_one([q for q in a.get('evidence_paths',[]) if q.get('event')==o.get('origin_event')
                     and q.get('experience_ref')==o.get('experience_ref')
                     and o.get('current_perceived_cue_ref') in q.get('received_cue_refs',[])])
    if not origin_path:return None
    refs=o.get('source_lived_care_event_refs',[])
    if (type(refs) is not list or any(type(ref) is not str or not ref for ref in refs)
            or len(set(refs))!=len(refs) or type(o.get('origin_event_clock')) is not int):return None
    prior=[]
    for ref in refs:
        c=_one([q for q in a.get('experienced_care_events',[]) if q.get('id')==ref
            and q.get('actor')==o.get('actor') and q.get('giver_ref')==o.get('caregiver_ref')
            and type(q.get('clock')) is int and q['clock']<o['origin_event_clock']])
        if not c:return None
        path=_one([q for q in a.get('evidence_paths',[]) if q.get('event')==c.get('event_ref')
            and q.get('experience_ref')==c.get('experience_ref')
            and c.get('received_cue_ref') in q.get('received_cue_refs',[])])
        if (not path or c['id']!=stable_id('personally_experienced_care',{'actor':o['actor'],
                'event':c['event_ref'],'care_cue':c['received_cue_ref']})):return None
        prior.append(c)
    return qualified_aggregate_regulation_origin(owner,o,origin_path,prior_nutrition=any(
        c.get('actual_felt_body_change_model',{}).get('nutrition',0)>0 for c in prior))


def particular_call_nonresponse_source(owner,path,ep,sign,parent):
    """Personally attempted unfinished call, not inferred rejection."""
    selected=_selected_particular_call_parent(owner,path,ep,parent)
    if not selected:return None
    a,scope,annotation,aff=selected
    from .co_regulation_history import qualified_unfinished_call
    found=[]
    for o in a.get('co_regulation_orientations',[]):
        if o.get('caregiver_ref')!=scope['giver_ref']:continue
        for r in o.get('response_history',[]):
            if r.get('event_ref')!=ep.get('event_ref') or r.get('received_sign_ref')!=sign:continue
            qualified=qualified_unfinished_call(owner,o,r)
            if qualified:found.append((o,r,qualified))
    hit=_one(found)
    if not hit:return None
    o,r,q=hit
    aggregate=_particular_aggregate_call_origin(owner,o)
    if aggregate is None:return None
    return {'orientation_ref':o['id'],'response_ref':r['id'],'qualified_unfinished_call':q,
            **({'original_aggregate_care_basis':aggregate} if aggregate else {}),
            'prior_affect_ref':parent,'prior_affect_digest':digest(aff),
            'selected_particular_current_digest':digest(annotation),
            'no_rejection_love_or_other_private_intention_inferred':True}

def particular_call_relief_source(owner,path,ep,sign,parent):
    """Independently answered own call with personally lived bodily relief.

    Reuse the existing exercised-co-regulation receipt, not a parallel care
    event. An aggregate origin may participate through the already admitted,
    independently world-qualified orientation. Runtime offers from its
    projected care view and constitution reprojects that same world gate.
    Nutrition-origin use additionally requires the exact earlier lived
    nutrition evidence in the orientation's own source list, not recognition
    inferred from aggregate food delivery.
    """
    selected=_selected_particular_call_parent(owner,path,ep,parent)
    if not selected:return None
    a,scope,annotation,aff=selected
    clock=ep.get('clock')
    if type(clock) is not int:return None
    from .co_regulation_history import exercised_coregulation_sources
    sources=[q for q in exercised_coregulation_sources(owner,scope['location'],clock+1,[ep['id']])
        if q.get('event_ref')==ep.get('event_ref') and q.get('caregiver_ref')==scope['giver_ref']
        and q.get('clock')==clock]
    source=_one(sources)
    if not source:return None
    if source.get('aggregate_origin_care_refs'):
        o=_one([q for q in a.get('co_regulation_orientations',[]) if q.get('id')==source['orientation_ref']])
        if not o:return None
        origins=_particular_aggregate_call_origin(owner,o)
        if not origins or [q['period_ref'] for q in origins]!=source['aggregate_origin_care_refs']:return None
        if [q['period_digest'] for q in origins]!=source['aggregate_origin_care_digests']:return None
    c=_one([q for q in a.get('experienced_care_events',[]) if q.get('id')==source['care_ref']
            and q.get('received_cue_ref')==sign])
    if not c or not any(type(v) in (int,float) and v>=.025 for v in c.get('actual_felt_body_change_model',{}).values()):return None
    return {'exercised_coregulation_source':source,'response_ref':source['response_ref'],'care_ref':c['id'],
            'prior_affect_ref':parent,'prior_affect_digest':digest(aff),
            'selected_particular_current_digest':digest(annotation),
            'not_love_assurance_or_future_response_inferred':True}


def _view(owner):
    return owner if isinstance(owner,dict) else {**vars(owner),'id':owner.actor}


def care_exploration_sources(owner,event,experience,*,expected=None):
    """Repeated particular care can participate in own bodily exploration.

    Use the existing lived care-affect, independent care receipt and own
    selected activity owners. No inference that relief causes exploration
    or that the child represents a caregiver's mental state.
    """
    from .historical_formation import _receiving_exercise
    from .expectation_afterlife import lived_affect_standing
    from .types import copy
    actor=_view(owner);aid=actor['id']
    if actor.get('role')!='child':return []
    ep=_receiving_exercise(actor,event,experience)
    if (not ep or ep.get('actor_felt_attempt')!='PRACTICE'
            or ep.get('selected_project_refs')!=[] or ep.get('selected_addressed_party_ref') is not None
            or type(ep.get('clock')) is not int):return []
    clock=ep['clock'];site=ep['location'];paths=actor.get('evidence_paths',[])
    p=_one([q for q in paths if q.get('event')==event and q.get('experience_ref')==experience])
    part=_one([q for q in actor.get('participation_history',[]) if q.get('actor')==aid
              and q.get('event_ref')==event and q.get('experience_ref')==experience
              and q.get('own_attempted_operation')=='PRACTICE' and q.get('own_status')=='PERFORMED'])
    if (not p or not part or p.get('own_action')!='PRACTICE'
            or p.get('selected_project_refs')!=[] or p.get('practical_option_ref')!=ep.get('selected_practical_option_ref')
            or ep.get('selected_practical_option_ref')!=stable_id('practical_option',
                {'actor':aid,'clock':clock-1,'action':'PRACTICE','project_ref':None})):return []
    sign=_one([q for q in ep.get('personally_perceived_sign_sources',[])
              if q.get('kind')=='performed_practice' and q.get('source_actor')==aid])
    if not sign or not all(sign['cue_ref'] in row for row in
        (ep.get('received_sign_refs',[]),p.get('received_cue_refs',[]),part.get('received_cue_refs',[]))):return []
    motor=_one([q for q in part.get('bodily_differences_objective_analytic_not_actor_beliefs',[])
                if q.get('feature')=='motor' and q.get('source')=='ACTUAL_ACTOR_BODY_DELTA'])
    if not motor or not 0<=motor.get('prior',-1)<motor.get('after',-1)<=1:return []
    active=p.get('pre_event_affective_recruitment_analytic_only',[])
    if not isinstance(active,list) or len(active)!=len(set(active)):return []
    forms=actor.get('forms',{});out=[]
    for ref in sorted(set(active)):
        if expected is not None and ref!=expected.get('affect_form_ref'):continue
        f=forms.get(ref,{})
        b=(f.get('lived_affect') or {}).get('basis',{})
        scope=b.get('received_care_affect_scope') or {}
        giver=scope.get('giver_ref')
        if (b.get('source_kind')!='RECEIVED_PARTICULAR_CARE' or scope.get('location')!=site
                or type(b.get('clock')) is not int or b['clock']>=clock or not isinstance(giver,str)
                or not lived_affect_standing(actor,f)):continue
        presence=_one([q for q in ep.get('personally_perceived_sign_sources',[])
                       if q.get('kind')=='coactor_present' and q.get('source_actor')==giver])
        if not presence or not all(presence['cue_ref'] in row for row in
            (ep.get('received_sign_refs',[]),p.get('received_cue_refs',[]),part.get('received_cue_refs',[]))):continue
        prior=[]
        for old in actor.get('lived_genesis_episodes',[]):
            if (old.get('actor')!=aid or old.get('location')!=site
                    or type(old.get('clock')) is not int or old['clock']>=clock):continue
            path=_one([q for q in paths if q.get('event')==old.get('event_ref') and q.get('experience_ref')==old.get('experience_ref')])
            if not path:continue
            for cue in old.get('personally_perceived_sign_sources',[]):
                if cue.get('source_actor')!=giver or cue.get('kind') not in ('performed_care','performed_feed'):continue
                source=received_care_affect_source(actor,path,old,cue['cue_ref'])
                if source:
                    prior.append({'episode_ref':old['id'],'event_ref':old['event_ref'],'experience_ref':old['experience_ref'],
                                  'clock':old['clock'],'source':source,'episode_digest':digest(old),'path_digest':digest(path)})
        origin=_one([q for q in prior if q['event_ref']==b.get('current_event_ref')
                     and q['source']['received_sign_ref']==b.get('current_cue_ref')])
        if not origin:continue
        earlier=[q for q in prior if q['event_ref']!=origin['event_ref'] and q['clock']<origin['clock']]
        if not earlier:continue
        # A retained exact history, not an arbitrary numerical attachment
        # score. Two distinct actually received care courses are enough
        # for this provisional offer, not a universal developmental law.
        previous=max(earlier,key=lambda q:(q['clock'],q['episode_ref']))
        if expected is not None and expected.get('prior_care')!=[previous,origin]:continue
        fields={'actor':aid,'event_ref':event,'experience_ref':experience,'clock':clock,'location':site,
                'giver_ref':giver,'affect_form_ref':ref,'affect_digest':digest(f['lived_affect']),
                'prior_care':[previous,origin],
                'current_episode_ref':ep['id'],'current_episode_digest':digest(ep),
                'current_participation_digest':digest(part),'current_path_digest':digest(p),
                'current_sign_ref':sign['cue_ref'],'presence_ref':presence['cue_ref'],
                'not_causal_proof_or_automatic_attachment_or_new_means':True}
        q={'id':stable_id('care_exploration_source',fields),**fields}
        if expected is None or q==expected:out.append(q)
        if expected is None and len(out)>=4:break
    return out


def possible_care_explorations(actor,experience,event):
    if (experience.get('actor')!=actor['id'] or experience.get('own_action')!='PRACTICE'
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True):return []
    seen={q['id'] for q in experience.get('perceived_cues',[])}
    return [b for b in care_exploration_sources(actor,event,experience['ref'])
            if {b['current_sign_ref'],b['presence_ref']}<=seen]


def _world_care_exploration_receipt(world,actor,basis):
    """Bind the native independently settled occurrences to personal receipt.

    No new care law, account, institutional permission or causal assertion.
    The receipt is analyst-only and must not become the child's experience.
    A contemporaneous principal CARE/FEED occurrence is necessary here;
    indirect or aggregated care keeps its separate native owner.
    """
    try:
        aid=actor['id'];giver=basis['giver_ref'];rows=world['public_history']
        if basis['actor']!=aid or len(basis['prior_care'])!=2:return None
        receipts=[]
        for prior in basis['prior_care']:
            src=prior['source'];sign=src['received_sign_ref']
            path=_one([q for q in actor.get('evidence_paths',[]) if q.get('event')==prior['event_ref']
                       and q.get('experience_ref')==prior['experience_ref']])
            op={'RECEIVED_CARE':'CARE','RECEIVED_FEEDING':'FEED'}.get((path or {}).get('own_action'))
            occ=_one([q for q in rows if q.get('primary_occurrence_cue_ref')==sign])
            if (not op or not occ or src['giver_ref']!=giver
                    or (occ.get('actor'),occ.get('action'),occ.get('status'),occ.get('clock'),occ.get('target'))!=
                        (giver,op,'PERFORMED',prior['clock'],aid)):return None
            receipts.append({'episode_ref':prior['episode_ref'],'sign_ref':sign,'operation':op,
                             'occurrence_digest':digest(occ)})
        own=_one([q for q in rows if q.get('primary_occurrence_cue_ref')==basis['current_sign_ref']])
        if (not own or (own.get('actor'),own.get('action'),own.get('status'),own.get('clock'))!=
                (aid,'PRACTICE','PERFORMED',basis['clock'])):return None
        if len({q['sign_ref'] for q in receipts}|{basis['current_sign_ref']})!=3:return None
        fields={'actor':aid,'source_ref':basis['id'],'care_occurrences':receipts,
                'own_occurrence_digest':digest(own),'not_actor_knowledge_of_hidden_cause':True}
        return {'id':stable_id('care_exploration_world_receipt',fields),**fields}
    except (KeyError,TypeError,ValueError):return None


def issue_world_care_explorations(world,actor,experience,event):
    issued=[]
    for b in possible_care_explorations(actor,experience,event):
        receipt=_world_care_exploration_receipt(world,actor,b)
        if receipt:issued.append({**b,'objective_care_exploration':receipt})
    return issued


def _care_exploration_local_standing(owner,b):
    if not isinstance(b,dict):return False
    receipt=b.get('objective_care_exploration')
    local={k:v for k,v in b.items() if k!='objective_care_exploration'}
    if (not isinstance(receipt,dict) or receipt.get('source_ref')!=b.get('id')
            or receipt.get('actor')!=b.get('actor')
            or receipt.get('not_actor_knowledge_of_hidden_cause') is not True
            or receipt.get('id')!=stable_id('care_exploration_world_receipt',{k:v for k,v in receipt.items() if k!='id'})):
        return False
    return care_exploration_sources(owner,b.get('event_ref'),b.get('experience_ref'),expected=local)==[local]


def qualified_care_exploration_refs(world,actor):
    refs=set()
    for form in actor.get('forms',{}).values():
        b=(form.get('historical_formation') or {}).get('care_exploration_basis')
        if (_care_exploration_local_standing(actor,b)
                and _world_care_exploration_receipt(world,actor,b)==b.get('objective_care_exploration')):
            refs.add(b['id'])
    for form in actor.get('forms',{}).values():
        b=(form.get('historical_formation') or {}).get('plural_care_configuration_basis')
        if (_plural_care_local_standing(actor,b)
                and _world_plural_care_receipt(world,actor,b,refs)==b.get('objective_plural_care_configuration')):
            refs.add(b['id'])
    return sorted(refs)


def care_exploration_offers(issued):
    return [{'id':b['id'],'affect_form_ref':b['affect_form_ref'],'giver_ref':b['giver_ref'],
             'location':b['location'],'prior_episode_refs':[q['episode_ref'] for q in b['prior_care']],
             'current_sign_ref':b['current_sign_ref'],'presence_ref':b['presence_ref'],
             'not_automatic_attachment_or_formation':True} for b in issued]


def _care_exploration_formation_shape(form,formation,b):
    return (formation.get('event')==b['event_ref'] and formation.get('experience_ref')==b['experience_ref']
            and formation.get('source_form_refs')==[b['affect_form_ref']]
            and [q.get('ref') for q in formation.get('prior_episodes',[])]==[q['episode_ref'] for q in b['prior_care']]
            and [q.get('ref') for q in formation.get('received_signs',[])]==[b['current_sign_ref'],b['presence_ref']]
            and formation.get('retained_prior_episode_dependency') is True
            and formation.get('retained_current_receipt_dependency') is True
            and formation.get('qualified_operations')==['PRACTICE']
            and not formation.get('activity_refs') and not formation.get('new_undertaking_ref')
            and not formation.get('reconstitutive_source_links')
            and form.get('kind')=='TENSION' and form.get('access','tacit')=='tacit'
            and form.get('scope')=={'locations':[b['location']],'counterpart':b['giver_ref']}
            and form.get('cues')==['practice'] and form.get('enables')==['PRACTICE']
            and bool(form.get('tendencies'))
            and all(q.get('action')=='PRACTICE' and q.get('polarity') in ('APPROACH','WITHHOLD')
                    and not q.get('cue_terms') for q in form['tendencies']))


def qualify_care_exploration(actor,experience,event,candidate,form,formation,issued):
    b=_one([q for q in issued if q.get('id')==candidate.get('care_exploration_basis_ref')])
    if (not b or not _care_exploration_local_standing(actor,b)
            or {k:v for k,v in b.items() if k!='objective_care_exploration'} not in possible_care_explorations(actor,experience,event)):
        raise ValueError('UNISSUED_CARE_EXPLORATION')
    if (candidate.get('kind')!='ADD_FORM'
            or set(candidate)!={'kind','form','formation_basis','care_exploration_basis_ref'}
            or not _care_exploration_formation_shape(form,formation,b)):
        raise ValueError('CARE_EXPLORATION_REQUIRES_LOCAL_TACIT_FORMATION')
    from .types import copy
    return copy(b)


def care_exploration_standing(owner,form,formation):
    b=formation.get('care_exploration_basis')
    if not _care_exploration_local_standing(owner,b):return False
    refs=owner.get('qualified_care_exploration_refs') if isinstance(owner,dict) else owner.qualified_care_exploration_refs
    return ((refs is None or b['id'] in refs)
            and _care_exploration_formation_shape(form,formation,b))


def care_exploration_solicited(form,access):
    b=(form.get('historical_formation') or {}).get('care_exploration_basis')
    if not b:return False
    return any(q.get('kind')=='coactor_present' and q.get('source_actor')==b['giver_ref'] for q in access.cues)


def plural_care_configuration_sources(owner,event,experience,*,expected=None):
    """The actual child can encounter differently constituted relations together.

    Two distinct earlier exploratory formations, each from its own particular
    received-care history, must be co-recruited in a later selected own act.
    No comparison is attributed to the child, no generic attachment category,
    no caregiver's motive or interchangeability, no new action is licensed.
    """
    from itertools import combinations
    from .historical_formation import _receiving_exercise,historical_form_standing
    actor=_view(owner);aid=actor['id']
    if actor.get('role')!='child':return []
    ep=_receiving_exercise(actor,event,experience)
    if (not ep or ep.get('actor_felt_attempt')!='PRACTICE'
            or ep.get('selected_project_refs')!=[] or ep.get('selected_addressed_party_ref') is not None
            or type(ep.get('clock')) is not int):return []
    clock=ep['clock'];site=ep['location']
    if ep.get('selected_practical_option_ref')!=stable_id('practical_option',
        {'actor':aid,'clock':clock-1,'action':'PRACTICE','project_ref':None}):return []
    p=_one([q for q in actor.get('evidence_paths',[]) if q.get('event')==event and q.get('experience_ref')==experience])
    part=_one([q for q in actor.get('participation_history',[]) if q.get('actor')==aid
              and q.get('event_ref')==event and q.get('experience_ref')==experience
              and q.get('own_attempted_operation')=='PRACTICE' and q.get('own_status')=='PERFORMED'])
    if (not p or not part or p.get('own_action')!='PRACTICE'
            or p.get('selected_project_refs')!=[]
            or p.get('practical_option_ref')!=ep.get('selected_practical_option_ref')):return []
    received=set(ep.get('received_sign_refs',[]))&set(p.get('received_cue_refs',[]))&set(part.get('received_cue_refs',[]))
    signs=[q for q in ep.get('personally_perceived_sign_sources',[]) if q.get('cue_ref') in received]
    sign=_one([q for q in signs if q.get('kind')=='performed_practice' and q.get('source_actor')==aid])
    active=p.get('pre_event_affective_recruitment_analytic_only',[])
    if not sign or not isinstance(active,list) or len(active)!=len(set(active)):return []
    roots=[]
    for fid in sorted(active):
        f=actor.get('forms',{}).get(fid,{})
        b=(f.get('historical_formation') or {}).get('care_exploration_basis')
        if (not b or b.get('location')!=site or type(b.get('clock')) is not int or b['clock']>=clock
                or not historical_form_standing(owner,f)):continue
        giver=b['giver_ref']
        presence=_one([q for q in signs if q.get('kind')=='coactor_present' and q.get('source_actor')==giver])
        if presence:
            roots.append({'form_ref':fid,'care_exploration_ref':b['id'],'giver_ref':giver,
                          'origin_episode_ref':b['current_episode_ref'],'origin_clock':b['clock'],
                          'presence_ref':presence['cue_ref'],'formation_digest':digest(f['historical_formation'])})
    out=[]
    for a,b in combinations(roots,2):
        if (a['giver_ref']==b['giver_ref'] or a['origin_episode_ref']==b['origin_episode_ref']
                or a['origin_clock']==b['origin_clock']):continue
        fields={'actor':aid,'event_ref':event,'experience_ref':experience,'clock':clock,'location':site,
                'roots':[a,b],'current_episode_ref':ep['id'],'current_sign_ref':sign['cue_ref'],
                'episode_digest':digest(ep),'path_digest':digest(p),'participation_digest':digest(part),
                'not_conscious_comparison_or_automatic_integration':True}
        q={'id':stable_id('plural_care_exploration_source',fields),**fields}
        if expected is None or q==expected:out.append(q)
        if expected is None and len(out)>=4:break
    return out


def _world_plural_care_receipt(world,actor,basis,refs):
    try:
        if not all(q['care_exploration_ref'] in refs for q in basis['roots']):return None
        own=_one([q for q in world['public_history'] if q.get('primary_occurrence_cue_ref')==basis['current_sign_ref']])
        if (not own or (own.get('actor'),own.get('action'),own.get('status'),own.get('clock'))!=
                (actor['id'],'PRACTICE','PERFORMED',basis['clock'])):return None
        fields={'source_ref':basis['id'],'actor':actor['id'],
                'source_receipts':[actor['forms'][q['form_ref']]['historical_formation']['care_exploration_basis']['objective_care_exploration']['id']
                                    for q in basis['roots']],
                'own_occurrence_digest':digest(own),'not_actor_knowledge_of_hidden_cause':True}
        return {'id':stable_id('plural_care_world_receipt',fields),**fields}
    except (KeyError,TypeError,ValueError):return None


def issue_world_plural_care_configurations(world,actor,experience,event):
    if (experience.get('actor')!=actor['id'] or experience.get('own_action')!='PRACTICE'
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True):return []
    refs=qualified_care_exploration_refs(world,actor)
    out=[]
    seen={q['id'] for q in experience.get('perceived_cues',[])}
    for b in plural_care_configuration_sources(actor,event,experience['ref']):
        if not {b['current_sign_ref'],*(q['presence_ref'] for q in b['roots'])}<=seen:continue
        receipt=_world_plural_care_receipt(world,actor,b,refs)
        if receipt:out.append({**b,'objective_plural_care_configuration':receipt})
    return out


def plural_care_configuration_offers(issued):
    return [{'id':b['id'],'location':b['location'],'current_sign_ref':b['current_sign_ref'],
             'source_form_refs':[q['form_ref'] for q in b['roots']],
             'prior_episode_refs':[q['origin_episode_ref'] for q in b['roots']],
             'presence_refs':[q['presence_ref'] for q in b['roots']],
             'giver_refs':[q['giver_ref'] for q in b['roots']],
             'not_compulsory_reconstitution':True} for b in issued]


def _plural_care_local_standing(owner,b):
    if not isinstance(b,dict):return False
    receipt=b.get('objective_plural_care_configuration')
    local={k:v for k,v in b.items() if k!='objective_plural_care_configuration'}
    if (not isinstance(receipt,dict) or receipt.get('source_ref')!=b.get('id')
            or receipt.get('actor')!=b.get('actor')
            or receipt.get('not_actor_knowledge_of_hidden_cause') is not True
            or receipt.get('id')!=stable_id('plural_care_world_receipt',{k:v for k,v in receipt.items() if k!='id'})):
        return False
    return plural_care_configuration_sources(owner,b.get('event_ref'),b.get('experience_ref'),expected=local)==[local]


def _plural_care_shape(form,formation,b):
    from .historical_formation import RECONSTITUTIVE_RELATIONS
    refs=[q['form_ref'] for q in b['roots']]
    links=formation.get('reconstitutive_source_links',[])
    return (form.get('kind')=='MEDIATOR' and form.get('access','tacit')=='tacit'
            and form.get('cues')==['practice'] and form.get('scope')=={'locations':[b['location']]}
            and form.get('enables')==[] and not form.get('tendencies')
            and formation.get('event')==b['event_ref'] and formation.get('experience_ref')==b['experience_ref']
            and formation.get('source_form_refs')==refs
            and [q['ref'] for q in formation.get('prior_episodes',[])]==[q['origin_episode_ref'] for q in b['roots']]
            and [q['ref'] for q in formation.get('received_signs',[])]==[b['current_sign_ref']]+[q['presence_ref'] for q in b['roots']]
            and formation.get('retained_prior_episode_dependency') is True
            and formation.get('retained_current_receipt_dependency') is True
            and formation.get('qualified_operations')==[] and not formation.get('activity_refs')
            and len(links)==2 and {q['source_form_ref'] for q in links}==set(refs)
            and all(q.get('direction')=='FROM_NEW_FORM' and q.get('contexts')==[b['location']]
                    and q.get('relation') in RECONSTITUTIVE_RELATIONS for q in links))


def qualify_plural_care_configuration(actor,experience,event,candidate,form,formation,issued):
    b=_one([q for q in issued if q.get('id')==candidate.get('plural_care_configuration_basis_ref')])
    if (not b or not _plural_care_local_standing(actor,b)
            or b.get('event_ref')!=event or b.get('experience_ref')!=experience.get('ref')):
        raise ValueError('UNISSUED_PLURAL_CARE_CONFIGURATION')
    if (set(candidate)!={'kind','form','formation_basis','source_links','plural_care_configuration_basis_ref'}
            or candidate.get('kind')!='ADD_FORM' or not _plural_care_shape(form,formation,b)):
        raise ValueError('PLURAL_CARE_CONFIGURATION_REQUIRES_TWO_PARTICULAR_RECONSTITUTIVE_LINKS')
    from .types import copy
    return copy(b)


def plural_care_configuration_standing(owner,form,formation):
    b=formation.get('plural_care_configuration_basis')
    if not _plural_care_local_standing(owner,b):return False
    refs=owner.get('qualified_care_exploration_refs') if isinstance(owner,dict) else owner.qualified_care_exploration_refs
    return (refs is None or b['id'] in refs) and _plural_care_shape(form,formation,b)


def plural_care_configuration_solicited(form,access):
    b=(form.get('historical_formation') or {}).get('plural_care_configuration_basis')
    if not b:return False
    present={q.get('source_actor') for q in access.cues if q.get('kind')=='coactor_present'}
    return access.location==b['location'] and {q['giver_ref'] for q in b['roots']}<=present


def own_particular_care_response_source(owner,path,ep,sign):
    """A caregiver's own elected, costly response to a personally heard call.

    No access to the caller's affect, no inference of obligation or consent.
    The existing costly-care and participation owners independently qualify
    the own contribution. A bare sign or coincident care is insufficient.
    """
    a=_view(owner);aid=a['id'];ev=ep.get('event_ref');ex=ep.get('experience_ref');clock=ep.get('clock')
    if (a.get('role')!='adult' or ep.get('actor')!=aid or type(clock) is not int
            or ep.get('actor_felt_attempt')!='CARE' or path.get('own_action')!='CARE'
            or path.get('event')!=ev or path.get('experience_ref')!=ex
            or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or not ep.get('selected_practical_option_ref')
            or path.get('practical_option_ref')!=ep['selected_practical_option_ref']):return None
    part=_one([q for q in a.get('participation_history',[]) if q.get('actor')==aid
        and q.get('event_ref')==ev and q.get('experience_ref')==ex and q.get('experienced_clock')==clock
        and q.get('own_attempted_operation')=='CARE' and q.get('own_status')=='PERFORMED'
        and q.get('joint_participation_perceived') is True])
    if not part or part.get('id')!=stable_id('participation',{'actor':aid,'event':ev,'experience':ex,'operation':'CARE'}):return None
    other=part.get('reciprocated_partner_actor_visible')
    if type(other) is not str or not other or other==aid:return None
    rows=[q for q in a.get('care_contribution_episodes',[]) if q.get('actor')==aid
        and q.get('recipient_ref')==other and q.get('operation')=='CARE' and q.get('event_ref')==ev
        and q.get('experience_ref')==ex and q.get('clock')==clock and q.get('location')==ep.get('location')
        and q.get('selection_source')==ep['selection_source'] and q.get('actually_received_attempt_sign') is True
        and q.get('world_performed_success_analyst_only') is True
        and type(q.get('bodily_cost_rest_delta')) in (int,float) and 0<q['bodily_cost_rest_delta']<=1
        and q.get('id')==stable_id('costly_personally_offered_care',{'actor':aid,'target':other,'event':ev,'operation':'CARE'})]
    care=_one(rows)
    if not care:return None
    rest=_one([q for q in part.get('bodily_differences_objective_analytic_not_actor_beliefs',[])
        if q.get('feature')=='rest' and q.get('source')=='ACTUAL_ACTOR_BODY_DELTA'
        and type(q.get('prior')) in (float,int) and type(q.get('after')) in (float,int)
        and 0<=q['after']<q['prior']<=1])
    if not rest or round(rest['prior']-rest['after'],5)!=care['bodily_cost_rest_delta']:return None
    own=_one([q for q in path.get('lived_affect_signs_analytic_only',[]) if q.get('kind')=='performed_care'
        and q.get('source_actor')==aid and 'independent_coactor_contribution' in q.get('tags',[])])
    call=_one([q for q in path.get('lived_affect_signs_analytic_only',[]) if q.get('ref')==sign
        and q.get('kind')=='performed_signal' and q.get('source_actor')==other
        and 'joint_activity_performed' in q.get('tags',[])])
    if not own or not call:return None
    for q in (own,call):
        ref=q['ref']
        if not all(ref in refs for refs in (path.get('received_cue_refs',[]),ep.get('received_sign_refs',[]),part.get('received_cue_refs',[]))):return None
        if {'cue_ref':ref,'kind':q['kind'],'source_actor':q['source_actor']} not in ep.get('personally_perceived_sign_sources',[]):return None
    return {'recipient_ref':other,'location':ep['location'],'call_sign_ref':sign,'own_care_sign_ref':own['ref'],
        'care_contribution_ref':care['id'],'care_contribution_digest':digest(care),'participation_ref':part['id'],
        'participation_digest':digest(part),'not_love_obligation_or_other_private_state':True}



def world_own_care_response_standing(world, actor, basis):
    """Independent occurrence gate for the adult's local response source.

    Public event and both objective signs must agree. Neither replaces
    personal receipt. Historical sign retention is not present availability.
    """
    source=basis.get('own_care_response_source') or {}
    if basis.get('source_kind')!='OWN_PARTICULAR_CARE_RESPONSE':return False
    aid=actor.get('id');other=source.get('recipient_ref');clock=basis.get('clock')
    call=source.get('call_sign_ref');care=source.get('own_care_sign_ref')
    if (not aid or not other or other==aid or type(clock) is not int or not call or not care or call==care):return False
    event=_one([r for r in world.get('public_history',[]) if r.get('primary_occurrence_cue_ref')==call])
    if (not event or (event.get('actor'),event.get('target'),event.get('action'),event.get('status'),event.get('coactor'),event.get('coactor_action'),event.get('clock'))
            !=(other,aid,'SIGNAL','PERFORMED',aid,'CARE',clock)
            or event.get('coactor_contribution_cue_refs',[]).count(care)!=1):return False
    for ref,kind,who,tag in ((call,'performed_signal',other,'joint_activity_performed'),(care,'performed_care',aid,'independent_coactor_contribution')):
        cue=_one([q for q in world.get('cues',[]) if q.get('id')==ref])
        if (not cue or (cue.get('kind'),cue.get('source_actor'),cue.get('clock'),cue.get('location'))
                !=(kind,who,clock,source.get('location')) or tag not in cue.get('tags',[])):return False
        if ref==care and cue.get('actor_accessible_target_ref')!=other:return False
    return True


def qualified_own_care_response_refs(world,actor):
    return sorted(f['id'] for f in actor.get('forms',{}).values()
        if world_own_care_response_standing(world,actor,(f.get('lived_affect') or {}).get('basis',{})))
