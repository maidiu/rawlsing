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
    if b.get('relation_kind')==TITLE_KIND:return _title_standing(a,b)
    if b.get('relation_kind')==RESITUATED_TITLE_KIND:return _resituated_standing(owner,a,b)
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


def _possible_loan(actor,experience,event_ref):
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


TITLE_KIND='PERSONALLY_LIVED_TITLE_TRANSITION'


def _title_own(a,r,op):
    o=_own(a,r,op)
    if not o or r.get('received_source_actor')!=a['id'] or not isinstance(r.get('received_title_act_ref'),str):return None
    if r.get('received_clock')!=o['clock'] or r.get('received_location')!=o['location']:return None
    if r.get('received_public_description')!=op+'_PERFORMED':return None
    return {**o,'title_act_sign_ref':r['received_title_act_ref']}


def _title_received(a,r,op,other):
    o=_received_custody(a,r,op,other)
    if not o or not isinstance(r.get('received_title_act_ref'),str):return None
    p=_one([p for p in a['evidence_paths'] if p.get('event')==o['event_ref'] and p.get('experience_ref')==o['experience_ref']])
    if not p or not any(s.get('ref')==o['sign_ref'] and s.get('kind')==r['source_kind']
                         and s.get('source_actor')==other for s in p.get('lived_affect_signs_analytic_only',[])):return None
    return {**o,'title_act_sign_ref':r['received_title_act_ref']}


def _title_basis(a,obj,role,prior,offer,accept,later):
    rows=[prior,offer,accept,later]
    if not all(rows) or not prior['clock']<offer['clock']<accept['clock']<later['clock']:return None
    if len({r['location'] for r in rows})!=1:return None
    if role=='OWN_OFFER':
        other=offer.get('addressed_party_ref')
        if other in (None,a['id']) or other!=accept.get('source_actor'):return None
    elif role=='OWN_ACCEPTANCE':
        other=accept.get('addressed_party_ref')
        if other in (None,a['id']) or other!=offer.get('source_actor'):return None
    else:return None
    b={'relation_kind':TITLE_KIND,'actor':a['id'],'material_object_ref':obj,'location':later['location'],
       'role':role,'earlier_inspection':prior,'offer_sign':offer,'acceptance_sign':accept,'later_inspection':later,
       'same_transaction_not_inferred_from_visible_sequence':True,'not_current_title_or_material_right':True,
       'other_persons_purpose':'NOT_KNOWN_FROM_TITLE','grade':GRADE}
    return {'id':stable_id('reciprocal_productive_investment_basis',b),**b}


def _title_standing(a,b):
    obj=b['material_object_ref'];role=b.get('role');rows=[]
    if role not in ('OWN_OFFER','OWN_ACCEPTANCE'):return False
    for k,op,own in [('earlier_inspection','INSPECT',True),('offer_sign','OFFER_OBJECT_TITLE',role=='OWN_OFFER'),
                     ('acceptance_sign','ACCEPT_OBJECT_TITLE',role=='OWN_ACCEPTANCE'),('later_inspection','INSPECT',True)]:
        pin=b.get(k)
        if not isinstance(pin,dict):return False
        r=_receipt(a,pin.get('encounter_ref'),obj)
        if not r:return False
        fresh=(_own(a,r,op) if op=='INSPECT' else _title_own(a,r,op) if own else _title_received(a,r,op,pin.get('source_actor')))
        if fresh!=pin:return False
        rows.append(fresh)
    return b==_title_basis(a,obj,role,*rows)


def _possible_title(actor,experience,event_ref):
    # Only actual chosen later inspection can support a new title-related meaning.
    if experience.get('actor')!=actor['id'] or experience.get('own_action')!='INSPECT' or experience.get('status')!='PERFORMED':return []
    sel=experience.get('own_practical_selection') or {};obj=(sel.get('world_request') or {}).get('material_object_ref')
    if not isinstance(obj,str) or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT' or sel.get('possible_end_trial') is not None or sel.get('selected_project_refs')!=[]:return []
    a=_view(actor);rs=[r for r in a['object_encounters'] if r.get('material_object_ref')==obj]
    sign=_one([s for s in experience.get('perceived_cues',[]) if s.get('kind')=='performed_inspect' and s.get('source_actor')==a['id'] and s.get('material_object_ref')==obj])
    if not sign:return []
    current=_one([r for r in rs if r.get('event_ref')==event_ref and r.get('experience_ref')==experience['ref'] and r.get('perceived_cue_ref')==sign['id']])
    later=_own(a,current,'INSPECT') if current else None
    if not later:return []
    def latest(rows):
        if not rows:return None
        return _one([r for r in rows if r['clock']==max(x['clock'] for x in rows)])
    # Most recent personally qualified acceptance, not a search for a favourable older course.
    accepts=[]
    for r in rs:
        o=_title_own(a,r,'ACCEPT_OBJECT_TITLE')
        v=_title_received(a,r,'ACCEPT_OBJECT_TITLE',r.get('received_source_actor')) if r.get('received_source_actor') not in (None,a['id']) else None
        for role,x in [('OWN_ACCEPTANCE',o),('OWN_OFFER',v)]:
            if x and x['clock']<later['clock']:accepts.append({**x,'role':role})
    accept=latest(accepts)
    if not accept:return []
    role=accept.pop('role');offers=[]
    for r in rs:
        o=(_title_own(a,r,'OFFER_OBJECT_TITLE') if role=='OWN_OFFER' else
           _title_received(a,r,'OFFER_OBJECT_TITLE',r.get('received_source_actor')) if r.get('received_source_actor') not in (None,a['id']) else None)
        if o and o['clock']<accept['clock']:offers.append(o)
    offer=latest(offers)
    if not offer:return []
    prior=latest([o for r in rs if (o:=_own(a,r,'INSPECT')) and o['clock']<offer['clock']])
    b=_title_basis(a,obj,role,prior,offer,accept,later)
    if not b or any((x.get('reciprocal_material_basis') or {}).get('acceptance_sign',{}).get('event_ref')==accept['event_ref'] for x in actor.get('material_investments',[])):return []
    return [b]


RESITUATED_TITLE_KIND='PERSONALLY_RESITUATED_TITLE_INVESTMENT'


def _investments(owner):
    return owner.get('material_investments',[]) if isinstance(owner,dict) else getattr(owner,'material_investments',[])


def _resituated_basis(a,prior,later):
    old=prior.get('reciprocal_material_basis') or {}
    obj=prior.get('material_object_ref')
    if (old.get('relation_kind')!=TITLE_KIND or prior.get('actor')!=a['id'] or old.get('actor')!=a['id']
            or prior.get('status')!='ACTIVE' or prior.get('orientation') not in ('SUSTAIN','WITHHOLD','UNRESOLVED')
            or not isinstance(prior.get('personal_meaning'),str) or not prior['personal_meaning'].strip()
            or old.get('material_object_ref')!=obj or not isinstance(obj,str)
            or not _title_standing(a,old)):return None
    # No context widening from transported property alone. Require own new
    # selected performed perception of the exact material referent elsewhere.
    if not later or old['location']==later['location'] or old['later_inspection']['clock']>=later['clock']:return None
    b={'relation_kind':RESITUATED_TITLE_KIND,'actor':a['id'],'material_object_ref':obj,'location':later['location'],
       'source_investment_ref':prior['id'],'source_investment_digest':digest(prior),'source_basis_ref':old['id'],
       'earlier_inspection':old['later_inspection'],'later_inspection':later,'origin_location':old['location'],
       'no_automatic_context_widening':True,'not_current_title_or_material_right':True,'grade':GRADE}
    return {'id':stable_id('reciprocal_productive_investment_basis',b),**b}


def _resituated_standing(owner,a,b):
    prior=_one([r for r in _investments(owner) if r.get('id')==b.get('source_investment_ref') and r.get('material_object_ref')==b['material_object_ref']])
    if not prior or not isinstance(b.get('later_inspection'),dict):return False
    r=_receipt(a,b['later_inspection'].get('encounter_ref'),b['material_object_ref'])
    return bool(r and b==_resituated_basis(a,prior,_own(a,r,'INSPECT')))


def _possible_resituated(actor,experience,event_ref):
    if experience.get('actor')!=actor['id'] or experience.get('own_action')!='INSPECT' or experience.get('status')!='PERFORMED':return []
    sel=experience.get('own_practical_selection') or {};obj=(sel.get('world_request') or {}).get('material_object_ref')
    if not isinstance(obj,str) or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT' or sel.get('possible_end_trial') is not None or sel.get('selected_project_refs')!=[]:return []
    sign=_one([s for s in experience.get('perceived_cues',[]) if s.get('kind')=='performed_inspect' and s.get('source_actor')==actor['id'] and s.get('material_object_ref')==obj])
    if not sign:return []
    a=_view(actor);r=_one([r for r in a['object_encounters'] if r.get('material_object_ref')==obj and r.get('event_ref')==event_ref and r.get('experience_ref')==experience['ref'] and r.get('perceived_cue_ref')==sign['id']])
    later=_own(a,r,'INSPECT') if r else None
    if not later:return []
    out=[]
    for prior in _investments(actor):
        if prior.get('material_object_ref')!=obj:continue
        b=_resituated_basis(a,prior,later)
        if not b:continue
        # A separate context is not a repeated opportunity for identical
        # source-basis proliferation. No recursive chain of derived bases.
        if any((i.get('reciprocal_material_basis') or {}).get('source_investment_ref')==prior['id'] and
               (i.get('reciprocal_material_basis') or {}).get('location')==later['location'] for i in _investments(actor)):continue
        out.append(b)
    return out[:6]


def _possible(actor,experience,event_ref):
    return _possible_loan(actor,experience,event_ref)+_possible_title(actor,experience,event_ref)+_possible_resituated(actor,experience,event_ref)


def possible_reciprocal_material_meanings(actor,experience,event_ref):
    # No objective title history, hidden use, numeric condition or other motive.
    out=[]
    for b in _possible(actor,experience,event_ref):
        row={'basis_ref':b['id'],'material_object_ref':b['material_object_ref'],
             'earlier_appearance':b['earlier_inspection']['description'],
             'later_appearance':b['later_inspection']['description'],
             'current_inspection_sign_ref':b['later_inspection']['sign_ref'],
             'possible_personal_meaning_not_a_causal_explanation':True,
             'possible_orientations':['SUSTAIN','WITHHOLD','UNRESOLVED'],'grade':GRADE}
        if b.get('relation_kind')==TITLE_KIND:
            row.update(historical_relation_kind=TITLE_KIND,own_role=b['role'],
                personally_received_offer_sign_ref=b['offer_sign']['sign_ref'],
                personally_received_acceptance_sign_ref=b['acceptance_sign']['sign_ref'],
                not_current_title_or_material_right=True)
        elif b.get('relation_kind')==RESITUATED_TITLE_KIND:
            source=_one([i for i in _investments(actor) if i.get('id')==b['source_investment_ref']])
            row.update(historical_relation_kind=RESITUATED_TITLE_KIND,prior_own_investment_ref=source['id'],
                       prior_own_personal_meaning=source['personal_meaning'],prior_own_orientation=source['orientation'],
                       earlier_lived_context=b['origin_location'],current_lived_context=b['location'],
                       not_current_title_or_material_right=True)
        else:row.update(personally_received_return_ref=b['received_return']['sign_ref'],own_production_sign_ref=b['own_production']['sign_ref'])
        out.append(row)
    return out


def qualify_reciprocal_material_meaning(actor,experience,event_ref,candidate):
    b=_one([b for b in _possible(actor,experience,event_ref) if b['id']==candidate.get('reciprocal_material_basis_ref')
            and b['material_object_ref']==candidate.get('material_object_ref')])
    meaning=candidate.get('personal_meaning')
    if not b or not isinstance(meaning,str) or not meaning.strip() or len(meaning)>1000:
        raise ValueError('RECIPROCAL_MATERIAL_MEANING_UNQUALIFIED')
    return copy(b)
