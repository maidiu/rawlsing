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
    if (event.get('action')!='CARE' or event.get('status')!='PERFORMED' or event.get('outcome')!='CARE_GIVEN'):return None
    rows=[r for r in world.get('social_reproductive_labor',[]) if r['id']==event.get('social_reproductive_labor_ref')]
    if len(rows)!=1:raise ValueError('CARE_CONTACT_MISSING_ACTUAL_LABOR')
    row=rows[0];giver=event['actor'];recipient=event['target'];t=event['clock']
    if (row['settlement_kind']!='DIRECT_CARE' or (row['giver'],row['recipient'],row['clock'],row['site'])!=(giver,recipient,t,site)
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


def project_direct_contact(world,actor,cue,site):
    """Only the particular recipient has this touch sign; no source attribution."""
    a=actor['id'];t=world['clock'];q=contact_policy(world,site)
    if (q is None or cue.get('clock')!=t or cue.get('last_access_clock')!=t or cue.get('location')!=site or cue.get('private_to')!=a
        or world['positions'].get(a)!=site or cue.get('modality')!='tactile' or actor['body']['sensor']<q['threshold']
        or cue.get('threshold')!=q['threshold'] or cue.get('care_contact_policy_digest')!=digest(q)
        or cue.get('contact_quality')!=q['quality'] or cue.get('tags')!=['bodily_contact','contact_quality:'+q['quality']]
        or cue.get('description')!='Bodily contact: '+q['quality']+'.'):return None
    actual=[e for e in world['public_history'] if e.get('action')=='CARE' and e.get('clock')==t and e.get('status')=='PERFORMED'
            and e.get('actor')==cue.get('source_actor') and e.get('target')==a and e.get('social_reproductive_labor_ref')==cue.get('care_contact_labor_ref')]
    if len(actual)!=1 or _actual_care(world,actual[0],site) is None:return None
    matches=[(i,c) for i,c in enumerate(world['cues']) if c.get('care_contact_labor_ref')==cue['care_contact_labor_ref']]
    if len(matches)!=1 or matches[0][1]!=cue:return None
    i=matches[0][0]
    if cue['id']!=stable_id('cue',{'n':t,'tags':cue['tags'],'s':cue['source_actor'],'d':cue['description'],'index':i}):return None
    # Actual visual recognition of a source, if available, remains a separate
    # occurrence. Touch alone does not identify that person or its meaning.
    return {**{k:copy(cue[k]) for k in ('id','clock','last_access_clock','kind','tags','location','modality','description','private_to','threshold','contact_quality')},
            'source_actor':None,'source_identification_not_established':True,'not_affection_or_causal_comprehension':True}
