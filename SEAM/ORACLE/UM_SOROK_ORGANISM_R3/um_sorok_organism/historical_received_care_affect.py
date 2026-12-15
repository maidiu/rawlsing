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
    scope=(form.get('lived_affect') or {}).get('basis',{}).get('received_care_affect_scope')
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
