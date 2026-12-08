"""A bounded nonlexical historical formation basis, not a new psyche owner.

Actual contact and actual own response qualify a possible later organization.
The existing development owner admits a semantic hypothesis; no valence,
caregiver recognition, skill or conscious explanation is forced here.
"""
from .types import stable_id,copy
from .bodily_care_contact import response_ref


def _get(owner,key,default=None):return owner.get(key,default) if isinstance(owner,dict) else getattr(owner,key,default)
def _one(rows):return rows[0] if len(rows)==1 else None


def _standing_pair(owner,contact,orientation,t,site,quality,*,current_event=None,current_experience=None):
    a=_get(owner,'id',_get(owner,'actor'));paths=_get(owner,'evidence_paths',[]);parts=_get(owner,'participation_history',[]);eps=_get(owner,'lived_genesis_episodes',[])
    origin=_one([p for p in paths if p.get('own_action')=='RECEIVED_CARE' and contact in p.get('received_cue_refs',[])])
    own=_one([p for p in paths if p.get('own_action')=='ORIENT' and orientation in p.get('received_cue_refs',[])])
    if not origin or not own or origin['event']==own['event']:return None
    if current_event is not None and (own['event'],own['experience_ref'])!=(current_event,current_experience):return None
    option=stable_id('care_contact_orientation_option',{'actor':a,'clock':t-1,'contact':contact})
    if own.get('practical_option_ref')!=option:return None
    term='contact_quality:'+quality
    def match(path,clock,op,status,ref):
        r=_one([x for x in parts if x.get('actor')==a and x.get('event_ref')==path['event'] and x.get('experience_ref')==path['experience_ref']
            and x.get('experienced_clock')==clock and x.get('own_attempted_operation')==op and x.get('own_status')==status and ref in x.get('received_cue_refs',[])])
        if not r or r['id']!=stable_id('participation',{'actor':a,'event':path['event'],'experience':path['experience_ref'],'operation':op}):return None
        return r
    received=match(origin,t-1,None,'OBSERVED',contact);performed=match(own,t,'ORIENT','PERFORMED',orientation)
    if not received or received.get('felt_effect_grade')!='SOMATIC_CARE_CANDIDATE' or not performed:return None
    def episode(path,clock,ref,kind,source):
        e=_one([x for x in eps if x.get('actor')==a and x.get('event_ref')==path['event'] and x.get('experience_ref')==path['experience_ref']
            and x.get('clock')==clock and x.get('location')==site and ref in x.get('received_sign_refs',[]) and term.casefold() in x.get('received_sign_tags',[])
            and {'cue_ref':ref,'kind':kind,'source_actor':source} in x.get('personally_perceived_sign_sources',[])])
        if not e or e['id']!=stable_id('personally_lived_genesis_episode',{'actor':a,'event':path['event'],'experience':path['experience_ref']}):return None
        return e
    e0=episode(origin,t-1,contact,'care_bodily_contact',None);e1=episode(own,t,orientation,'performed_orient',a)
    if not e0 or not e1 or e0.get('actor_felt_attempt') is not None or e1.get('actor_felt_attempt')!='ORIENT' or e1.get('selected_practical_option_ref')!=option:return None
    basis={'actor':a,'site':site,'clock':t,'contact_quality':quality,'contact_cue_ref':contact,'orientation_cue_ref':orientation,
        'contact_episode_ref':e0['id'],'orientation_episode_ref':e1['id'],'contact_event_ref':origin['event'],'orientation_event_ref':own['event'],
        'contact_experience_ref':origin['experience_ref'],'orientation_experience_ref':own['experience_ref'],
        'contact_participation_ref':received['id'],'orientation_participation_ref':performed['id'],
        'selected_orientation_option_ref':option,'source_identity_not_established':True,'not_a_conscious_self_account':True}
    basis['id']=stable_id('contact_formation_basis',basis);return basis


def possible_contact_formations(actor,experience,event_ref):
    a=actor['id'];sel=experience.get('own_practical_selection') or {};t=experience.get('clock');site=experience.get('location')
    if (actor['body']['language']>=.25 or experience.get('actor')!=a or experience.get('own_action')!='ORIENT'
        or experience.get('status')!='PERFORMED' or experience.get('participated') is not True or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
        or sel.get('actor')!=a or type(t) is not int or t<1):return []
    c=_one([q for q in experience.get('perceived_cues',[]) if q.get('kind')=='performed_orient' and q.get('prior_contact_cue_ref')])
    if not c:return []
    ref=c['prior_contact_cue_ref'];quality=c.get('contact_quality')
    if (type(quality) is not str or c.get('source_actor')!=a or c.get('private_to')!=a or c.get('clock')!=t
        or c.get('location')!=site or c.get('no_second_contact_inferred') is not True or c.get('tags')!=['orient','contact_orientation','contact_quality:'+quality]
        or sel.get('world_request')!={'operation':'ORIENT','addressed_party_ref':None,'material_object_ref':response_ref(a,{'id':ref,'clock':t-1})}):return []
    b=_standing_pair(actor,ref,c['id'],t,site,quality,current_event=event_ref,current_experience=experience['ref'])
    if b is None or sel.get('option_id')!=b['selected_orientation_option_ref']:return []
    return [b]


def qualify_contact_formation(actor,experience,event_ref,candidate,form,formation):
    ref=candidate['contact_orientation_basis_ref'];b=_one([x for x in possible_contact_formations(actor,experience,event_ref) if x['id']==ref])
    if b is None:raise ValueError('CONTACT_FORMATION_NO_OWN_EXERCISED_BASIS')
    term='contact_quality:'+b['contact_quality'];effects=set(form.get('enables',[]))|{t['action'] for t in form.get('tendencies',[])}
    if (set(form.get('cues',[]))!={term} or effects!={'ORIENT'} or form.get('access','tacit')!='tacit'
        or form.get('scope',{}).get('counterpart') is not None or candidate.get('new_undertaking') or candidate.get('activity_refs')
        or {x['ref'] for x in formation['received_signs']}!={b['orientation_cue_ref']}
        or {x['ref'] for x in formation['prior_episodes']}!={b['contact_episode_ref']}
        or formation.get('retained_prior_episode_dependency') is not True):raise ValueError('CONTACT_FORMATION_UNQUALIFIED_OPERATIVE_SCOPE')
    return copy(b)


def contact_formation_standing(owner,basis):
    if type(basis) is not dict:return False
    if not all(k in basis for k in ('contact_cue_ref','orientation_cue_ref','clock','site','contact_quality','orientation_event_ref','orientation_experience_ref')):return False
    fresh=_standing_pair(owner,basis['contact_cue_ref'],basis['orientation_cue_ref'],basis['clock'],basis['site'],basis['contact_quality'],current_event=basis['orientation_event_ref'],current_experience=basis['orientation_experience_ref'])
    return fresh is not None and fresh==basis
