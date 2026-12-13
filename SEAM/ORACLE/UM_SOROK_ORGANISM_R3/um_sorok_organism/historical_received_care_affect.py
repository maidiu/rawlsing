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
