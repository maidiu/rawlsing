"""R9 third MULCH: freeze situated policy grounds BEFORE world settlement.

A person can really act without being able to explain why. This records only
which historically acquired pressures were causally IN THE SOURCEFREE POLICY
path, not an ontological truth about drive, consent, reflective intention, or
unconscious motive. The world/Other/experience remain distinct owners.
"""

GRADE='SOURCEFREE_RESEARCH_OPERATIVE_SELECTION_WITNESS'
NONPROJECT_APPROACH='FICTIONAL_PREPROJECT_ORIENTATION_NOT_CONSCIOUS_INTENTION'
NONPROJECT_DEFERRAL='HEURISTIC_DEFERRAL_UNDER_NONPROJECT_WITHHOLD_OR_CONTRADICTION'


def _preproject(option):
    p=option.get('preproject_recruitment')
    if p is None:
        return None
    if not isinstance(p,dict) or not isinstance(p.get('ground_refs'),list):
        raise ValueError('OPERATIVE_MALFORMED_CURRENT')
    if any(not isinstance(s,str) or not s for s in p['ground_refs']):
        raise ValueError('OPERATIVE_MALFORMED_GROUND')
    if len(set(p['ground_refs']))!=len(p['ground_refs']):
        raise ValueError('OPERATIVE_DUPLICATED_GROUND')
    return p


def freeze_operative_witness(actor_id,clock,options,chosen_action,proposal,provider_grade,
                             selected_projects=None):
    """State which SOURCEFREE policy rule used which currently recruited grounds.

    Do not infer that all eligible currents were effective motives. A semantic
    provider's authored action is an attribution to an operation, not proof of
    conscious initiation. Offline heuristic paths get stronger but still
    purely computational policy-identity receipts.
    """
    if not isinstance(actor_id,str) or not actor_id or type(clock) is not int or clock<0:
        raise ValueError('OPERATIVE_INVALID_ACTOR_CLOCK')
    if not isinstance(options,list) or not isinstance(proposal,dict):
        raise ValueError('OPERATIVE_INVALID_INPUT')
    if not isinstance(chosen_action,str):
        raise ValueError('OPERATIVE_INVALID_ACTION')
    if not isinstance(selected_projects,list) or any(type(v) is not str for v in selected_projects):
        raise ValueError('OPERATIVE_INVALID_PROJECTS')
    chosen=[o for o in options if o.get('action')==chosen_action]
    if len(chosen)!=1:
        raise ValueError('OPERATIVE_ACTION_NOT_SINGULARLY_ISSUED')
    for opt in options:_preproject(opt)
    recorded={
        'actor':actor_id,'as_of_clock':clock,'chosen_operation':chosen_action,
        'selected_project_refs':list(selected_projects),
        'policy_path':'INDETERMINATE_SEMANTIC_CHOICE',
        'recruited_ground_refs_at_choice':[],
        'affected_option_refs':[],
        'other_coexisting_currents_not_overwritten':True,
        'not_actor_self_knowledge':True,
        'not_objective_world_cause':True,
        'not_a_clinical_claim_about_motive':True,
        'grade':GRADE,
    }
    # The exact issued destination is part of the computational choice,
    # not an explanation of why the actor wished to go there.
    if chosen_action=='MOVE' and proposal.get('practical_option_id') is not None:
        matches=[p for p in chosen[0].get('practical_alternatives',[])
                 if p['option_id']==proposal['practical_option_id']
                 and p.get('grounds_status')=='HISTORICALLY_FAMILIAR_DESTINATION']
        if matches:
            if len(matches)!=1:
                raise ValueError('OPERATIVE_AMBIGUOUS_FAMILIAR_DESTINATION')
            from .types import copy
            m=matches[0];source=m['familiar_destination_basis']
            if (m['actor']!=actor_id or m['as_of_clock']!=clock
                    or m['world_request']['material_object_ref']!=source['site']
                    or source['experienced_clock']>=clock or selected_projects):
                raise ValueError('OPERATIVE_UNQUALIFIED_FAMILIAR_DESTINATION')
            recorded['familiar_destination_choice']={
                'option_ref':m['option_id'],'source':copy(source),
                'not_current_permission_or_conscious_reason':True}
    if chosen_action=='PRACTICE' and proposal.get('practical_option_id') is not None:
        matches=[p for p in chosen[0].get('practical_alternatives',[])
                 if p['option_id']==proposal['practical_option_id']
                 and p.get('grounds_status')=='PERSONALLY_ACCESSIBLE_PRACTICE_OPENING']
        if matches:
            from .types import copy, stable_id
            if len(matches)!=1:raise ValueError('OPERATIVE_AMBIGUOUS_PRACTICE_OPENING')
            m=matches[0];b=m.get('practice_opening_basis') or {}
            if (m['actor']!=actor_id or m['as_of_clock']!=clock or selected_projects or
                    b.get('receiving_actor')!=actor_id or b.get('support_actor') in (None,actor_id) or
                    b.get('cue_ref') not in chosen[0].get('practice_opening_sign_refs',[]) or
                    type(b.get('sign_clock')) is not int or b['sign_clock']>clock or
                    m['option_id']!=stable_id('situated_practice_opening',
                        {'actor':actor_id,'clock':clock,'source':b})):
                raise ValueError('OPERATIVE_UNQUALIFIED_PRACTICE_OPENING')
            recorded['situated_practice_opening_choice']={
                'option_ref':m['option_id'],'source':copy(b),
                'not_current_permission_or_conscious_reason':True}
    if 'historical_form_exercise_ref' in proposal:
        from .types import stable_id,copy
        if (selected_projects or type(proposal.get('practical_option_id')) is not str
                or set(proposal)-{'task','action','practical_option_id','historical_form_exercise_ref','semantic_grade'}):
            raise ValueError('OPERATIVE_CONFLICTING_PROJECT_FREE_FORM_EXERCISE')
        matches=[a for a in chosen[0].get('practical_alternatives',[]) if a.get('option_id')==proposal['practical_option_id']]
        if len(matches)!=1:raise ValueError('OPERATIVE_UNISSUED_PROJECT_FREE_FORM_EXERCISE')
        alt=matches[0];rows=[q for q in alt.get('historical_form_exercise_choices',[]) if q.get('id')==proposal['historical_form_exercise_ref']]
        if (len(rows)!=1 or alt.get('project_id') is not None or alt.get('binding_status')!='UNATTRIBUTED_OPERATION'
                or alt.get('world_request')!={'operation':chosen_action,'addressed_party_ref':None,'material_object_ref':None}
                or alt.get('option_id')!=stable_id('practical_option',{'actor':actor_id,'clock':clock,'action':chosen_action,'project_ref':None})):
            raise ValueError('OPERATIVE_UNISSUED_PROJECT_FREE_FORM_EXERCISE')
        q=rows[0]
        if (q.get('actor')!=actor_id or q.get('as_of_clock')!=clock or q.get('operation')!=chosen_action
                or q.get('option_ref')!=alt['option_id'] or q.get('source_form_ref') not in chosen[0].get('basis',[])
                or q.get('not_a_causal_self_explanation') is not True
                or q.get('id')!=stable_id('project_free_formation_exercise',{k:v for k,v in q.items() if k!='id'})):
            raise ValueError('OPERATIVE_UNQUALIFIED_PROJECT_FREE_FORM_EXERCISE')
        recorded.update(policy_path='SEMANTIC_EXPLICIT_PROJECT_FREE_FORM_EXERCISE_NOT_CAUSAL_PROOF',
            recruited_ground_refs_at_choice=[q['source_form_ref']],affected_option_refs=[q['option_ref']],
            historical_form_exercise=copy(q))
        return recorded
    if 'relational_coenactment_ref' in proposal:
        from .types import stable_id,copy
        from .psychodynamics import (RELATIONAL_COENACTMENT_OPERATIONS,
            LEGACY_RELATIONAL_COENACTMENT_OPERATIONS,coenactment_option_binding)
        rows=[r for r in chosen[0].get('relational_coenactments',[]) if r['id']==proposal['relational_coenactment_ref']]
        if (len(rows)!=1 or chosen_action not in RELATIONAL_COENACTMENT_OPERATIONS or selected_projects
                or chosen[0].get('possible_end_trials')
                or any(proposal.get(k) is not None for k in ('possible_end_trial_id','project_id','project_ids'))):
            raise ValueError('OPERATIVE_UNISSUED_RELATIONAL_COENACTMENT')
        r=rows[0];alts=chosen[0].get('practical_alternatives',[])
        legacy=chosen_action in LEGACY_RELATIONAL_COENACTMENT_OPERATIONS
        matches=[a for a in alts if a.get('option_id')==r['option_ref']]
        if (len(matches)!=1 or (legacy and len(alts)!=1)
                or proposal.get('practical_option_id')!=r['option_ref']):
            raise ValueError('OPERATIVE_UNQUALIFIED_RELATIONAL_COENACTMENT_OPTION')
        binding=coenactment_option_binding(matches[0],actor_id,clock,chosen_action)
        if (not binding or (legacy and 'practical_binding' in r)
                or (not legacy and (r.get('practical_binding')!=binding or r.get('semantic_selection_only') is not True))):
            raise ValueError('OPERATIVE_UNQUALIFIED_RELATIONAL_COENACTMENT_OPTION')
        if (r['actor']!=actor_id or r['as_of_clock']!=clock or r['operation']!=chosen_action
                or r['id']!=stable_id('relational_coenactment',{k:v for k,v in r.items() if k!='id'})
                ):
            raise ValueError('OPERATIVE_UNQUALIFIED_RELATIONAL_COENACTMENT')
        opt=chosen[0];extra=r.get('additional_direct_grounds',[]);counter=r.get('retained_opposition',[])
        expected=[r['direct_form_ref'],'motif:'+r['motif_ref']]+[g['form_ref'] for g in extra]
        if len(set(expected))!=len(expected) or set(expected)!=set(r['support_refs']):
            raise ValueError('OPERATIVE_UNQUALIFIED_RELATIONAL_COENACTMENT')
        if counter:
            poles=opt.get('opposed_currents',{})
            if (opt.get('psychodynamic_status')!='UNRESOLVED_CONTRADICTION'
                    or set(poles.get('approach',[]))!=set(expected)
                    or set(poles.get('withhold',[]))!={g['form_ref'] for g in counter}
                    or any(g.get('polarity')!='WITHHOLD' for g in counter)
                    or r.get('contradiction_not_resolved_by_positive_joint_course') is not True):
                raise ValueError('OPERATIVE_UNQUALIFIED_RELATIONAL_COENACTMENT_OPPOSITION')
        elif (set(expected)!=set(opt.get('support_currents',[]))
                or opt.get('psychodynamic_status')!='ACQUIRED_APPROACH_WITHOUT_RECORDED_COUNTERCURRENT'):
            raise ValueError('OPERATIVE_UNQUALIFIED_RELATIONAL_COENACTMENT')
        if any(g.get('polarity')!='APPROACH' for g in extra):
            raise ValueError('OPERATIVE_UNQUALIFIED_RELATIONAL_COENACTMENT')
        native=provider_grade=='SOURCEFREE_RULE_BASED_PLACEHOLDER_NO_LLM'
        if (extra or counter or not legacy) and (native or r.get('semantic_selection_only') is not True
                or set(proposal)-{'task','action','practical_option_id','relational_coenactment_ref','semantic_grade','purpose_selection_grade','basis'}):
            raise ValueError('OPERATIVE_EXTENDED_COENACTMENT_REQUIRES_EXPLICIT_SEMANTIC_CHOICE')
        if native and (proposal.get('purpose_selection_grade')!='SOURCEFREE_RELATIONAL_COENACTMENT' or proposal.get('basis')!=[r['id']]):
            raise ValueError('OPERATIVE_RELATIONAL_COENACTMENT_POLICY_MISMATCH')
        recorded.update({'policy_path':'OFFLINE_RELATIONAL_COENACTMENT' if native else 'SEMANTIC_EXPLICIT_RELATIONAL_COENACTMENT_NOT_CAUSAL_PROOF',
                         'recruited_ground_refs_at_choice':copy(r['support_refs']),
                         'affected_option_refs':[r['option_ref']],'relational_coenactment':copy(r),'not_a_claim_of_complete_motive_resolution':True})
        if counter:recorded['retained_countercurrent_refs']=[g['form_ref'] for g in counter]
        return recorded
    # Never grant an external model the internal offline-policy witness simply
    # because it submitted an identically worded selection_grade string.
    if provider_grade!='SOURCEFREE_RULE_BASED_PLACEHOLDER_NO_LLM':
        return recorded
    marker=proposal.get('purpose_selection_grade')
    if marker=='SOURCEFREE_PARTICULAR_PREPROJECT_RECOVERY':
        from .types import copy,stable_id
        b=chosen[0].get('particular_preproject_recovery') or {};p=_preproject(chosen[0])
        rival=[o for o in options if o.get('action')=='ORIENT' and (_preproject(o) or {}).get('status')=='ACQUIRED_NONPROJECT_APPROACH']
        rival_refs=sorted({ref for o in rival for ref in o['preproject_recruitment']['ground_refs']})
        if (chosen_action!='REST' or selected_projects or not p or p.get('status')!='ACQUIRED_NONPROJECT_APPROACH'
                or len(rival)>1 or any(o.get('action') not in ('REST','ORIENT') and (_preproject(o) or {}).get('status')=='ACQUIRED_NONPROJECT_APPROACH' for o in options) or b.get('actor')!=actor_id or b.get('as_of_clock')!=clock
                or b.get('operation')!='REST' or proposal.get('basis')!=[b.get('id')]
                or b.get('origin_event_ref') not in p['ground_refs'] or not 0<=b.get('current_exhaustion',1)<.4
                or {r['origin_event_ref'] for r in b.get('orienting_history',[])}!=set(rival_refs)
                or b.get('id')!=stable_id('particular_preproject_recovery',{k:v for k,v in b.items() if k!='id'})):
            raise ValueError('OPERATIVE_UNQUALIFIED_PREPROJECT_RECOVERY')
        relations=b.get('relational_suspensions',[])
        relational_refs=[q['orientation_ref'] for q in relations]+[n['response_ref'] for q in relations for n in q['nonresponse_sources']]
        recorded.update({'policy_path':'OFFLINE_PARTICULAR_PREPROJECT_RECOVERY',
                         'recruited_ground_refs_at_choice':sorted([b['expectation_ref'],b['origin_episode_ref'],*rival_refs,*relational_refs]),
                         'affected_option_refs':['REST']+(['ORIENT'] if rival else []),'particular_preproject_recovery':copy(b),
                         'not_a_claim_of_complete_motive_resolution':True})
    elif marker==NONPROJECT_APPROACH:
        p=_preproject(chosen[0]);refs=p['ground_refs'] if p else []
        if (not p or p.get('status')!='ACQUIRED_NONPROJECT_APPROACH'
                or chosen_action not in ('ORIENT','SIGNAL') or selected_projects):
            raise ValueError('OPERATIVE_FALSE_PREPROJECT_ATTRIBUTION')
        recorded.update({'policy_path':'OFFLINE_HISTORICALLY_RECRUITED_ORIENTATION',
                         'recruited_ground_refs_at_choice':sorted(refs),
                         'affected_option_refs':[chosen_action],
                         'recruitment_is_not_conscious_reason':True})
    elif marker==NONPROJECT_DEFERRAL:
        if chosen_action!='WAIT' or selected_projects:
            raise ValueError('OPERATIVE_FALSE_DEFERRAL')
        pressing=[o for o in options if (_preproject(o) or {}).get('status') in
                  ('ACQUIRED_NONPROJECT_WITHHOLD','UNRESOLVED_PREPROJECT_CONTRADICTION')]
        approaching=[o for o in options if (_preproject(o) or {}).get('status')==
                     'ACQUIRED_NONPROJECT_APPROACH']
        if not pressing or approaching:
            raise ValueError('OPERATIVE_UNGROUNDED_DEFERRAL')
        refs=sorted({ref for o in pressing for ref in o['preproject_recruitment']['ground_refs']})
        recorded.update({'policy_path':'OFFLINE_DEFERRAL_FROM_RECRUITED_INHIBITION',
                         'recruited_ground_refs_at_choice':refs,
                         'affected_option_refs':sorted(o['action'] for o in pressing),
                         'deferral_is_not_universal_response_to_conflict':True})
    return recorded