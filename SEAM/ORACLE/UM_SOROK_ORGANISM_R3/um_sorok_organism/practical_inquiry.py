"""SORACLE R12 — practical inquiry arises from frustrated activity, not omniscience.

An actor who previously attempted something under a real obstruction may
notice that an institution publishes a relevant public notice.  Their history
can make INSPECT a possible next action.  The world decides what is actually
posted; inspecting never grants privileged access to a confidential rule,
the original reason for refusal, or a counterfactual success.  Once a notice
was personally encountered, that actor can recognize having inspected it,
without assigning belief, agreement, or complete comprehension.
"""
from .types import GRADE, stable_id, copy, digest
from .organism import eligible


POSTED_DESTINATION_POLICY='SOURCEFREE_PROSPECTIVE_PUBLIC_DESTINATION_R1'


POSTED_STOCK_INPUT_POLICY='SOURCEFREE_PROSPECTIVE_LOCAL_STOCK_INPUT_R1'


def post_sourcefree_destination_notice(world,spec):
    """Preserve the destination-only incumbent API and provenance ABI."""
    if type(spec) is not dict or spec.get('policy')!=POSTED_DESTINATION_POLICY:
        raise ValueError('POSTED_DESTINATION_INVALID_CONTRACT')
    return _post_sourcefree_notice(world,spec)


def post_sourcefree_stock_input_notice(world,spec):
    """One posted-notice owner, separately qualified material observation.

    Establish the actual public observation surface on a present qualified
    stock site. No inventory, actor reception, or productive act is created.
    """
    if type(spec) is not dict or spec.get('policy')!=POSTED_STOCK_INPUT_POLICY:
        raise ValueError('POSTED_STOCK_INPUT_INVALID_CONTRACT')
    return _post_sourcefree_notice(world,spec)


def _post_sourcefree_notice(world,spec):
    """Shared append-only public inscription; each policy has its own scope."""
    from .types import digest
    fields={'policy','source_ref','at_world_clock','id','location',
            'public_text','public_terms','effective_until'}
    if type(spec) is not dict or set(spec)!=fields or spec['policy'] not in (
            POSTED_DESTINATION_POLICY,POSTED_STOCK_INPUT_POLICY):
        raise ValueError('POSTED_NOTICE_INVALID_CONTRACT')
    def text(v,n):
        return type(v) is str and bool(v.strip()) and len(v)<=n
    now=world['clock'];start=spec['at_world_clock'];end=spec['effective_until']
    terms=spec['public_terms'];location=spec['location']
    if (not text(spec['id'],160) or not text(spec['source_ref'],160)
            or not text(location,160) or location not in world['sites']
            or not text(spec['public_text'],500) or type(start) is not int or start<0
            or (end is not None and (type(end) is not int or not start<=end<=start+3650))
            or type(terms) is not list or not 1<=len(terms)<=8
            or any(not text(t,92) for t in terms)):
        raise ValueError('POSTED_NOTICE_INVALID_TERMS')
    stock=spec['policy']==POSTED_STOCK_INPUT_POLICY
    site=world['sites'][location]
    if stock:
        from .material_provisioning import stock_input_notice_ref,controllerless_stock_contract
        from .world import _effective_material_controller
        controller,error=_effective_material_controller(world,location,site)
        if (terms!=['local_stock_input_inquiry']
                or spec['public_text']!='Local work input may be inspected.'
                or spec['id']!=stock_input_notice_ref(location)
                or controllerless_stock_contract(world,location) is None
                or controller is not None or error):
            raise ValueError('POSTED_STOCK_INPUT_NOT_QUALIFIED')
    elif sorted(terms)!=['destination:'+t for t in public_destination_terms(['inspect','public_notice']+terms)]:
        raise ValueError('POSTED_DESTINATION_INVALID_TERMS')
    source_key='posted_stock_input_sources' if stock else 'posted_destination_sources'
    notice={'id':spec['id'],'location':location,'public':True,
            'public_text':spec['public_text'],'public_terms':copy(terms),
            'effective_from':start,'effective_until':end}
    provenance={'notice_ref':notice['id'],'source_ref':spec['source_ref'],
                'at_world_clock':start,'spec_digest':digest(spec),
                'notice_digest':digest(notice),'policy':spec['policy']}
    notices=[q for q in world.get('public_notices',[]) if q.get('id')==notice['id']]
    sources=[q for q in world.get(source_key,[]) if q.get('notice_ref')==notice['id']]
    if notices or sources:
        if (notices!=[notice] or sources!=[provenance] or start>now
                or (stock and site.get('controllerless_stock_input_notice_ref')!=notice['id'])):
            raise ValueError('POSTED_NOTICE_CONFLICTING_REPLAY')
        return {'status':'ALREADY_POSTED','notice_ref':notice['id'],'source':copy(provenance)}
    if start!=now:raise ValueError('POSTED_NOTICE_NOT_CURRENT_CUT')
    if stock and 'controllerless_stock_input_notice_ref' in site:
        raise ValueError('POSTED_STOCK_INPUT_ALREADY_ESTABLISHED')
    world.setdefault('public_notices',[]).append(notice)
    world.setdefault(source_key,[]).append(provenance)
    if stock:site['controllerless_stock_input_notice_ref']=notice['id']
    return {'status':'POSTED_SOURCEFREE','notice_ref':notice['id'],'source':copy(provenance)}


POSTED_STOCK_RESULT_POLICY='SOURCEFREE_PUBLIC_STOCK_CIRCULATION_RESULT_R1'
STOCK_RESULT_TERM='local_stock_circulation_result'


def _stock_result_publication(world,spec):
    """A deliberate public inscription of a settled material result.

    No automatic public announcement, cause attribution, worker identity,
    or agreement. Quantity and withholding status are what the explicit
    publication releases, not the whole underlying supply archive.
    """
    from .material_provisioning import institutional_supply_contracts,_NONCASH_SUPPLY_FIELDS
    fields={'policy','source_ref','at_world_clock','contract_ref','delivery_clock','location','effective_until'}
    if type(spec) is not dict or set(spec)!=fields or spec['policy']!=POSTED_STOCK_RESULT_POLICY:
        raise ValueError('POSTED_STOCK_RESULT_INVALID_SPEC')
    source=spec['source_ref'];cid=spec['contract_ref'];loc=spec['location']
    start=spec['at_world_clock'];t=spec['delivery_clock'];end=spec['effective_until']
    if (any(type(x) is not str or not x.strip() or len(x)>160 for x in (source,cid,loc))
            or any(type(x) is not int for x in (start,t)) or not 1<=t<=start<=world['clock']
            or (end is not None and (type(end) is not int or not start<=end<=start+3650))):
        raise ValueError('POSTED_STOCK_RESULT_INVALID_TERMS')
    contracts,seen=institutional_supply_contracts(world)
    c=contracts.get(cid);row=seen.get((cid,t))
    if c is None or c['commodity']!='stock' or c['policy'] not in _NONCASH_SUPPLY_FIELDS or row is None or loc not in (c['supplier_site'],c['buyer_site']):
        raise ValueError('POSTED_STOCK_RESULT_NO_ACTUAL_LOCAL_SETTLEMENT')
    direction='incoming' if loc==c['buyer_site'] else 'outgoing'
    withheld=bool(row.get('circulation_interruption_refs') or row.get('lifecycle_transition_refs'))
    status='withheld' if withheld else 'shortfall' if row['stock_shortfall_units']>0 else 'delivered'
    ref=stable_id('posted_stock_circulation_result',{'world':world['id'],'contract':cid,'clock':t,'site':loc})
    notice={'id':ref,'location':loc,'public':True,'effective_from':start,'effective_until':end,
            'public_terms':[STOCK_RESULT_TERM,'circulation:'+direction,'circulation_result:'+status],
            'public_text':f"Local {direction} material delivery, boundary {t}: requested {row['requested_units']} units; delivered {row['delivered_units']} units; result {status}."}
    prov={'notice_ref':ref,'source_ref':source,'at_world_clock':start,'policy':POSTED_STOCK_RESULT_POLICY,
          'spec':copy(spec),'spec_digest':digest(spec),'notice_digest':digest(notice),
          'settlement_ref_analyst_only':row['id'],'settlement_digest_analyst_only':digest(row),
          'not_actor_reception_or_comprehension':True,'grade':GRADE}
    return notice,prov


def post_sourcefree_stock_result_notice(world,spec):
    """Append to the incumbent public notice estate, not an actor event."""
    notice,prov=_stock_result_publication(world,spec)
    existing=[q for q in world.get('public_notices',[]) if q.get('id')==notice['id']]
    sources=[q for q in world.get('posted_stock_result_sources',[]) if q.get('notice_ref')==notice['id']
             or q.get('source_ref')==prov['source_ref']]
    if existing or sources:
        if existing!=[notice] or sources!=[prov]:raise ValueError('POSTED_STOCK_RESULT_CONFLICTING_REPLAY')
        return {'status':'ALREADY_POSTED','notice_ref':notice['id'],'source':copy(prov)}
    if spec['at_world_clock']!=world['clock']:raise ValueError('POSTED_STOCK_RESULT_NOT_CURRENT_CUT')
    world.setdefault('public_notices',[]).append(notice)
    world.setdefault('posted_stock_result_sources',[]).append(prov)
    return {'status':'POSTED_SOURCEFREE','notice_ref':notice['id'],'source':copy(prov)}


def stock_result_publication(world,notice_ref):
    """Requalify the actual publication, not an arbitrary same-word notice."""
    try:
        ns=[q for q in world.get('public_notices',[]) if q.get('id')==notice_ref]
        ps=[q for q in world.get('posted_stock_result_sources',[]) if q.get('notice_ref')==notice_ref]
        if len(ns)!=1 or len(ps)!=1:return None
        n,p=_stock_result_publication(world,ps[0]['spec'])
        if ns!=[n] or ps!=[p] or sum(q.get('source_ref')==p['source_ref'] for q in world['posted_stock_result_sources'])!=1:return None
        return n,p
    except (KeyError,ValueError,TypeError,ArithmeticError,AttributeError):return None


def personally_lived_stock_result_notice(world,actor,cue_ref):
    """Actual own inspection of published words, not inferred awareness."""
    return _personally_lived_qualified_notice(world,actor,cue_ref,stock_result_publication,
        'personally_lived_stock_result_notice','not_current_stock_or_causal_understanding_or_assent')


def _personally_lived_qualified_notice(world,actor,cue_ref,qualify,kind,boundary):
    """One receipt mechanism for source-qualified material public inscriptions."""
    from .ordinary_occasions import _personally_lived_occurrence
    try:
        signs=[q for q in world.get('cues',[]) if q.get('id')==cue_ref]
        if len(signs)!=1:return None
        cue,=signs;aid=actor['id'];t=cue['clock'];ref=cue['public_notice_ref']
        qualified=qualify(world,ref)
        if qualified is None:return None
        n,p=qualified;site=n['location']
        if (not 1<=t<=world['clock'] or n not in notices_present(world,site,t-1)
                or cue.get('private_to')!=aid or cue.get('source_actor')!=aid or cue.get('location')!=site
                or cue.get('modality')!='visual' or cue.get('tags')!=['inspect','public_notice']+n['public_terms']
                or cue.get('description')!=n['public_text'] or cue.get('world_rule_truth_not_inferred_from_public_text') is not True):return None
        events=[e for e in world.get('public_history',[]) if e.get('primary_occurrence_cue_ref')==cue_ref
                and e.get('outcome')=='PUBLIC_NOTICE_INSPECTED']
        if len(events)!=1:return None
        own=_personally_lived_occurrence(world,actor,events[0],'INSPECT',site)
        if own is None:return None
        exposures=[x for x in actor.get('notice_exposures',[]) if x.get('received_cue_ref')==cue_ref
                   and x.get('public_notice_ref')==ref and x.get('event_ref')==own['event_ref']
                   and x.get('experience_ref')==own['experience_ref'] and x.get('inspected_at_clock')==t
                   and x.get('public_words_available')==cue['tags']]
        if len(exposures)!=1:return None
        basis={'actor':aid,'site':site,'clock':t,'notice_ref_as_received':ref,
               'words_as_received':cue['description'],'terms_as_received':copy(n['public_terms']),
               'notice_exposure_ref':exposures[0]['id'],'publication_digest_analyst_only':digest(p),
               **own,boundary:True,'grade':GRADE}
        return {**basis,'id':stable_id(kind,basis)}
    except (KeyError,ValueError,TypeError,ArithmeticError,AttributeError):return None



POSTED_CARRIER_FARE_POLICY='SOURCEFREE_PUBLIC_CARRIER_FARE_TERMS_R1'
CARRIER_FARE_TERM='carrier_fare_terms'


def _carrier_fare_publication(world,spec):
    """An explicit departure-site inscription of exact independently dated terms.

    Posting is separate from setting the fare. The dated words may remain
    present after a later change; they are not a guarantee of current fare.
    """
    from .ordinary_mobility import _network
    from .ordinary_route_interruptions import fare_revision_sources,effective_route_edges
    fields={'policy','source_ref','at_world_clock','fare_revision_ref','location','effective_until'}
    if type(spec) is not dict or set(spec)!=fields or spec['policy']!=POSTED_CARRIER_FARE_POLICY:
        raise ValueError('POSTED_CARRIER_FARE_INVALID_SPEC')
    source=spec['source_ref'];ref=spec['fare_revision_ref'];loc=spec['location']
    start=spec['at_world_clock'];end=spec['effective_until']
    if (any(type(x) is not str or not x.strip() or len(x)>160 for x in (source,ref,loc))
            or type(start) is not int or not 0<=start<=world['clock']
            or (end is not None and (type(end) is not int or not start<=end<=start+3650))):
        raise ValueError('POSTED_CARRIER_FARE_INVALID_TERMS')
    network=_network(world)
    rows=[q for q in fare_revision_sources(world,network) if q['id']==ref]
    if len(rows)!=1 or rows[0]['spec']['at_world_clock']>start:
        raise ValueError('POSTED_CARRIER_FARE_NO_ISSUED_TERMS')
    row=rows[0];s=row['spec']
    edges=[e for e in effective_route_edges(world,network) if e['id']==s['route_ref']]
    if len(edges)!=1 or edges[0]['origin']!=loc:
        raise ValueError('POSTED_CARRIER_FARE_WRONG_DEPARTURE_SITE')
    edge=edges[0]
    nid=stable_id('posted_carrier_fare_terms',{'world':world['id'],'revision':ref,'site':loc})
    notice={'id':nid,'location':loc,'public':True,'effective_from':start,'effective_until':end,
            'public_terms':[CARRIER_FARE_TERM],
            'public_text':f"Announced fare from {loc} to {edge['destination']}, dated boundary {s['effective_clock']}: {s['amount']} cash units. Later changes possible."}
    prov={'notice_ref':nid,'source_ref':source,'at_world_clock':start,'policy':POSTED_CARRIER_FARE_POLICY,
          'spec':copy(spec),'spec_digest':digest(spec),'notice_digest':digest(notice),
          'fare_revision_ref_analyst_only':ref,'fare_revision_digest_analyst_only':digest(row),
          'not_actor_reception_or_comprehension':True,'grade':GRADE}
    return notice,prov


def post_sourcefree_carrier_fare_notice(world,spec):
    """Publish exact dated terms via the incumbent public-notice owner."""
    notice,prov=_carrier_fare_publication(world,spec)
    existing=[q for q in world.get('public_notices',[]) if q.get('id')==notice['id']]
    sources=[q for q in world.get('posted_carrier_fare_sources',[]) if q.get('notice_ref')==notice['id']
             or q.get('source_ref')==prov['source_ref']]
    if existing or sources:
        if existing!=[notice] or sources!=[prov]:raise ValueError('POSTED_CARRIER_FARE_CONFLICTING_REPLAY')
        return {'status':'ALREADY_POSTED','notice_ref':notice['id'],'source':copy(prov)}
    if spec['at_world_clock']!=world['clock']:raise ValueError('POSTED_CARRIER_FARE_NOT_CURRENT_CUT')
    world.setdefault('public_notices',[]).append(notice)
    world.setdefault('posted_carrier_fare_sources',[]).append(prov)
    return {'status':'POSTED_SOURCEFREE','notice_ref':notice['id'],'source':copy(prov)}


def carrier_fare_publication(world,notice_ref):
    """Requalify the public words; arbitrary same-tag notices are not fare terms."""
    try:
        ns=[q for q in world.get('public_notices',[]) if q.get('id')==notice_ref]
        ps=[q for q in world.get('posted_carrier_fare_sources',[]) if q.get('notice_ref')==notice_ref]
        if len(ns)!=1 or len(ps)!=1:return None
        n,p=_carrier_fare_publication(world,ps[0]['spec'])
        if ns!=[n] or ps!=[p] or sum(q.get('source_ref')==p['source_ref'] for q in world['posted_carrier_fare_sources'])!=1:return None
        return n,p
    except (KeyError,ValueError,TypeError,ArithmeticError,AttributeError):return None


def personally_lived_carrier_fare_notice(world,actor,cue_ref):
    """The actor's own qualified receipt of dated words, not present fare knowledge."""
    return _personally_lived_qualified_notice(world,actor,cue_ref,carrier_fare_publication,
        'personally_lived_carrier_fare_notice','not_current_fare_or_causal_understanding_or_assent')


def selected_own_local_notice_receipt(world,actor,experience,event_ref,notice,episode_ref):
    """One exact actor-elected project-free local public inspection.
    An imposed INSPECT can receive actual words without establishing this
    particular actor-selected historical course."""
    aid=actor['id'];clock=experience.get('clock');site=experience.get('location')
    if (experience.get('actor')!=aid or experience.get('own_action')!='INSPECT'
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True
            or type(clock) is not int or clock!=world['clock']
            or world['positions'].get(aid)!=site):return False
    selection=experience.get('own_practical_selection') or {}
    paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==event_ref
           and p.get('experience_ref')==experience.get('ref')]
    if len(paths)!=1:return False
    path,=paths
    if (path.get('purpose_status')!='ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE'
            or path.get('selected_project_refs')!=[] or path.get('provisional_end_trial_ref_analytic_only')):return False
    presence='public_notice_visible:'+notice+':'+str(clock-1)
    opt=stable_id('visible_notice_inspection',{'actor':aid,'clock':clock-1,'cue':presence})
    if (selection.get('option_id')!=opt or selection.get('selected_public_notice_presence_ref')!=presence
            or path.get('practical_option_ref')!=opt
            or (selection.get('world_request') or {}).get('material_object_ref')!=notice):return False
    eps=[q for q in actor.get('lived_genesis_episodes',[]) if q.get('id')==episode_ref]
    return (len(eps)==1 and eps[0].get('selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            and eps[0].get('selected_practical_option_ref')==opt and eps[0].get('selected_project_refs')==[]
            and not eps[0].get('selected_possible_end_trial_ref') and eps[0].get('selected_addressed_party_ref') is None)


def possible_stock_result_contextual_formations(world,actor,experience,event_ref):
    """Earlier own material observation and later own received public words.
    Neither correct causal explanation, automatic agreement nor knowledge
    of the actual supply archive is delivered to the model."""
    from .material_provisioning import personally_lived_stock_input_observation
    aid=actor['id'];clock=experience.get('clock');site=experience.get('location')
    if (experience.get('actor')!=aid or experience.get('own_action')!='INSPECT'
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True
            or type(clock) is not int or clock!=world['clock']):return []
    current=[]
    for sign in experience.get('perceived_cues',[]):
        if sign.get('kind')!='performed_inspect' or STOCK_RESULT_TERM not in sign.get('tags',[]):continue
        row=personally_lived_stock_result_notice(world,actor,sign['id'])
        if (row is not None and row['event_ref']==event_ref and row['experience_ref']==experience['ref']
                and row['site']==site and 'circulation:incoming' in row['terms_as_received']):current.append(row)
    if len(current)!=1:return []
    now,=current
    if not selected_own_local_notice_receipt(world,actor,experience,event_ref,now['notice_ref_as_received'],now['episode_ref']):return []
    previous=[]
    for n in actor.get('notice_exposures',[])[-64:]:
        t=n.get('inspected_at_clock')
        if type(t) is not int or not 0<t<clock:continue
        row=personally_lived_stock_input_observation(world,actor,n.get('received_cue_ref'))
        if (row is not None and row['site']==site and row['clock']==t
                and row['experience_ref']==n.get('experience_ref') and row['event_ref']==n.get('event_ref')):previous.append(row)
    if not previous:return []
    previous.sort(key=lambda x:(x['clock'],x['id']))
    prior=previous[-1]
    if sum(x['clock']==prior['clock'] for x in previous)!=1:return []
    return [{'kind':'ADD_FORM','actor':aid,'location':site,'as_of_clock':clock,
             'prior_received_input_snapshot':{k:prior[k] for k in ('received_cue_ref','observed_opening_clock',
                 'available_input_units_as_received','nominal_detailed_work_input_units_as_received')},
             'current_received_public_words':{k:now[k] for k in ('notice_ref_as_received','words_as_received','terms_as_received')},
             'formation_basis':{'experience_ref':experience['ref'],'cue_refs':[now['perceived_cue_ref']],
                 'prior_episode_refs':[prior['episode_ref']],'source_form_refs':[],
                 'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True},
             'optional_local_meaning_not_causal_explanation_current_stock_or_new_means':True}]


def notices_present(world, location, clock):
    out=[]
    for notice in world.get('public_notices',[]):
        if not isinstance(notice,dict) or not notice.get('public'):
            continue
        if notice.get('location') != location:
            continue
        if type(notice.get('id')) is not str or not notice['id']:
            continue
        start=notice.get('effective_from',0)
        finish=notice.get('effective_until')
        if type(start) is not int or (finish is not None
                                     and type(finish) is not int):
            continue
        if start<=clock and (finish is None or clock<=finish):
            # This reserved result surface must be a genuine authored
            # publication. Other ordinary public claims remain unchanged.
            terms=notice.get('public_terms')
            if type(terms) is list and STOCK_RESULT_TERM in terms and stock_result_publication(world,notice['id']) is None:
                continue
            if type(terms) is list and CARRIER_FARE_TERM in terms and carrier_fare_publication(world,notice['id']) is None:
                continue
            from .ordinary_occasions import ISSUED_OCCASION_TERM,issued_occasion_publication
            if type(terms) is list and ISSUED_OCCASION_TERM in terms and not issued_occasion_publication(world,notice):
                continue
            out.append(notice)
    return sorted(out,key=lambda n:n['id'])


def offer_actor_inquiry(constitution,access):
    """Qualified historical encounter changes available investigative means.

    An apparent institutional obstacle can prompt evidence seeking even when
    the actor cannot identify that institution as the actual cause.
    """
    if constitution.actor!=access.actor:
        raise ValueError('INQUIRY_FOREIGN_ACTOR')
    visible={str(x.get('public_notice_ref'))
             for x in access.cues if isinstance(x,dict)
             and x.get('kind')=='public_notice_visible'
             and type(x.get('public_notice_ref')) is str}
    if not visible:
        return {'offered':[],'readset':[],'grade':GRADE}
    already={x.get('public_notice_ref') for x in
             getattr(constitution,'notice_exposures',[])}
    uninspected=sorted(visible-already)
    if not uninspected:
        return {'offered':[],'readset':[],'grade':GRADE}
    prior=[r for r in getattr(constitution,'power_exercises',[])
           if isinstance(r,dict) and r.get('attempt_status_analyst_receipt') in
           ('BLOCKED','PARTIAL') and
           r.get('encounter_location')==access.location]
    learned=[r for r in getattr(constitution,
              'institutional_expectations',[])
             if isinstance(r,dict) and
             r.get('status')=='PROVISIONAL' and
             r.get('operative_possible_means')=='INSPECT' and
             r.get('scope')=='POSTED_INSTITUTIONAL_PROCEDURE'
             and type(r.get('observed_at_clock')) is int
             and r['observed_at_clock']<=constitution.clock]
    if not prior and not learned:
        return {'offered':[],'readset':[],'grade':GRADE}
    allowed,_=eligible(constitution.body,'INSPECT')
    if not allowed:
        return {'offered':[],'readset':[],'grade':GRADE}
    # The old difficulty and the public sign may be unrelated. The actor
    # is allowed to investigate, not preapproved to learn a causal verdict.
    route=('HISTORICALLY_FRUSTRATED_EVIDENCE_SEEKING' if prior
           else 'HISTORICALLY_LEARNED_INSTITUTIONAL_INQUIRY')
    basis=(['HISTORICALLY_FRUSTRATED_ATTEMPT']+
           [x['experience_ref'] for x in prior[-8:]]
           if prior else
           ['HISTORICALLY_EXERCISED_COLLECTIVE_PROCEDURE']+
           [x['own_received_experience_ref'] for x in learned[-8:]])
    return {'offered':[{
        'action':'INSPECT','score':.17,
        'basis':basis,
        'source_grounds_status':route,
        'candidate_notice_refs':uninspected[:8],
        'opportunity':'ACTOR_HISTORICAL_EVIDENCE_SEEKING',
        'no_conscious_curiosity_motive_inferred':True,
        'relevant_notice_relation':'UNRESOLVED_MAY_BE_UNRELATED',
        'public_only_not_privileged_world_CAUSE':True,'grade':GRADE}],
        'readset':([x['event_ref'] for x in prior[-8:]]+
                   [x['origin_public_event_ref'] for x in learned[-8:]]),
        'candidate_notices':uninspected[:8],
        'grade':GRADE}


def retain_personal_notice_exposure(actor,experience,event_ref):
    if actor.get('id')!=experience.get('actor'):
        raise ValueError('INQUIRY_NOTICE_ACTOR_MISMATCH')
    received=[x for x in experience.get('perceived_cues',[])
              if isinstance(x,dict) and
              x.get('kind')=='performed_inspect' and
              type(x.get('public_notice_ref')) is str]
    if not received:
        return []
    records=[]
    for cue in received:
        ref=cue['public_notice_ref']
        key=stable_id('encountered_public_notice',{
            'actor':actor['id'],'event':event_ref,'notice':ref,
            'received_cue':cue.get('id')})
        if any(x.get('id')==key for x in actor.get('notice_exposures',[])):
            continue
        private='own_wage_statement' in cue.get('tags',[])
        if private and (cue.get('private_to')!=actor['id'] or cue.get('source_actor')!=actor['id']
                        or experience.get('own_action')!='INSPECT' or experience.get('status')!='PERFORMED'):
            raise ValueError('INQUIRY_FOREIGN_PRIVATE_STATEMENT')
        row={
            'id':key,'public_notice_ref':ref,
            'inspected_at_clock':experience.get('clock'),
            'event_ref':event_ref,'experience_ref':experience.get('ref'),
            'received_cue_ref':cue.get('id'),
            'public_words_available':(['inspect','public_notice','wage_inquiry'] if private else copy(cue.get('tags',[]))),
            **({'own_statement_words_available':copy(cue['tags']),
                'private_statement_not_public_content':True} if private else {}),
            'actor_comprehension':'NOT_ESTABLISHED',
            'actor_accepted_interpretation':'NOT_ESTABLISHED',
            'actual_hidden_rule_caused_prior_block':'NOT_ESTABLISHED',
            'grade':GRADE,
        }
        actor.setdefault('notice_exposures',[]).append(row)
        records.append({'kind':'RETAIN_PERSONAL_PUBLIC_NOTICE_EXPOSURE',
                        'ref':key,'grade':GRADE})
    return records


def choose_grounded_public_inquiry(options):
    """Sourcefree fallback when only one historically grounded notice is live.

    An institution is not compelled to tell the truth simply because an
    individual inspected its public document. The actor need not consciously
    call this behavior an investigation or a political challenge.
    """
    choices=[a for option in options if option.get('action')=='INSPECT'
             and not option.get('project_courses')
             for a in option.get('practical_alternatives',[])
             if a.get('grounds_status') in (
             'HISTORICALLY_FRUSTRATED_EVIDENCE_SEEKING',
             'HISTORICALLY_LEARNED_INSTITUTIONAL_INQUIRY')]
    distinct={a['option_id']:a for a in choices}
    if len(distinct)!=1:
        return None
    choice=next(iter(distinct.values()))
    return {
        'action':'INSPECT',
        'practical_option_id':choice['option_id'],
        'project_id':None,
        'semantic_grade':'SOURCEFREE_ACTOR_GROUNDED_EVIDENCE_SEEKING',
        'selection_is_not_conscious_explanation':True,
        'public_notice_ref_analyst_only':choice['world_request']['material_object_ref'],
    }


# HA XXXI: explicitly posted destination references, not a hidden route map.
PUBLIC_DESTINATION_GROUND='PERSONALLY_INSPECTED_PUBLIC_DESTINATION'


def public_destination_terms(words):
    """Bounded authored vocabulary, not natural-language comprehension.

    A publisher may include destination:<site-ref> in public terms.
    The reference is a fallible name; existence, access and route are
    never inferred from it. No scanning world sites for names.
    """
    import re
    if type(words) is not list or len(words)>64 or words[:2]!=['inspect','public_notice']:return []
    return sorted({w[len('destination:'):] for w in words[2:]
        if type(w) is str and re.fullmatch(r'destination:[A-Za-z0-9][A-Za-z0-9_.-]{0,79}',w)})[:8]


def _public_destination_receipt_matches(actor,exposure,sign,notice):
    """Exact retained public inscription and private-to-actor reception."""
    aid=actor;clock=exposure.get('inspected_at_clock');site=notice.get('location')
    start=notice.get('effective_from',0);end=notice.get('effective_until')
    words=exposure.get('public_words_available');terms=notice.get('public_terms')
    return bool(type(clock) is int and clock>=1 and type(start) is int
        and start<=clock-1 and (end is None or type(end) is int and clock-1<=end)
        and notice.get('public') is True and isinstance(site,str) and site
        and isinstance(notice.get('id'),str) and notice['id']==exposure.get('public_notice_ref')==sign.get('public_notice_ref')
        and sign.get('id')==exposure.get('received_cue_ref') and sign.get('source_actor')==aid
        and sign.get('private_to')==aid and sign.get('kind')=='performed_inspect'
        and sign.get('clock')==clock and sign.get('location')==site
        and type(terms) is list and all(type(t) is str for t in terms)
        and words==sign.get('tags')==['inspect','public_notice']+terms
        and not exposure.get('private_statement_not_public_content')
        and not any(t.startswith('own_') and 'statement' in t for t in terms)
        and public_destination_terms(words)
        and exposure.get('id')==stable_id('encountered_public_notice',{
            'actor':aid,'event':exposure.get('event_ref'),'notice':notice['id'],'received_cue':sign['id']}))


def public_destination_sources(world,actor,as_of_clock):
    """Independent actual INSPECT and actor-local reception, before election."""
    from .ordinary_occasions import _personally_lived_occurrence
    if type(as_of_clock) is not int or as_of_clock>world['clock']:return []
    aid=actor['id'];out=[]
    for n in actor.get('notice_exposures',[]):
        if not public_destination_terms(n.get('public_words_available')):continue
        clock=n.get('inspected_at_clock')
        if type(clock) is not int or clock>as_of_clock:continue
        signs=[s for s in world.get('cues',[]) if s.get('id')==n.get('received_cue_ref')]
        notices=[s for s in world.get('public_notices',[]) if s.get('id')==n.get('public_notice_ref')]
        if len(signs)!=1 or len(notices)!=1 or not _public_destination_receipt_matches(aid,n,signs[0],notices[0]):continue
        if sum(q.get('id')==n['id'] for q in actor.get('notice_exposures',[]))!=1:continue
        events=[e for e in world.get('public_history',[]) if e.get('primary_occurrence_cue_ref')==signs[0]['id']
                and e.get('object_ref')==notices[0]['id']]
        if len(events)!=1:continue
        own=_personally_lived_occurrence(world,actor,events[0],'INSPECT',notices[0]['location'])
        if not own or own['event_ref']!=n.get('event_ref') or own['experience_ref']!=n.get('experience_ref'):continue
        from .types import digest
        for destination in public_destination_terms(n['public_words_available']):
            out.append({'notice_ref':notices[0]['id'],'exposure_ref':n['id'],
                'exposure_digest':digest(n),'clock':clock,'received_at_site':notices[0]['location'],
                'destination_ref':destination,**own})
    return sorted(out,key=lambda q:(q['clock'],q['exposure_ref'],q['destination_ref']))


def public_destination_option(actor,clock,origin,source):
    """Pure option composition over an already qualified historical source."""
    dest=source['destination_ref']
    if dest==origin or source['clock']>clock:return None
    basis={'actor':actor,'clock':clock,'origin':origin,'source':source}
    return {'option_id':stable_id('public_destination_attempt',basis),
        'actor':actor,'as_of_clock':clock,'operation':'MOVE','project_id':None,
        'grounds_status':PUBLIC_DESTINATION_GROUND,
        'binding_status':'PUBLICLY_NAMED_DESTINATION_NOT_ROUTE_OR_PERMISSION',
        'world_request':{'operation':'MOVE','addressed_party_ref':None,'material_object_ref':dest},
        'received_destination_source':copy(source),'departure_site':origin,
        'anticipated_difference':None,'beneficiary_as_apprehended':None,'priority':None,
        'not_actor_self_account':True,'not_world_outcome':True,'source_grade':GRADE}


def public_destination_alternatives(world,actor,access):
    """Actor-local fallible exploration. No objective feasibility filtering."""
    aid=actor['id'];clock=world['clock'];site=access.location
    if (access.actor!=aid or access.world_clock!=clock or world['positions'].get(aid)!=site
            or actor.get('location')!=site or actor['body'].get('language',0)<.35
            or not eligible(actor['body'],'MOVE')[0]):return []
    if not actor.get('notice_exposures'):return []
    out=[];seen=set()
    for source in reversed(public_destination_sources(world,actor,clock)):
        dest=source['destination_ref']
        if dest in seen:continue
        row=public_destination_option(aid,clock,site,source)
        if row is not None:
            seen.add(dest);out.append(row)
        if len(out)>=8:break
    return out


def qualifies_public_destination_selection(world,actor,access,action,selected,option_id,selected_refs,trial_choice,requesting_actor):
    if (action!='MOVE' or type(selected) is not dict or type(option_id) is not str
            or selected.get('option_id')!=option_id or selected_refs
            or trial_choice is not None or requesting_actor is not None
            or selected.get('grounds_status')!=PUBLIC_DESTINATION_GROUND):return False
    return sum(row==selected for row in public_destination_alternatives(world,actor,access))==1


def own_move_arrival_event(world,actor,ev,origin,site):
    """Qualify separate departure and arrival signs of the same settled MOVE.

    Return a local event projection for the existing personal occurrence
    reader; never rewrite the objective primary cue. Actual sensory receipt
    remains a separate downstream condition.
    """
    aid=actor['id'];clock=ev.get('clock')
    dep=ev.get('primary_occurrence_cue_ref');arr=ev.get('own_arrival_cue_ref')
    if (ev.get('actor')!=aid or ev.get('action')!='MOVE'
            or ev.get('status')!='PERFORMED' or ev.get('object_ref')!=site
            or not isinstance(origin,str) or not isinstance(site,str) or origin==site
            or type(clock) is not int or not isinstance(dep,str)
            or not isinstance(arr,str) or dep==arr):return None
    ds=[q for q in world.get('cues',[]) if q.get('id')==dep]
    ars=[q for q in world.get('cues',[]) if q.get('id')==arr]
    if len(ds)!=1 or len(ars)!=1:return None
    d,a=ds[0],ars[0]
    if (d.get('kind')!='performed_move' or d.get('source_actor')!=aid
            or d.get('clock')!=clock or d.get('location')!=origin
            or a.get('kind')!='performed_move' or a.get('source_actor')!=aid
            or a.get('private_to')!=aid or a.get('clock')!=clock
            or a.get('location')!=site or a.get('modality')!='visual'
            or a.get('tags')!=['move','arrival']
            or a.get('departure_occurrence_cue_ref')!=dep):return None
    return {**ev,'primary_occurrence_cue_ref':arr}


def _arrival_get(owner,key):
    return owner.get(key,[]) if isinstance(owner,dict) else getattr(owner,key,[])


def _arrival_local_receipt(owner,receipt,op,site,clock):
    """Recheck the original local occurrence receipt; not world qualification."""
    from .historical_symbolic_means import performed_episode
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    if not isinstance(receipt,dict) or type(clock) is not int:return None
    ev=receipt.get('event_ref');ex=receipt.get('experience_ref');sign=receipt.get('perceived_cue_ref')
    if not all(isinstance(x,str) and x for x in (ev,ex,sign)):return None
    paths=[p for p in _arrival_get(owner,'evidence_paths') if p.get('event')==ev and p.get('experience_ref')==ex]
    eps=[e for e in _arrival_get(owner,'lived_genesis_episodes') if e.get('event_ref')==ev and e.get('experience_ref')==ex]
    parts=[q for q in _arrival_get(owner,'participation_history') if q.get('event_ref')==ev and q.get('experience_ref')==ex]
    if len(paths)!=1 or len(eps)!=1 or len(parts)!=1:return None
    p,e,q=paths[0],eps[0],parts[0]
    if (p.get('own_action')!=op or sign not in p.get('received_cue_refs',[])
            or e.get('actor')!=aid or e.get('location')!=site or e.get('clock')!=clock
            or e.get('actor_felt_attempt')!=op or e.get('unfinished_own_activity') is not False
            or e.get('id')!=receipt.get('episode_ref')
            or e.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':ev,'experience':ex})
            or q.get('actor')!=aid or q.get('own_attempted_operation')!=op or q.get('own_status')!='PERFORMED'
            or q.get('experienced_clock')!=clock or q.get('id')!=receipt.get('participation_ref')
            or q.get('id')!=stable_id('participation',{'actor':aid,'event':ev,'experience':ex,'operation':op})
            or digest(e)!=receipt.get('episode_digest') or digest(q)!=receipt.get('participation_digest')
            or sign not in e.get('received_sign_refs',[]) or sign not in q.get('received_cue_refs',[])):return None
    if not performed_episode({'id':aid,'evidence_paths':paths,'participation_history':parts},e):return None
    return p,e


def public_destination_arrival_standing(owner,basis):
    """Actor-local historical selection, prior inscription and actual receipt.

    World standing separately requalifies both independent occurrences and
    their signs. This local reader does not infer present availability.
    """
    if not isinstance(basis,dict):return False
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    if (basis.get('actor')!=aid or basis.get('id')!=stable_id('lived_public_destination_arrival',
            {k:v for k,v in basis.items() if k!='id'})):return False
    sel=basis.get('selection');own=basis.get('arrival_receipt')
    if not isinstance(sel,dict) or not isinstance(own,dict):return False
    src=sel.get('received_destination_source')
    clock=basis.get('clock');site=basis.get('location');origin=sel.get('departure_site')
    if (not isinstance(src,dict) or type(clock) is not int or not isinstance(site,str)
            or not isinstance(origin,str) or src.get('destination_ref')!=site
            or type(src.get('clock')) is not int or not 0<src['clock']<clock
            or sel!=public_destination_option(aid,clock-1,origin,src)):return False
    prior=_arrival_local_receipt(owner,src,'INSPECT',src.get('received_at_site'),src['clock'])
    arrival=_arrival_local_receipt(owner,own,'MOVE',site,clock)
    if not prior or not arrival:return False
    notices=[n for n in _arrival_get(owner,'notice_exposures') if n.get('id')==src.get('exposure_ref')]
    if len(notices)!=1:return False
    n=notices[0]
    if (digest(n)!=src.get('exposure_digest') or n.get('public_notice_ref')!=src.get('notice_ref')
            or n.get('event_ref')!=src.get('event_ref') or n.get('experience_ref')!=src.get('experience_ref')
            or n.get('received_cue_ref')!=src.get('perceived_cue_ref') or n.get('inspected_at_clock')!=src['clock']
            or n.get('private_statement_not_public_content')
            or site not in public_destination_terms(n.get('public_words_available'))):return False
    p,e=arrival
    return (p.get('selected_public_destination_analytic_only')==sel
            and p.get('selected_project_refs')==[] and p.get('purpose_status')=='ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE'
            and p.get('practical_option_ref')==sel['option_id'] and not p.get('provisional_end_trial_ref_analytic_only')
            and e.get('selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            and e.get('selected_practical_option_ref')==sel['option_id'] and e.get('selected_project_refs')==[]
            and not e.get('selected_possible_end_trial_ref') and e.get('selected_addressed_party_ref') is None)


def personally_lived_public_destination_arrivals(world,actor,site,*,after_clock=-1,before_clock=None):
    """Derived actual earlier arrivals at a place, not continuous residence.

    Retain only exact independently settled and personally received arrivals
    elected through the public destination route. No newly persisted store.
    """
    from .ordinary_occasions import _personally_lived_occurrence
    if before_clock is None:before_clock=world['clock']+1
    if type(after_clock) is not int or type(before_clock) is not int:return []
    if not any(p.get('selected_public_destination_analytic_only') for p in actor.get('evidence_paths',[])):return []
    aid=actor['id'];out=[]
    for p in actor.get('evidence_paths',[]):
        sel=p.get('selected_public_destination_analytic_only')
        if not isinstance(sel,dict) or not isinstance(sel.get('received_destination_source'),dict):continue
        src=sel['received_destination_source'];clock=sel.get('as_of_clock')
        if (src.get('destination_ref')!=site or type(clock) is not int
                or not after_clock<clock+1<before_clock or clock+1>world['clock']):continue
        events=[e for e in world.get('public_history',[]) if e.get('actor')==aid
            and e.get('action')=='MOVE' and e.get('object_ref')==site and e.get('clock')==clock+1]
        if len(events)!=1:continue
        arrival=own_move_arrival_event(world,actor,events[0],sel.get('departure_site'),site)
        if arrival is None:continue
        own=_personally_lived_occurrence(world,actor,arrival,'MOVE',site)
        if not own or own['event_ref']!=p.get('event') or own['experience_ref']!=p.get('experience_ref'):continue
        data={'actor':aid,'clock':clock+1,'location':site,'selection':copy(sel),
              'arrival_receipt':own,'not_continuous_residence_or_motive':True,'grade':GRADE}
        basis={'id':stable_id('lived_public_destination_arrival',data),**data}
        if public_destination_arrival_standing(actor,basis) and src in public_destination_sources(world,actor,clock):
            out.append(basis)
    return sorted(out,key=lambda q:(q['clock'],q['id']))


def possible_public_destination_arrival_formations(world,actor,experience,event_ref):
    """The existing formation route now shares the historical arrival reader."""
    aid=actor['id'];clock=experience.get('clock');site=experience.get('location')
    if (experience.get('actor')!=aid or experience.get('own_action')!='MOVE'
            or experience.get('status')!='PERFORMED' or type(clock) is not int
            or clock!=world['clock'] or world['positions'].get(aid)!=site):return []
    out=[]
    for basis in personally_lived_public_destination_arrivals(world,actor,site,after_clock=clock-1,before_clock=clock+1):
        own=basis['arrival_receipt'];source=basis['selection']['received_destination_source']
        if own['event_ref']!=event_ref or own['experience_ref']!=experience['ref']:continue
        signs=[s for s in experience.get('perceived_cues',[]) if s.get('id')==own['perceived_cue_ref']
               and s.get('kind')=='performed_move' and s.get('source_actor')==aid]
        if len(signs)!=1:continue
        out.append({'kind':'ADD_FORM','prior_received_notice_ref':source['notice_ref'],
             'actually_reached_site':site,
             'formation_basis':{'experience_ref':experience['ref'],'cue_refs':[own['perceived_cue_ref']],
                 'prior_episode_refs':[source['episode_ref']],'source_form_refs':[],
                 'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True},
             'optional_formation_not_proof_of_comprehension_cause_or_new_means':True})
    return out[:1]
