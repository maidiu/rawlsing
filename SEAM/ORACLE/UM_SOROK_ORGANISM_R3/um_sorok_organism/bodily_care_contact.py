"""Opt-in material tactile contact in actual direct caregiving.

A sourcefree site may specify a concrete quality of bodily care contact.
Contact is a separate physical sign, not an inference of affection or the
identity of a caregiver. No aggregate care period generates such signs.
"""
from math import isfinite
from .types import stable_id, digest, copy

POLICY='SOURCEFREE_DIRECT_CARE_CONTACT_R1'


def contact_policy(world,site):
    q=world['sites'].get(site,{}).get('direct_care_contact')
    if q is None:return None
    if (type(q) is not dict or set(q)!={'policy','source_ref','quality','threshold'} or q['policy']!=POLICY
        or type(q['source_ref']) is not str or not q['source_ref'] or type(q['quality']) is not str or not q['quality'] or len(q['quality'])>64
        or type(q['threshold']) not in (int,float) or not isfinite(q['threshold']) or not 0<=q['threshold']<=1):
        raise ValueError('CARE_CONTACT_INVALID_POLICY')
    return q


def _actual_care(world,event,site):
    if event.get('status')!='PERFORMED':return None
    direct=event.get('action')=='CARE' and event.get('outcome')=='CARE_GIVEN'
    responsive=(event.get('action')=='SIGNAL' and event.get('outcome')=='JOINT_ACTIVITY_PERFORMED'
                and event.get('coactor_action')=='CARE' and event.get('coactor')==event.get('target'))
    if not (direct or responsive):return None
    rows=[r for r in world.get('social_reproductive_labor',[]) if r['id']==event.get('social_reproductive_labor_ref')]
    if len(rows)!=1:raise ValueError('CARE_CONTACT_MISSING_ACTUAL_LABOR')
    row=rows[0];giver=event['actor'] if direct else event['coactor'];recipient=event['target'] if direct else event['actor'];t=event['clock']
    if (row['settlement_kind']!=('DIRECT_CARE' if direct else 'CONTINGENT_RESPONSE') or (row['giver'],row['recipient'],row['clock'],row['site'])!=(giver,recipient,t,site)
        or row['id']!=stable_id('care_work',{'giver':giver,'recipient':recipient,'clock':t,'location':site})):
        raise ValueError('CARE_CONTACT_DIVERGENT_ACTUAL_LABOR')
    return row


def retain_direct_contact(world,event,site):
    q=contact_policy(world,site)
    if q is None:return None
    row=_actual_care(world,event,site)
    if row is None:return None
    from .world import add_cue
    if any(c.get('care_contact_labor_ref')==row['id'] for c in world['cues']):raise ValueError('CARE_CONTACT_DUPLICATE_ACTUAL_CONTACT')
    if event['clock']!=world['clock'] or any(world['positions'].get(a)!=site for a in (row['giver'],row['recipient'])):
        raise ValueError('CARE_CONTACT_NOT_CURRENT_SETTLEMENT')
    c=add_cue(world,'care_bodily_contact',['bodily_contact','contact_quality:'+q['quality']],site,'tactile',
        'Bodily contact: '+q['quality']+'.',row['giver'],row['recipient'],threshold=q['threshold'])
    c.update(care_contact_labor_ref=row['id'],care_contact_policy_digest=digest(q),contact_quality=q['quality'])
    return c['id']


def project_direct_contact(world,actor,cue,site,*,at=None):
    """Only the particular recipient has this touch sign; no source attribution."""
    a=actor['id'];t=world['clock'] if at is None else at;q=contact_policy(world,site)
    if (q is None or cue.get('clock')!=t or cue.get('last_access_clock')!=t or cue.get('location')!=site or cue.get('private_to')!=a
        or world['positions'].get(a)!=site or cue.get('modality')!='tactile' or actor['body']['sensor']<q['threshold']
        or cue.get('threshold')!=q['threshold'] or cue.get('care_contact_policy_digest')!=digest(q)
        or cue.get('contact_quality')!=q['quality'] or cue.get('tags')!=['bodily_contact','contact_quality:'+q['quality']]
        or cue.get('description')!='Bodily contact: '+q['quality']+'.'):return None
    actual=[e for e in world['public_history'] if e.get('clock')==t and e.get('status')=='PERFORMED'
            and e.get('social_reproductive_labor_ref')==cue.get('care_contact_labor_ref')]
    if len(actual)!=1:return None
    row=_actual_care(world,actual[0],site)
    if row is None or (row['giver'],row['recipient'])!=(cue.get('source_actor'),a):return None
    matches=[(i,c) for i,c in enumerate(world['cues']) if c.get('care_contact_labor_ref')==cue['care_contact_labor_ref']]
    if len(matches)!=1 or matches[0][1]!=cue:return None
    i=matches[0][0]
    if cue['id']!=stable_id('cue',{'n':t,'tags':cue['tags'],'s':cue['source_actor'],'d':cue['description'],'index':i}):return None
    # Actual visual recognition of a source, if available, remains a separate
    # occurrence. Touch alone does not identify that person or its meaning.
    return {**{k:copy(cue[k]) for k in ('id','clock','last_access_clock','kind','tags','location','modality','description','private_to','threshold','contact_quality')},
            'source_actor':None,'source_identification_not_established':True,'not_affection_or_causal_comprehension':True}


def _own_contact_receipt(owner,cue):
    """Exact received event and bodily participation, not merely access."""
    a=owner['id'] if isinstance(owner,dict) else owner.actor
    def get(name):return owner.get(name,[]) if isinstance(owner,dict) else getattr(owner,name,[])
    paths=[p for p in get('evidence_paths') if cue['id'] in p.get('received_cue_refs',[]) and p.get('own_action') in ('RECEIVED_CARE','SIGNAL')]
    if len(paths)!=1:return False
    p=paths[0];operation='SIGNAL' if p['own_action']=='SIGNAL' else None
    parts=[r for r in get('participation_history') if r.get('actor')==a and r.get('event_ref')==p['event'] and r.get('experience_ref')==p['experience_ref']
        and r.get('experienced_clock')==cue['clock'] and r.get('own_attempted_operation')==operation and r.get('own_status')==('PERFORMED' if operation else 'OBSERVED') and r.get('felt_effect_grade')=='SOMATIC_CARE_CANDIDATE'
        and cue['id'] in r.get('received_cue_refs',[])]
    return len(parts)==1 and parts[0]['id']==stable_id('participation',{'actor':a,'event':p['event'],'experience':p['experience_ref'],'operation':operation})


def response_ref(actor,cue):return stable_id('care_contact_response',{'actor':actor,'contact':cue['id'],'clock':cue['clock']})
def is_response_ref(ref):return isinstance(ref,str) and ref.startswith('care_contact_response_')


def contact_orientation_alternatives(constitution,access):
    from .organism import eligible
    a=constitution.actor;t=access.world_clock
    if a!=access.actor or constitution.clock!=t or not eligible(constitution.body,'ORIENT')[0]:return []
    out=[]
    for c in access.cues:
        if (c.get('kind')!='care_bodily_contact' or c.get('private_to')!=a or c.get('clock')!=t or c.get('source_actor') is not None
            or not _own_contact_receipt(constitution,c)):continue
        ref=response_ref(a,c)
        out.append({'option_id':stable_id('care_contact_orientation_option',{'actor':a,'clock':t,'contact':c['id']}),
            'actor':a,'as_of_clock':t,'operation':'ORIENT','project_id':None,
            'grounds_status':'OWN_RECEIVED_NONLEXICAL_CONTACT_ORIENTATION','binding_status':'RESPONSE_TO_OWN_CONTACT_NOT_REPEATED_TOUCH',
            'received_contact_cue_ref':c['id'],'contact_quality':c['contact_quality'],
            'world_request':{'operation':'ORIENT','addressed_party_ref':None,'material_object_ref':ref},
            'anticipated_difference':None,'beneficiary_as_apprehended':None,'priority':None,
            'not_actor_self_account':True,'not_world_outcome':True})
    return out[:8]


def qualify_contact_response(world,actor,attempt,site):
    if attempt.actor!=actor['id'] or attempt.action!='ORIENT' or attempt.target is not None:return None
    found=[]
    for c in world['cues']:
        if c.get('kind')!='care_bodily_contact' or response_ref(actor['id'],c)!=attempt.object_ref:continue
        projected=project_direct_contact(world,actor,c,site)
        if projected is not None and _own_contact_receipt(actor,projected):found.append(projected)
    return found[0] if len(found)==1 else None


def project_contact_response(world,actor,cue,site):
    a=actor['id'];t=world['clock'];ref=cue.get('prior_contact_cue_ref')
    if (cue.get('kind')!='performed_orient' or cue.get('clock')!=t or cue.get('last_access_clock')!=t or cue.get('location')!=site
        or cue.get('source_actor')!=a or cue.get('private_to')!=a or cue.get('modality')!='tactile'):return None
    raw=[c for c in world['cues'] if c.get('id')==ref and c.get('kind')=='care_bodily_contact']
    if len(raw)!=1:return None
    prior=project_direct_contact(world,actor,raw[0],site,at=t-1)
    if prior is None or not _own_contact_receipt(actor,prior):return None
    quality=prior['contact_quality'];expected='Bodily orientation following contact: '+quality+'.'
    if (cue.get('tags')!=['orient','contact_orientation','contact_quality:'+quality] or cue.get('description')!=expected
        or cue.get('threshold')!=prior['threshold'] or cue.get('contact_quality')!=quality
        or cue.get('no_second_contact_inferred') is not True):return None
    events=[e for e in world['public_history'] if e.get('actor')==a and e.get('clock')==t and e.get('action')=='ORIENT'
        and e.get('status')=='PERFORMED' and e.get('outcome')=='CONTACT_ORIENTATION_PERFORMED'
        and e.get('object_ref')==response_ref(a,prior) and e.get('primary_occurrence_cue_ref')==cue['id']]
    if len(events)!=1:return None
    return copy(cue)
