"""SORACLE R12 — practical inquiry arises from frustrated activity, not omniscience.

An actor who previously attempted something under a real obstruction may
notice that an institution publishes a relevant public notice.  Their history
can make INSPECT a possible next action.  The world decides what is actually
posted; inspecting never grants privileged access to a confidential rule,
the original reason for refusal, or a counterfactual success.  Once a notice
was personally encountered, that actor can recognize having inspected it,
without assigning belief, agreement, or complete comprehension.
"""
from .types import GRADE, stable_id, copy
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


def possible_public_destination_arrival_formations(world,actor,experience,event_ref):
    """A personally elected, actually reached destination may become history.

    Requalify the previous inscription and exact selected option at the
    earlier election clock. A merely named or unsuccessfully approached
    place is not treated as a lived arrival. Generic formation remains.
    """
    from .ordinary_occasions import _personally_lived_occurrence
    aid=actor['id'];clock=experience.get('clock');site=experience.get('location')
    if (experience.get('actor')!=aid or experience.get('own_action')!='MOVE'
            or experience.get('status')!='PERFORMED' or type(clock) is not int
            or clock!=world['clock'] or world['positions'].get(aid)!=site):return []
    paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==event_ref
           and p.get('experience_ref')==experience.get('ref')]
    if len(paths)!=1:return []
    p=paths[0];sel=p.get('selected_public_destination_analytic_only')
    if not isinstance(sel,dict) or not isinstance(sel.get('received_destination_source'),dict):return []
    source=sel['received_destination_source'];origin=sel.get('departure_site')
    if (not isinstance(origin,str) or not origin or origin==site or source.get('destination_ref')!=site
            or source not in public_destination_sources(world,actor,clock-1)
            or sel!=public_destination_option(aid,clock-1,origin,source)
            or p.get('own_action')!='MOVE' or p.get('selected_project_refs')!=[]
            or p.get('purpose_status')!='ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE'
            or p.get('practical_option_ref')!=sel['option_id']
            or p.get('provisional_end_trial_ref_analytic_only')):return []
    events=[e for e in world.get('public_history',[]) if e.get('actor')==aid
            and e.get('action')=='MOVE' and e.get('object_ref')==site and e.get('clock')==clock]
    if len(events)!=1:return []
    arrival=own_move_arrival_event(world,actor,events[0],origin,site)
    if arrival is None:return []
    own=_personally_lived_occurrence(world,actor,arrival,'MOVE',site)
    if not own or own['event_ref']!=event_ref or own['experience_ref']!=experience['ref']:return []
    eps=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('id')==own['episode_ref']]
    if (len(eps)!=1 or eps[0].get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or eps[0].get('selected_practical_option_ref')!=sel['option_id']
            or eps[0].get('selected_project_refs')!=[] or eps[0].get('selected_possible_end_trial_ref')
            or eps[0].get('selected_addressed_party_ref') is not None):return []
    signs=[s for s in experience.get('perceived_cues',[]) if s.get('id')==own['perceived_cue_ref']
           and s.get('kind')=='performed_move' and s.get('source_actor')==aid]
    if len(signs)!=1:return []
    return [{'kind':'ADD_FORM','prior_received_notice_ref':source['notice_ref'],
             'actually_reached_site':site,
             'formation_basis':{'experience_ref':experience['ref'],'cue_refs':[own['perceived_cue_ref']],
                 'prior_episode_refs':[source['episode_ref']],'source_form_refs':[],
                 'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True},
             'optional_formation_not_proof_of_comprehension_cause_or_new_means':True}]
