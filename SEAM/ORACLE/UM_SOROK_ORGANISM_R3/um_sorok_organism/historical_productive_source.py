"""A formative object, a current means, and a newly produced thing differ.

Only the actual world owner determines the required borrowed means. The
actor's formative source is retained separately from the unbound production
request and the personally received product. No physical use or title inferred.
"""
from .types import stable_id, copy, GRADE
from .historical_new_direction import _occurrence, _view, _one


def source_standing(owner,end):
    a=_view(owner);obj=end.get('origin_material_object_ref');cue=end.get('actor_perceived_cue_ref')
    if not isinstance(obj,str) or not isinstance(cue,str):return False
    p=_one([p for p in a['evidence_paths'] if p.get('event')==end.get('origin_event')
        and p.get('experience_ref')==end.get('experience_ref') and cue in p.get('received_cue_refs',[])])
    o=_one([o for o in a['object_encounters'] if o.get('actor')==a['id'] and o.get('event_ref')==end.get('origin_event')
        and o.get('experience_ref')==end.get('experience_ref') and o.get('perceived_cue_ref')==cue
        and o.get('material_object_ref')==obj and o.get('id')==stable_id('object_experience',
            {'actor':a['id'],'event':end.get('origin_event'),'cue':cue,'object':obj})])
    return bool(p and o)


def _trial_product(a,end,t):
    if (t.get('operation')!='MAKE_OBJECT' or t.get('actor_experienced_status')!='PERFORMED'
            or t.get('source_material_object_ref')!=end.get('origin_material_object_ref')
            or t.get('eliciting_possible_end_ref')!=end['id']):return None
    obj=t.get('personally_received_produced_object_ref');sign=t.get('produced_object_cue_ref')
    if (not isinstance(obj,str) or obj==end['origin_material_object_ref']
            or sign not in t.get('received_sign_refs',[])):return None
    receipt=_occurrence(a,t['event_ref'],t['experience_ref'],'MAKE_OBJECT',obj,sign,t['original_situated_trial_ref'])
    return (obj,receipt) if receipt else None


def qualify_product_takeup(owner,end,event,experience,clock,location):
    a=_view(owner)
    if not source_standing(a,end):return None
    matches=[]
    for t in end.get('trial_history',[]):
        prod=_trial_product(a,end,t)
        if not prod:continue
        obj,prior=prod
        if prior['location']!=location or prior['clock']>=clock:continue
        for o in a['object_encounters']:
            if o.get('event_ref')!=event or o.get('experience_ref')!=experience or o.get('material_object_ref')!=obj:continue
            later=_occurrence(a,event,experience,'INSPECT',obj,o['perceived_cue_ref'])
            if later and later['clock']==clock and later['location']==location:
                b={'actor':a['id'],'end_ref':end['id'],'source_object_ref':end['origin_material_object_ref'],
                   'trial_ref':t['id'],'product_ref':obj,'production_occurrence':prior,'later_inspection':later,
                   'location':location,'not_title_or_required_means_inferred':True,'grade':GRADE}
                b['id']=stable_id('source_product_takeup',b);matches.append(b)
    return _one(matches)


def product_project_available(owner,project,location):
    b=project.get('source_product_takeup_basis')
    if b is None:return True
    a=_view(owner)
    end=_one([e for e in a['possible_ends'] if e.get('id')==b.get('end_ref')
             and e.get('status')=='TAKEN_UP_AS_PRACTICAL_PROJECT'
             and any(t.get('project_ref')==project['id'] for t in e.get('subsequent_takeup',[]))])
    if not end or project.get('means')!=['MAKE_OBJECT'] or location!=b.get('location'):return False
    o=b.get('later_inspection') or {}
    return b==qualify_product_takeup(a,end,o.get('event_ref'),o.get('experience_ref'),o.get('clock'),location)


def possible_product_takeups(actor,experience,event_ref):
    if experience.get('own_action')!='INSPECT' or experience.get('status')!='PERFORMED':return []
    offers=[]
    for end in actor.get('possible_ends',[]):
        if (end.get('status')!='POSSIBLE_NOT_ACQUIRED_MOTIVE' or 'MAKE_OBJECT' not in end.get('possible_means',[])
                or not end.get('origin_material_object_ref')):continue
        b=qualify_product_takeup(actor,end,event_ref,experience['ref'],experience['clock'],experience['location'])
        if b:offers.append({'kind':'TAKE_UP_POSSIBLE_END','possible_end_ref':end['id'],'means':['MAKE_OBJECT'],
                            'later_perceived_cue_ref':b['later_inspection']['sign_ref'],
                            'source_product_takeup_basis_ref':b['id']})
    return offers[:8]
