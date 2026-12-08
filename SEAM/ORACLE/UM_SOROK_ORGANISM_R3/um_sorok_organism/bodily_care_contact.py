"""Opt-in material tactile contact in actual direct caregiving.

A sourcefree site may specify a concrete quality of bodily care contact.
Contact is a separate physical sign, not an inference of affection or the
identity of a caregiver. No aggregate care period generates such signs.
"""
from math import isfinite
from .types import stable_id, digest, copy

POLICY='SOURCEFREE_DIRECT_CARE_CONTACT_R1'
FEED_POLICY='SOURCEFREE_MATERIAL_FEEDING_CONTACT_R1'
FEED_ORIGIN_POLICY='SOURCEFREE_MATERIAL_FEEDING_CONTACT_BY_ORIGIN_R2'
CARE_KIND='care_bodily_contact'
FEED_KIND='feeding_bodily_contact'
CONTACT_KINDS=(CARE_KIND,FEED_KIND)

def quality_term(kind,quality):
    return ('feeding_contact_quality:' if kind==FEED_KIND else 'contact_quality:')+quality


def contact_policy(world,site,kind=CARE_KIND,*,origin=None):
    q=world['sites'].get(site,{}).get('direct_feeding_contact' if kind==FEED_KIND else 'direct_care_contact')
    if q is None:return None
    if kind==FEED_KIND and type(q) is dict and q.get('policy')==FEED_ORIGIN_POLICY:
        from .material_provisioning import ORIGINS
        table=q.get('qualities_by_origin')
        if (set(q)!={'policy','source_ref','qualities_by_origin'} or type(q['source_ref']) is not str or not q['source_ref']
            or type(table) is not dict or not table or not set(table)<=ORIGINS):
            raise ValueError('FEED_CONTACT_INVALID_ORIGIN_POLICY')
        for row in table.values():
            if (type(row) is not dict or set(row)!={'quality','threshold'} or type(row['quality']) is not str
                or not row['quality'] or len(row['quality'])>64 or type(row['threshold']) not in (int,float)
                or not isfinite(row['threshold']) or not 0<=row['threshold']<=1):
                raise ValueError('FEED_CONTACT_INVALID_ORIGIN_QUALITY')
        if origin not in table:return None
        # Digest the entire independently authored source and the selected
        # actual origin; this analyst basis never enters the tactile packet.
        return {'policy':FEED_ORIGIN_POLICY,'source_ref':q['source_ref'],'origin':origin,
                'source_digest':digest(q),**copy(table[origin])}
    if (type(q) is not dict or set(q)!={'policy','source_ref','quality','threshold'} or q['policy']!=(FEED_POLICY if kind==FEED_KIND else POLICY)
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


def _actual_feeding(world,event,site):
    """Actual full food-unit transaction, distinct from the care labor model."""
    if event.get('status')!='PERFORMED':return None
    direct=event.get('action')=='FEED' and event.get('outcome')=='MATERIAL_FOOD_GIVEN'
    responsive=(event.get('action')=='SIGNAL' and event.get('outcome')=='JOINT_ACTIVITY_PERFORMED'
                and event.get('coactor_action')=='FEED' and event.get('coactor')==event.get('target'))
    if not (direct or responsive):return None
    giver=event['actor'] if direct else event['coactor'];recipient=event['target'] if direct else event['actor'];t=event['clock']
    rows=[r for r in world.get('material_feeding_events',[]) if r['id']==event.get('material_feeding_ref')]
    if len(rows)!=1:raise ValueError('FEED_CONTACT_MISSING_ACTUAL_MATERIAL')
    row=rows[0];origin=row.get('food_source')
    from .material_provisioning import ORIGINS
    if (origin not in ORIGINS or type(row.get('food_consumed')) not in (int,float) or row['food_consumed']!=1 or row.get('human_authored_offer_ref')
        or (row['giver'],row['recipient'],row['clock'],row['site'])!=(giver,recipient,t,site)
        or row['id']!=stable_id('independently_performed_feeding',{'world':world['id'],'clock':t,'giver':giver,'recipient':recipient,'origin':origin})):
        raise ValueError('FEED_CONTACT_DIVERGENT_MATERIAL')
    labor=[r for r in world.get('social_reproductive_labor',[]) if r.get('material_feed_ref')==row['id']]
    if (len(labor)!=1 or labor[0].get('id')!=row['id']+':labor' or labor[0].get('work_kind')!='DIRECT_MATERIAL_FEEDING'
        or (labor[0]['giver'],labor[0]['recipient'],labor[0]['clock'],labor[0]['site'])!=(giver,recipient,t,site)):
        raise ValueError('FEED_CONTACT_DIVERGENT_LABOR')
    return row


def retain_feeding_contact(world,event,site):
    row=_actual_feeding(world,event,site)
    if row is None:return None
    q=contact_policy(world,site,FEED_KIND,origin=row['food_source'])
    if q is None:return None
    from .world import add_cue
    if any(c.get('feeding_contact_material_ref')==row['id'] for c in world['cues']):raise ValueError('FEED_CONTACT_DUPLICATE')
    if event['clock']!=world['clock'] or any(world['positions'].get(a)!=site for a in (row['giver'],row['recipient'])):
        raise ValueError('FEED_CONTACT_NOT_CURRENT_SETTLEMENT')
    c=add_cue(world,FEED_KIND,['bodily_feeding_contact',quality_term(FEED_KIND,q['quality'])],site,'tactile',
        'Feeding contact: '+q['quality']+'.',row['giver'],row['recipient'],threshold=q['threshold'])
    c.update(feeding_contact_material_ref=row['id'],care_contact_policy_digest=digest(q),contact_quality=q['quality'])
    return c['id']


def project_direct_contact(world,actor,cue,site,*,at=None):
    """Only the particular recipient has this touch sign; no source attribution."""
    a=actor['id'];t=world['clock'] if at is None else at;kind=cue.get('kind')
    if kind not in CONTACT_KINDS:return None
    feeding=kind==FEED_KIND
    ref_key='feeding_contact_material_ref' if feeding else 'care_contact_labor_ref'
    event_key='material_feeding_ref' if feeding else 'social_reproductive_labor_ref'
    if (type(cue.get(ref_key)) is not str or cue.get('clock')!=t or cue.get('last_access_clock')!=t or cue.get('location')!=site or cue.get('private_to')!=a
        or world['positions'].get(a)!=site or cue.get('modality')!='tactile'):return None
    actual=[e for e in world['public_history'] if e.get('clock')==t and e.get('status')=='PERFORMED'
            and e.get(event_key)==cue.get(ref_key)]
    if len(actual)!=1:return None
    row=(_actual_feeding if feeding else _actual_care)(world,actual[0],site)
    if row is None or (row['giver'],row['recipient'])!=(cue.get('source_actor'),a):return None
    q=contact_policy(world,site,kind,origin=row.get('food_source') if feeding else None)
    if (q is None or actor['body']['sensor']<q['threshold'] or cue.get('threshold')!=q['threshold']
        or cue.get('care_contact_policy_digest')!=digest(q) or cue.get('contact_quality')!=q['quality']
        or cue.get('tags')!=['bodily_feeding_contact' if feeding else 'bodily_contact',quality_term(kind,q['quality'])]
        or cue.get('description')!=('Feeding contact: ' if feeding else 'Bodily contact: ')+q['quality']+'.'):return None
    matches=[(i,c) for i,c in enumerate(world['cues']) if c.get(ref_key)==cue[ref_key]]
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
    paths=[p for p in get('evidence_paths') if cue['id'] in p.get('received_cue_refs',[]) and p.get('own_action') in ('RECEIVED_CARE','RECEIVED_FEEDING','SIGNAL')]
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
        if (c.get('kind') not in CONTACT_KINDS or c.get('private_to')!=a or c.get('clock')!=t or c.get('source_actor') is not None
            or not _own_contact_receipt(constitution,c)):continue
        ref=response_ref(a,c)
        out.append({'option_id':stable_id('care_contact_orientation_option',{'actor':a,'clock':t,'contact':c['id']}),
            'actor':a,'as_of_clock':t,'operation':'ORIENT','project_id':None,
            'grounds_status':'OWN_RECEIVED_NONLEXICAL_CONTACT_ORIENTATION','binding_status':'RESPONSE_TO_OWN_CONTACT_NOT_REPEATED_TOUCH',
            'received_contact_cue_ref':c['id'],'contact_quality':c['contact_quality'],
            **({'contact_kind':FEED_KIND} if c['kind']==FEED_KIND else {}),
            'world_request':{'operation':'ORIENT','addressed_party_ref':None,'material_object_ref':ref},
            'anticipated_difference':None,'beneficiary_as_apprehended':None,'priority':None,
            'not_actor_self_account':True,'not_world_outcome':True})
    return out[:8]


def qualify_contact_response(world,actor,attempt,site):
    if attempt.actor!=actor['id'] or attempt.action!='ORIENT' or attempt.target is not None:return None
    found=[]
    for c in world['cues']:
        if c.get('kind') not in CONTACT_KINDS or response_ref(actor['id'],c)!=attempt.object_ref:continue
        projected=project_direct_contact(world,actor,c,site)
        if projected is not None and _own_contact_receipt(actor,projected):found.append(projected)
    return found[0] if len(found)==1 else None


def project_contact_response(world,actor,cue,site):
    a=actor['id'];t=world['clock'];ref=cue.get('prior_contact_cue_ref')
    if (cue.get('kind')!='performed_orient' or cue.get('clock')!=t or cue.get('last_access_clock')!=t or cue.get('location')!=site
        or cue.get('source_actor')!=a or cue.get('private_to')!=a or cue.get('modality')!='tactile'):return None
    raw=[c for c in world['cues'] if c.get('id')==ref and c.get('kind') in CONTACT_KINDS]
    if len(raw)!=1:return None
    prior=project_direct_contact(world,actor,raw[0],site,at=t-1)
    if prior is None or not _own_contact_receipt(actor,prior):return None
    quality=prior['contact_quality'];feeding=prior['kind']==FEED_KIND
    expected=('Bodily orientation following feeding contact: ' if feeding else 'Bodily orientation following contact: ')+quality+'.'
    if (cue.get('tags')!=['orient','contact_orientation',quality_term(prior['kind'],quality)] or cue.get('description')!=expected
        or cue.get('threshold')!=prior['threshold'] or cue.get('contact_quality')!=quality
        or cue.get('prior_contact_kind')!=(FEED_KIND if feeding else None)
        or cue.get('no_second_contact_inferred') is not True):return None
    events=[e for e in world['public_history'] if e.get('actor')==a and e.get('clock')==t and e.get('action')=='ORIENT'
        and e.get('status')=='PERFORMED' and e.get('outcome')=='CONTACT_ORIENTATION_PERFORMED'
        and e.get('object_ref')==response_ref(a,prior) and e.get('primary_occurrence_cue_ref')==cue['id']]
    if len(events)!=1:return None
    return copy(cue)
