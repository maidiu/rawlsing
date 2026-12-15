"""Candidate bridge from native historical receipts to bounded analytic recurrence.

No acquired state, personality class, probability, new motive, action or world
right is minted. This is a narrow evidence reader preceding optional semantics.
"""
from collections import Counter
from .types import canonical, copy, digest, stable_id
from .recurrence_context import recurrent_context, recurrence_across_perceived_company


def _coactivation_configuration(actor, path, episode, form_stands, origin_clocks):
    from .relational_metabolism import _coactivation_receipt,coactivation_form_matches_receipt
    r = _coactivation_receipt(actor, path)
    if not r or r.get('participated') is not True or r.get('not_actor_conscious_or_causal_proof') is not True:
        return None
    before = r.get('pre_clock')
    if (type(before) is not int or before >= episode['clock']
            or r.get('receipt_clock') != episode['clock'] or r.get('location') != episode['location']
            or r.get('received_cue_refs') != sorted(episode.get('received_sign_refs', []))):
        return None
    # Use the existing exact as-of relational effect owner. Neither
    # dropping the whole receipt nor silently flattening mediation into
    # its directly recruited sources conserves the acquisition complex.
    direct = r.get('direct_form_refs')
    inhibited = r.get('reached_inhibited_form_refs')
    origins = r.get('form_origin_digests')
    if (type(direct) is not list or type(inhibited) is not list or type(origins) is not dict
            or not direct or not all(type(q) is str and q for q in direct+inhibited)
            or len(set(direct+inhibited)) != len(direct+inhibited)
            or not 2 <= len(origins) <= 12 or set(origins) != set(direct+inhibited)):
        return None
    configuration = []
    for ref in sorted(origins):
        f = actor.get('forms', {}).get(ref)
        if (not isinstance(f, dict) or f.get('actor') != actor['id']
                or not isinstance(f.get('origin'), list) or not f['origin']
                or any(type(e) is not str or e not in origin_clocks or origin_clocks[e] > before for e in f['origin'])
                or not coactivation_form_matches_receipt(f,ref,r) or not form_stands(f)):
            return None
        meanings=r.get('form_meaning_digests',{})
        configuration.append({'form_ref': ref, 'origin_digest': origins[ref],
                              **({'meaning_digest':meanings[ref]} if ref in meanings else {}),
                              'situated_role': 'DIRECT' if ref in direct else 'REACHED_INHIBITED'})
    mediations=r.get('operative_mediations',[])
    if not isinstance(mediations,list) or len(mediations)>8:return None
    if mediations:
        from .relational_metabolism import coactivation_mediation_at_receipt
        seen=set()
        for m in mediations:
            if not isinstance(m,dict) or not isinstance(m.get('motif_ref'),str) or m['motif_ref'] in seen:return None
            seen.add(m['motif_ref'])
            actual=coactivation_mediation_at_receipt(actor,r,m['motif_ref'])
            if not actual or actual['receipt_effect']!=m:return None
            # Retain the operative relation and exact historical version
            # in the comparison key. Mere same operation, labels or form
            # IDs do not establish recurrent organization.
            configuration.append({'situated_role':'MEDIATED',
                **{k:copy(actual[k]) for k in ('motif_ref','motif_origin_digest','motif_effect_digest',
                     'motif_effect_revision_ref','source_form_refs','inhibited_source_refs')},
                'effect':copy(actual['effect'])})
        configuration[len(origins):]=sorted(configuration[len(origins):],key=lambda q:q['motif_ref'])
    if 'operative_direct_currents' in r:
        from .relational_metabolism import _direct_recurrent_current_partition
        rows=r['operative_direct_currents']
        if (not _direct_recurrent_current_partition(actor['forms'],rows)
                or before!=episode['clock']-1
                or rows!=sorted(rows,key=lambda q:(q['form_ref'],q['polarity']))
                or any(q['form_ref'] not in direct or q['operation']!=episode['actor_felt_attempt']
                       or q['meaning_digest']!=r.get('form_meaning_digests',{}).get(q['form_ref'])
                       or q['origin_digest']!=origins[q['form_ref']] for q in rows)
                or episode.get('selected_project_refs')!=[] or episode.get('selected_addressed_party_ref') is not None
                or episode.get('selected_practical_option_ref')!=stable_id('practical_option',{
                    'actor':actor['id'],'clock':before,'action':episode['actor_felt_attempt'],'project_ref':None})):return None
        configuration.extend({'situated_role':'DIRECT_CURRENT',**copy(q)} for q in rows)
    return {'family': 'COACTIVATION', 'receipt_ref': r['id'], 'receipt_digest': digest(r),
            'configuration': configuration}


def _pressure_configuration(actor, path):
    from .historical_self_organization import _qualified_pressure_contexts
    raw = path.get('historical_pressure_context_analytic_only')
    if not isinstance(raw,dict) or not isinstance(raw.get('co_recruited_orientations'),list) or not 1 <= len(raw['co_recruited_orientations']) <= 8:
        return None
    rows = _qualified_pressure_contexts(actor, path, include_social=True)
    # Do not treat an invalid partial receipt as a genuine new configuration.
    if not rows or len(rows) != len(raw.get('co_recruited_orientations', [])):
        return None
    pp = sorted([q['particular_pressure'] for q in rows], key=lambda q: q['orientation_ref'])
    return {'family': 'PRESSURE', 'receipt_ref': raw['id'], 'receipt_digest': digest(raw),
            'configuration': [{k: copy(q[k]) for k in ('orientation_ref','orientation_origin_event',
                                'orientation_constitution_digest','polarities')} for q in pp],
            'as_of_revision_sources': [{k: copy(q[k]) for k in ('orientation_ref','revision_count',
                                         'revision_source_digest')} for q in pp]}


def _receipt(actor, path, form_stands, origin_clocks):
    from .historical_formation import _receiving_exercise
    from .historical_self_organization import _received_pressure_social_field
    event, ex = path.get('event'), path.get('experience_ref')
    if not any(k in path for k in ('historical_pressure_context_analytic_only','situated_coactivation_analytic_only')):
        return None
    ep = _receiving_exercise(actor, event, ex)
    if (not ep or type(ep.get('clock')) is not int or path.get('own_action') != ep.get('actor_felt_attempt')
            or path.get('practical_option_ref') != ep.get('selected_practical_option_ref')):
        return None
    social = _received_pressure_social_field(actor, path, ep)
    if social is None:
        return None
    sources = []
    if 'historical_pressure_context_analytic_only' in path:
        q = _pressure_configuration(actor, path)
        if q is None:
            return None
        sources.append(q)
    if 'situated_coactivation_analytic_only' in path:
        q = _coactivation_configuration(actor, path, ep, form_stands, origin_clocks)
        if q is None:
            return None
        sources.append(q)
    return {'actor':actor['id'], 'event_ref':event, 'experience_ref':ex, 'episode_ref':ep['id'],
            'episode_digest':digest(ep), 'clock':ep['clock'], 'location':ep['location'],
            'operation':ep['actor_felt_attempt'], 'perceived_company':social['perceived_other_refs'],
            'sources':sources}


def situated_recurrence_context(actor, experience, event):
    """Read at most 64 candidate path rows, only on an actual performed course.

    Known company and exact local operation are conserved. No inference from
    missing receipts, compressed periods, adult backfill or passage of time.
    Current standing is conservative; this is not a historical as-of database.
    """
    if (experience.get('actor') != actor['id'] or experience.get('status') != 'PERFORMED'
            or experience.get('participated') is not True or type(experience.get('clock')) is not int):
        return []
    return _recurrence_at_receipt(actor,event,experience.get('ref'),experience['clock'],
                                  experience.get('location'),require_latest=True)


def world_qualified_recurrent_offers(world,actor,experience,event):
    """One ephemeral native owner-side join for the three related entrances.

    Coactivation, symbolic recognition and later symbolic participation
    must not supply new historical meaning from a world-severed source.
    Do not persist this view or substitute it for actor history. Local
    receipt standing alone is still useful for historical reconstruction.
    """
    if experience.get('actor')!=actor['id']:return [],[],[],[]
    paths=actor.get('evidence_paths',[])
    latest=paths[-1] if paths else {}
    performed=experience.get('status')=='PERFORMED' and experience.get('participated') is True
    forms=[f.get('historical_formation') or {} for f in actor.get('forms',{}).values()]
    recurrence_possible=(performed and latest.get('event')==event and
        any(k in latest for k in ('historical_pressure_context_analytic_only','situated_coactivation_analytic_only')))
    recognition_possible=(experience.get('status')=='OBSERVED' and experience.get('own_action') is None
        and any(_symbolic_target_family(f) is not None for f in forms))
    participation_possible=performed and any(_symbolic_mediator_family(f) is not None for f in forms)
    if not (recurrence_possible or recognition_possible or participation_possible):return [],[],[],[]
    from .historical_formation import world_qualified_formation_view
    view=world_qualified_formation_view(world,actor)
    context=situated_recurrence_context(view,experience,event) if recurrence_possible else []
    formations=recurrent_formation_sources(view,event,experience['ref'],hypotheses=context) if context else []
    recognition=possible_symbolic_recognitions(view,experience,event) if recognition_possible else []
    participation=[]
    if participation_possible:
        arrivals=[]
        if any(p.get('selected_public_destination_analytic_only') for p in paths):
            from .practical_inquiry import personally_lived_public_destination_arrivals
            arrivals=personally_lived_public_destination_arrivals(world,actor,experience['location'],
                                                                  before_clock=experience['clock'])
        participation=(possible_symbolic_participations(view,experience,event,arrivals=arrivals)
                       if arrivals else possible_symbolic_participations(view,experience,event))
        participation=[q for q in participation if not _requires_material_symbolic_world(q)
                       or world_material_symbolic_participation_standing(world,view,q)]
    return context,formations,recognition,participation


def _recurrence_at_receipt(actor,event,experience_ref,clock,location,*,require_latest=False):
    """Same native bounded sample at its actual historical receiving cut.

    No replayed or invented experience. The original path and own episode
    are still necessary; later paths cannot join its earlier sample.
    """
    from .historical_formation import historical_form_standing_reader
    from .expectation_afterlife import _lived_receipt
    paths = actor.get('evidence_paths', [])
    positions = [i for i,p in enumerate(paths) if p.get('event') == event]
    if len(positions) != 1 or (require_latest and positions[0] != len(paths)-1):
        return []
    current = paths[positions[0]]
    if current.get('experience_ref') != experience_ref or not any(k in current for k in
            ('historical_pressure_context_analytic_only','situated_coactivation_analytic_only')):
        return []
    # Cheap necessary-condition filter: do not read all source histories on
    # a new or isolated course. This is a sample boundary, not forgetting.
    candidates = [p for p in paths[max(0, positions[0]-63):positions[0]]
                  if p.get('own_action') == current.get('own_action') and any(
                      isinstance(p.get(k),dict) and p[k].get('location') == location
                      for k in ('historical_pressure_context_analytic_only','situated_coactivation_analytic_only'))]
    if len(candidates) < 3:
        return []
    # Count ambiguous event identities across retained history. Candidate read
    # remains bounded; indexes below are ordinary in-memory read helpers.
    counts = Counter(p.get('event') for p in paths)
    by_origin = {}
    for ep in actor.get('lived_genesis_episodes', []):
        if ep.get('actor') == actor['id'] and type(ep.get('event_ref')) is str:
            by_origin.setdefault(ep['event_ref'], []).append(ep)
    origin_clocks = {}
    for ref, eps in by_origin.items():
        if len(eps) != 1 or counts[ref] != 1 or type(eps[0].get('clock')) is not int:
            continue
        origin_clocks[ref] = eps[0]['clock']
    # Exact origin receipt validation is lazy and only requested for a form
    # participating in the small candidate sample.
    standing = historical_form_standing_reader(actor)
    origin_standing = {}
    def form_stands(f):
        for ref in f['origin']:
            if ref not in origin_standing:
                ep = by_origin[ref][0]
                r = _lived_receipt(actor, ref, ep.get('experience_ref'))
                origin_standing[ref] = bool(r and r[1] == ep)
            if not origin_standing[ref]:
                return False
        return standing(f)
    now = _receipt(actor, current, form_stands, origin_clocks)
    if not now or now['clock'] != clock or now['location'] != location:
        return []
    rows = [now]
    for p in candidates:
        if counts[p.get('event')] != 1 or p.get('own_action') != now['operation']:
            continue
        # Avoid full owner qualification for evidently unrelated scopes.
        raw = p.get('historical_pressure_context_analytic_only') or p.get('situated_coactivation_analytic_only')
        if not isinstance(raw, dict) or raw.get('location') != now['location']:
            continue
        q = _receipt(actor, p, form_stands, origin_clocks)
        if q and q['clock'] < now['clock']:
            rows.append(q)
    # Preserve original exact-company hypotheses and their identities.
    local=[q for q in rows if q['perceived_company']==now['perceived_company']]
    out = recurrent_context(local, actor['id'], event, now['clock'])
    from .relational_metabolism import DIRECT_RECURRENT_OPERATIONS
    if now['operation'] in DIRECT_RECURRENT_OPERATIONS and any(
            q.get('situated_role')=='DIRECT_CURRENT' for s in now['sources']
            for q in s['configuration'] if isinstance(q,dict)):
        out += recurrence_across_perceived_company(rows,actor['id'],event,now['clock'])
    # Refuse whole over-budget hypotheses, never cut receipt ancestry or
    # silently truncate a configuration. No additional provider call.
    kept = []
    for hypothesis in out:
        if len(canonical(kept+[hypothesis]).encode('utf-8')) <= 24576:
            kept.append(hypothesis)
    return kept


def recurrent_formation_sources(owner,event,experience_ref,*,hypotheses=None):
    """Optional further acquisition from genuinely repeated mediation.

    Keep a compact identity of the existing recurrence result, not another
    history store. Only a received, performed local course qualifies.
    An observation does not force any particular new meaning or formation.
    """
    from .historical_formation import _receiving_exercise
    actor=owner if isinstance(owner,dict) else {**vars(owner),'id':owner.actor}
    ep=_receiving_exercise(actor,event,experience_ref)
    from .relational_metabolism import DIRECT_RECURRENT_OPERATIONS
    if (not ep or ep.get('actor_felt_attempt') not in ({'SING','REST'}|DIRECT_RECURRENT_OPERATIONS)
            or ep.get('selected_project_refs') or ep.get('selected_addressed_party_ref')
            or type(ep.get('clock')) is not int):return []
    op=ep['actor_felt_attempt'];clock=ep['clock']
    if ep.get('selected_practical_option_ref')!=stable_id('practical_option',
            {'actor':actor['id'],'clock':clock-1,'action':op,'project_ref':None}):return []
    paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==event
           and p.get('experience_ref')==experience_ref]
    signs=[q['cue_ref'] for q in ep.get('personally_perceived_sign_sources',[])
           if q.get('source_actor')==actor['id'] and q.get('kind')=='performed_'+op.lower()]
    if (len(paths)!=1 or len(signs)!=1 or signs[0] not in paths[0].get('received_cue_refs',[])
            or paths[0].get('practical_option_ref')!=ep['selected_practical_option_ref']):return []
    if hypotheses is None:
        hypotheses=_recurrence_at_receipt(actor,event,experience_ref,clock,ep['location'])
    result=[]
    for q in hypotheses:
        current=q.get('current_receipt',{})
        if (q.get('current_matches') is not True or current.get('episode_ref')!=ep['id']
                or current.get('episode_digest')!=digest(ep)
                or current.get('event_ref')!=event or q.get('operation')!=op
                or q.get('location')!=ep['location'] or q.get('as_of_clock')!=clock):continue
        # Preserve the old mediated route. A new, independent route uses
        # exact operative direct-current evidence in early bodily activity;
        # generic co-presence of forms still cannot constitute acquisition.
        configurations=[x for source in q['recurring_configuration'] if source['family']=='COACTIVATION'
                        for x in source['configuration']]
        mediated=any(x.get('situated_role')=='MEDIATED' for x in configurations)
        direct=any(x.get('situated_role')=='DIRECT_CURRENT' for x in configurations)
        if (not (mediated or direct and op in DIRECT_RECURRENT_OPERATIONS)
                or any('form_ref' in x and not x.get('meaning_digest') for x in configurations)):continue
        if op in DIRECT_RECURRENT_OPERATIONS and not direct:continue
        support=q['prior_support']
        if len(support)<3:continue
        b={'actor':actor['id'],'event_ref':event,'experience_ref':experience_ref,'clock':clock,
           'location':ep['location'],'receiving_operation':op,'current_sign_ref':signs[0],
           'current_episode_ref':ep['id'],'current_episode_digest':digest(ep),
           'prior_episode_refs':[v['episode_ref'] for v in support],
           'prior_event_refs':[v['event_ref'] for v in support],
           'configuration_digest':digest(q['recurring_configuration']),
           'recurrence_hypothesis_digest':digest(q),
           'sampled_prior_support_count':q['sampled_prior_support_count'],
           **({'company_variation':copy(q['company_variation'])} if 'company_variation' in q else {}),
           **({'configuration_kind':'EXACT_OPERATIVE_DIRECT_CURRENT_RECURRENCE'}
              if direct else {}),
           'no_automatic_formation_or_new_means':True}
        result.append({'id':stable_id('recurrent_formation_source',b),**b})
    return result


RECURRENT_INHABITED_MODE='INHABITED_RECEIVED_COMPANY_FIELD'


def recurrent_inhabited_context(owner,claim,*,hypotheses=None):
    """Exact received ordinary contexts, not an inferred personality gravity.

    The optional acquired solicitation does not require another enactment
    of the original operation. It neither retains the whole old event nor
    generalizes to a new site or an unreceived company field.
    """
    if (not isinstance(claim,dict) or not all(isinstance(claim.get(k),str) and claim[k]
            for k in ('event_ref','experience_ref','location','id')) or type(claim.get('clock')) is not int):return None
    actor=owner if isinstance(owner,dict) else {**vars(owner),'id':owner.actor}
    if hypotheses is None:
        hypotheses=_recurrence_at_receipt(actor,claim['event_ref'],claim['experience_ref'],
                                          claim['clock'],claim['location'])
    rows=[q for q in hypotheses if q.get('current_matches') is True
          and digest(q)==claim.get('recurrence_hypothesis_digest')]
    if len(rows)!=1:return None
    q=rows[0]
    fields=q.get('company_variation',{}).get('company_fields',[q.get('perceived_company')])
    if (not isinstance(fields,list) or not 1<=len(fields)<=2
            or any(not isinstance(v,list) or any(not isinstance(x,str) or not x or x==actor['id'] for x in v)
                   or v!=sorted(set(v)) for v in fields)
            or len({tuple(v) for v in fields})!=len(fields)):return None
    return {'kind':RECURRENT_INHABITED_MODE,'location':claim['location'],
            'company_fields':sorted(copy(fields)),'recurrence_source_ref':claim['id'],
            'not_objective_solitude_conscious_recall_or_automatic_action':True}


def inhabited_recurrent_context(form,access):
    """Current accessible company is not a claim about unperceived Others."""
    f=form.get('historical_formation') or {}
    b=f.get('recurrent_recruitment_context')
    if not isinstance(b,dict) or b.get('kind')!=RECURRENT_INHABITED_MODE or b.get('location')!=access.location:return False
    company=sorted({q['source_actor'] for q in access.cues if q.get('kind')=='coactor_present'
                    and isinstance(q.get('source_actor'),str) and q['source_actor']!=access.actor})
    return company in b.get('company_fields',[])


def recurrent_formation_standing(owner,formation,form=None):
    claim=formation.get('recurrent_configuration_basis')
    contextual=formation.get('recurrent_recruitment_context')
    if claim is None:return 'recurrent_recruitment_context' not in formation
    if not isinstance(claim,dict):return False
    if claim.get('configuration_kind')=='EXACT_OPERATIVE_DIRECT_CURRENT_RECURRENCE':
        op=claim.get('receiving_operation')
        if (not isinstance(form,dict) or form.get('kind')!='TENSION'
                or not form.get('tendencies') or set(form.get('enables',[]))!={op}
                or any(t.get('action')!=op for t in form['tendencies'])
                or form.get('scope')!={'locations':[claim.get('location')]}
                or formation.get('qualified_operations')!=[op]
                or formation.get('retained_prior_episode_dependency') is not True
                or formation.get('retained_current_receipt_dependency') is not True
                or [q.get('ref') for q in formation.get('prior_episodes',[])]!=claim.get('prior_episode_refs')
                or [q.get('ref') for q in formation.get('received_signs',[])]!=[claim.get('current_sign_ref')]
                or formation.get('source_form_refs') or formation.get('activity_refs')
                or formation.get('new_undertaking_ref')):return False
        from .historical_formation import terms as cue_terms
        terms=set().union(*(cue_terms(q) for q in formation['received_signs']))
        if (any(not isinstance(v,str) or v.casefold() not in terms for v in form.get('cues',[]))
                or any(any(not isinstance(v,str) or v.casefold() not in terms for v in t.get('cue_terms',[]))
                       for t in form['tendencies'])):return False
    if 'recurrent_recruitment_context' in formation:
        if not isinstance(contextual,dict) or contextual.get('kind')!=RECURRENT_INHABITED_MODE:return False
        if (not isinstance(form,dict) or form.get('scope')!={'locations':[claim.get('location')]}
                or formation.get('retained_prior_episode_dependency') is not True
                or formation.get('retained_current_receipt_dependency') is not True
                or not all(isinstance(claim.get(k),str) and claim[k] for k in ('event_ref','experience_ref','location'))
                or type(claim.get('clock')) is not int):return False
        actor=owner if isinstance(owner,dict) else {**vars(owner),'id':owner.actor}
        hypotheses=_recurrence_at_receipt(actor,claim['event_ref'],claim['experience_ref'],claim['clock'],claim['location'])
        return (recurrent_inhabited_context(owner,claim,hypotheses=hypotheses)==contextual
                and claim in recurrent_formation_sources(owner,formation.get('event'),formation.get('experience_ref'),
                                                           hypotheses=hypotheses))
    return claim in recurrent_formation_sources(owner,formation.get('event'),formation.get('experience_ref'))


def _symbolic_target_family(formation):
    if isinstance(formation.get('recurrent_configuration_basis'),dict):return 'RECURRENT_CONFIGURATION'
    b=formation.get('work_care_basis')
    if isinstance(b,dict) and 'recurrent_work_care_courses' in b:return 'RECURRENT_WORK_CARE'
    if isinstance(formation.get('aggregate_practice_basis'),dict):return 'AGGREGATE_PRACTICE'
    if isinstance(formation.get('symbolic_participation_basis'),dict):return 'SYMBOLIC_PARTICIPATION'
    return None


def _other_symbolic_target(actor,formation,site,before):
    """Retain particular local historical constituents, not a generic label.

    Source standing is checked separately by the incumbent form reader.
    Objective work settlements, pool administration and unrendered episodes
    must not become the actor's purported symbolic knowledge.
    """
    family=_symbolic_target_family(formation)
    if family=='RECURRENT_WORK_CARE':
        b=formation['work_care_basis'];care=b.get('care') or {}
        origin=(care.get('episode_ref'),care.get('event_ref'),care.get('experience_ref'),care.get('clock'),care.get('location'))
        episode_digest=care.get('episode_digest')
        if not isinstance(b.get('recurrent_work_care_courses'),list) or not b['recurrent_work_care_courses']:return None
        courses=[]
        for pair in b['recurrent_work_care_courses']:
            if not isinstance(pair,dict) or any(not isinstance(pair.get(k),dict) for k in ('work','care')):return None
            courses.append({k:{n:copy(pair[k].get(n)) for n in ('episode_ref','event_ref','clock','operation','target','work_outcome')}
                            for k in ('work','care')})
        relief=b.get('relief_source')
        detail={'historical_basis_ref':b['id'],'particular_courses':courses,
                **({'personally_received_alternative':{k:copy(relief.get(k)) for k in ('episode_ref','event_ref','clock','operation','unfinished_work_ref')}}
                   if relief else {}),
                'not_inferred_pay_or_objective_institutional_knowledge':True}
    elif family=='AGGREGATE_PRACTICE':
        b=formation['aggregate_practice_basis']
        # Native aggregate source carries receiving episode identity and
        # digest, not a duplicated event/clock. Obtain those from its actual
        # retained personal episode and the native formation receipt.
        receiving=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('actor')==actor['id']
            and e.get('id')==b.get('receiving_episode_ref') and digest(e)==b.get('receiving_episode_digest')]
        if len(receiving)!=1:return None
        ep=receiving[0]
        origin=(ep['id'],ep.get('event_ref'),ep.get('experience_ref'),ep.get('clock'),b.get('location'))
        episode_digest=b.get('receiving_episode_digest')
        detail={k:copy(b.get(k)) for k in ('id','practice_ref','prior_episode_ref','source_operation','receiving_operation','anchor_formed_source_ref')}
        detail['not_recalled_microepisode_or_inferred_recurring_meaning']=True
    elif family=='SYMBOLIC_PARTICIPATION':
        b=formation['symbolic_participation_basis']
        origin=(b.get('current_episode_ref'),b.get('event_ref'),b.get('experience_ref'),b.get('clock'),b.get('location'))
        episode_digest=b.get('current_episode_digest')
        # Preserve this generation's actual acquisition, not an invented
        # recollection of its remote ancestors or a recursively copied packet.
        detail={k:copy(b.get(k)) for k in ('id','mediator_ref','target_ref','source_episode_ref',
                'source_operation','receiving_operation')}
        if b.get('cross_setting_arrival'):
            detail['arrival_episode_ref']=b['cross_setting_arrival']['arrival_receipt']['episode_ref']
        detail['not_inferred_assent_causality_or_remote_ancestral_knowledge']=True
    else:return None
    ep_id,event,ex,clock,location=origin
    if (not isinstance(ep_id,str) or not isinstance(event,str) or not isinstance(ex,str)
            or type(clock) is not int or clock>=before or location!=site
            or formation.get('event')!=event or formation.get('experience_ref')!=ex):return None
    eps=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('actor')==actor['id']
         and e.get('id')==ep_id and e.get('event_ref')==event and e.get('experience_ref')==ex
         and e.get('clock')==clock and e.get('location')==site]
    if len(eps)!=1 or digest(eps[0])!=episode_digest:return None
    return eps[0],{'target_formation_kind':family,'historical_constituents':detail}


def symbolic_recognition_sources(owner,event,experience_ref,words,sign_ref,*,limit=4,only_targets=None):
    """Actual addressed words and earlier acquired recurrent organizations.

    This is a semantic opportunity, not a resemblance metric, doctrine
    classifier, automatic identification or a claim about another mind.
    Reuse the existing addressed receipt, recurrence and form owners.
    """
    from .historical_private_self import _addressed_expression_standing
    from .historical_formation import historical_form_standing_reader
    actor=owner if isinstance(owner,dict) else {**vars(owner),'id':owner.actor}
    if not isinstance(words,str) or not words.strip() or len(words)>500:return []
    paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==event
           and p.get('experience_ref')==experience_ref]
    if len(paths)!=1:return []
    path=paths[0]
    addresses=[q for q in path.get('addressed_self_expression_analytic_only',[])
               if q.get('kind')=='RECEIVED_ADDRESS_FROM_OTHER' and q.get('sign_ref')==sign_ref
               and q.get('words_digest')==digest(words)
               and _addressed_expression_standing(actor,path,q)]
    if len(addresses)!=1:return []
    address=addresses[0];clock=address['clock'];site=address['location']
    if not isinstance(clock,int):return []
    episodes=actor.get('lived_genesis_episodes',[])
    # Only powers already constituted before this encounter qualify.
    # The full native earlier recurrence is retained as historical material,
    # not flattened to an approach/withhold score.
    targets=[]
    stands=historical_form_standing_reader(actor)
    for ref,f in sorted(actor.get('forms',{}).items()):
        if only_targets is not None and ref not in only_targets:continue
        formation=f.get('historical_formation') or {}
        family=_symbolic_target_family(formation)
        if family is None or f.get('id')!=ref or (only_targets is None and f.get('lifecycle','ACTIVE')=='ENDED'):continue
        if family!='RECURRENT_CONFIGURATION':
            qualified=_other_symbolic_target(actor,formation,site,clock)
            if not qualified:continue
            ep,detail=qualified
            if f.get('origin')!=[ep['event_ref']] or not stands(f):continue
            semantic={k:copy(f.get(k)) for k in ('kind','content','object','cues','enables','tendencies')}
            targets.append({'form_ref':ref,'form_meaning_digest':digest(semantic),
                'personal_meaning':semantic,'formation_digest':digest(formation),
                'origin_episode_ref':ep['id'],'origin_event_ref':ep['event_ref'],
                'origin_clock':ep['clock'],**detail})
            continue
        b=formation.get('recurrent_configuration_basis')
        if (not isinstance(b,dict) or b.get('location')!=site or type(b.get('clock')) is not int
                or b['clock']>=clock or f.get('id')!=ref
                or f.get('origin')!=[b.get('event_ref')]
                or formation.get('event')!=b.get('event_ref')
                or formation.get('experience_ref')!=b.get('experience_ref')
                or (only_targets is None and f.get('lifecycle','ACTIVE')=='ENDED')):continue
        ep=[e for e in episodes if e.get('actor')==actor['id'] and e.get('id')==b.get('current_episode_ref')
            and e.get('event_ref')==b['event_ref'] and e.get('experience_ref')==b['experience_ref']
            and e.get('clock')==b['clock']]
        if len(ep)!=1 or not stands(f):continue
        hypotheses=_recurrence_at_receipt(actor,b['event_ref'],b['experience_ref'],b['clock'],site)
        exact=[q for q in hypotheses if digest(q)==b.get('recurrence_hypothesis_digest')]
        if len(exact)!=1:continue
        # Semantic content and tendencies constitute the power. Current
        # scope/lifecycle are not substituted for its historical substance.
        semantic={k:copy(f.get(k)) for k in ('kind','content','object','cues','enables','tendencies')}
        targets.append({'form_ref':ref,'form_meaning_digest':digest(semantic),
                        'personal_meaning':semantic,'formation_digest':digest(formation),
                        'origin_episode_ref':ep[0]['id'],'origin_event_ref':ep[0]['event_ref'],
                        'origin_clock':ep[0]['clock'],'recurrent_configuration':copy(exact[0]['recurring_configuration']),
                        'recurrence_hypothesis_digest':digest(exact[0])})
    # Offer a bounded genuinely plural field. A source may be inhibited or
    # not presently recruited. No ranking by perceived ideological affinity.
    targets.sort(key=lambda q:(-q['origin_clock'],q['form_ref']))
    targets=targets[:limit]
    if not targets:return []
    b={'actor':actor['id'],'event_ref':event,'experience_ref':experience_ref,'clock':clock,
       'location':site,'current_sign_ref':sign_ref,'address_ref':address['id'],
       'address_digest':digest(address),'source_actor':address['other_ref'],
       'received_words':words,'words_digest':digest(words),'targets':targets,
       'not_assent_truth_comprehension_or_automatic_formation':True}
    return [{'id':stable_id('symbolic_recognition_source',b),**b}]


def possible_symbolic_recognitions(actor,experience,event):
    if (experience.get('actor')!=actor['id'] or experience.get('status')!='OBSERVED'
            or experience.get('own_action') is not None):return []
    out=[]
    for q in experience.get('perceived_cues',[]):
        if (q.get('kind')!='performed_speak' or q.get('lexical_acquisition_route')!='VOLUNTARILY_ADDRESSED_TO_SELF'
                or q.get('utterance_grade')!='SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE'
                or q.get('utterance_text_hash')!=digest(q.get('spoken_text'))
                or q.get('clock')!=experience.get('clock') or q.get('location')!=experience.get('location')):continue
        out.extend(symbolic_recognition_sources(actor,event,experience['ref'],q.get('spoken_text'),q.get('id')))
    return out[:4]


def symbolic_recognition_standing(owner,form,formation):
    b=formation.get('symbolic_recognition_basis')
    if b is None:return True
    if (not isinstance(b,dict) or b.get('event_ref')!=formation.get('event')
            or b.get('experience_ref')!=formation.get('experience_ref')
            or b.get('id')!=stable_id('symbolic_recognition_source',{k:v for k,v in b.items() if k!='id'})
            or not isinstance(b.get('targets'),list) or not 1<=len(b['targets'])<=4
            or any(not isinstance(q,dict) or not isinstance(q.get('form_ref'),str) for q in b['targets'])):return False
    refs=formation.get('source_form_refs',[])
    targets={q['form_ref']:q for q in b['targets']}
    if (not isinstance(refs,list) or not refs or any(not isinstance(ref,str) for ref in refs)
            or not set(refs)<=targets.keys() or len(targets)!=len(b['targets'])):return False
    # Requalify exactly the selected historical ingredients. A merely
    # available alternative is not a dependency of the acquired form.
    # Later lifecycle or roster changes do not rewrite the earlier offer.
    fresh=symbolic_recognition_sources(owner,b['event_ref'],b['experience_ref'],b.get('received_words'),
                                      b.get('current_sign_ref'),only_targets=set(refs))
    if len(fresh)!=1:return False
    live=fresh[0]
    if ({k:v for k,v in live.items() if k not in ('id','targets')}!=
            {k:v for k,v in b.items() if k not in ('id','targets')}
            or {q['form_ref']:q for q in live['targets']}!={ref:targets[ref] for ref in refs}):return False
    links=formation.get('reconstitutive_source_links',[])
    if (not refs or not set(refs)<=targets.keys() or len(refs)!=len(set(refs))
            or {q.get('source_form_ref') for q in links}!=set(refs)
            or len(links)!=len(refs)
            or [q['ref'] for q in formation.get('prior_episodes',[])]!=list(dict.fromkeys(targets[ref]['origin_episode_ref'] for ref in refs))
            or [q['ref'] for q in formation.get('received_signs',[])]!=[b['current_sign_ref']]
            or form.get('kind')!='MEDIATOR' or form.get('enables')!=[] or form.get('tendencies')
            or formation.get('qualified_operations')!=[] or form.get('scope')!={'locations':[b['location']]}
            or form.get('cues')!=['speech'] or formation.get('activity_refs') or formation.get('new_undertaking_ref')
            or formation.get('retained_prior_episode_dependency') is not True
            or formation.get('retained_current_receipt_dependency') is not True):return False
    return True


def symbolic_recognition_solicited(form,access):
    """Exact renewed lexical solicitation, not generic speech or word overlap.

    Other qualified associative links may also recruit this form. Neither
    source identity nor truth is inferred from an audible articulation.
    """
    b=(form.get('historical_formation') or {}).get('symbolic_recognition_basis')
    if not isinstance(b,dict):return False
    return any(q.get('kind')=='performed_speak'
               and q.get('utterance_grade')=='SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE'
               and q.get('lexical_comprehension')=='SOURCEFREE_CAPACITY_ELIGIBLE'
               and q.get('utterance_text_hash')==b['words_digest']
               and digest(q.get('spoken_text'))==b['words_digest']
               for q in access.cues)


# The symbolic articulation supplies no new motor means. It may participate
# in the exercise of an already acquired power, and that actual exercise may
# subsequently become a historical ingredient of a different activity.
_POSITIVE_SYMBOLIC_EDGES=frozenset(('RECRUITS','SUPPORTS','ACTIVATES','REINFORCES'))
_SYMBOLIC_PARTICIPATION_EDGES=_POSITIVE_SYMBOLIC_EDGES|{'COMPETES'}


_NONVERBAL_MEDIATION_OPERATIONS={'performed_rest':'REST','performed_eat':'EAT',
    'performed_practice':'PRACTICE','performed_signal':'SIGNAL','performed_sing':'SING'}


def _symbolic_mediator_family(formation):
    """The dedicated recognition or native reconstitution of received words.

    Nomination only: the latter is a bounded historical-source route, not a
    relaxation of dedicated recognition admission or inferred understanding.
    """
    if not isinstance(formation,dict):return None
    if 'symbolic_recognition_basis' in formation:
        return 'ISSUED_SYMBOLIC_RECOGNITION' if isinstance(formation['symbolic_recognition_basis'],dict) else None
    witness=formation.get('reconstitutive_current_witness') or {}
    signs=formation.get('received_signs',[])
    if (isinstance(witness,dict) and witness.get('kind') in ('RECEIVED_OTHER_SIGN','LIVED_EPISODE')
            and isinstance(signs,list) and len(signs)==1 and isinstance(signs[0],dict)
            and isinstance(signs[0].get('kind'),str)
            and all(isinstance(signs[0].get(k),str) and signs[0][k] for k in ('source_actor','ref'))
            and formation.get('reconstitutive_source_links')
            and formation.get('retained_prior_episode_dependency') is True
            and formation.get('retained_current_receipt_dependency') is True):
        if signs[0]['kind']=='performed_speak':return 'RECEIVED_ADDRESS_RECONSTITUTION'
        if witness.get('kind')=='RECEIVED_OTHER_SIGN' and signs[0]['kind'] in _NONVERBAL_MEDIATION_OPERATIONS:
            return 'RECEIVED_NONVERBAL_RECONSTITUTION'
    return None


def _received_address_mediator_source(actor,form,before):
    """Read an exact addressed receipt of an existing generic mediator.

    Native form and relation standing are separate required readers.
    Preserve actual lexical address, current receipt and the historical
    formation, not an assertion of word meaning, assent or shared belief.
    """
    from .historical_private_self import _addressed_expression_standing
    if not isinstance(form,dict) or not isinstance(actor,dict) or type(before) is not int:return None
    f=form.get('historical_formation') or {}
    if (_symbolic_mediator_family(f)!='RECEIVED_ADDRESS_RECONSTITUTION'
            or not isinstance(actor.get('id'),str) or not actor['id']
            or f.get('actor')!=actor['id'] or form.get('origin')!=[f.get('event')]
            or not all(isinstance(f.get(k),str) and f[k] for k in ('event','experience_ref'))
            or form.get('kind')!='MEDIATOR' or form.get('enables')!=[] or form.get('tendencies')
            or f.get('qualified_operations')!=[] or f.get('activity_refs') or f.get('new_undertaking_ref')):return None
    if f['received_signs'][0]['source_actor']==actor['id']:return None
    paths=[p for p in actor.get('evidence_paths',[]) if isinstance(p,dict) and p.get('event')==f.get('event')
           and p.get('experience_ref')==f.get('experience_ref')]
    if len(paths)!=1:return None
    p=paths[0];sign=f['received_signs'][0];w=f['reconstitutive_current_witness']
    observed=None
    if w.get('kind')=='LIVED_EPISODE':
        # The incumbent genesis owner now conserves actual addressed
        # observation as its own lived episode. It is NOT a performed own act.
        # Reuse that exact reader, not a fabricated RECEIVED_OTHER_SIGN fallback.
        from .expectation_afterlife import _lived_receipt
        from .historical_formation import explicit_current_formation_standing
        lived=_lived_receipt(actor,f['event'],f['experience_ref'])
        if (not lived or lived[0]!=p or not explicit_current_formation_standing(actor,f)):return None
        ep=lived[1];prefix=w.get('witness') or {}
        if (ep.get('actor_felt_attempt') is not None or ep.get('received_relief')
                or ep.get('selection_source')!='NO_OWN_SELECTED_ATTEMPT'
                or ep.get('received_address_not_own_attempt_or_bodily_relief') is not True
                or prefix.get('episode_ref')!=ep.get('id') or prefix.get('episode_digest')!=digest(ep)
                or prefix.get('path_digest')!=digest(p)):return None
        observed=ep
    elif (w.get('path_digest')!=digest(p) or w.get('received_sign_refs')!=[sign.get('ref')]):return None
    addresses=[q for q in p.get('addressed_self_expression_analytic_only',[])
               if isinstance(q,dict) and q.get('kind')=='RECEIVED_ADDRESS_FROM_OTHER'
               and q.get('sign_ref')==sign.get('ref') and q.get('other_ref')==sign.get('source_actor')
               and type(q.get('clock')) is int and q['clock']<before
               and _addressed_expression_standing(actor,p,q)]
    if len(addresses)!=1:return None
    q=addresses[0]
    if observed is not None and (observed.get('clock')!=q['clock'] or observed.get('location')!=q['location']
            or {'receipt_ref':q['id'],'sign_ref':q['sign_ref'],'other_ref':q['other_ref'],
                'receipt_digest':digest(q)} not in observed.get('observed_address_receipts',[])):return None
    return {'kind':'RECEIVED_ADDRESS_RECONSTITUTION','event_ref':f['event'],
            'experience_ref':f['experience_ref'],'clock':q['clock'],'location':q['location'],
            'address_ref':q['id'],'address_digest':digest(q),'source_actor':q['other_ref'],
            'words_digest':q['words_digest'],
            'received_sign_ref':sign['ref'],'current_witness_digest':digest(w),
            **({'observed_episode_ref':observed['id'],'observed_episode_digest':digest(observed)} if observed is not None else {}),
            'not_assent_truth_or_actor_self_account':True}


def _received_nonverbal_mediator_source(actor,form,before):
    """An acquired mediation can originate in received embodied activity.

    The native retained received-event witness is the source; neither a
    presumed verbal proposition nor an imported motor skill is required.
    Keep care, collective settlements, and institutional effects with their
    particular owners. This route is an ordinary outward sign only.
    """
    from .reflective_regulation import _received_event_memory_witness
    from .historical_formation import explicit_current_formation_standing
    f=form.get('historical_formation') or {}
    if (_symbolic_mediator_family(f)!='RECEIVED_NONVERBAL_RECONSTITUTION'
            or f.get('actor')!=actor['id'] or form.get('origin')!=[f.get('event')]
            or form.get('kind')!='MEDIATOR' or form.get('enables')!=[] or form.get('tendencies')
            or f.get('qualified_operations')!=[] or f.get('activity_refs') or f.get('new_undertaking_ref')
            or not explicit_current_formation_standing(actor,f)):return None
    sign=f['received_signs'][0]
    if sign['source_actor']==actor['id']:return None
    receipt=_received_event_memory_witness(actor,actor['id'],{'origin':[f['event']],
        'experience':f['experience_ref']},sign['ref'])
    w=f['reconstitutive_current_witness']
    if (not receipt or receipt['sign_kind']!=sign['kind'] or receipt['source_actor']!=sign['source_actor']
            or type(receipt.get('clock')) is not int or receipt['clock']>=before
            or receipt['path_digest']!=w.get('path_digest') or w.get('received_sign_refs')!=[sign['ref']]):return None
    return {'kind':'RECEIVED_NONVERBAL_RECONSTITUTION','event_ref':f['event'],
            'experience_ref':f['experience_ref'],'clock':receipt['clock'],'location':receipt['location'],
            'source_actor':receipt['source_actor'],'received_sign_ref':sign['ref'],'sign_kind':sign['kind'],
            'received_source_witness_digest':digest(receipt),'current_witness_digest':digest(w),
            'not_assent_truth_or_actor_self_account':True}


def _world_received_nonverbal_mediation_standing(world,owner,b,occurrence):
    """One actual earlier outward sign and its independently performed act."""
    try:
        source=b['historical_mediation_source']
        if source!=_received_nonverbal_mediator_source(owner,owner['forms'][b['mediator_ref']],
                occurrence['occurrence_clock']):return False
        sign=source['received_sign_ref'];speaker=source['source_actor'];clock=source['clock']
        kind=source['sign_kind'];location=source['location']
        cues=[q for q in world['cues'] if q.get('id')==sign]
        rows=[q for q in world['public_history'] if q.get('primary_occurrence_cue_ref')==sign]
        return (len(cues)==len(rows)==1 and cues[0].get('modality') in ('auditory','visual')
                and cues[0].get('private_to') is None
                and all(cues[0].get(k)==v for k,v in {'kind':kind,'source_actor':speaker,
                    'clock':clock,'location':location}.items())
                and all(rows[0].get(k)==v for k,v in {'actor':speaker,'clock':clock,
                    'action':_NONVERBAL_MEDIATION_OPERATIONS[kind],'status':'PERFORMED'}.items()))
    except (KeyError,TypeError,ValueError,AttributeError):return False


def _world_received_address_mediation_standing(world,owner,b,occurrence):
    """Join the personally qualified address to the native lexical world owner.

    Historical identity only: not current audibility, assent, inferred intent,
    or a grant of access to the Other's own psychological account.
    """
    from .world import qualified_addressed_utterance_basis
    try:
        source=b['historical_mediation_source']
        mediator=owner['forms'][b['mediator_ref']]
        before=occurrence['occurrence_clock']
        if source!=_received_address_mediator_source(owner,mediator,before):return False
        actual=qualified_addressed_utterance_basis(world,source['source_actor'],owner['id'],
            source['received_sign_ref'],source['clock'],source['location'])
        return bool(actual and actual['utterance_text_hash']==source['words_digest'])
    except (KeyError,TypeError,ValueError,AttributeError):return False


def _ordinary_lived_symbolic_target(actor,form,site,before):
    """A native ordinary acquisition, before its later articulation.

    This is not a new developmental family. The prior power must have an
    explicit retained own lived origin and independently elected performed
    activity. Specialized target courts are never bypassed by this route.
    """
    from .historical_formation import _receiving_exercise,explicit_current_formation_standing
    f=form.get('historical_formation') or {}
    if (not isinstance(f,dict) or _symbolic_target_family(f) is not None
            or f.get('actor')!=actor['id'] or form.get('actor',actor['id'])!=actor['id']
            or form.get('kind') not in ('TENSION','PRACTICE','VALUE','CONCERN')
            or form.get('origin')!=[f.get('event')]
            or not all(isinstance(f.get(k),str) and f[k] for k in ('event','experience_ref'))
            or f.get('retained_current_receipt_dependency') is not True):return None
    witness=f.get('explicit_current_receipt_witness')
    if not isinstance(witness,dict) or witness.get('kind')!='LIVED_EPISODE':return None
    ep=_receiving_exercise(actor,f['event'],f['experience_ref'])
    if (not ep or type(ep.get('clock')) is not int or ep['clock']>=before or ep.get('location')!=site
            or ep.get('selected_project_refs')!=[] or ep.get('selected_addressed_party_ref') is not None):return None
    op=ep.get('actor_felt_attempt')
    if (op not in ('REST','EAT','PRACTICE','SIGNAL','SING','ORIENT')
            or op not in f.get('qualified_operations',[])
            or not explicit_current_formation_standing(actor,f)):return None
    signs=[q.get('cue_ref') for q in ep.get('personally_perceived_sign_sources',[])
           if q.get('kind')=='performed_'+op.lower() and q.get('source_actor')==actor['id']
           and q.get('cue_ref') in ep.get('received_sign_refs',[])
           and isinstance(q.get('cue_ref'),str)]
    if len(signs)!=1 or signs[0] not in {q.get('ref') for q in f.get('received_signs',[])}:return None
    orientation=None
    if op=='ORIENT':
        from .historical_formation import selected_orientation_receipt
        paths=[q for q in actor.get('evidence_paths',[]) if q.get('event')==f['event']
               and q.get('experience_ref')==f['experience_ref']]
        if len(paths)!=1:return None
        orientation=selected_orientation_receipt(actor,ep,paths[0],signs[0])
        if orientation is None:return None
    return {'event_ref':f['event'],'experience_ref':f['experience_ref'],'episode_ref':ep['id'],
            'episode_digest':digest(ep),'clock':ep['clock'],'location':site,'operation':op,
            'own_sign_ref':signs[0],'current_witness_digest':digest(witness),
            **({'origin_orientation':orientation} if orientation is not None else {}),
            'not_new_skill_or_remembered_explanation':True}


def _world_symbolic_orientation_standing(world,owner,event,experience,sign,binding):
    from .historical_formation import world_selected_orientation_standing
    paths=[q for q in owner.get('evidence_paths',[]) if q.get('event')==event and q.get('experience_ref')==experience]
    eps=[q for q in owner.get('lived_genesis_episodes',[]) if q.get('event_ref')==event and q.get('experience_ref')==experience]
    return (len(paths)==len(eps)==1 and world_selected_orientation_standing(world,owner,eps[0],paths[0],sign,binding))


def _world_ordinary_symbolic_target_standing(world,owner,b):
    try:
        origin=b['ordinary_lived_target_origin'];mediation=b['historical_mediation_source']
        f=owner['forms'][b['target_ref']]
        if origin!=_ordinary_lived_symbolic_target(owner,f,origin['location'],mediation['clock']):return False
        if origin['operation']=='ORIENT' and not _world_symbolic_orientation_standing(
                world,owner,origin['event_ref'],origin['experience_ref'],origin['own_sign_ref'],origin.get('origin_orientation')):return False
        rows=[q for q in world['public_history'] if q.get('primary_occurrence_cue_ref')==origin['own_sign_ref']]
        return (len(rows)==1 and (rows[0].get('actor'),rows[0].get('action'),rows[0].get('status'),
                                  rows[0].get('clock'))==(owner['id'],origin['operation'],'PERFORMED',origin['clock']))
    except (KeyError,TypeError,ValueError,AttributeError):return False


def _symbolic_edge_identity(link):
    return {k:copy(link.get(k)) for k in
            ('id','source','target','relation','contexts','origin','historically_reconstitutive_edge','evidence')}


def _symbolic_revision_identity(history):
    """The exact qualified single-setting prefix, not a new revision owner."""
    if not history:return {}
    last=history[-1]
    revision=last.get('reconstitutive_revision')
    if (not isinstance(revision,dict) or not isinstance(revision.get('id'),str)
            or not isinstance(last.get('event'),str)):return None
    return {'operative_revision_ref':revision['id'],
            'operative_revision_event_ref':last['event'],
            'operative_revision_prefix_digest':digest(history)}


def _symbolic_context_revision_identity(link, location):
    """Identity of the received local prefix of a shared historical relation.

    The common genesis remains common; a revision at a different place is
    neither a constituent of this witness nor a veto over this place.
    Mixed general/legacy-care revision histories remain outside this route.
    """
    scope=link.get('contexts',[])
    if (not isinstance(scope,list) or len(scope)<2 or len(set(scope))!=len(scope)
            or location not in scope or link.get('relational_history')):return None
    local=[q for q in link.get('contextual_revaluations',[]) if q.get('location')==location]
    if any(q.get('basis',{}).get('shared_origin_contexts')!=scope for q in local):return None
    return {'operative_context_scope':copy(scope),
            'operative_context_revision_prefix_digest':digest(local),
            **({'operative_context_revision_ref':local[-1]['id'],
                'operative_context_revision_event_ref':local[-1]['event_ref']} if local else {})}


def _historical_shared_symbolic_edge(actor, link, row, order, path_index):
    """Replay the existing native local revision court at the source cut."""
    from .historical_formation import shared_reconstitutive_revision_standing
    from .relational_metabolism import situated_relation_links
    site=row.get('location');origin=link['origin'][0]
    scope=link.get('contexts',[])
    if (not isinstance(scope,list) or len(scope)<2 or site not in scope
            or len(set(scope))!=len(scope) or link.get('relational_history')):return False
    initial=copy(link);initial.pop('contextual_revaluations',None)
    from .historical_formation import reconstitutive_link_standing
    if not reconstitutive_link_standing(actor,initial):return False
    accepted=[];predecessor=None;previous=initial['relation'];seen=set()
    for rev in link.get('contextual_revaluations',[]):
        ev=rev.get('event_ref');rank=order.get(ev)
        # An unknown chronology in this local history is not evidence that
        # the change was made after the source activity.
        if rev.get('location')==site and rank is None:return False
        if rank is None or rank>=path_index:continue
        if ev in seen:
            if rev.get('location')==site:return False
            continue
        seen.add(ev)
        if rev.get('location')!=site:continue
        if (rank<=order[origin] or not shared_reconstitutive_revision_standing(
                actor,initial,rev,previous,predecessor,order)):return False
        accepted.append(copy(rev));previous=rev['new_relation'];predecessor=rev
    projected={**initial,'contextual_revaluations':accepted}
    identity=_symbolic_context_revision_identity(projected,site)
    keys=('operative_context_scope','operative_context_revision_prefix_digest',
          'operative_context_revision_ref','operative_context_revision_event_ref')
    if identity is None or {k:row[k] for k in keys if k in row}!=identity:return False
    projected=situated_relation_links([projected],site)[0]
    return (projected.get('relation') in _SYMBOLIC_PARTICIPATION_EDGES
            and (row.get('competing_relation')=='COMPETES' if projected['relation']=='COMPETES'
                 else 'competing_relation' not in row)
            and digest(_symbolic_edge_identity(projected))==row.get('edge_digest'))


def freeze_symbolic_course_edges(constitution,situated,location):
    """Compact pre-world witness using the existing qualified graph.

    Positive routes and actual co-recruited competition qualify, including
    native qualified single-setting or shared local revision prefix. Competition
    does not recruit the target: both powers must actually reach the situated
    field. Quarantined and vetoed routes remain excluded.
    """
    from .relational_metabolism import situated_relation_links,quarantine_pairs
    active={q['id'] for q in situated['recruited']}
    forms=constitution.forms
    if not any(_symbolic_mediator_family(forms[ref].get('historical_formation') or {})
               for ref in active):return []
    links=situated_relation_links(constitution.links,location)
    partitions=quarantine_pairs(links,location)
    out=[]
    for link in links:
        source,target=link.get('source'),link.get('target')
        if (source not in active or target not in active or (source,target) in partitions
                or link.get('relation') not in _SYMBOLIC_PARTICIPATION_EDGES
                or location not in link.get('contexts',[])
                or link.get('historically_reconstitutive_edge') is not True):continue
        if link.get('contexts')==[location]:
            if link.get('contextual_revaluations'):continue
            revision=_symbolic_revision_identity(link.get('relational_history',[]))
        else:
            revision=_symbolic_context_revision_identity(link,location)
        if revision is None:continue
        competition=link['relation']=='COMPETES'
        if competition and not any(q.get('a')==source and q.get('b')==target
                and q.get('reason')=='ADMITTED_COMPETITION' for q in situated.get('disagreements',[])):continue
        f=forms[source];formation=f.get('historical_formation') or {}
        family=_symbolic_mediator_family(formation)
        if family is None or target not in formation.get('source_form_refs',[]):continue
        if family!='ISSUED_SYMBOLIC_RECOGNITION' and f.get('kind')!='MEDIATOR':continue
        row={'actor':constitution.actor,'choice_clock':constitution.clock,'location':location,
             'mediator_ref':source,'target_ref':target,'edge_ref':link['id'],
             'edge_digest':digest(_symbolic_edge_identity(link)),
             'mediator_meaning_digest':digest(f['content']),
             **({'historical_mediation_kind':family} if family!='ISSUED_SYMBOLIC_RECOGNITION' else {}),
             **({'competing_relation':'COMPETES'} if competition else {}),
             **revision,
             'not_sole_cause_or_actor_self_account':True}
        out.append({'id':stable_id('symbolic_course_edge',row),**row})
    return sorted(out,key=lambda q:q['id'])[:16]


def _historical_symbolic_edge(actor,row,path_index):
    """Reconstruct the native qualified relation as of the source exercise.

    A later valid revision need not erase a power constituted earlier.
    No present-day edge substitution or inference from a missing revision.
    """
    from .historical_formation import (reconstitutive_link_standing,
                                       project_reconstitutive_relation_revisions)
    links=[q for q in actor.get('links',[]) if q.get('id')==row.get('edge_ref')]
    if len(links)!=1:return False
    link=links[0]
    paths=actor.get('evidence_paths',[])
    order={}
    for n,p in enumerate(paths):
        ev=p.get('event')
        if ev in order:return False
        order[ev]=n
    if (link.get('source')!=row.get('mediator_ref') or link.get('target')!=row.get('target_ref')
            or len(link.get('origin',[]))!=1 or order.get(link['origin'][0],path_index)>=path_index):return False
    if 'operative_context_scope' in row:
        if any(k in row for k in ('operative_revision_ref','operative_revision_event_ref',
                                  'operative_revision_prefix_digest')):return False
        return _historical_shared_symbolic_edge(actor,link,row,order,path_index)
    if any(k in row for k in ('operative_context_revision_prefix_digest',
                              'operative_context_revision_ref','operative_context_revision_event_ref')):return False
    hist=link.get('relational_history',[])
    local=link.get('contextual_revaluations',[])
    if any(order.get(q.get('event_ref'),-1)<path_index for q in local):return False
    # Same-event revisions are admitted after the pre-world choice. Preserve
    # their future effects without reading them into the earlier exercise.
    ranks=[order.get(q.get('event'),-1) for q in hist]
    if any(rank<=order[link['origin'][0]] for rank in ranks) or ranks!=sorted(ranks):return False
    prefix=[q for q,rank in zip(hist,ranks) if rank<path_index]
    initial=copy(link)
    if hist:
        initial['relation']=hist[0].get('relation')
        initial['contexts']=hist[0].get('contexts')
    initial.pop('relational_history',None);initial.pop('contextual_revaluations',None)
    if not reconstitutive_link_standing(actor,initial):return False
    projected=initial
    if prefix:
        version=copy(initial)
        version['relational_history']=copy(prefix)
        projected=project_reconstitutive_relation_revisions(actor,version)
        if projected.get('relational_history')!=prefix:return False
    revision=_symbolic_revision_identity(prefix)
    if revision is None or {k:row[k] for k in ('operative_revision_ref','operative_revision_event_ref',
            'operative_revision_prefix_digest') if k in row}!=revision:return False
    return (projected.get('relation') in _SYMBOLIC_PARTICIPATION_EDGES
            and (row.get('competing_relation')=='COMPETES' if projected['relation']=='COMPETES'
                 else 'competing_relation' not in row)
            and projected.get('contexts')==[row.get('location')]
            and digest(_symbolic_edge_identity(projected))==row.get('edge_digest'))


def _requires_material_symbolic_world(b):
    return ('material_target_kind' in b or 'cross_setting_arrival' in b or 'receiving_care' in b
            or 'historical_mediation_source' in b or 'ordinary_lived_target_origin' in b
            or 'material_orientation_receipt' in (b.get('source_use') or {})
            or b.get('source_operation')=='ORIENT' or b.get('receiving_operation')=='ORIENT')


def symbolic_participation_scope(b):
    scope={'locations':[b.get('location')]}
    if 'receiving_care' in b:
        care=b['receiving_care']
        if not isinstance(care,dict) or not isinstance(care.get('target'),str) or not care['target']:return None
        scope['counterpart']=care['target']
    return scope


def symbolic_care_available(form,access):
    """A particular care tension may stand without its Other being here."""
    b=(form.get('historical_formation') or {}).get('symbolic_participation_basis') or {}
    care=b.get('receiving_care')
    return care is None or (isinstance(care,dict) and any(
        q.get('kind')=='coactor_present' and q.get('source_actor')==care.get('target')
        for q in access.cues))


def symbolic_participation_prior_refs(b):
    """The move is a distinct historical constituent, not a transferred power."""
    out=[b.get('source_episode_ref')]
    arrival=b.get('cross_setting_arrival')
    if arrival is not None:
        if not isinstance(arrival,dict) or not isinstance(arrival.get('arrival_receipt'),dict):return []
        out.append(arrival['arrival_receipt'].get('episode_ref'))
    return out if all(isinstance(q,str) and q for q in out) and len(set(out))==len(out) else []


def _symbolic_cross_setting_arrival(owner,arrivals,source_site,source_clock,destination,receiving_clock):
    """Reuse the native personally received public-destination owner.

    No projection from current coordinates, mere travel possibility, or
    externally imposed movement. No claim of continuous presence since arrival.
    """
    from .practical_inquiry import public_destination_arrival_standing
    if source_site==destination:return None
    eligible=[]
    for a in arrivals:
        if (not isinstance(a,dict) or type(a.get('clock')) is not int
                or a.get('location')!=destination
                or (a.get('selection') or {}).get('departure_site')!=source_site
                or not source_clock<a['clock']<receiving_clock
                or not public_destination_arrival_standing(owner,a)):continue
        eligible.append(a)
    if not eligible:return None
    return copy(max(eligible,key=lambda a:(a['clock'],a['id'])))


def symbolic_participation_sources(owner,event,experience_ref,*,expected=None,arrivals=()):
    """Earlier actual symbolic/selected-power co-exercise -> distinct local act.

    The elected target is the operative ground recorded by the incumbent
    project-free owner. The articulation was actually co-recruited via a
    qualified positive or co-recruited competing graph edge, not itself a
    newly granted motor skill. Competition is not an inferred agreement,
    cancellation, or compulsory resolution.
    The receiving activity supplies its own means and material outcome.
    """
    from .historical_formation import (_receiving_exercise,project_free_formation_source_rows,
                                      historical_form_standing)
    from .relational_metabolism import _coactivation_receipt,coactivation_form_matches_receipt
    actor=owner if isinstance(owner,dict) else {**vars(owner),'id':owner.actor}
    now=_receiving_exercise(actor,event,experience_ref)
    if (not now or type(now.get('clock')) is not int
            or now.get('actor_felt_attempt') in (None,'WAIT','SPEAK','MOVE')):return []
    clock=now['clock'];site=now['location'];op=now['actor_felt_attempt']
    care=None
    if op=='CARE':
        # Reuse the work/care owner's actual, project-selected, costly,
        # recipient-specific contribution. No claim about the recipient's
        # consent, feelings or future availability.
        from .historical_work_care import _source
        care=_source(actor,now,'CARE')
        if care is None:return []
    elif now.get('selected_project_refs')!=[] or now.get('selected_addressed_party_ref') is not None:return []
    paths=actor.get('evidence_paths',[]);forms=actor.get('forms',{})
    current=[p for p in paths if p.get('event')==event and p.get('experience_ref')==experience_ref]
    if len(current)!=1:return []
    path=current[0]
    signs=sorted({q['cue_ref'] for q in now.get('personally_perceived_sign_sources',[])
                  if q.get('kind')=='performed_'+op.lower() and q.get('source_actor')==actor['id']
                  and q.get('cue_ref') in path.get('received_cue_refs',[])})
    if (not signs or path.get('own_action')!=op
            or path.get('selected_project_refs')!=now.get('selected_project_refs')
            or path.get('practical_option_ref')!=now.get('selected_practical_option_ref')):return []
    if care:
        if signs!=[care['own_sign_ref']] or care['presence_ref'] not in path.get('received_cue_refs',[]):return []
        signs=sorted(set(signs+[care['presence_ref']]))
    part=[p for p in actor.get('participation_history',[]) if p.get('actor')==actor['id']
          and p.get('event_ref')==event and p.get('experience_ref')==experience_ref
          and p.get('own_attempted_operation')==op and p.get('own_status')=='PERFORMED']
    if len(part)!=1 or not set(signs)<=set(part[0].get('received_cue_refs',[])):return []
    receiving_orientation=None
    if op=='ORIENT':
        from .historical_formation import selected_orientation_receipt
        if len(signs)!=1:return []
        receiving_orientation=selected_orientation_receipt(actor,now,path,signs[0])
        if receiving_orientation is None:return []
    idx=next(n for n,p in enumerate(paths) if p is path)
    out=[]
    # Bounded issuance; standing of an admitted exact source is not lost
    # merely because subsequent history grows beyond the offer window.
    start=0 if expected is not None else max(0,idx-64)
    for j in range(idx-1,start-1,-1):
        p=paths[j]
        if expected is not None and p.get('event')!=expected.get('source_event_ref'):continue
        w=p.get('pre_world_operative_policy_witness_analytic_only') or {}
        use=w.get('historical_form_exercise') or {}
        target=use.get('source_form_ref')
        if target not in forms or use.get('operation')==op:continue
        receipt=_coactivation_receipt(actor,p)
        if (not receipt or receipt.get('participated') is not True
                or not isinstance(receipt.get('location'),str)
                or type(receipt.get('receipt_clock')) is not int or receipt['receipt_clock']>=clock
                or target not in receipt.get('direct_form_refs',[])):continue
        source_site=receipt['location'];arrival=None
        if source_site!=site:
            allowed_arrivals=([expected['cross_setting_arrival']] if expected and expected.get('cross_setting_arrival')
                              else arrivals)
            arrival=_symbolic_cross_setting_arrival(actor,allowed_arrivals,source_site,
                                    receipt['receipt_clock'],site,clock)
            if arrival is None or op not in ('REST','EAT','PRACTICE','SIGNAL','SING','CARE','ORIENT'):continue
        elif expected and 'cross_setting_arrival' in expected:continue
        prior=_receiving_exercise(actor,p.get('event'),p.get('experience_ref'))
        if (not prior or prior.get('clock')!=receipt['receipt_clock'] or prior.get('location')!=source_site
                or receipt.get('pre_clock')!=prior['clock']-1
                or receipt.get('not_actor_conscious_or_causal_proof') is not True
                or receipt.get('received_cue_refs')!=sorted(prior.get('received_sign_refs',[]))):continue
        for row in p.get('symbolic_course_edges_analytic_only',[]):
            if (not isinstance(row,dict) or row.get('id')!=stable_id('symbolic_course_edge',{k:v for k,v in row.items() if k!='id'})
                    or row.get('target_ref')!=target or row.get('actor')!=actor['id']
                    or row.get('choice_clock')!=receipt['pre_clock'] or row.get('location')!=source_site
                    or row.get('not_sole_cause_or_actor_self_account') is not True):continue
            ref=row.get('mediator_ref');f=forms.get(ref,{})
            formation=f.get('historical_formation') or {};mediation=_symbolic_mediator_family(formation)
            if mediation is None:continue
            if mediation=='ISSUED_SYMBOLIC_RECOGNITION':
                if 'historical_mediation_kind' in row:continue
                b=formation['symbolic_recognition_basis'];mediator_source=None
            else:
                if row.get('historical_mediation_kind')!=mediation:continue
                reader=(_received_address_mediator_source if mediation=='RECEIVED_ADDRESS_RECONSTITUTION'
                        else _received_nonverbal_mediator_source)
                mediator_source=reader(actor,f,prior['clock'])
                if mediator_source is None:continue
                b=mediator_source
            if (type(b.get('clock')) is not int or b['clock']>=prior['clock']
                    or ref==target or ref not in receipt.get('direct_form_refs',[])
                    or not coactivation_form_matches_receipt(f,ref,receipt)
                    or not coactivation_form_matches_receipt(forms[target],target,receipt)
                    or digest(f.get('content'))!=row.get('mediator_meaning_digest')):continue
            # Check historical direction before recursive source readers.
            target_basis=forms[target].get('historical_formation') or {}
            family=_symbolic_target_family(target_basis);ordinary_origin=None
            if family is None and mediator_source is not None:
                # The generic received-address route may recruit an ordinary
                # native power without installing a recurrence classification.
                ordinary_origin=_ordinary_lived_symbolic_target(actor,forms[target],source_site,b['clock'])
                if ordinary_origin is None or op not in ('REST','EAT','PRACTICE','SIGNAL','SING','CARE','ORIENT'):continue
            elif family=='RECURRENT_CONFIGURATION':
                rb=target_basis.get('recurrent_configuration_basis') or {}
                if type(rb.get('clock')) is not int or rb['clock']>=b['clock']:continue
            else:
                if family not in ('RECURRENT_WORK_CARE','AGGREGATE_PRACTICE','SYMBOLIC_PARTICIPATION'):continue
                earlier=_other_symbolic_target(actor,target_basis,source_site,b['clock'])
                if not earlier:continue
                # Work and care themselves retain their project/Other
                # owners; initial expanded route uses elected relief only.
                if family=='RECURRENT_WORK_CARE' and (use.get('operation')!='DRAW_WAGE_RELIEF'
                        or 'relief_source' not in target_basis['work_care_basis']):continue
                # Do not infer new institutional or interpersonal effects
                # from symbolic participation. Bounded independent receipt.
                if op not in ('REST','EAT','PRACTICE','SIGNAL','SING','CARE','ORIENT'):continue
            if not historical_form_standing(actor,f) or not _historical_symbolic_edge(actor,row,j):continue
            uses=project_free_formation_source_rows(actor,forms[target],source_site,clock,[prior['id']],allow_material_orientation=True)
            if len(uses)!=1:continue
            fields={'actor':actor['id'],'event_ref':event,'experience_ref':experience_ref,
                    'clock':clock,'location':site,'receiving_operation':op,'current_sign_refs':signs,
                    'current_episode_ref':now['id'],'current_episode_digest':digest(now),
                    'current_path_digest':digest(path),'current_participation_digest':digest(part[0]),
                    'mediator_ref':ref,'target_ref':target,
                    'mediator_formation_digest':digest(f['historical_formation']),
                    'mediator_meaning':f['content'],'target_meaning':forms[target]['content'],
                    'source_event_ref':p['event'],'source_episode_ref':prior['id'],
                    'source_operation':prior['actor_felt_attempt'],'source_use':uses[0],
                    'source_coactivation_digest':digest(receipt),'edge':copy(row),
                    **({'historical_mediation_source':mediator_source} if mediator_source is not None else {}),
                    **({'receiving_care':copy(care),'not_new_care_project_or_recipient_assent':True} if care else {}),
                    **({'cross_setting_arrival':arrival,'source_location':source_site,
                        'not_portable_means_or_current_access':True} if arrival is not None else {}),
                    **({'ordinary_lived_target_origin':ordinary_origin} if ordinary_origin is not None else {}),
                    **({'receiving_orientation':receiving_orientation} if receiving_orientation is not None else {}),
                    **({'material_target_kind':family,
                        'not_objective_entitlement_or_transferred_resource':True}
                       if family is not None and family!='RECURRENT_CONFIGURATION' else {}),
                    'not_transferred_skill_assent_or_sole_cause':True}
            candidate={'id':stable_id('symbolic_participation_source',fields),**fields}
            if expected is None or candidate==expected:out.append(candidate)
            if expected is None and len(out)>=4:return out
    return out


def possible_symbolic_participations(actor,experience,event,*,arrivals=()):
    if (experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True):return []
    if not any(_symbolic_mediator_family(f.get('historical_formation') or {}) is not None
               for f in actor.get('forms',{}).values()):return []
    return symbolic_participation_sources(actor,event,experience['ref'],arrivals=arrivals)


def world_material_symbolic_participation_standing(world,owner,b):
    """Join actual source and receiving occurrences without exposing accounts.

    Native historical source standing is additional to this objective
    check. A relief-related target requires a new actual selected draw;
    the original receipt that constituted that target is not sufficient.
    """
    from .historical_formation import qualified_exercised_occurrence
    from .labor_dependency import qualified_elected_relief_transfer
    try:
        family=b.get('material_target_kind')
        if family not in ('RECURRENT_WORK_CARE','AGGREGATE_PRACTICE','SYMBOLIC_PARTICIPATION') and not (
                family is None and (b.get('cross_setting_arrival') or b.get('receiving_care')
                                    or b.get('historical_mediation_source')
                                    or 'material_orientation_receipt' in (b.get('source_use') or {})
                                    or b.get('source_operation')=='ORIENT' or b.get('receiving_operation')=='ORIENT')):return False
        use=b['source_use'];aid=owner['id']
        occurrence=qualified_exercised_occurrence(world,owner,use)
        if not occurrence or use['source_form_ref']!=b['target_ref']:return False
        if use['operation']=='ORIENT':
            binding={k:use[k] for k in ('material_orientation_receipt','ambient_orientation_feature_ref',
                                        'ambient_orientation_access_ref') if k in use}
            if not _world_symbolic_orientation_standing(world,owner,use['event_ref'],use['experience_ref'],
                    occurrence['own_sign_ref'],binding):return False
        if family=='RECURRENT_WORK_CARE':
            if use['operation']!='DRAW_WAGE_RELIEF' or not qualified_elected_relief_transfer(
                world,aid,use['location'],occurrence['occurrence_clock'],occurrence['own_sign_ref']):return False
        if occurrence['occurrence_clock']>=b['clock']:return False
        if 'historical_mediation_source' in b:
            kind=b['historical_mediation_source'].get('kind')
            if kind=='RECEIVED_ADDRESS_RECONSTITUTION':reader=_world_received_address_mediation_standing
            elif kind=='RECEIVED_NONVERBAL_RECONSTITUTION':reader=_world_received_nonverbal_mediation_standing
            else:return False
            if not reader(world,owner,b,occurrence):return False
        if 'ordinary_lived_target_origin' in b and (family is not None or not _world_ordinary_symbolic_target_standing(world,owner,b)):return False
        arrival=b.get('cross_setting_arrival')
        if use['location']!=b['location']:
            from .practical_inquiry import personally_lived_public_destination_arrivals
            if (not arrival or b.get('source_location')!=use['location']
                    or (arrival.get('selection') or {}).get('departure_site')!=use['location']
                    or arrival not in personally_lived_public_destination_arrivals(world,owner,b['location'],
                        after_clock=occurrence['occurrence_clock'],before_clock=b['clock'])):return False
        elif arrival is not None:return False
        signs=b['current_sign_refs']
        care=b.get('receiving_care')
        if not isinstance(signs,list):return False
        if care:
            if (b['receiving_operation']!='CARE' or care['clock']!=b['clock'] or care['location']!=b['location']
                    or signs!=sorted({care['own_sign_ref'],care['presence_ref']})):return False
            primary=care['own_sign_ref']
        else:
            if len(signs)!=1:return False
            primary=signs[0]
        if b['receiving_operation']=='ORIENT' and not _world_symbolic_orientation_standing(world,owner,
                b['event_ref'],b['experience_ref'],primary,b.get('receiving_orientation')):return False
        rows=[e for e in world['public_history'] if e.get('primary_occurrence_cue_ref')==primary]
        return (len(rows)==1 and (rows[0].get('actor'),rows[0].get('action'),rows[0].get('status'),
                                 rows[0].get('clock'))==(aid,b['receiving_operation'],'PERFORMED',b['clock'])
                and (not care or (rows[0].get('target')==care['target'] and rows[0].get('outcome')=='CARE_GIVEN')))
    except (KeyError,TypeError,ValueError,AttributeError):return False


def qualified_material_symbolic_participation_refs(world,actor):
    out=set()
    for f in actor.get('forms',{}).values():
        b=(f.get('historical_formation') or {}).get('symbolic_participation_basis') or {}
        if _requires_material_symbolic_world(b) and world_material_symbolic_participation_standing(world,actor,b):
            out.add(b['id'])
    return sorted(out)


def symbolic_participation_standing(owner,form,formation):
    b=formation.get('symbolic_participation_basis')
    if b is None:return True
    if (not isinstance(b,dict) or b.get('event_ref')!=formation.get('event')
            or b.get('experience_ref')!=formation.get('experience_ref')
            or formation.get('source_form_refs')!=[b.get('mediator_ref'),b.get('target_ref')]
            or not symbolic_participation_prior_refs(b)
            or [q.get('ref') for q in formation.get('prior_episodes',[])]!=symbolic_participation_prior_refs(b)
            or [q.get('ref') for q in formation.get('received_signs',[])]!=b.get('current_sign_refs')
            or formation.get('qualified_operations')!=[b.get('receiving_operation')]
            or form.get('kind')!='TENSION' or form.get('scope')!=symbolic_participation_scope(b)
            or (b.get('receiving_care') is not None and form.get('enables')!=[])
            or formation.get('retained_prior_episode_dependency') is not True
            or formation.get('retained_current_receipt_dependency') is not True
            or formation.get('activity_refs') or formation.get('new_undertaking_ref')):return False
    if _requires_material_symbolic_world(b):
        refs=owner.get('qualified_material_symbolic_participation_refs') if isinstance(owner,dict) else getattr(
            owner,'qualified_material_symbolic_participation_refs',None)
        if refs is not None and b.get('id') not in refs:return False
    op=b.get('receiving_operation');tendencies=form.get('tendencies',[])
    enables=form.get('enables',[])
    if (not isinstance(op,str) or not isinstance(tendencies,list) or not tendencies
            or any(not isinstance(t,dict) or t.get('action')!=op for t in tendencies)
            or not isinstance(enables,list) or any(a!=op for a in enables)):return False
    current=[p for p in _history_paths(owner) if p.get('event')==b['event_ref']
             and p.get('experience_ref')==b['experience_ref']]
    if len(current)!=1:return False
    terms={v.casefold() for q in current[0].get('lived_affect_signs_analytic_only',[])
           if q.get('ref') in b['current_sign_refs'] for v in [q.get('kind'),*q.get('tags',[])]
           if isinstance(v,str)}
    cues=form.get('cues',[])
    if (not cues or any(not isinstance(v,str) or v.casefold() not in terms for v in cues)
            or any(any(not isinstance(v,str) or v.casefold() not in terms for v in t.get('cue_terms',[]))
                   for t in tendencies)):return False
    return symbolic_participation_sources(owner,b['event_ref'],b['experience_ref'],expected=b)==[b]


def _history_paths(owner):
    return owner.get('evidence_paths',[]) if isinstance(owner,dict) else owner.evidence_paths
