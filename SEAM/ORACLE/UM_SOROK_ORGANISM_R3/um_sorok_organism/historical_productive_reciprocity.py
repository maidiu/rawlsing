"""A person's own product can return from another's life as a changed object.

The material owner settles production, custody and change independently. Here
only the maker's personally received signs, chosen actions and historical
source relations can qualify a new object investment. Neither the existence
of a productive-use audit nor an absent person's acts establish their meaning,
or even that the maker knows why the object has changed.
"""
from .types import stable_id, digest, copy, GRADE
from .historical_new_direction import _view, _one, _occurrence, CHOSEN
from .historical_symbolic_means import performed_episode

APPEARANCES=frozenset({'visible material appearance: '+x for x in
    ('visibly_worn','apparently_repaired','apparently_sound')})


def _own(a,receipt,operation):
    if receipt.get('source_kind')!='performed_'+operation.lower():return None
    o=_occurrence(a,receipt['event_ref'],receipt['experience_ref'],operation,
        receipt['material_object_ref'],receipt['perceived_cue_ref'])
    if not o and operation=='MAKE_OBJECT':
        # Own actually selected established productive purpose, not an injected
        # making act or an assumed intention from a material maker field.
        ev=receipt['event_ref'];ex=receipt['experience_ref'];sign=receipt['perceived_cue_ref'];obj=receipt['material_object_ref']
        e=_one([e for e in a['lived_genesis_episodes'] if e.get('actor')==a['id'] and e.get('event_ref')==ev
            and e.get('experience_ref')==ex and e.get('actor_felt_attempt')==operation and e.get('selection_source')==CHOSEN
            and e.get('selected_possible_end_trial_ref') is None and len(e.get('selected_project_refs') or [])==1
            and isinstance(e.get('selected_practical_option_ref'),str) and sign in e.get('received_sign_refs',[])])
        if (not e or type(e.get('clock')) is not int or type(e.get('location')) is not str
                or e.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':a['id'],'event':ev,'experience':ex})
                or not performed_episode(a,e)):return None
        project=_one([p for p in a['projects'] if p.get('id')==e['selected_project_refs'][0] and operation in p.get('means',[])])
        path=_one([p for p in a['evidence_paths'] if p.get('event')==ev and p.get('experience_ref')==ex
            and p.get('selected_project_refs')==e['selected_project_refs'] and p.get('practical_option_ref')==e['selected_practical_option_ref']
            and p.get('purpose_status')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE' and sign in p.get('received_cue_refs',[])])
        act=_one([h for h in (project or {}).get('operational_history',[]) if h.get('event')==ev and h.get('project')==project['id']
            and h.get('operation')==operation and h.get('performed_status')=='PERFORMED' and h.get('selected_at_actor_attempt') is True
            and h.get('intent_attribution')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'])
        if not path or not act or receipt.get('actor')!=a['id'] or receipt.get('personally_attempted_operation')!=operation:return None
        if receipt.get('id')!=stable_id('object_experience',{'actor':a['id'],'event':ev,'cue':sign,'object':obj}):return None
        o={'episode_ref':e['id'],'clock':e['clock'],'location':e['location'],'encounter_ref':receipt['id'],
            'event_ref':ev,'experience_ref':ex,'sign_ref':sign,'operation':operation,'trial_ref':None,
            'option_ref':e['selected_practical_option_ref'],'project_ref':project['id'],'activity_digest':digest(act)}
    if not o:return None
    e=_one([x for x in a['lived_genesis_episodes'] if x.get('id')==o['episode_ref']])
    if not e or not any(s.get('cue_ref')==o['sign_ref'] and s.get('source_actor')==a['id']
        and s.get('kind')==receipt['source_kind'] for s in e.get('personally_perceived_sign_sources',[])):return None
    return {**o,'receipt_digest':digest(receipt),
        'description':receipt['received_public_description'],
        'addressed_party_ref':e.get('selected_addressed_party_ref')}


def _received_custody(a,receipt,operation,other):
    if (receipt.get('source_kind')!='performed_'+operation.lower()
            or receipt.get('actor')!=a['id'] or receipt.get('received_source_actor')!=other
            or type(receipt.get('received_clock')) is not int
            or type(receipt.get('received_location')) is not str
            or receipt.get('received_public_description')!=operation+'_PERFORMED'
            or receipt.get('id')!=stable_id('object_experience',{'actor':a['id'],
                'event':receipt.get('event_ref'),'cue':receipt.get('perceived_cue_ref'),
                'object':receipt.get('material_object_ref')})):return None
    path=_one([p for p in a['evidence_paths'] if p.get('event')==receipt['event_ref']
        and p.get('experience_ref')==receipt['experience_ref']
        and receipt['perceived_cue_ref'] in p.get('received_cue_refs',[])
        and p.get('own_action') is None])
    if not path:return None
    return {'encounter_ref':receipt['id'],'receipt_digest':digest(receipt),
        'event_ref':receipt['event_ref'],'experience_ref':receipt['experience_ref'],
        'sign_ref':receipt['perceived_cue_ref'],'clock':receipt['received_clock'],
        'location':receipt['received_location'],'source_actor':other}


def _basis(a,obj,rows):
    made,prior,offer,accept,returned,later=rows
    if not all(rows):return None
    if (not made['clock']<prior['clock']<offer['clock']<accept['clock']<returned['clock']<later['clock']
            or len({r['location'] for r in rows})!=1
            or offer['addressed_party_ref'] in (None,a['id'])
            or accept['source_actor']!=offer['addressed_party_ref']
            or returned['source_actor']!=accept['source_actor']
            or prior['description'] not in APPEARANCES or later['description'] not in APPEARANCES
            or prior['description']==later['description']):return None
    b={'actor':a['id'],'material_object_ref':obj,'location':later['location'],
       'own_production':made,'earlier_inspection':prior,'own_offer':offer,
       'received_acceptance':accept,'received_return':returned,'later_inspection':later,
       'cause_of_changed_appearance':'NOT_ESTABLISHED_BY_PERSONAL_RECEPTION',
       'other_persons_purpose':'NOT_KNOWN_FROM_CUSTODY','grade':GRADE}
    return {'id':stable_id('reciprocal_productive_investment_basis',b),**b}


def _receipt(a,ref,obj):
    return _one([r for r in a['object_encounters'] if r.get('id')==ref and r.get('material_object_ref')==obj])


def reciprocal_basis_standing(owner,b):
    a=_view(owner)
    if not isinstance(b,dict) or b.get('actor')!=a['id'] or not isinstance(b.get('material_object_ref'),str):return False
    obj=b['material_object_ref'];rows=[]
    for k,op in [('own_production','MAKE_OBJECT'),('earlier_inspection','INSPECT'),('own_offer','OFFER_ARTIFACT_LOAN'),
                 ('received_acceptance','ACCEPT_ARTIFACT_LOAN'),('received_return','RETURN_ARTIFACT_LOAN'),('later_inspection','INSPECT')]:
        pinned=b.get(k)
        if not isinstance(pinned,dict):return False
        r=_receipt(a,pinned.get('encounter_ref'),obj)
        if not r:return False
        fresh=(_received_custody(a,r,op,pinned.get('source_actor')) if k.startswith('received_') else _own(a,r,op))
        if fresh!=pinned:return False
        rows.append(fresh)
    return b==_basis(a,obj,rows)


def _current_selected_inspection(actor,experience,event_ref):
    if (experience.get('actor')!=actor['id'] or experience.get('own_action')!='INSPECT'
            or experience.get('status')!='PERFORMED'):return []
    sel=experience.get('own_practical_selection') or {};obj=(sel.get('world_request') or {}).get('material_object_ref')
    if (not isinstance(obj,str) or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or sel.get('possible_end_trial') is not None or sel.get('selected_project_refs')!=[]):return []
    sign=_one([s for s in experience.get('perceived_cues',[]) if s.get('kind')=='performed_inspect'
        and s.get('source_actor')==actor['id'] and s.get('material_object_ref')==obj])
    if not sign:return []
    a=_view(actor);receipts=[r for r in a['object_encounters'] if r.get('material_object_ref')==obj]
    current=_one([r for r in receipts if r.get('event_ref')==event_ref and r.get('experience_ref')==experience['ref']
        and r.get('perceived_cue_ref')==sign['id']])
    later=_own(a,current,'INSPECT') if current else None
    if not later:return []
    return a,obj,receipts,later


def _possible(actor,experience,event_ref):
    current=_current_selected_inspection(actor,experience,event_ref)
    if not current:return []
    a,obj,receipts,later=current
    own={op:[x for r in receipts if (x:=_own(a,r,op)) and x['clock']<later['clock']]
         for op in ('MAKE_OBJECT','INSPECT','OFFER_ARTIFACT_LOAN')}
    made=_one(own['MAKE_OBJECT'])
    if not made:return []
    # Exact latest received return and its most recent personally enacted offer.
    # Never skip a newer incompatible course to manufacture a convenient old one.
    returned=max((x for r in receipts if (x:=_received_custody(a,r,'RETURN_ARTIFACT_LOAN',r.get('received_source_actor')))
                   and x['clock']<later['clock'] and x['source_actor'] not in (None,a['id'])),
                   key=lambda x:x['clock'],default=None)
    if not returned:return []
    offer=max((x for x in own['OFFER_ARTIFACT_LOAN'] if x['clock']<returned['clock']),key=lambda x:x['clock'],default=None)
    if not offer or offer['addressed_party_ref']!=returned['source_actor']:return []
    accept=_one([x for r in receipts if (x:=_received_custody(a,r,'ACCEPT_ARTIFACT_LOAN',returned['source_actor']))
                 and offer['clock']<x['clock']<returned['clock']])
    prior=max((x for x in own['INSPECT'] if x['clock']<offer['clock']),key=lambda x:x['clock'],default=None)
    b=_basis(a,obj,[made,prior,offer,accept,returned,later])
    if not b:return []
    # One formation per actually returned course. Repeated inspection does not
    # create independent evidence for arbitrary duplication of the same concern.
    if any((x.get('reciprocal_material_basis') or {}).get('received_return',{}).get('event_ref')==returned['event_ref']
           for x in actor.get('material_investments',[])):return []
    return [b]


def possible_reciprocal_material_meanings(actor,experience,event_ref):
    # No analyst wear receipts, hidden borrower activity, numeric condition,
    # title or interpreted motive enter the semantic offer.
    return [{'basis_ref':b['id'],'material_object_ref':b['material_object_ref'],
        'earlier_appearance':b['earlier_inspection']['description'],
        'later_appearance':b['later_inspection']['description'],
        'personally_received_return_ref':b['received_return']['sign_ref'],
        'own_production_sign_ref':b['own_production']['sign_ref'],
        'current_inspection_sign_ref':b['later_inspection']['sign_ref'],
        'possible_personal_meaning_not_a_causal_explanation':True,
        'possible_orientations':['SUSTAIN','WITHHOLD','UNRESOLVED'],'grade':GRADE}
        for b in _possible(actor,experience,event_ref)]


def qualify_reciprocal_material_meaning(actor,experience,event_ref,candidate):
    b=_one([b for b in _possible(actor,experience,event_ref) if b['id']==candidate.get('reciprocal_material_basis_ref')
            and b['material_object_ref']==candidate.get('material_object_ref')])
    meaning=candidate.get('personal_meaning')
    if not b or not isinstance(meaning,str) or not meaning.strip() or len(meaning)>1000:
        raise ValueError('RECIPROCAL_MATERIAL_MEANING_UNQUALIFIED')
    return copy(b)


def _own_product_reencounter_basis(a,obj,made,prior,later):
    """A changed appearance of one's own product can matter without knowing why.

    These are independently qualified own acts, not a custody/causal account.
    Earlier and later sites may differ; present efficacy is local to later site.
    """
    if not all((made,prior,later)):return None
    if (not made['clock']<prior['clock']<later['clock']
            or prior['description'] not in APPEARANCES or later['description'] not in APPEARANCES
            or prior['description']==later['description']):return None
    b={'actor':a['id'],'material_object_ref':obj,'location':later['location'],
       'own_production':made,'earlier_inspection':prior,'later_inspection':later,
       'custody_and_cause_not_established':True,'other_persons_purpose_not_inferred':True,'grade':GRADE}
    return {'id':stable_id('own_product_reencounter_basis',b),**b}


def _possible_own_product_reencounters(actor,experience,event_ref):
    current=_current_selected_inspection(actor,experience,event_ref)
    if not current:return []
    a,obj,receipts,later=current
    # Do not duplicate the complete H16 offer on the same occasion.
    if _possible(actor,experience,event_ref):return []
    # An existing complete formation blocks another claim on that exact
    # receipt, not a genuinely new personally received later inspection.
    if any((x.get('reciprocal_material_basis') or {}).get('later_inspection')==later
           for x in actor.get('material_investments',[])):return []
    made=_one([x for r in receipts if (x:=_own(a,r,'MAKE_OBJECT')) and x['clock']<later['clock']])
    earlier=[x for r in receipts if (x:=_own(a,r,'INSPECT')) and x['clock']<later['clock']]
    clock=max((x['clock'] for x in earlier),default=None)
    prior=_one([x for x in earlier if x['clock']==clock])
    b=_own_product_reencounter_basis(a,obj,made,prior,later)
    if not b:return []
    if any((x.get('own_product_reencounter_basis') or {}).get('id')==b['id']
           for x in actor.get('material_investments',[])):return []
    return [b]


def possible_own_product_reencounters(actor,experience,event_ref):
    return [{'basis_ref':b['id'],'material_object_ref':b['material_object_ref'],
             'own_production_sign_ref':b['own_production']['sign_ref'],
             'earlier_appearance':b['earlier_inspection']['description'],
             'later_appearance':b['later_inspection']['description'],
             'current_inspection_sign_ref':b['later_inspection']['sign_ref'],
             'custody_and_cause_not_established':True,
             'possible_orientations':['SUSTAIN','WITHHOLD','UNRESOLVED'],'grade':GRADE}
            for b in _possible_own_product_reencounters(actor,experience,event_ref)]


def qualify_own_product_reencounter(actor,experience,event_ref,candidate):
    if set(candidate)!={'kind','material_object_ref','orientation','personal_meaning','own_product_reencounter_basis_ref'}:
        raise ValueError('OWN_PRODUCT_REENCOUNTER_FIELDS')
    b=_one([b for b in _possible_own_product_reencounters(actor,experience,event_ref)
            if b['id']==candidate.get('own_product_reencounter_basis_ref')
            and b['material_object_ref']==candidate.get('material_object_ref')])
    meaning=candidate.get('personal_meaning')
    if not b or not isinstance(meaning,str) or not meaning.strip() or len(meaning)>1000:
        raise ValueError('OWN_PRODUCT_REENCOUNTER_UNQUALIFIED')
    return copy(b)


def own_product_reencounter_standing(owner,b):
    """Historical standing uses named receipts, not a moving opportunity roster."""
    a=_view(owner)
    if not isinstance(b,dict) or b.get('actor')!=a['id'] or not isinstance(b.get('material_object_ref'),str):return False
    obj=b['material_object_ref'];rows=[]
    for key,op in (('own_production','MAKE_OBJECT'),('earlier_inspection','INSPECT'),('later_inspection','INSPECT')):
        pinned=b.get(key)
        if not isinstance(pinned,dict):return False
        r=_receipt(a,pinned.get('encounter_ref'),obj)
        if not r:return False
        fresh=_own(a,r,op)
        if fresh!=pinned:return False
        rows.append(fresh)
    return b==_own_product_reencounter_basis(a,obj,*rows)
