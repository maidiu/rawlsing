"""SORACLE R11: evidence-constrained adult entrances and blinded interview.

Source survey joints constrain fictional adults, never identify childhood or
provide direct answer keys for later behavior. A blind operational interview
must omit questionnaire-keyed forms and the original sampled target.
SOURCEFREE: conditional inputs must be supplied by a PYAT-qualified caller.
"""
from .types import GRADE, copy, stable_id


def adult_conditioning_input(source_packet):
    """A single adult entrance, without requiring a questionnaire.

    Explicit non-survey modes are authored hypotheses, not native PYAT
    receipts. Legacy survey packets retain their original validation.
    """
    if type(source_packet) is not dict:
        raise ValueError('PARENT_WHOLE_JOINT_MISSING')
    kind=source_packet.get('input_kind','SUPPLIED_SURVEY_CONFIGURATION')
    if kind not in ('SUPPLIED_SURVEY_CONFIGURATION','SAMPLED_SURVEY_CONFIGURATION',
                    'THIN_BIOGRAPHY','AUTHORED_WORLD_HISTORY'):
        raise ValueError('PARENT_UNSUPPORTED_INPUT_KIND')
    answers=source_packet.get('answers',{})
    if type(answers) is not dict:
        raise ValueError('PARENT_WHOLE_JOINT_MISSING')
    if kind in ('THIN_BIOGRAPHY','AUTHORED_WORLD_HISTORY'):
        if answers:
            raise ValueError('PARENT_NONSURVEY_ANSWERS_AMBIGUOUS')
        if (source_packet.get('source_grade')!='EXPLICIT_FICTIONAL_HISTORICAL_INPUT'
                or type(source_packet.get('source_ref')) is not str
                or not source_packet['source_ref'].strip()
                or type(source_packet.get('biographical_context')) is not dict
                or not source_packet['biographical_context']):
            raise ValueError('PARENT_NONSURVEY_CONTEXT_UNQUALIFIED')
    elif not answers:
        raise ValueError('PARENT_NO_OBSERVED_INSTRUMENT')
    return kind,answers


def historically_conditioned_entrances(source_packet):
    kind,answers=adult_conditioning_input(source_packet)
    source=source_packet.get('source_ref','UNVERIFIED_SURVEY_INPUT')
    support=source_packet.get('conditional_support',{})
    if type(support) is not dict:
        raise ValueError('PARENT_INVALID_SUPPORT_PROFILE')
    denominators=support.get('denominators',{})
    if denominators and type(denominators) is not dict:
        raise ValueError('PARENT_INVALID_CONDITIONAL_DENOMINATORS')
    alternatives=source_packet.get('historically_supported_alternatives',[])
    if type(alternatives) is not list:
        raise ValueError('PARENT_INVALID_HISTORICAL_ALTERNATIVES')
    qualified=[]
    # Reject overflow rather than silently thinning supplied rich inputs.
    if len(alternatives)>24:
        raise ValueError('PARENT_HISTORICAL_ALTERNATIVES_CAPACITY_EXCEEDED')
    for index,alt in enumerate(alternatives):
        if type(alt) is not dict or type(alt.get('source_ref')) is not str:
            raise ValueError('PARENT_ALTERNATIVE_WITHOUT_SOURCE_WARRANT')
        if type(alt.get('historical_scope')) is not str:
            raise ValueError('PARENT_HISTORICAL_SCOPE_MISSING')
        qualified.append({
            'candidate_id':stable_id('parent_historical_entrance',
                   {'source':source,'index':index,'alternative':alt}),
            'historical_scope':alt['historical_scope'],
            'source_ref':alt['source_ref'],
            'conditional_observation_ref':alt.get('conditional_observation_ref'),
            'material_practice_constraints':copy(
                alt.get('material_practice_constraints',[])),
            'compatible_but_not_unique_biography':True,
            'not_identified_respondent_childhood':True,
            'evidence_quality':alt.get('grade','UNQUALIFIED_CANDIDATE'),
        })
    return {
        'source_ref':source,
        'input_kind':kind,
        'observed_instrument_size':len(answers),
        'biographical_context':copy(source_packet.get('biographical_context',{})),
        'survey_conditioning_state':('NO_SURVEY_SUPPLIED' if not answers
                                     else 'SUPPLIED_NOT_INDEPENDENTLY_QUALIFIED'),
        'observational_universe':source_packet.get(
            'respondent_universe','UNQUALIFIED'),
        'source_weighting':source_packet.get('weighting','NOT_PROVIDED'),
        'instrument_routing':copy(source_packet.get('routing',{})),
        'conditional_denominators':copy(denominators),
        'alternative_support':copy(support.get('alternatives',[])),
        'historically_supported_alternatives':qualified,
        'historical_specificity_loss':(
            'MISSING_HISTORICAL_BRIDGE' if not qualified else
            'MULTIPLE_UNDERIDENTIFIED_COMPATIBLE_ANTEDECENTS'),
        'fictional_prehistory_not_observed_respondent':True,
        'sampled_answers_not_an_adult_motive_algorithm':True,
        'requires_authorized_PYAT_conditioning':bool(answers),
        'native_PYAT_authority_not_issued_here':True,'grade':GRADE,
    }


def actor_only_interview_packet(actor, instrument, world=None):
    if type(actor) is not dict or actor.get('role')!='adult':
        raise ValueError('BLIND_INTERVIEW_ACTOR_NOT_ADULT')
    if type(instrument) is not list or any(type(q) is not str for q in instrument):
        raise ValueError('BLIND_INTERVIEW_INVALID_INSTRUMENT')
    from .bounded_adult_history import adult_basis_available
    retained={}
    for fid,f in actor.get('forms',{}).items():
        if type(f) is not dict:continue
        # The fallback adult constructor literally encodes the response in
        # MEDIATOR content. Removing its answer key alone is insufficient.
        if ('asserted_answer' in f or f.get('object') in instrument or
                not adult_basis_available(actor,f.get('adult_historical_basis'))):
            continue
        retained[fid]=copy(f)
    operative={
        'actor_id':actor['id'],'age_days':actor.get('age_days'),
        'body':copy(actor['body']),
        'acquired_non_questionnaire_forms':retained,
        'activities':[copy(p) for p in actor.get('projects',[])
                      if adult_basis_available(actor,p.get('adult_historical_basis'))],
        'links':[copy(l) for l in actor.get('links',[])
                 if l.get('source') in retained and l.get('target') in retained],
        'experienced_participation':copy(actor.get('participation_history',[])[-96:]),
        'functional_bindings':copy(actor.get('functional_bindings',[])[-96:]),
        'private_models':copy(actor.get('other_models',{})),
        'self_model':copy(actor.get('self_model',{})),
        'source_measurement_answers_excluded':True,
        'source_identity_excluded':True,
    }
    context=None if world is None else {
        'clock':world.get('clock'),
        'location':world.get('positions',{}).get(actor['id']),
        'material_site':copy(world.get('sites',{}).get(
            world.get('positions',{}).get(actor['id']),{})),
        'no_respondent_source_target':True,
    }
    return {'task':'blind_adult_interview','actor':operative,
            'world_context':context,'instrument':copy(instrument),
            'instruction':'INFER_FROM_FUNCTIONING_ACTOR_ONLY_NO_STORED_SURVEY_KEY',
            'sourcefree_inference_not_empirical_fidelity':True,
            'grade':GRADE}


def render_blind_interview(actor,instrument,semantic,world=None):
    packet=actor_only_interview_packet(actor,instrument,world)
    result=semantic.proposal('blind_adult_interview',packet)
    answers=result.get('responses',{})
    if type(answers) is not dict or set(answers)-set(instrument):
        raise ValueError('BLIND_INTERVIEW_INVALID_PROVIDER_RESPONSE')
    return {
        'responses':copy(answers),
        'unanswered':[q for q in instrument if q not in answers],
        'quality':'INDEPENDENT_ACTOR_ORGANIZATION_PROPOSAL_UNCALIBRATED',
        'provider_grade':getattr(semantic.provider,'grade',
                          'INJECTED_SEMANTIC_PROVIDER_UNVERIFIED'),
        'source_answers_were_unavailable_to_provider':True,
        'whole_joint_correspondence':'NOT_EVALUATED_IN_THIS_CALL',
        'grade':GRADE,
    }


# Selected-route first construction of SEAM/20 and SC-03. This is a
# sourcefree staged forward meeting/conception/birth path, NOT the full
# later-selection/backward-father inverse chronology.
FAMILY_GRADE='EXPLICIT_SOURCEFREE_CONDITIONAL_GENEALOGY'
FAMILY_SOURCE='FICTIONAL_FAMILY_PATHWAY_CANDIDATES'
FAMILY_FIELDS={'id','source_ref','intersection_clock','intersection_site',
               'conception_clock','birth_clock','counterpart_id','counterpart_name',
               'counterpart_packet','child_id','child_name','prior_shared_effects'}

BIRTH_BODY_MODEL_POLICY='SOURCEFREE_MATERNAL_NUTRITION_TO_BIRTH_RESERVE_R1'


def qualify_birth_body_model(model):
    """Explicit fictional computational premise, not a biomedical law."""
    import math
    keys={'policy','source_ref','reference_maternal_nutrition','sensitivity','maximum_reduction'}
    if (type(model) is not dict or set(model)!=keys or model['policy']!=BIRTH_BODY_MODEL_POLICY
            or type(model['source_ref']) is not str or not model['source_ref'].strip()
            or any(type(model[k]) not in (int,float) or not math.isfinite(model[k]) or not 0<=model[k]<=1
                   for k in ('reference_maternal_nutrition','sensitivity','maximum_reduction'))
            or model['maximum_reduction']>.25):
        raise ValueError('FAMILY_INVALID_BIRTH_BODY_MODEL')
    return copy(model)


BIRTH_CARE_MODEL_POLICY='SOURCEFREE_EXPLICIT_POSTNATAL_CARE_AUTHORITY_R1'


def qualify_birth_care_model(world,actors,child_id,model):
    """An explicitly authored fictional legal/material premise, not kinship.

    Each named adult must independently exist. A legal responsibility or
    authority does not establish willingness, co-residence, performance,
    affection, or the child's experience.
    """
    if (type(model) is not dict or set(model)!={'policy','source_ref','caregivers','duration_clock_units','max_age_days'}
            or model['policy']!=BIRTH_CARE_MODEL_POLICY
            or type(model['source_ref']) is not str or not model['source_ref'].strip()
            or type(model['caregivers']) is not list or not 1<=len(model['caregivers'])<=16
            or any(type(a) is not str or not a or a==child_id for a in model['caregivers'])
            or len(set(model['caregivers']))!=len(model['caregivers'])
            or type(model['duration_clock_units']) is not int or not 1<=model['duration_clock_units']<=120*365
            or type(model['max_age_days']) is not int or not 0<=model['max_age_days']<=120*365):
        raise ValueError('FAMILY_INVALID_POSTNATAL_CARE_MODEL')
    for aid in model['caregivers']:
        a=(actors or {}).get(aid)
        if (not isinstance(a,dict) or a.get('id')!=aid or a.get('role')!='adult'
                or world.get('positions',{}).get(aid) not in world['sites']
                or a.get('location')!=world['positions'][aid]):
            raise ValueError('FAMILY_POSTNATAL_CARE_ADULT_NOT_INDEPENDENT')
    if child_id in world.get('dependent_mobility_authorities',{}):
        raise ValueError('FAMILY_POSTNATAL_CARE_AUTHORITY_ALREADY_EXISTS')
    return copy(model)


def _birth_care_authority(world,actors,path,chosen,source_digest):
    from .ordinary_mobility import CARE_POLICY
    from .types import digest
    model=qualify_birth_care_model(world,actors,path['child_id'],chosen['postnatal_care_authority'])
    start=path['birth_clock']
    row={'policy':CARE_POLICY,'source_ref':model['source_ref'],
        'caregivers':copy(model['caregivers']),'max_age_days':model['max_age_days'],
        'first_clock':start,'last_clock':start+model['duration_clock_units']-1,
        'family_path_ref':path['id'],'family_source_digest':source_digest,
        'birth_care_model_digest':digest(model),'not_care_performance_or_actor_consent':True}
    row['id']=stable_id('birth_care_authority',{'child':path['child_id'],**row})
    return row


def apply_birth_care_authority(world,family):
    """Apply only the recomputed selected grant inside the existing birth transaction.

    Runtime proposes; the storage owner separately recomputes from the sealed
    source and canonical adults. This helper is not an independent grant API.
    """
    birth=family.get('birth',{});row=birth.get('postnatal_care_authority')
    if row is None:return
    from .ordinary_mobility import _authority
    child=birth.get('child');path=family['selected_pathway']
    if (family.get('stage')!='CHILD_BORN' or world.get('family_genesis')!=family
            or child!=path['child_id'] or world.get('positions',{}).get(child)!=birth.get('location')
            or row.get('first_clock')!=world['clock'] or row.get('family_source_digest')!=family['source_digest']
            or child in world.get('dependent_mobility_authorities',{})):
        raise ValueError('FAMILY_POSTNATAL_CARE_ADMISSION_MISMATCH')
    world.setdefault('dependent_mobility_authorities',{})[child]=copy(row)
    _authority(world,child)


def birth_from_gestational_course(world,source,source_digest,ledger_events=(),*,actors=None):
    """Construct the original sparse newborn with an optional bounded body effect.

    Only the sealed, selected family premise may authorize this provisional
    transformation. A complete modeled aggregate course is required. Actual
    unknown intervals never become adequate nutrition by default. Endpoint
    quadrature is a declared approximation, not observed nutrition over time.
    No adult motive, identity, relationship, memory or meaning is inherited.
    """
    from .types import newborn,digest
    from .ordinary_life import gestational_course
    import math
    family=world.get('family_genesis',{});path=family.get('selected_pathway',{})
    if (family.get('stage')!='CONCEPTION_ADMITTED' or world['clock']!=path.get('birth_clock')
            or family.get('source_digest')!=source_digest
            or digest({'category':FAMILY_SOURCE,'content':source})!=source_digest
            or source.get('mother')!=path.get('mother') or source.get('grade')!=FAMILY_GRADE):
        raise ValueError('FAMILY_BIRTH_GESTATIONAL_SOURCE_MISMATCH')
    matches=[x for x in source['candidates'] if x['id']==path['id']]
    if len(matches)!=1:raise ValueError('FAMILY_BIRTH_GESTATIONAL_PATH_NOT_UNIQUE')
    chosen=matches[0]
    if (any(path[k]!=chosen[k] for k in ('id','source_ref','intersection_clock','intersection_site',
            'conception_clock','birth_clock','child_id','child_name'))
            or path['counterpart']!=chosen['counterpart_id']):
        raise ValueError('FAMILY_BIRTH_GESTATIONAL_PATH_MISMATCH')
    location=world['positions'].get(path['mother'])
    if location not in world['sites'] or path['child_id'] in world['positions']:
        raise ValueError('FAMILY_BIRTH_GESTATIONAL_LOCATION_OR_ROSTER')
    course=gestational_course(world,ledger_events)
    child=newborn(path['child_id'],path['child_name'],location)
    covered=course.get('covered_clock_units',course['covered_period_clock_units'])
    context={'course_ref':course['id'],'covered_clock_units':covered,
        'unknown_clock_units':course['unmodeled_clock_units'],
        'interval_refs':course['interval_refs'],'model_status':'NO_DECLARED_BODY_MODEL',
        'no_fetal_experience_or_inherited_psyche':True}
    if 'gestational_birth_model' in chosen:
        model=qualify_birth_body_model(chosen['gestational_birth_model'])
        context.update(model_source_ref=model['source_ref'],model_digest=digest(model),
            model_status='WITHHELD_INCOMPLETE_MODELED_COVERAGE')
        if course['unmodeled_clock_units']==0 and covered>0:
            mean=math.fsum((q['end_clock']-q['start_clock'])*(q['body_before']['nutrition']+q['body_after']['nutrition'])/2
                for q in course['maternal_conditions'])/covered
            before=child['body']['nutrition']
            reduction=min(model['maximum_reduction'],max(0.,model['reference_maternal_nutrition']-mean)*model['sensitivity'])
            child['body']['nutrition']=round(max(0.,before-reduction),5)
            context.update(model_status='APPLIED_DECLARED_SOURCEFREE_ENDPOINT_APPROXIMATION',
                modeled_maternal_endpoint_mean=round(mean,8),
                newborn_nutrition_before=before,newborn_nutrition_after=child['body']['nutrition'],
                not_human_physiology_or_clinical_prediction=True)
    result=copy(family);result['stage']='CHILD_BORN'
    result['birth']={'id':stable_id('conditional_birth',path),'clock':world['clock'],
        'child':child['id'],'biological_lineage_refs':[path['mother'],path['counterpart']],
        'conception_ref':family['conception']['id'],'location':location,
        'household_care_relationship_and_psyche_not_inferred':True,'grade':FAMILY_GRADE,
        'gestational_context':context}
    if 'postnatal_care_authority' in chosen:
        result['birth']['postnatal_care_authority']=_birth_care_authority(world,actors,path,chosen,source_digest)
    return child,result


def _existing_counterpart(world,row,actors):
    """Only an already canonical adult, never an implicit new biography."""
    if row.get('prior_shared_effects')!='RETAIN_EXISTING_ACTUAL_HISTORY':
        return None
    aid=row.get('counterpart_id')
    person=(actors or {}).get(aid)
    if (row.get('counterpart_packet') is not None or not person
            or person.get('id')!=aid or person.get('role')!='adult'
            or person.get('name')!=row.get('counterpart_name')
            or world.get('positions',{}).get(aid)!=person.get('location')
            or aid not in world.get('positions',{})):
        return None
    return person


def qualify_family_pathways(world,mother,rows,existing_actors=None,*,allow_birth_body_model=False,allow_birth_care_authority=False):
    if (mother.get('role')!='adult' or world['positions'].get(mother['id'])!=mother['location']
            or type(rows) is not list or not 1<=len(rows)<=16):
        raise ValueError('FAMILY_PATHWAY_UNQUALIFIED_MATERNAL_SOURCE')
    known=set(world['positions'])|set(world.get('accounts',{}))|set(world.get('holdings',{}))|set(world.get('neighbor_users',{}));ids=set()
    for x in rows:
        if type(x) is not dict or not FAMILY_FIELDS<=set(x)<=FAMILY_FIELDS|{'gestational_birth_model','postnatal_care_authority'}:
            raise ValueError('FAMILY_PATHWAY_INVALID_FIELDS')
        if 'gestational_birth_model' in x:
            if not allow_birth_body_model:raise ValueError('FAMILY_BIRTH_BODY_CONSUMER_NOT_ADOPTED')
            qualify_birth_body_model(x['gestational_birth_model'])
        if any(type(x[k]) is not str or not x[k].strip() for k in
               ('id','source_ref','intersection_site','counterpart_id','counterpart_name',
                'child_id','child_name','prior_shared_effects')):
            raise ValueError('FAMILY_PATHWAY_INVALID_IDENTITY')
        existing=_existing_counterpart(world,x,existing_actors)
        if (x['id'] in ids or x['child_id'] in known
                or x['counterpart_id'] in (x['child_id'],mother['id'])
                or x['intersection_site'] not in world['sites']
                or (existing is None and (
                    x['counterpart_id'] in known or
                    x['prior_shared_effects']!='UNMODELED_NO_RETROACTIVE_WRITE'))):
            raise ValueError('FAMILY_PATHWAY_OVERLAP_OR_IDENTITY')
        ids.add(x['id'])
        t,c,b=(x[k] for k in ('intersection_clock','conception_clock','birth_clock'))
        if (any(type(v) is not int for v in (t,c,b))
                or not world['clock']<t<c<b<=world['clock']+120*365):
            raise ValueError('FAMILY_PATHWAY_INVALID_CLOCKS')
        if 'postnatal_care_authority' in x:
            if not allow_birth_care_authority:raise ValueError('FAMILY_BIRTH_CARE_CONSUMER_NOT_ADOPTED')
            qualify_birth_care_model(world,existing_actors,x['child_id'],x['postnatal_care_authority'])
        if existing is None:adult_conditioning_input(x['counterpart_packet'])
    return {'grade':FAMILY_GRADE,'mother':mother['id'],'proposal_clock':world['clock'],
            'maternal_proposal_state_digest':stable_id('maternal_proposal',mother),
            'candidates':copy(rows),'unknown_prior_shared_effects_not_denied':True,
            'not_empirical_couple_probability_or_reproductive_consent':True}

def situated_family_pathways(world,mother,source,existing_actors=None):
    if (source.get('grade')!=FAMILY_GRADE or source.get('mother')!=mother['id']
            or world['clock']<=source.get('proposal_clock',world['clock'])
            or world.get('family_genesis',{}).get('selected_pathway')):return []
    # At least one actual lived maternal attempt after proposal, not merely
    # passage of time or a narrative about her development.
    if not any(e.get('actor')==mother['id']
               and e.get('clock',-1)>source['proposal_clock']
               and e.get('actor_felt_attempt') is not None
               for e in mother.get('lived_genesis_episodes',[])):return []
    out=[]
    for x in source['candidates']:
        site=world['sites'][x['intersection_site']]
        existing=_existing_counterpart(world,x,existing_actors)
        retained=x['prior_shared_effects']=='RETAIN_EXISTING_ACTUAL_HISTORY'
        if (world['clock']!=x['intersection_clock']
                or world['positions'].get(mother['id'])!=x['intersection_site']
                or x['child_id'] in world['positions']
                or (retained and (existing is None or
                    existing['location']!=x['intersection_site']))
                or (not retained and (x['counterpart_id'] in world['positions'] or
                    (site.get('access')!='public' and x['counterpart_id'] not in site.get('admitted',[]))))):continue
        # Do not put the other candidate's survey or private source packet
        # into the maternal semantic selection call.
        out.append({k:copy(x[k]) for k in ('id','source_ref','intersection_clock',
                        'intersection_site','conception_clock','birth_clock')})
    return out

def existing_family_binding(world,mother,source,selected,actors,sid,sha):
    """Exact world-only binding; same adult before, during and after selection.

    Existing history is not a conditional reconstruction. The ledger verifies
    this same producer on current canonical actors. No encounter, consent,
    cohabitation, conception or change to either person's psyche is inferred.
    """
    offers=situated_family_pathways(world,mother,source,actors)
    person=_existing_counterpart(world,selected,actors)
    if (not person or not any(x['id']==selected['id'] for x in offers)
            or selected not in source['candidates']):
        raise ValueError('FAMILY_EXISTING_COUNTERPART_NOT_SITUATED')
    row={k:copy(selected[k]) for k in ('id','source_ref','intersection_clock',
         'intersection_site','conception_clock','birth_clock','child_id','child_name')}
    row.update({'mother':mother['id'],'counterpart':person['id'],
                'admitted_clock':world['clock'],'proposal_clock':source['proposal_clock'],
                'maternal_proposal_state_digest':source['maternal_proposal_state_digest'],
                'maternal_selection_state_digest':stable_id('maternal_proposal',mother),
                'counterpart_selection_state_digest':stable_id('existing_counterpart',person),
                'prior_shared_effects':'RETAIN_EXISTING_ACTUAL_HISTORY',
                'counterpart_entrance':'EXISTING_INDEPENDENT_ADULT'})
    return {'stage':'COUNTERPART_ADMITTED','source_seal_id':sid,
            'source_digest':sha,'selected_pathway':row,
            'not_relationship_household_consent_or_conception':True}


def family_encounter_evidence(world,selected):
    """An actual directed performed act after roster admission, not a
    proof of reciprocity, sexual consent, affection or shared household."""
    pair={selected['mother'],selected['counterpart']}
    return [copy(e) for e in world.get('public_history',[])
            if e.get('clock',-1)>selected['admitted_clock']
            and e.get('clock',-1)<=world['clock']
            and e.get('status')=='PERFORMED'
            and e.get('action') in ('CARE','FEED','PLEDGE_CARE')
            and e.get('actor') in pair and e.get('target') in pair
            and e['actor']!=e['target']]
