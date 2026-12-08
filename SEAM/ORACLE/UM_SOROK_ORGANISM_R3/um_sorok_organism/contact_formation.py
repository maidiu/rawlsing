"""A bounded nonlexical historical formation basis, not a new psyche owner.

Actual contact and actual own response qualify a possible later organization.
The existing development owner admits a semantic hypothesis; no valence,
caregiver recognition, skill or conscious explanation is forced here.
"""
from .types import stable_id,copy,digest
from .bodily_care_contact import response_ref,CARE_KIND,FEED_KIND,CONTACT_KINDS,quality_term,_own_contact_receipt


def _get(owner,key,default=None):return owner.get(key,default) if isinstance(owner,dict) else getattr(owner,key,default)
def _one(rows):return rows[0] if len(rows)==1 else None


def _standing_pair(owner,contact,orientation,t,site,quality,*,kind=CARE_KIND,current_event=None,current_experience=None):
    a=_get(owner,'id',_get(owner,'actor'));paths=_get(owner,'evidence_paths',[]);parts=_get(owner,'participation_history',[]);eps=_get(owner,'lived_genesis_episodes',[])
    if kind not in CONTACT_KINDS:return None
    feeding=kind==FEED_KIND
    origin=_one([p for p in paths if p.get('own_action') in ('RECEIVED_FEEDING' if feeding else 'RECEIVED_CARE','SIGNAL') and contact in p.get('received_cue_refs',[])])
    own=_one([p for p in paths if p.get('own_action')=='ORIENT' and orientation in p.get('received_cue_refs',[])])
    if not origin or not own or origin['event']==own['event']:return None
    if current_event is not None and (own['event'],own['experience_ref'])!=(current_event,current_experience):return None
    option=stable_id('care_contact_orientation_option',{'actor':a,'clock':t-1,'contact':contact})
    if own.get('practical_option_ref')!=option:return None
    term=quality_term(kind,quality)
    def match(path,clock,op,status,ref):
        r=_one([x for x in parts if x.get('actor')==a and x.get('event_ref')==path['event'] and x.get('experience_ref')==path['experience_ref']
            and x.get('experienced_clock')==clock and x.get('own_attempted_operation')==op and x.get('own_status')==status and ref in x.get('received_cue_refs',[])])
        if not r or r['id']!=stable_id('participation',{'actor':a,'event':path['event'],'experience':path['experience_ref'],'operation':op}):return None
        return r
    origin_operation='SIGNAL' if origin['own_action']=='SIGNAL' else None
    received=match(origin,t-1,origin_operation,'PERFORMED' if origin_operation else 'OBSERVED',contact);performed=match(own,t,'ORIENT','PERFORMED',orientation)
    if not received or received.get('felt_effect_grade')!='SOMATIC_CARE_CANDIDATE' or not performed:return None
    def episode(path,clock,ref,kind,source):
        e=_one([x for x in eps if x.get('actor')==a and x.get('event_ref')==path['event'] and x.get('experience_ref')==path['experience_ref']
            and x.get('clock')==clock and x.get('location')==site and ref in x.get('received_sign_refs',[]) and term.casefold() in x.get('received_sign_tags',[])
            and {'cue_ref':ref,'kind':kind,'source_actor':source} in x.get('personally_perceived_sign_sources',[])])
        if not e or e['id']!=stable_id('personally_lived_genesis_episode',{'actor':a,'event':path['event'],'experience':path['experience_ref']}):return None
        return e
    e0=episode(origin,t-1,contact,kind,None);e1=episode(own,t,orientation,'performed_orient',a)
    if not e0 or not e1 or e0.get('actor_felt_attempt')!=origin_operation or e1.get('actor_felt_attempt')!='ORIENT' or e1.get('selected_practical_option_ref')!=option:return None
    if feeding and e0.get('received_relief',{}).get('nutrition',0)<=0:return None
    if origin_operation:
        signal_option=e0.get('selected_practical_option_ref')
        if (not isinstance(signal_option,str) or origin.get('practical_option_ref')!=signal_option
            or e0.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or e0.get('unfinished_own_activity') or not e0.get('received_relief')):return None
    basis={'actor':a,'site':site,'clock':t,'contact_quality':quality,'contact_cue_ref':contact,'orientation_cue_ref':orientation,
        'contact_episode_ref':e0['id'],'orientation_episode_ref':e1['id'],'contact_event_ref':origin['event'],'orientation_event_ref':own['event'],
        'contact_experience_ref':origin['experience_ref'],'orientation_experience_ref':own['experience_ref'],
        'contact_participation_ref':received['id'],'orientation_participation_ref':performed['id'],
        'selected_orientation_option_ref':option,'source_identity_not_established':True,'not_a_conscious_self_account':True}
    if feeding:basis['contact_kind']=FEED_KIND
    if origin_operation:basis['own_signal_option_ref']=signal_option
    basis['id']=stable_id('contact_formation_basis',basis);return basis


def _particular_care(owner,event,experience,contact,site,clock,kind=CARE_KIND):
    """Join the existing personal care owner, not the hidden tactile giver.

    A co-received public performed CARE sign and an actual bodily gain
    qualify a particular relational hypothesis; neither recognition nor
    causal comprehension or a stable caregiver disposition is asserted.
    """
    aid=_get(owner,'id',_get(owner,'actor'));feeding=kind==FEED_KIND
    visual_kind='performed_feed' if feeding else 'performed_care'
    ep=_one([e for e in _get(owner,'lived_genesis_episodes',[]) if
        (e.get('actor'),e.get('event_ref'),e.get('experience_ref'),e.get('location'),e.get('clock'))==
        (aid,event,experience,site,clock) and contact in e.get('received_sign_refs',[])])
    path=_one([p for p in _get(owner,'evidence_paths',[]) if
        p.get('event')==event and p.get('experience_ref')==experience and p.get('own_action') in ('RECEIVED_FEEDING' if feeding else 'RECEIVED_CARE','SIGNAL')
        and contact in p.get('received_cue_refs',[])])
    if not ep or not path:return None
    responsive=path['own_action']=='SIGNAL'
    care=_one([c for c in _get(owner,'experienced_care_events',[]) if
        (c.get('actor'),c.get('event_ref'),c.get('experience_ref'),c.get('location'),c.get('clock'))==
        (aid,event,experience,site,clock) and c.get('source_care_event_type')==('INDEPENDENT_CARE_RESPONSE_TO_SIGNAL' if responsive else 'RECEIVED_UNSOLICITED_CARE')
        and c.get('received_cue_ref') in path.get('received_cue_refs',[])])
    if not care:return None
    ref=care['received_cue_ref'];giver=care.get('giver_ref')
    if (not isinstance(giver,str) or giver==aid or ref==contact or care['id']!=stable_id('personally_experienced_care',
        {'actor':aid,'event':event,'care_cue':ref}) or ref not in ep.get('received_sign_refs',[])
        or {'cue_ref':ref,'kind':'performed_signal' if responsive else visual_kind,'source_actor':aid if responsive else giver} not in ep.get('personally_perceived_sign_sources',[])
        or care.get('lived_bodily_regulation')!='SOURCEFREE_EVENT_QUALIFIED'
        or care.get('actual_felt_body_change_model',{}).get('nutrition' if feeding else 'comfort',0)<=0):return None
    visual_ref=ref
    if responsive:
        visual=_one([q for q in ep.get('personally_perceived_sign_sources',[]) if q.get('kind')==visual_kind
            and q.get('source_actor')==giver and q.get('cue_ref') in path.get('received_cue_refs',[]) and q.get('cue_ref') in ep.get('received_sign_refs',[])])
        if not visual:return None
        visual_ref=visual['cue_ref']
    return {'counterpart_ref':giver,'received_care_sign_ref':visual_ref,'experienced_care_ref':care['id'],
            'experienced_care_digest':digest(care),'co_received_not_identity_recognition':True,
            **({'received_response_signal_ref':ref} if responsive else {})}


def _particular_basis(owner,basis):
    joined=_particular_care(owner,basis['contact_event_ref'],basis['contact_experience_ref'],
        basis['contact_cue_ref'],basis['site'],basis['clock']-1,basis.get('contact_kind',CARE_KIND))
    if joined is None:return None
    b={k:copy(v) for k,v in basis.items() if k!='id'}
    b['particular_care_basis']=joined
    b['id']=stable_id('contact_formation_basis',b)
    return b


def particular_contact_available(owner,access,basis):
    """A typed form recruits only on a fresh own received matching contact.
    A particular form also requires the co-received named care act.

    Mere presence of the historical caregiver alongside another's touch is
    insufficient. A current dark contact remains anonymous even after learning.
    This is an operation-specific approximation, not a general recognition law.
    """
    if basis is None:return True
    particular=basis.get('particular_care_basis');giver=particular['counterpart_ref'] if particular else None
    a=access.actor;t=access.world_clock
    kind=basis.get('contact_kind',CARE_KIND);feeding=kind==FEED_KIND
    for c in access.cues:
        if (c.get('kind')!=kind or c.get('private_to')!=a or c.get('clock')!=t
            or c.get('contact_quality')!=basis['contact_quality'] or c.get('source_actor') is not None
            or not _own_contact_receipt(owner,c)):continue
        if not particular:return True
        path=_one([p for p in _get(owner,'evidence_paths',[]) if p.get('own_action') in ('RECEIVED_FEEDING' if feeding else 'RECEIVED_CARE','SIGNAL')
            and c['id'] in p.get('received_cue_refs',[])])
        if path is None:continue
        current=_particular_care(owner,path['event'],path['experience_ref'],c['id'],access.location,t,kind)
        if current and current['counterpart_ref']==giver and any(q.get('id')==current['received_care_sign_ref']
            and q.get('kind')==('performed_feed' if feeding else 'performed_care') and q.get('source_actor')==giver
            and q.get('actor_accessible_target_ref')==a and q.get('clock')==t for q in access.cues):return True
    return False


def possible_contact_formations(actor,experience,event_ref):
    a=actor['id'];sel=experience.get('own_practical_selection') or {};t=experience.get('clock');site=experience.get('location')
    if (actor['body']['language']>=.25 or experience.get('actor')!=a or experience.get('own_action')!='ORIENT'
        or experience.get('status')!='PERFORMED' or experience.get('participated') is not True or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
        or sel.get('actor')!=a or type(t) is not int or t<1):return []
    c=_one([q for q in experience.get('perceived_cues',[]) if q.get('kind')=='performed_orient' and q.get('prior_contact_cue_ref')])
    if not c:return []
    ref=c['prior_contact_cue_ref'];quality=c.get('contact_quality');kind=c.get('prior_contact_kind',CARE_KIND)
    if kind not in CONTACT_KINDS:return []
    if (type(quality) is not str or c.get('source_actor')!=a or c.get('private_to')!=a or c.get('clock')!=t
        or c.get('location')!=site or c.get('no_second_contact_inferred') is not True or c.get('tags')!=['orient','contact_orientation',quality_term(kind,quality)]
        or sel.get('world_request')!={'operation':'ORIENT','addressed_party_ref':None,'material_object_ref':response_ref(a,{'id':ref,'clock':t-1})}):return []
    b=_standing_pair(actor,ref,c['id'],t,site,quality,kind=kind,current_event=event_ref,current_experience=experience['ref'])
    if b is None or sel.get('option_id')!=b['selected_orientation_option_ref']:return []
    particular=_particular_basis(actor,b)
    return [b]+([particular] if particular else [])


def qualify_contact_formation(actor,experience,event_ref,candidate,form,formation):
    ref=candidate['contact_orientation_basis_ref'];b=_one([x for x in possible_contact_formations(actor,experience,event_ref) if x['id']==ref])
    if b is None:raise ValueError('CONTACT_FORMATION_NO_OWN_EXERCISED_BASIS')
    term=quality_term(b.get('contact_kind',CARE_KIND),b['contact_quality']);effects=set(form.get('enables',[]))|{t['action'] for t in form.get('tendencies',[])}
    particular=b.get('particular_care_basis');counterpart=particular['counterpart_ref'] if particular else None
    if (set(form.get('cues',[]))!={term} or effects!={'ORIENT'} or form.get('access','tacit')!='tacit'
        or form.get('scope',{}).get('counterpart')!=counterpart or candidate.get('new_undertaking') or candidate.get('activity_refs')
        or {x['ref'] for x in formation['received_signs']}!={b['orientation_cue_ref']}
        or {x['ref'] for x in formation['prior_episodes']}!={b['contact_episode_ref']}
        or formation.get('retained_prior_episode_dependency') is not True):raise ValueError('CONTACT_FORMATION_UNQUALIFIED_OPERATIVE_SCOPE')
    return copy(b)


def contact_formation_standing(owner,basis):
    if type(basis) is not dict:return False
    if not all(k in basis for k in ('contact_cue_ref','orientation_cue_ref','clock','site','contact_quality','orientation_event_ref','orientation_experience_ref')):return False
    fresh=_standing_pair(owner,basis['contact_cue_ref'],basis['orientation_cue_ref'],basis['clock'],basis['site'],basis['contact_quality'],kind=basis.get('contact_kind',CARE_KIND),current_event=basis['orientation_event_ref'],current_experience=basis['orientation_experience_ref'])
    if fresh is not None and 'particular_care_basis' in basis:fresh=_particular_basis(owner,fresh)
    return fresh is not None and fresh==basis
