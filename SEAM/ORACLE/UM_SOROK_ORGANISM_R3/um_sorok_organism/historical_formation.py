"""H01-M1: candidate-specific fictional formation in the incumbent form owner.

This is a qualification operation, not a second psyche, model or event store.
A model constructs meanings; only actual actor-local ancestry can anchor their
operative discriminants and means. A receipt does not verify the truth of a
personal interpretation or establish an empirical developmental law.
"""
from .types import copy, GRADE, stable_id
from .practical_difference import validate_expected_difference
from math import isfinite
from .historical_symbolic_means import performed_episode, qualify_symbolic_means
from .relational_metabolism import RELATIONS, link_ref


class InvalidHistoricalFormation(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise InvalidHistoricalFormation('H01_FORMATION_' + reason)


def refs(value, limit=16):
    require(type(value) is list and len(value) <= limit and
            all(type(v) is str and v for v in value) and
            len(value) == len(set(value)), 'INVALID_REFS')
    return value


def terms(cue):
    return {v.casefold() for v in [cue.get('kind'), *cue.get('tags', [])]
            if type(v) is str and v}


def qualify_formation(actor, experience, event_ref, candidate, form):
    """Return exact derived basis and explicitly proposed native source links."""
    basis = candidate.get('formation_basis')
    require(type(basis) is dict and set(basis) == {
        'experience_ref', 'cue_refs', 'prior_episode_refs', 'source_form_refs'},
        'BASIS_REQUIRED')
    require(basis['experience_ref'] == experience.get('ref') and
            experience.get('actor') == actor['id'], 'FOREIGN_EXPERIENCE')
    cue_refs = refs(basis['cue_refs'])
    prior_refs = refs(basis['prior_episode_refs'])
    source_refs = refs(basis['source_form_refs'])
    cues = {c['id']: c for c in experience.get('perceived_cues', [])
            if type(c) is dict and type(c.get('id')) is str}
    require(bool(cue_refs) and set(cue_refs) <= cues.keys(), 'UNRECEIVED_SIGN')
    selected = [cues[k] for k in cue_refs]
    require(any(c.get('kind') not in ('coactor_present', 'material_object_present',
                'public_notice_visible', 'visitor_vocal_partner') for c in selected),
            'MERE_PRESENCE_NOT_FORMATION')
    # The current receipt is issued by runtime before development. A model
    # cannot name another actor's event or mint a replacement experience.
    current = [p for p in actor.get('evidence_paths', [])
               if p.get('event') == event_ref and p.get('experience_ref') == experience['ref']]
    require(len(current) == 1 and set(cue_refs) <= set(current[0].get('received_cue_refs', [])),
            'CURRENT_RECEIPT_MISMATCH')
    episodes = {e['id']: e for e in actor.get('lived_genesis_episodes', [])
                if e.get('actor') == actor['id'] and e.get('event_ref') != event_ref
                and e.get('clock', -1) <= experience['clock']}
    require(set(prior_refs) <= episodes.keys(), 'UNKNOWN_PRIOR_EPISODE')
    prior = [episodes[k] for k in prior_refs]
    for e in prior:
        paths = [p for p in actor.get('evidence_paths', []) if
                 p.get('event') == e['event_ref'] and p.get('experience_ref') == e['experience_ref']]
        require(len(paths) == 1 and e['id'] == stable_id('personally_lived_genesis_episode',
                {'actor':actor['id'],'event':e['event_ref'],'experience':e['experience_ref']}) and
                set(e.get('received_sign_refs', [])) <= set(paths[0].get('received_cue_refs', [])) and
                (not e.get('actor_felt_attempt') or paths[0].get('own_action') == e['actor_felt_attempt']),
                'PRIOR_RECEIPT_MISMATCH')
    available_terms = set().union(*(terms(c) for c in selected))
    locations = {experience.get('location')}
    counterparts = {c.get('source_actor') for c in selected}
    operations = set()
    if (experience.get('participated') is True and experience.get('status') == 'PERFORMED'
            and experience.get('own_action') and
            (experience.get('felt_enactment') or {}).get('attempted_operation') == experience['own_action']):
        operations.add(experience['own_action'])
    for e in prior:
        available_terms.update(t.casefold() for t in e.get('received_sign_tags', []) if type(t) is str)
        locations.add(e.get('location'))
        counterparts.update(s.get('source_actor') for s in e.get('personally_perceived_sign_sources', []))
        if e.get('actor_felt_attempt') and performed_episode(actor,e):
            operations.add(e['actor_felt_attempt'])
    previous_events = {e['event_ref'] for e in prior}
    source_forms = actor['forms']
    require(set(source_refs) <= source_forms.keys(), 'UNKNOWN_SOURCE_FORM')
    method_uses=[]
    for fid in source_refs:
        f = source_forms[fid]
        from .bounded_adult_history import adult_basis_available
        require(adult_basis_available(actor,f.get('adult_historical_basis')),
                'SEVERED_ADULT_HISTORICAL_FORM')
        method_use=None
        if f.get('routine_reorganization_basis'):
            # Explicitly recruiting a historically learned method as a source
            # for another organization needs its *actual* earlier exercise,
            # not just the method's words or a matching sign.
            from .historical_routine_reorganization import exercised_method_source_rows
            uses=exercised_method_source_rows(actor,f,experience['location'],experience['clock'],prior_refs)
            require(bool(uses),'UNEXERCISED_REGULATORY_METHOD_SOURCE')
            method_use=uses[0];method_uses.append(method_use)
        origins = set(f.get('origin', []))
        # A pre-world recruited adult form may constitute a selected project
        # whose actual result supplies a different sign. This is a source
        # path, not inferred recollection of a hypothetical childhood event.
        pre_event_adult_link = (bool(f.get('adult_historical_basis')) and
            fid in current[0].get('pre_event_adult_historical_recruitment_analytic_only',[]) and
            experience.get('status')=='PERFORMED' and
            current[0].get('purpose_status')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE' and
            any(l.get('source')==fid and l.get('relation')=='RECRUITS_ACTIVITY' and
                l.get('target') in current[0].get('selected_project_refs',[]) and
                (not l.get('contexts') or experience.get('location') in l['contexts'])
                for l in actor.get('activity_links',[])))
        require(f.get('actor', actor['id']) == actor['id'] and origins and
                event_ref not in origins and
                (origins & previous_events or pre_event_adult_link or method_use is not None or
                 {t.casefold() for t in f.get('cues', [])} & available_terms),
                'UNRELATED_SOURCE_FORM')
        # A prior dormant form can contribute historical vocabulary, not
        # automatically become a presently active means or a world right.
        available_terms.update(t.casefold() for t in f.get('cues', []))
        if f.get('lifecycle', 'ACTIVE') == 'ACTIVE':
            operations.update(f.get('enables', []))
    require(set(form) <= {'id','kind','content','object','cues','enables','scope',
            'strength','body_min','access','lifecycle','tendencies'}, 'UNSUPPORTED_FORM_FIELDS')
    content = form.get('content')
    require(type(content) is str and 0 < len(content.strip()) <= 1024, 'EMPTY_PERSONAL_MEANING')
    require(form.get('lifecycle','ACTIVE') in ('ACTIVE','DORMANT'), 'INVALID_LIFECYCLE')
    if actor['body'].get('language', 0) < .25:
        require(form.get('access','tacit') == 'tacit', 'PREVERBAL_NOT_SELF_ACCOUNT')
    triggers = {t.casefold() for t in form['cues']}
    require(bool(triggers) and triggers <= available_terms, 'UNQUALIFIED_RECRUITMENT_TERMS')
    scope = form.get('scope', {})
    require(set(scope) <= {'locations','counterpart'} and
            set(scope.get('locations', [])) <= locations and
            (scope.get('counterpart') is None or scope['counterpart'] in counterparts),
            'UNQUALIFIED_SCOPE')
    symbolic = None
    new_undertaking = candidate.get('new_undertaking') or {}
    if 'symbolic_means_basis_ref' in new_undertaking:
        try:
            symbolic = qualify_symbolic_means(actor, experience, event_ref,
                new_undertaking['symbolic_means_basis_ref'], cue_refs)
        except ValueError as exc:
            raise InvalidHistoricalFormation(str(exc)) from exc
        operations.add(symbolic['operation'])
    effects = set(form.get('enables', []))
    for tendency in form.get('tendencies', []):
        effects.add(tendency['action'])
        require({t.casefold() for t in tendency.get('cue_terms', [])} <= available_terms,
                'UNQUALIFIED_TENDENCY_TERMS')
    require(effects and effects <= operations, 'UNQUALIFIED_OPERATIVE_MEANS')
    links = candidate.get('source_links', [])
    require(type(links) is list and len(links) <= 8 and all(type(l) is dict and
            set(l) == {'source_form_ref','relation'} and
            l['source_form_ref'] in source_refs and l['relation'] in RELATIONS for l in links),
            'UNQUALIFIED_SOURCE_LINK')
    activity_refs = refs(candidate.get('activity_refs', []), 8)
    # Reconstitute recruitment of an existing undertaken activity, not a new
    # object of duty attributed by the analyst. Reuse native FORM->ACTIVITY.
    selected_projects = set(current[0].get('selected_project_refs', [])) if experience.get('own_practical_selection') else set()
    for e in prior:
        selected_projects.update(e.get('selected_project_refs') or [])
    projects = {p['id']:p for p in actor.get('projects', [])}
    require(set(activity_refs) <= selected_projects & projects.keys(), 'UNEXERCISED_ACTIVITY')
    for pid in activity_refs:
        p = projects[pid]
        require(p.get('status','active') == 'active' and set(p.get('means', [])) <= operations
                and bool(set(p.get('means', [])) & effects), 'UNQUALIFIED_ACTIVITY_MEANS')
    receipt = {'actor':actor['id'], 'event':event_ref, 'experience_ref':experience['ref'],
        'received_signs':[{'ref':c['id'],'kind':c.get('kind'),'tags':copy(c.get('tags', [])),
                           'source_actor':c.get('source_actor')} for c in selected],
        'prior_episodes':[{'ref':e['id'],'event':e['event_ref'],'experience_ref':e['experience_ref']} for e in prior],
        'source_form_refs':copy(source_refs),'activity_refs':copy(activity_refs),
        **({'regulatory_method_uses':copy(method_uses)} if method_uses else {}),
        'qualified_operations':sorted(effects),
        **({'symbolic_means_basis':copy(symbolic)} if symbolic is not None else {}),
        'grade':GRADE,'meaning_is_fallible_analytic_hypothesis':True}
    return receipt, links


def install_source_links(actor, form_id, links, receipt):
    for proposal in links:
        link = {'source':proposal['source_form_ref'],'target':form_id,
                'relation':proposal['relation'],'contexts':[],
                'origin':[receipt['event']], 'evidence':copy(receipt),'grade':GRADE}
        link['id'] = link_ref(link)
        if not any(link_ref(old) == link['id'] for old in actor['links']):
            actor['links'].append(link)
    for pid in receipt['activity_refs'] + ([receipt['new_undertaking_ref']]
            if receipt.get('new_undertaking_ref') else []):
        cross=receipt.get('cross_setting_concern_basis')
        contexts=([s['exercise']['location'] for s in cross['sources']
                   if s['exercise']['project_ref']==pid] if cross else [])
        if receipt.get('work_care_basis'):
            contexts=[receipt['work_care_basis']['care']['location']]
        link = {'source':form_id,'target':pid,'relation':'RECRUITS_ACTIVITY',
                'contexts':contexts,'origin':[receipt['event']],
                'evidence':copy(receipt),'grade':GRADE}
        if link not in actor.setdefault('activity_links', []):
            actor['activity_links'].append(link)


def qualify_new_undertaking(actor, experience, event_ref, candidate, form, receipt):
    """Constitute a new situated undertaking, not a retrospective attribution.

    Same native project/FORM->ACTIVITY owner as already exercised activities.
    One may acquire a new end without acquiring a new bodily operation or
    another person's willingness. No proposal is a material entitlement.
    """
    p = candidate.get('new_undertaking')
    require(type(p) is dict and set(p) <= {'id','object','motive','means',
            'addressed_party_ref','priority','expected_difference','symbolic_means_basis_ref'}, 'UNDERTAKING_FIELDS')
    require(form.get('lifecycle','ACTIVE') == 'ACTIVE', 'UNDERTAKING_DORMANT_FORM')
    for key in ('id','object','motive'):
        require(type(p.get(key)) is str and 0 < len(p[key].strip()) <= 512,
                'UNDERTAKING_CONTENT')
    require(not any(q['id'] == p['id'] for q in actor.get('projects', [])),
            'UNDERTAKING_DUPLICATE')
    means = refs(p.get('means'), 8)
    require(bool(means) and set(means) <= set(form.get('enables', [])),
            'UNDERTAKING_UNQUALIFIED_MEANS')
    # Unlike a possible end/trial, durable project admission needs an
    # independently selected and actually performed non-trial operation.
    chosen = experience.get('own_practical_selection') or {}
    exercised = set()
    if (experience.get('status') == 'PERFORMED' and chosen.get('status') ==
            'ACTOR_POLICY_PRACTICAL_ATTEMPT' and not chosen.get('possible_end_trial') and
            (experience.get('felt_enactment') or {}).get('attempted_operation') == experience.get('own_action')):
        exercised.add(experience['own_action'])
    for e in actor.get('lived_genesis_episodes', []):
        if e['id'] in {q['ref'] for q in receipt['prior_episodes']} and (
                e.get('selection_source') == 'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE' and
                performed_episode(actor,e) and not e.get('selected_possible_end_trial_ref')):
            exercised.add(e.get('actor_felt_attempt'))
    symbolic = receipt.get('symbolic_means_basis')
    if symbolic is not None:
        require(means == ['SPEAK'] and form.get('enables') == ['SPEAK']
                and p.get('addressed_party_ref') is None, 'SYMBOLIC_MEANS_EXACT_PUBLIC_OBJECT')
        # New composition, not a falsely attributed earlier SPEAK.
        require('SPEAK' not in exercised, 'SYMBOLIC_MEANS_NOT_PRIOR_EXERCISE')
    else:
        require(set(means) <= exercised, 'UNDERTAKING_UNEXERCISED_MEANS')
    target = p.get('addressed_party_ref')
    sources = {x['source_actor'] for x in receipt['received_signs'] if
               x['kind'] != 'coactor_present' and x['source_actor'] not in (None,actor['id'])}
    triadic = receipt.get('witnessed_relational_basis')
    if target is not None:
        require(type(target) is str and (target in sources or (triadic is not None and
                target==triadic['witness']['target_actor_ref'] and triadic.get('new_undertaking_ref')==p['id'])) and
                form.get('scope',{}).get('counterpart') == target,
                'UNDERTAKING_UNQUALIFIED_COUNTERPART')
    priority = p.get('priority',.4)
    require(type(priority) in (int,float) and isfinite(priority) and priority >= 0,
            'UNDERTAKING_PRIORITY')
    try: expected = validate_expected_difference(p.get('expected_difference'))
    except ValueError as exc: raise InvalidHistoricalFormation('H01_FORMATION_UNDERTAKING_EXPECTATION') from exc
    if expected:
        require(all(expected.get(k) in (None, actor['id'], target) for k in
                    ('affected_party_ref','beneficiary_ref')), 'UNDERTAKING_UNQUALIFIED_BEARER')
        signs = {t.casefold() for row in receipt['received_signs'] for t in row['tags']}
        require({t.casefold() for t in expected.get('sign_tags',[])} <= signs,
                'UNDERTAKING_UNQUALIFIED_EXPECTATION_SIGNS')
    # An infant's analyst-described end is a tacit orientation, not a verbal
    # commitment, adult destination or an attribution of self-knowledge.
    return {**copy(p),'means':copy(means),'priority':priority,'expected_difference':expected,
            'status':'active','contextual_only':True,'cue_terms':[],
            'origin':[event_ref],'grade':GRADE,
            **({'symbolic_means_basis':copy(symbolic),'material_object_ref':symbolic['object_ref']}
               if symbolic else {}),
            **({'witnessed_relational_basis':copy(triadic)} if triadic else {}),
            **({'collective_opening_basis':copy(receipt['collective_opening_basis'])}
               if receipt.get('collective_opening_basis') else {}),
            **({'witnessed_autonomy_basis':copy(receipt['witnessed_autonomy_basis'])}
               if receipt.get('witnessed_autonomy_basis') else {}),
            **({'resumed_care_basis':copy(receipt['resumed_care_basis'])}
               if receipt.get('resumed_care_basis') else {}),
            'historical_undertaking_basis':{'actor':actor['id'],'event':event_ref,
                'experience_ref':experience['ref'],'form_ref':form['id'],
                'exercised_operations':sorted(set(means)&exercised),
                **({'newly_composed_means':copy(symbolic)} if symbolic else {}),
                'received_sign_refs':
                    [q['ref'] for q in receipt['received_signs']],
                **({'regulatory_method_uses':copy(receipt['regulatory_method_uses'])}
                   if receipt.get('regulatory_method_uses') else {}),
                'not_an_actor_self_account':True,'not_future_other_consent':True}}
