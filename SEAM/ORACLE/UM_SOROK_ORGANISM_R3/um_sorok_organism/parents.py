"""Fictional adult initializer; survey is conditioning, not respondent latent psyche.

A live LLM may be injected through ValidatingSemanticService; deterministic
fallback is deliberately crude and direct-keyed. The latter cannot certify
independent questionnaire reproduction.
"""
from .types import adult, copy, stable_id, GRADE
from .psychodynamics import validate_tendencies
from .organism import ACTIONS
from .development import validate_activity_priority
from .relational_metabolism import validate_motif, refuse_unissued_cross_context_history
from .practical_difference import validate_expected_difference
from .historical_parent_bridge import (historically_conditioned_entrances, adult_conditioning_input,
    situated_family_pathways, FAMILY_GRADE, _existing_counterpart)
from .mediated_efficacy import seed_fictional_adult_training
from .bounded_adult_history import MODE, issued_practice_alternatives, install_historical_organization


def construct_parent(actor_id,name,source_packet,semantic,*,originary_context=None):
    # Preserve the legacy refusal diagnostic, while accepting explicit
    # non-survey historical entrances through the identical constructor.
    if (type(source_packet) is dict and 'input_kind' not in source_packet
            and (not source_packet.get('answers') or not isinstance(source_packet['answers'],dict))):
        raise ValueError('PSEUDO_RESPONDENT_REQUIRED')
    kind,answers=adult_conditioning_input(source_packet)
    person=adult(actor_id,name)
    historical=historically_conditioned_entrances(source_packet)
    strict=source_packet.get('historical_organization_mode')==MODE
    if 'historical_organization_mode' in source_packet and not strict:
        raise ValueError('ADULT_HISTORY_UNKNOWN_MODE')
    constraints=issued_practice_alternatives(historical,person['age_days']) if strict else {}
    if originary_context is not None and (originary_context.get('actor')!=actor_id or originary_context.get('id')!=stable_id('originary_adult_material_context',{k:v for k,v in originary_context.items() if k!='id'})):
        raise ValueError('PARENT_ORIGINARY_CONTEXT_MISMATCH')
    result=semantic.proposal('adult_constructor',{'actor_id':actor_id,'name':name,
        **({'originary_material_context':copy(originary_context)} if originary_context is not None else {}),
        **({'historical_organization_mode':MODE,'issued_practice_constraints':copy(constraints)} if strict else {}),
        'input_kind':kind,
        'historically_conditioned_alternatives':copy(historical),
        'pseudo_respondent':copy(source_packet),'historical_grade':'FICTIONAL_INVERSE_UNDERIDENTIFIED'})
    if strict:
        install_historical_organization(person,result,constraints,answers,
                source_packet.get('source_grade','UNQUALIFIED_SURVEY_INPUT'))
    else:
        for form in result.get('forms',[]):
            if 'id' not in form or form['id'] in person['forms']:raise ValueError('INVALID_INITIAL_FORM')
            f=copy(form);validate_tendencies(f)
            if not isinstance(f.get('enables',[]),list) or any(not isinstance(op,str) or op not in ACTIONS for op in f.get('enables',[])):
                raise ValueError('UNSUPPORTED_ACQUIRED_OPERATION')
            f['actor']=actor_id
            f['origin']=['fictional_init:'+actor_id]
            f['grade']='FICTIONAL_ABDUCTIVE_INITIALIZATION'
            person['forms'][f['id']]=f
        person['links']=copy(result.get('links',[]))
        # Source-conditioned adult history is an explicitly FICTIONAL construction.
        # No questionnaire answer is assumed to reveal a hidden psychodynamic motif.
        for motif in result.get('relational_motifs',[]):
            refuse_unissued_cross_context_history(motif)
            validate_motif(motif,person['forms'])
            if (not isinstance(motif.get('id'),str) or not motif['id'] or
                    any(x.get('id')==motif['id'] for x in person['relational_motifs'])):
                raise ValueError('DUPLICATE_OR_UNIDENTIFIED_ADULT_MOTIF')
            sealed=copy(motif)
            sealed['origin']=['fictional_init:'+actor_id]
            sealed['grade']='FICTIONAL_ABDUCTIVE_INITIALIZATION'
            sealed['not_respondent_unconscious_truth']=True
            sealed['status']=sealed.get('status','ACTIVE')
            person['relational_motifs'].append(sealed)
        projects=copy(result.get('projects',[]))
        for project in projects:
            if not isinstance(project,dict) or not isinstance(project.get('means',[]),list) or any(not isinstance(op,str) or op not in ACTIONS for op in project.get('means',[])):
                raise ValueError('UNSUPPORTED_ACTIVITY_MEANS')
            validate_activity_priority(project.get('priority',.5))
            if 'expected_difference' in project:
                project['expected_difference']=validate_expected_difference(
                    project['expected_difference'])
        person['projects']=projects
        if not person['forms'] and not person['projects']:
            raise ValueError('NO_OPERATIVE_FICTIONAL_PARENT_CONSTITUTION')
        # Dense historically plausible adult practice is an expressly fictional
        # *aggregate*, not thousands of invented success events. Survey responses
        # do not prove which apprenticeship or informal routine occurred.
        # The LLM constructor can propose these periods; a declared fictional
        # scenario seed may supply them when the placeholder model cannot.
        practice_proposals=result.get('fictional_practice_periods')
        if practice_proposals is None:
            practice_proposals=source_packet.get(
                'fictional_seed',{}).get('practice_periods',[])
        historical_practice=seed_fictional_adult_training(
            person,copy(practice_proposals),
            source_grade=source_packet.get('source_grade','UNQUALIFIED_SURVEY_INPUT'))
        person['fictional_practice_period_refs']=[
            row['id'] for row in historical_practice]
        person['fictional_backfill']=copy(result.get('fictional_backfill',{}))
    person['historical_entrances']=copy(historical)
    if originary_context is not None:person['historical_entrances']['originary_material_context_ref']=originary_context['id']
    person['initialization']={'source_ref':source_packet.get('source_ref','UNVERIFIED_INPUT'),
        'input_kind':kind,
        'observed_question_count':len(answers),
        'source_grade':source_packet.get('source_grade','REPRESENTATIVE_TEST_FIXTURE'),
        'abduction_grade':'SOURCEFREE_FICTIONAL_HYPOTHESIS',
        'questionnaire_as_live_behavior':('UNPROVEN_WITHOUT_BLIND_SURVEY_RECONSTRUCTION'
                                         if answers else 'NO_SOURCE_INSTRUMENT_SUPPLIED'),
        'not_real_respondent_psyche':True}
    person['unknowns'].extend(['private_respondent_life_is_unidentified',
        'causal_explanation_of_survey_answers_unproved'] if answers else
        ['fictional_antecedents_underidentified','no_source_instrument_supplied'])
    return person


def interview_readout(person,instrument):
    """Test whether initial constitution supplies independently generatable answers.
    Direct asserted-answer recovery is flagged, NOT celebrated as independent.
    """
    responses={};quality={}
    for q in instrument:
        forms=[f for f in person['forms'].values() if f.get('object')==q]
        if forms:
            # Model provider must define an operational evaluator to graduate.
            with_answer=[f for f in forms if 'asserted_answer' in f]
            if with_answer:
                responses[q]=with_answer[0]['asserted_answer']
                quality[q]='DIRECT_ANSWER_LEAKAGE_NOT_INDEPENDENT'
            else:
                quality[q]='NO_INDEPENDENT_OPERATIONAL_EVALUATOR'
        else:quality[q]='NO_FORM'
    return {'responses':responses,'evidence_quality':quality,
        'independent_whole_respondent_correspondence':'NOT_DEMONSTRATED',
        'grade':GRADE}


def select_staged_counterpart(world,mother,source,semantic,existing_actors=None):
    offers=situated_family_pathways(world,mother,source,existing_actors)
    if not offers:raise ValueError('FAMILY_NO_SITUATED_PATHWAY')
    selection=semantic.proposal('family_pathway_selection',{
        'mother':copy(mother),'selection_clock':world['clock'],
        'maternal_proposal_state_digest':source['maternal_proposal_state_digest'],
        'eligible_pathways':copy(offers),
        'analyst_candidate_selection_not_maternal_consent':True,
        'other_candidate_private_sources_excluded':True,'grade':FAMILY_GRADE})
    if selection.get('pathway_id') is None:return None
    matches=[x for x in offers if x['id']==selection.get('pathway_id')]
    if len(matches)!=1:raise ValueError('FAMILY_UNISSUED_PATHWAY_SELECTION')
    x=next(x for x in source['candidates'] if x['id']==matches[0]['id'])
    if x['prior_shared_effects']=='RETAIN_EXISTING_ACTUAL_HISTORY':
        father=_existing_counterpart(world,x,existing_actors)
        if father is None:raise ValueError('FAMILY_EXISTING_COUNTERPART_NOT_SITUATED')
        return x,father
    father=construct_parent(x['counterpart_id'],x['counterpart_name'],
                            x['counterpart_packet'],semantic)
    father['location']=x['intersection_site']
    father['initialization']['conditional_genealogy_scope']=FAMILY_GRADE
    father['initialization']['prior_shared_world_effects']='UNKNOWN_NOT_ADMITTED'
    return x,father
