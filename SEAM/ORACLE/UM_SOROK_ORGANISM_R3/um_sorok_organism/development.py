"""Research-only psychological afterlife: typed *fictional* formation and rewiring.

This is not CAN/ADP native authority. Every admitted form is actor-specific, bound
by actual experienced event, scoped, graded, and revisable. No LLM may edit an
objective world fact or another actor's state here.
"""
from .types import stable_id, copy, GRADE
from .psychodynamics import validate_tendencies
from .relational_metabolism import (
    RELATIONS, link_ref, validate_motif, admit_motif, InvalidRelationalMotif,
    qualify_lived_cross_context_revaluation,
)
from .organism import ACTIONS
from .practical_difference import validate_expected_difference, appraise_expected_difference
from .expectation_afterlife import admit_activity_affect, admit_expressive_practice
from .preproject_agency import admit_preproject_anticipation, revise_preproject_anticipation
from .reflective_regulation import (acquire_reflective_regulation, admit_private_possible_end,
                                    private_end_ground, qualified_ordinary_affect_memory, private_trial_path_matches)
from .attention_field import (received_undertaking_attention, received_correspondence_attention,
                              received_focal_encounter)
from .practical_powers import admit_repair_technique, active_repair_technique
from .historical_self_organization import (
    acquire_orientation, revise_orientation, acquire_operative_self,
    revise_operative_self, admit_lived_directional_orientation)
from .psychic_genesis import (admit_contrast_end, possible_dependency_project_takeups,
                             PRODUCTIVE_VOCAL_FAMILY, possible_productive_vocal_takeups)
from .activity import (possible_ordinary_context_transfers, possible_productive_witness_reorganizations, possible_provisioning_reorganizations,
                       possible_commons_provisioning_reorganizations,
                        possible_dependency_project_reorganizations,
                       possible_dependency_means_revisions, admit_interactivity_relation,
                       possible_lexical_project_revaluations)
from .joint_practice_genesis import admit_joint_practice
from .care_commitment_genesis import admit_care_commitment, admit_care_practice_revision
from .cultural_mediation import (
    admit_cultural_reference,admit_reference_revision)
from .social_vocal_development import admit_vocal_coordination
from .prospective_horizon import record_possible_end_trial
from .unintended_goods import (possible_unintended_goods, qualify_incidental_object_takeup,
                               possible_cross_object_significance)
from .historical_new_direction import (possible_independent_directions, world_qualified_independent_directions,
    is_direction_basis, RELIEF_KIND, world_relief_direction_standing)
from .functional_correspondence import (admit_functional_correspondence,
                                         admit_functional_revision)
from .material_investments import admit_material_investment
from .co_regulation_history import (
    admit_co_regulation, admit_co_regulation_revision)
from .plural_care_paths import admit_reopening
from .institutional_procedure_learning import (
    admit_public_procedure_expectation, admit_notice_expectation, admit_notice_revision,
    qualify_lived_institutional_difference,
)
from .routine_sources import admit_recurrent_routine, admit_routine_revision
import math
from .historical_formation import qualify_formation, install_source_links, qualify_new_undertaking, InvalidHistoricalFormation

class InvalidDevelopment(ValueError): pass


def _text_list(value,error):
    if not isinstance(value,list) or any(not isinstance(x,str) for x in value):
        raise InvalidDevelopment(error)
    return value

ALLOWED={'ADD_FORM','LINK_FORMS','DIFFERENTIATE','CHANGE_RECRUITMENT_SCOPE',
         'CHANGE_STRENGTH','SET_DORMANT','REACTIVATE','REORGANIZE_PROJECT',
         'TRACE','MEMORY','ACCESS_DECREASE','ACCESS_RESTORE','ACTOR_SELF_MODEL','ADD_PROJECT','CHANGE_OTHER_MODEL','LINK_ACTIVITY',
         'ACQUIRE_COMPOSITION_METHOD','ACQUIRE_RELATIONAL_MOTIF',
         'REVALUE_RELATION','REORGANIZE_RELATIONAL_MOTIF',
         'NOTICE_POSSIBLE_END','NOTICE_PRIVATE_POSSIBLE_END','TAKE_UP_POSSIBLE_END',
         'APPRAISE_EXPECTED_DIFFERENCE','ACQUIRE_ACTIVITY_AFFECT','REVISE_ACTIVITY_AFFECT','ACQUIRE_INTERACTIVITY_RELATION','ACQUIRE_EXPRESSIVE_PRACTICE','ACQUIRE_PREPROJECT_ANTICIPATION',
         'REVISE_PREPROJECT_ANTICIPATION','ACQUIRE_REFLECTIVE_REGULATION',
         'RECORD_POSSIBLE_END_TRIAL','ACQUIRE_FUNCTIONAL_CORRESPONDENCE',
         'REVISE_FUNCTIONAL_CORRESPONDENCE',
         'INVEST_MATERIAL_OBJECT','ACQUIRE_CO_REGULATION_ORIENTATION',
         'REVISE_CO_REGULATION_ORIENTATION',
         'ACQUIRE_HISTORICAL_ORIENTATION','ACQUIRE_LIVED_DIRECTIONAL_ORIENTATION',
         'REVISE_HISTORICAL_ORIENTATION',
         'REVISE_OPERATIVE_SELF_ORGANIZATION',
         'REOPEN_CO_REGULATION_ORIENTATION',
         'ACQUIRE_SITUATED_PUBLIC_PROCEDURE_EXPECTATION',
         'ACQUIRE_NOTICE_EXPECTATION','REVISE_NOTICE_EXPECTATION',
         'ACQUIRE_GENETIC_POSSIBLE_END',
         'ACQUIRE_CONDITIONAL_JOINT_PRACTICE',
         'ACQUIRE_COSTLY_CARE_PRACTICE','REVISE_COSTLY_CARE_PRACTICE','ACQUIRE_RECURRENT_ROUTINE','REVISE_RECURRENT_ROUTINE',
         'ACQUIRE_SITUATED_CULTURAL_REFERENCE',
         'REVISE_SITUATED_CULTURAL_REFERENCE',
         'ACQUIRE_SOCIAL_VOCAL_COORDINATION','ACQUIRE_REPAIR_TECHNIQUE','NO_CHANGE'}
KINDS={'MEDIATOR','TENSION','PRACTICE','EXPECTATION','DISCRIMINATION','RELATIONAL_INVESTMENT'}
# The typed historic PRE-A0 relational family is supplied by the
# owner-adjacent sourcefree relational read, not redefined locally.


def validate_project_status(value):
    if type(value) is not str or value not in ('active','inactive','dormant','suspended','ended','completed','abandoned'):
        raise InvalidDevelopment('INVALID_PROJECT_LIFECYCLE')
    return value


def validate_activity_priority(value):
    # Project importance is deliberately NOT capped at 1: existing acquired
    # purposes may have intense salience. It must, however, be a finite,
    # nonnegative number or it corrupts situated ranking and possibility.
    if (isinstance(value,bool) or not isinstance(value,(int,float)) or
            not math.isfinite(value) or value<0):
        raise InvalidDevelopment('INVALID_ACTIVITY_PRIORITY')
    return value


def admit(actor,experience,event_ref,candidates,*,issued_trial=None,issued_relation_revisions=(),issued_lived_affects=(),issued_course_affect_revisions=(),issued_related_self=(),issued_received_courses=(),issued_affective_motifs=(),issued_aggregate_practice_sources=(),issued_ordinary_course_end_bases=(),issued_ordinary_course_takeups=(),issued_co_regulation=(),issued_plural_care=(),issued_reopened_care=(),issued_co_regulation_revision=(),issued_exercised_coregulation_sources=(),issued_vocal_livelihood_sources=(),issued_vocal_reproduction_sources=(),issued_material_cultural_interactivity=(),issued_material_cultural_reconstitutions=(),issued_statement_methods=(),issued_statement_method_applications=(),issued_statement_method_uses=(),issued_contextual_meanings=(),issued_recurrent_formations=(),issued_symbolic_recognitions=(),issued_symbolic_participations=(),issued_recurrent_work_care=(),issued_remunerated_work_care=None,issued_work_care_obstructions=(),issued_care_explorations=(),vocal_world=None,issued_symbolic_means=None):
    """Atomic actor-owned admission; an issued trial cannot become its own motive.

    Preserve R3's one actual trial recorder and R13/R18's separate issuer
    and durable-project protections. A semantic candidate is never a ticket.
    """
    if type(candidates) is not list or any(type(c) is not dict for c in candidates):
        raise InvalidDevelopment('INVALID_DEVELOPMENT_CANDIDATES')
    from .co_regulation_history import require_issued_care_candidates
    try:
        require_issued_care_candidates(actor,candidates,issued_co_regulation=issued_co_regulation,issued_plural_care=issued_plural_care,issued_reopened_care=issued_reopened_care,issued_co_regulation_revision=issued_co_regulation_revision)
    except ValueError as error:
        raise InvalidDevelopment(str(error)) from error
    records=[c for c in candidates if c.get('kind')=='RECORD_POSSIBLE_END_TRIAL']
    if records and (issued_trial is None or len(records)!=1
                    or records[0].get('trial')!=issued_trial):
        raise InvalidDevelopment('UNISSUED_POSSIBLE_END_TRIAL')

    if issued_trial is not None:
        if (type(issued_trial) is not dict
                or issued_trial.get('actor')!=actor.get('id')):
            raise InvalidDevelopment('CURRENT_TRIAL_ISSUER_ACTOR_MISMATCH')
        # An issued exploratory operation cannot mature into a declared
        # enduring project through a synonymous generic ADD_PROJECT.
        if any(c.get('kind')=='ADD_PROJECT' or 'new_undertaking' in c for c in candidates):
            raise InvalidDevelopment('CURRENT_TRIAL_CANNOT_ACQUIRE_DURABLE_PROJECT')
        if any(c.get('kind')=='REORGANIZE_PROJECT' for c in candidates):
            raise InvalidDevelopment('CURRENT_TRIAL_CANNOT_REORGANIZE_DURABLE_PROJECT')
        if any(c.get('kind')=='TAKE_UP_POSSIBLE_END' for c in candidates):
            raise InvalidDevelopment('CURRENT_TRIAL_NOT_MATURE_MOTIVE')
        from .ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
        from .prospective_horizon import ordinary_material_play_trial_shape
        if (issued_trial.get('operation') in MATERIAL_PLAY_ACTIVITIES
                and not ordinary_material_play_trial_shape(issued_trial)):
            raise InvalidDevelopment('UNISSUED_MATERIAL_PLAY_TRIAL')
        # The two inherited ticket identities are both real historical
        # issuers: R13 used "end"; R3's prospective horizon uses
        # "possible_end" plus an optional functional bridge. Keep the
        # exact grammars, not arbitrary model-rehashed ticket strings.
        identity={'actor':actor['id'],
                  'clock':issued_trial.get('as_of_clock'),
                  'operation':issued_trial.get('operation')}
        valid_ids={
            stable_id('end_trial', {**identity,
                'end':issued_trial.get('possible_end_ref')}),
            stable_id('end_trial', {**identity,
                'possible_end':issued_trial.get('possible_end_ref'),
                'functional_bridge':issued_trial.get('functional_bridge_ref')}),
        }
        if issued_trial.get('selected_offer_option_ref') is not None:
            selected=experience.get('own_practical_selection') or {}
            offer=issued_trial.get('selected_human_food_offer_ref')
            option=issued_trial['selected_offer_option_ref']
            other=issued_trial.get('offered_by_ref')
            if (issued_trial.get('operation')!='SIGNAL'
                    or any(type(x) is not str or not x for x in (offer,option,other))
                    or selected.get('option_id')!=option
                    or selected.get('selected_human_food_offer_ref')!=offer
                    or selected.get('world_request',{}).get('addressed_party_ref')!=other):
                raise InvalidDevelopment('UNISSUED_POSSIBLE_END_OFFER_TRIAL')
            base=stable_id('end_trial',{**identity,
                'possible_end':issued_trial.get('possible_end_ref'),
                'functional_bridge':issued_trial.get('functional_bridge_ref')})
            valid_ids={stable_id('end_trial_actual_offer',{
                'trial':base,'option':option,'offer':offer})}
        if issued_trial.get('selected_occasion_option_ref') is not None:
            selected=experience.get('own_practical_selection') or {}
            course=selected.get('selected_ordinary_occasion_course') or {}
            option=issued_trial['selected_occasion_option_ref'];request=issued_trial.get('selected_occasion_world_request');terms=issued_trial.get('selected_occasion_terms')
            material_play=ordinary_material_play_trial_shape(issued_trial)
            if (issued_trial.get('operation')!='OFFER_ORDINARY_OCCASION' and not material_play
                    or issued_trial.get('selected_offer_option_ref') is not None
                    or type(option) is not str or type(request) is not dict or type(terms) is not dict
                    or selected.get('option_id')!=option or selected.get('world_request')!=request
                    or course.get('occasion_terms')!=terms):
                raise InvalidDevelopment('UNISSUED_POSSIBLE_END_ORDINARY_OFFER_TRIAL')
            base=stable_id('end_trial',{**identity,'possible_end':issued_trial.get('possible_end_ref'),
                    'functional_bridge':issued_trial.get('functional_bridge_ref')})
            if material_play and (selected.get('possible_end_trial')!=issued_trial
                    or course.get('grounds_status')!='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION'):
                raise InvalidDevelopment('UNISSUED_MATERIAL_PLAY_TRIAL')
            ticket_kind='end_trial_ordinary_material_play' if material_play else 'end_trial_ordinary_offer'
            valid_ids={stable_id(ticket_kind,{'trial':base,'option':option,'request':request,'terms':terms})}
        if issued_trial.get('selected_ambient_option_ref') is not None:
            from .ambient_sensory import is_ambient_ref
            selected=experience.get('own_practical_selection') or {}
            option=issued_trial['selected_ambient_option_ref'];feature=issued_trial.get('selected_ambient_feature_ref')
            if (issued_trial.get('operation')!='ORIENT' or type(option) is not str or not is_ambient_ref(feature)
                    or issued_trial.get('selected_occasion_option_ref') is not None or issued_trial.get('selected_offer_option_ref') is not None
                    or selected.get('option_id')!=option or selected.get('world_request')!={'operation':'ORIENT','addressed_party_ref':None,'material_object_ref':feature}):
                raise InvalidDevelopment('UNISSUED_POSSIBLE_END_AMBIENT_TRIAL')
            base=stable_id('end_trial',{**identity,'possible_end':issued_trial.get('possible_end_ref'),
                'functional_bridge':issued_trial.get('functional_bridge_ref')})
            valid_ids={stable_id('end_trial_ambient_orientation',{'trial':base,'option':option,'feature':feature})}
        if issued_trial.get('open_situated_correspondence_basis') is not None:
            from .functional_correspondence import received_open_situated_correspondence
            ends=[e for e in actor.get('possible_ends',[]) if e['id']==issued_trial.get('possible_end_ref')]
            if (len(ends)!=1 or not received_open_situated_correspondence(actor,ends[0],issued_trial,experience)
                    or issued_trial.get('functional_bridge_ref') is not None or issued_trial.get('selected_offer_option_ref') is not None):
                raise InvalidDevelopment('UNISSUED_OPEN_SITUATED_CORRESPONDENCE_TRIAL')
            base=stable_id('end_trial',{**identity,'possible_end':issued_trial['possible_end_ref'],'functional_bridge':None})
            valid_ids={stable_id('open_end_trial',{'trial':base,'basis':issued_trial['open_situated_correspondence_basis']['id']})}
        if (type(issued_trial.get('trial_id')) is not str
                or issued_trial['trial_id'] not in valid_ids):
            raise InvalidDevelopment('UNISSUED_POSSIBLE_END_TRIAL')
        # A physical event can be tried for at most one possible end;
        # copying it into a different end's history cannot multiply lives.
        if any(t.get('event_ref')==event_ref
               for end in actor.get('possible_ends',[])
               for t in end.get('trial_history',[]) if type(t) is dict):
            raise InvalidDevelopment('POSSIBLE_END_TRIAL_EVENT_ALREADY_CONSUMED')
        if not records:
            # A genuine sourcefree direct issuer call still records a trial;
            # runtime's explicit inserted R3 record is accepted only if it
            # matches the frozen ticket. Never record it twice.
            candidates=[{'kind':'RECORD_POSSIBLE_END_TRIAL',
                         'trial':copy(issued_trial)}]+candidates
    candidate_actor=copy(actor)
    result=_admit_in_place(candidate_actor,experience,event_ref,candidates,**({'vocal_world':vocal_world} if vocal_world is not None else {}),**({'issued_symbolic_means':issued_symbolic_means} if issued_symbolic_means is not None else {}),**({'issued_remunerated_work_care':issued_remunerated_work_care} if issued_remunerated_work_care is not None else {}),issued_relation_revisions=issued_relation_revisions,issued_lived_affects=issued_lived_affects,issued_course_affect_revisions=issued_course_affect_revisions,issued_related_self=issued_related_self,issued_received_courses=issued_received_courses,issued_affective_motifs=issued_affective_motifs,issued_aggregate_practice_sources=issued_aggregate_practice_sources,issued_ordinary_course_end_bases=issued_ordinary_course_end_bases,issued_ordinary_course_takeups=issued_ordinary_course_takeups,issued_exercised_coregulation_sources=issued_exercised_coregulation_sources,issued_vocal_livelihood_sources=issued_vocal_livelihood_sources,issued_vocal_reproduction_sources=issued_vocal_reproduction_sources,issued_material_cultural_interactivity=issued_material_cultural_interactivity,issued_material_cultural_reconstitutions=issued_material_cultural_reconstitutions,issued_statement_methods=issued_statement_methods,issued_statement_method_applications=issued_statement_method_applications,issued_statement_method_uses=issued_statement_method_uses,issued_contextual_meanings=issued_contextual_meanings,**({'issued_recurrent_formations':issued_recurrent_formations} if issued_recurrent_formations else {}),**({'issued_symbolic_recognitions':issued_symbolic_recognitions} if issued_symbolic_recognitions else {}),**({'issued_symbolic_participations':issued_symbolic_participations} if issued_symbolic_participations else {}),**({'issued_recurrent_work_care':issued_recurrent_work_care} if issued_recurrent_work_care else {}),**({'issued_work_care_obstructions':issued_work_care_obstructions} if issued_work_care_obstructions else {}),**({'issued_care_explorations':issued_care_explorations} if issued_care_explorations else {}))
    actor.clear()
    actor.update(candidate_actor)
    return result


def possible_practice_memory_access_decrease(actor,experience,event_ref):
    """ADP-016-inspired bounded sourcefree proposal, not a forgetting law.

    A later independently selected exercise of an already acquired technical
    organization can occasion optional reduced episodic accessibility. The
    retained memory and exact formation ancestry do not become the technique,
    and the technique does not depend on recalling them. No age-based decay.
    """
    if experience.get('own_action')=='WAIT':
        from .historical_memory_access import possible_compared_memory_access_decrease
        return possible_compared_memory_access_decrease(actor,experience,event_ref)
    if (experience.get('actor')!=actor['id'] or not experience.get('participated')
            or experience.get('own_action')!='REPAIR' or experience.get('status')!='PERFORMED'):
        return []
    selection=experience.get('own_practical_selection') or {}
    if selection.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT':return []
    loc=experience.get('location')
    facility=active_repair_technique(actor,loc)
    if not facility or experience.get('performed_repair_technique_ref_analytic_only')!=facility['id']:
        return []
    rows=[x for x in actor.get('power_exercises',[])
          if x.get('event_ref')==event_ref and x.get('experience_ref')==experience.get('ref')
          and x.get('actor')==actor['id'] and x.get('own_selected_repair_sign_ref')
          and x.get('worked_object_ref') not in facility['basis']['distinct_worked_objects']]
    if len(rows)!=1:return []
    row=rows[0]
    source=facility['basis']['event_refs'][-1]
    origins=[x for x in actor.get('power_exercises',[])
             if x.get('id')==facility['basis']['later_exercise_ref']
             and x.get('event_ref')==source and x.get('actor')==actor['id']
             and x.get('event_clock',0)<experience['clock']]
    if len(origins)!=1:return []
    candidates=[]
    for m in actor.get('memories',[]):
        if (m.get('status')!='ACTOR_ACCESSIBLE' or m.get('origin')!=[source]
                or m.get('experience')!=origins[0]['experience_ref']
                or not isinstance(m.get('content'),str) or not m['content'].strip()
                or not isinstance(m.get('id'),str)):continue
        basis={'actor':actor['id'],'memory_ref':m['id'],'technique_ref':facility['id'],
               'formation_event_ref':source,'later_exercise_ref':row['id'],
               'later_event_ref':event_ref,'received_sign_ref':row['own_selected_repair_sign_ref'],
               'location':loc}
        candidates.append({'kind':'ACCESS_DECREASE','basis':basis})
        if len(candidates)>=8:break
    return candidates


def _admit_in_place(actor,experience,event_ref,candidates,*,issued_relation_revisions=(),issued_lived_affects=(),issued_course_affect_revisions=(),issued_related_self=(),issued_received_courses=(),issued_affective_motifs=(),issued_aggregate_practice_sources=(),issued_ordinary_course_end_bases=(),issued_ordinary_course_takeups=(),issued_exercised_coregulation_sources=(),issued_vocal_livelihood_sources=(),issued_vocal_reproduction_sources=(),issued_material_cultural_interactivity=(),issued_material_cultural_reconstitutions=(),issued_statement_methods=(),issued_statement_method_applications=(),issued_statement_method_uses=(),issued_contextual_meanings=(),issued_recurrent_formations=(),issued_symbolic_recognitions=(),issued_symbolic_participations=(),issued_recurrent_work_care=(),issued_remunerated_work_care=None,issued_work_care_obstructions=(),issued_care_explorations=(),vocal_world=None,issued_symbolic_means=None):
    """Mutates only the stage copy; caller commits atomically with world.

    A proposal is admissible only after an event actually occurred to which the
    actor had a qualified exposure. This is *fictional sourcefree* admission,
    not validation of an empirical human-learning law.
    """
    if experience.get('actor')!=actor['id'] or not event_ref:
        raise InvalidDevelopment('ACTOR_OR_EVENT_IDENTITY_MISMATCH')
    if not experience.get('participated') and not experience.get('perceived_cues'):
        if candidates: raise InvalidDevelopment('NO_ACTOR_EXPERIENCE')
    report=[]
    for idx,c in enumerate(candidates):
        op=c.get('kind')
        if op not in ALLOWED: raise InvalidDevelopment('UNKNOWN_PSYCHIC_OPERATION')
        if 'cross_context_self_basis' in c and op!='ACTOR_SELF_MODEL':raise InvalidDevelopment('CROSS_CONTEXT_SELF_REQUIRES_OPERATIVE_ADMISSION')
        if 'cross_context_self_revision_basis' in c and op!='REVISE_OPERATIVE_SELF_ORGANIZATION':raise InvalidDevelopment('CROSS_CONTEXT_SELF_REVISION_UNQUALIFIED')
        if 'private_self_revision_basis' in c and op!='REVISE_OPERATIVE_SELF_ORGANIZATION':raise InvalidDevelopment('PRIVATE_SELF_REVISION_UNQUALIFIED')
        if 'addressed_private_self_revision_basis' in c and op!='REVISE_OPERATIVE_SELF_ORGANIZATION':raise InvalidDevelopment('ADDRESSED_PRIVATE_SELF_REVISION_UNQUALIFIED')
        if 'self_affect_mediation_basis' in c and op!='ACQUIRE_HISTORICAL_ORIENTATION':raise InvalidDevelopment('SELF_AFFECT_MEDIATION_UNQUALIFIED')
        if 'received_event_memory_ref' in c and op!='MEMORY':raise InvalidDevelopment('RECEIVED_EVENT_MEMORY_UNQUALIFIED')
        if 'ordinary_course_end_basis' in c and op!='NOTICE_POSSIBLE_END':raise InvalidDevelopment('ORDINARY_COURSE_END_REQUIRES_TYPED_ADMISSION')
        if 'material_play_end_basis' in c and op!='NOTICE_POSSIBLE_END':raise InvalidDevelopment('MATERIAL_PLAY_END_REQUIRES_TYPED_ADMISSION')
        if 'material_play_investment_basis' in c and op!='INVEST_MATERIAL_OBJECT':raise InvalidDevelopment('MATERIAL_PLAY_INVESTMENT_REQUIRES_TYPED_ADMISSION')
        if 'material_play_reconstitution_basis' in c and op!='INVEST_MATERIAL_OBJECT':raise InvalidDevelopment('MATERIAL_PLAY_RECONSTITUTION_REQUIRES_TYPED_ADMISSION')
        if any(k in c for k in ('cross_object_play_basis','cross_object_play_meaning')) and op!='INVEST_MATERIAL_OBJECT':raise InvalidDevelopment('CROSS_OBJECT_PLAY_REQUIRES_TYPED_ADMISSION')
        if any(k in c for k in ('material_affect_play_basis','affect_play_meaning')) and op!='INVEST_MATERIAL_OBJECT':raise InvalidDevelopment('MATERIAL_AFFECT_PLAY_REQUIRES_TYPED_ADMISSION')
        if 'ordinary_course_takeup_basis' in c and op!='TAKE_UP_POSSIBLE_END':raise InvalidDevelopment('ORDINARY_COURSE_TAKEUP_REQUIRES_TYPED_ADMISSION')
        if 'private_product_ref' in c and op!='MEMORY':raise InvalidDevelopment('PRIVATE_PRODUCT_MEMORY_UNQUALIFIED')
        if op=='NO_CHANGE':report.append({'kind':op,'status':'VALID_NO_CHANGE'});continue
        evidence={'event':event_ref,'actor':actor['id'],'experience_ref':experience['ref'],
                  'grade':GRADE,'semantic_hypothesis':True}
        if op in ('ADD_FORM','DIFFERENTIATE'):
            form=copy(c.get('form',{}))
            if 'lived_affect' in form:raise InvalidDevelopment('LIVED_AFFECT_REQUIRES_TYPED_ADMISSION')
            if form.get('kind') not in KINDS or not form.get('cues') or not isinstance(form.get('enables',[]),list):
                raise InvalidDevelopment('FORM_UNQUALIFIED')
            ident=form.get('id') or stable_id('form',{'actor':actor['id'],'event':event_ref,'index':idx,'content':form})
            if ident in actor['forms']:raise InvalidDevelopment('DUPLICATE_FORM_ID')
            validate_tendencies(form)
            if any(not isinstance(op,str) or op not in ACTIONS for op in form.get('enables',[])):
                raise InvalidDevelopment('UNSUPPORTED_ACQUIRED_OPERATION')
            formation=None
            if 'formation_basis' in c or 'source_links' in c or 'new_undertaking' in c or 'witnessed_relation_model_ref' in c or 'relational_revaluation' in c or 'collective_opening_basis_ref' in c or 'resumed_care_basis_ref' in c or 'witnessed_autonomy_basis_ref' in c or 'cross_setting_concern_basis_ref' in c or 'work_care_basis_ref' in c or 'work_care_obstruction_basis_ref' in c or form['kind']=='TENSION' or form.get('tendencies'):
                try:formation, source_links=qualify_formation(actor,experience,event_ref,c,form,**({'symbolic_world':vocal_world,'issued_symbolic_means':issued_symbolic_means} if isinstance(c.get('new_undertaking'),dict) and 'symbolic_means_basis_ref' in c['new_undertaking'] and (vocal_world is not None or issued_symbolic_means is not None) else {}),issued_aggregate_practice_sources=issued_aggregate_practice_sources,issued_exercised_coregulation_sources=issued_exercised_coregulation_sources,issued_vocal_livelihood_sources=issued_vocal_livelihood_sources,issued_vocal_reproduction_sources=issued_vocal_reproduction_sources,issued_material_cultural_reconstitutions=issued_material_cultural_reconstitutions,issued_statement_method_uses=issued_statement_method_uses,issued_contextual_meanings=issued_contextual_meanings,**({'issued_recurrent_formations':issued_recurrent_formations} if isinstance(c.get('formation_basis'),dict) and 'recurrent_configuration_basis_ref' in c['formation_basis'] else {}),**({'issued_symbolic_recognitions':issued_symbolic_recognitions} if isinstance(c.get('formation_basis'),dict) and 'symbolic_recognition_basis_ref' in c['formation_basis'] else {}),**({'issued_symbolic_participations':issued_symbolic_participations} if isinstance(c.get('formation_basis'),dict) and 'symbolic_participation_basis_ref' in c['formation_basis'] else {}))
                except InvalidHistoricalFormation as exc:raise InvalidDevelopment(str(exc)) from exc
                if 'witnessed_relation_model_ref' in c:
                    from .historical_relational_formation import qualify_reconstitution
                    try:formation['witnessed_relational_basis']=qualify_reconstitution(actor,experience,event_ref,c,form,formation)
                    except ValueError as exc:raise InvalidDevelopment(str(exc)) from exc
                if 'relational_revaluation' in c:
                    from .historical_relational_formation import qualify_revaluation
                    if 'witnessed_relational_basis' not in formation:
                        raise InvalidDevelopment('RELATIONAL_REVALUATION_REQUIRES_WITNESSED_FORM')
                    try:
                        revision=qualify_revaluation(actor,experience,c,form,formation,formation['witnessed_relational_basis'])
                    except ValueError as exc:raise InvalidDevelopment(str(exc)) from exc
                    formation['witnessed_relational_basis']['later_relational_revaluation']=revision
                if 'collective_opening_basis_ref' in c:
                    from .historical_collective_formation import qualify_collective_formation
                    try:formation['collective_opening_basis']=qualify_collective_formation(actor,experience,event_ref,c,form,formation)
                    except ValueError as exc:raise InvalidDevelopment(str(exc)) from exc
                if 'resumed_care_basis_ref' in c:
                    from .historical_recovery_formation import qualify_recovery_formation
                    try:formation['resumed_care_basis']=qualify_recovery_formation(actor,experience,event_ref,c,form,formation)
                    except ValueError as exc:raise InvalidDevelopment(str(exc)) from exc
                if 'witnessed_autonomy_basis_ref' in c:
                    from .historical_witnessed_autonomy import qualify_autonomy_formation
                    try:formation['witnessed_autonomy_basis']=qualify_autonomy_formation(actor,experience,event_ref,c,form,formation)
                    except ValueError as exc:raise InvalidDevelopment(str(exc)) from exc
                if 'cross_setting_concern_basis_ref' in c:
                    from .historical_cross_setting import qualify_cross_setting_concern
                    try:formation['cross_setting_concern_basis']=qualify_cross_setting_concern(actor,experience,event_ref,c,form,formation)
                    except ValueError as exc:raise InvalidDevelopment(str(exc)) from exc
                if 'work_care_basis_ref' in c:
                    from .historical_work_care import qualify_work_care
                    try:formation['work_care_basis']=qualify_work_care(actor,experience,event_ref,c,form,formation,**({'issued_recurrent_work_care':issued_recurrent_work_care} if issued_recurrent_work_care else {}),**({'issued_remunerated_work_care':issued_remunerated_work_care} if issued_remunerated_work_care is not None else {}))
                    except ValueError as exc:raise InvalidDevelopment(str(exc)) from exc
                if 'work_care_obstruction_basis_ref' in c:
                    from .historical_work_care import qualify_work_care_obstruction
                    try:formation['work_care_obstruction_basis']=qualify_work_care_obstruction(actor,experience,event_ref,c,form,formation,issued_work_care_obstructions)
                    except ValueError as exc:raise InvalidDevelopment(str(exc)) from exc
                if 'care_exploration_basis_ref' in c:
                    from .historical_received_care_affect import qualify_care_exploration
                    try:formation['care_exploration_basis']=qualify_care_exploration(actor,experience,event_ref,c,form,formation,issued_care_explorations)
                    except ValueError as exc:raise InvalidDevelopment(str(exc)) from exc
                if 'plural_care_configuration_basis_ref' in c:
                    from .historical_received_care_affect import qualify_plural_care_configuration
                    try:formation['plural_care_configuration_basis']=qualify_plural_care_configuration(actor,experience,event_ref,c,form,formation,issued_care_explorations)
                    except ValueError as exc:raise InvalidDevelopment(str(exc)) from exc
                form['historical_formation']=formation
            form.update({'id':ident,'actor':actor['id'],'origin':[event_ref],
                         'grade':GRADE,'lifecycle':form.get('lifecycle','ACTIVE'),
                         'evidence':evidence})
            form.setdefault('scope',{})
            form.setdefault('access','tacit')
            form.setdefault('strength',.4)
            form.setdefault('body_min',0)
            undertaking=None
            if 'new_undertaking' in c:
                try:undertaking=qualify_new_undertaking(actor,experience,event_ref,c,form,formation)
                except InvalidHistoricalFormation as exc:raise InvalidDevelopment(str(exc)) from exc
                # This link is admitted atomically with the new form and end;
                # it is not a claimed prior project or an exercised future act.
                formation['new_undertaking_ref']=undertaking['id']
                actor['projects'].append(undertaking)
            actor['forms'][ident]=form
            if formation is not None:install_source_links(actor,ident,source_links,formation)
            if 'relational_revaluation' in c:
                # The earlier form stands; a newly recruited differentiation
                # can restrain it through the incumbent inhibition graph.
                revision=formation['witnessed_relational_basis']['later_relational_revaluation']
                link={'source':ident,'target':revision['predecessor_form_ref'],
                      'relation':revision['relation'],'contexts':[experience['location']],
                      'origin':[event_ref],'evidence':copy(revision),'grade':GRADE}
                link['id']=link_ref(link)
                actor['links'].append(link)
            report.append({'kind':op,'form':ident,'status':'ADMITTED_SOURCEFREE_FICTIONAL',
                           **({'historical_formation':copy(formation)} if formation is not None else {})})
        elif op=='LINK_FORMS':
            a,b=c.get('source'),c.get('target')
            if a not in actor['forms'] or b not in actor['forms'] or c.get('relation') not in RELATIONS:
                raise InvalidDevelopment('UNRESOLVED_LINK')
            _text_list(c.get('contexts',[]),'INVALID_LINK_CONTEXTS')
            link={'source':a,'target':b,'relation':c['relation'],
                  'contexts':c.get('contexts',[]),'origin':[event_ref],
                  'evidence':evidence,'grade':GRADE}
            link['id']=link_ref(link)
            if not any(link_ref(old)==link['id'] for old in actor['links']):
                actor['links'].append(link)
            report.append({'kind':op,'from':a,'to':b,'status':'ADMITTED_SOURCEFREE_FICTIONAL'})
        elif op=='ACQUIRE_RELATIONAL_MOTIF':
            try:
                motif=admit_motif(actor,c,event_ref,experience,idx)
                if 'affective_motif_basis_ref' in c:
                    from .relational_metabolism import admit_affective_motif
                    admit_affective_motif(actor,motif,c,issued_affective_motifs)
            except InvalidRelationalMotif as exc:
                raise InvalidDevelopment(str(exc)) from exc
            actor.setdefault('relational_motifs',[]).append(motif)
            report.append({'kind':op,'motif':motif['id'],
                           'status':'ADMITTED_SOURCEFREE_RELATIONAL_FORMATION'})
        elif op=='REVALUE_RELATION' and 'lived_care_authority_basis' in c:
            from .relational_metabolism import qualify_care_authority_revaluation
            try:
                revision=qualify_care_authority_revaluation(actor,experience,event_ref,c)
            except InvalidRelationalMotif as exc:
                raise InvalidDevelopment(str(exc)) from exc
            link=next(x for x in actor['links'] if link_ref(x)==c['relation_id'])
            link.setdefault('id',c['relation_id'])
            # Owner records order within this atomic development batch.
            revision['admission_ordinal']=idx
            link.setdefault('contextual_revaluations',[]).append(revision)
            report.append({'kind':op,'relation':link['id'],'status':'ADMITTED_CONTEXTUAL_CARE_AUTHORITY_REVALUATION'})
        elif op=='REVALUE_RELATION':
            # The old relation remains in exact in-actor ancestry; replacement
            # changes how its endpoints become meaningful *now*, never the
            # fact that an earlier interpretation once operated.
            ident=c.get('relation_id')
            matches=[l for l in actor['links'] if link_ref(l)==ident]
            if len(matches)!=1 or c.get('new_relation') not in RELATIONS:
                raise InvalidDevelopment('UNQUALIFIED_RELATIONAL_REVALUATION')
            link=matches[0]
            contexts=c.get('contexts',link.get('contexts',[]))
            if (type(contexts) is not list or len(contexts)>20 or
                    not all(type(x) is str for x in contexts)):
                raise InvalidDevelopment('INVALID_RELATIONAL_REVALUATION_SCOPE')
            old={'relation':link['relation'],'contexts':copy(link.get('contexts',[])),
                 'event':event_ref,'prior_origin':copy(link.get('origin',[])),
                 'admission_ordinal':idx}
            if link.get('historically_reconstitutive_edge'):
                from .historical_formation import qualify_reconstitutive_relation_revision
                try:
                    old['reconstitutive_revision']=qualify_reconstitutive_relation_revision(
                        actor,link,experience,event_ref,c,issued_relation_revisions)
                except InvalidHistoricalFormation as exc:raise InvalidDevelopment(str(exc)) from exc
                revision=old['reconstitutive_revision']
                if 'shared_origin_contexts' in revision['basis']:
                    # The owner-qualified target may differ from the site of
                    # an actual private comparison. This is a psychic scope,
                    # not an assertion of a world occurrence at that site.
                    site=revision['basis']['contexts'][0]
                    link.setdefault('contextual_revaluations',[]).append({**revision,
                        'event_ref':event_ref,'experience_ref':experience['ref'],'location':site,
                        'previous_relation':revision['basis']['previous_relation'],'admission_ordinal':idx,'grade':GRADE})
                    report.append({'kind':op,'relation':ident,'status':'ADMITTED_CONTEXTUAL_RECONSTITUTIVE_RELATION_REVISION'})
                    continue
            elif 'reconstitution_basis_ref' in c:
                raise InvalidDevelopment('RECONSTITUTIVE_RELATION_REVISION_FOREIGN_EDGE')
            if 'lived_institutional_difference' in c:
                # A contradiction in actually experienced public practices
                # may occasion a different *personal* relation. The model
                # chooses the new relation; the owner verifies two separately
                # lived material sources and retains both historical cuts.
                if (event_ref in link.get('origin',[]) or
                        c['new_relation']==link['relation']):
                    raise InvalidDevelopment(
                        'R24_NOT_A_LATER_RELATIONAL_REVALUATION')
                try:
                    difference=qualify_lived_institutional_difference(
                        actor,experience,event_ref,
                        c['lived_institutional_difference'])
                except ValueError as exc:
                    raise InvalidDevelopment(str(exc)) from exc
                old['lived_institutional_difference']=difference
            link.setdefault('relational_history',[]).append(old)
            link.setdefault('id',ident)
            link['relation']=c['new_relation']
            # Caller cannot replace the immutable historical source of the
            # original relation; only its current actor-specific interpretation.
            link['contexts']=copy(contexts)
            link.setdefault('changes',[]).append(evidence)
            report.append({'kind':op,'relation':ident,
                           'status':'ADMITTED_SOURCEFREE_RELATIONAL_REVALUATION'})
        elif op=='REORGANIZE_RELATIONAL_MOTIF':
            ident=c.get('motif_id')
            motifs=actor.get('relational_motifs',[])
            found=next((x for x in motifs if x.get('id')==ident),None)
            if found is None:
                raise InvalidDevelopment('UNKNOWN_RELATIONAL_MOTIF')
            if 'care_authority_mediation_basis' in found or 'care_authority_lifecycle_basis' in c or 'care_authority_refunction_basis' in c:
                from .relational_metabolism import admit_care_authority_lifecycle
                try:admit_care_authority_lifecycle(actor,experience,event_ref,c,found)
                except InvalidRelationalMotif as exc:raise InvalidDevelopment(str(exc)) from exc
                report.append({'kind':op,'motif':ident,'status':('ADMITTED_SOURCEFREE_CARE_AUTHORITY_REFUNCTION' if 'care_authority_refunction_basis' in c else 'ADMITTED_SOURCEFREE_CARE_AUTHORITY_LIFECYCLE')})
                continue
            if found.get('affective_motif_origin'):
                from .relational_metabolism import revise_affective_motif
                try:revision=revise_affective_motif(actor,found,c,issued_affective_motifs,event_ref,experience)
                except InvalidRelationalMotif as exc:raise InvalidDevelopment(str(exc)) from exc
                report.append({'kind':op,'motif':ident,'revision':revision['id'],'status':'ADMITTED_SOURCEFREE_AFFECTIVE_MOTIF_REVISION'})
                continue
            if 'coactivation_revision_basis_ref' in c:
                if 'coactivation_origin' not in found:raise InvalidDevelopment('COACTIVATION_REVISION_WRONG_OWNER')
                from .relational_metabolism import revise_coactivation_motif
                try:revision=revise_coactivation_motif(actor,found,c,event_ref,experience)
                except InvalidRelationalMotif as exc:raise InvalidDevelopment(str(exc)) from exc
                report.append({'kind':op,'motif':ident,'revision':revision['id'],'status':'ADMITTED_SOURCEFREE_COACTIVATION_REVISION'})
                continue
            if ('coactivation_origin' in found or 'coenactment_association_origin' in found) and set(c)!={'kind','motif_id','status'}:
                raise InvalidDevelopment('COACTIVATION_MOTIF_REQUIRES_NEW_QUALIFIED_CONFIGURATION')
            if 'affective_motif_revision_basis_ref' in c:raise InvalidDevelopment('AFFECTIVE_MOTIF_REVISION_WRONG_OWNER')
            # Changes to an existing learned configuration are themselves
            # historically qualified, reversible in documentary history.
            cross_context_basis=None
            if 'lived_cross_context_basis' in c:
                try:
                    cross_context_basis, changed_effects=(
                        qualify_lived_cross_context_revaluation(
                            actor,experience,event_ref,c))
                except InvalidRelationalMotif as exc:
                    raise InvalidDevelopment(str(exc)) from exc
                c={'kind':op,'motif_id':ident,'effects':changed_effects}
            update=copy(found)
            for key in ('cue_terms','locations','effects','status',
                        'witnessed_source_actor_ref'):
                if key in c:update[key]=copy(c[key])
            try:validate_motif(update,actor['forms'])
            except InvalidRelationalMotif as exc:
                raise InvalidDevelopment(str(exc)) from exc
            new_witness=update.get('witnessed_source_actor_ref')
            if (new_witness != found.get('witnessed_source_actor_ref')
                    and new_witness is not None
                    and not any(isinstance(cue,dict)
                                and cue.get('source_actor')==new_witness
                                for cue in experience.get('perceived_cues',[]))):
                raise InvalidDevelopment('MOTIF_WITNESSED_OTHER_NOT_RECEIVED')
            found.setdefault('motif_history',[]).append({
                'event':event_ref,
                'previous':{key:copy(found.get(key)) for key in
                            ('cue_terms','locations','effects','status',
                             'witnessed_source_actor_ref')},
                'experience_ref':experience['ref'],'grade':GRADE})
            if cross_context_basis is not None:
                found['motif_history'][-1]['lived_cross_context_basis']=cross_context_basis
            for key in ('cue_terms','locations','effects','status',
                        'witnessed_source_actor_ref'):
                if key in c:found[key]=copy(update[key])
            report.append({'kind':op,'motif':ident,
                           'status':'ADMITTED_SOURCEFREE_MOTIF_REORGANIZATION'})
        elif op=='LINK_ACTIVITY':
            src,dst=c.get('source'),c.get('target')
            if src not in actor['forms'] or not any(p['id']==dst for p in actor['projects']):
                raise InvalidDevelopment('UNQUALIFIED_ACTIVITY_LINK')
            _text_list(c.get('contexts',[]),'INVALID_LINK_CONTEXTS')
            link={'source':src,'target':dst,'relation':'RECRUITS_ACTIVITY',
                  'contexts':c.get('contexts',[]),'origin':[event_ref],
                  'evidence':evidence,'grade':GRADE}
            if link not in actor.setdefault('activity_links',[]):actor['activity_links'].append(link)
            report.append({'kind':op,'form':src,'activity':dst,'status':'ADMITTED_SOURCEFREE_FICTIONAL'})
        elif op=='ACQUIRE_COMPOSITION_METHOD':
            # Not a pre-installed mature faculty: a proposed new organizing
            # *method* needs actual actor-performed practice now and historically
            # acquired, separately identified means to compose. The inference
            # remains fictional / underdetermined rather than an empirical law.
            refs=c.get('source_forms');operations=c.get('operations')
            if (not isinstance(refs,list) or len(set(refs))!=2 or
                len(refs)!=2 or any(x not in actor['forms'] for x in refs)):
                raise InvalidDevelopment('COMPOSITION_NEEDS_TWO_ACQUIRED_FORMS')
            if (not isinstance(operations,list) or len(operations)!=2 or
                len(set(operations))!=2 or any(x not in ACTIONS for x in operations)):
                raise InvalidDevelopment('COMPOSITION_NOT_AN_EXISTING_TWO_MEANS')
            if not all(actor['forms'][x].get('origin') for x in refs):
                raise InvalidDevelopment('COMPOSITION_MISSING_PRACTICE_HISTORY')
            if not all(any(x in actor['forms'][fid].get('enables',[]) for fid in refs)
                       for x in operations):
                raise InvalidDevelopment('COMPOSITION_MEANS_NOT_PRACTICED')
            enacted=experience.get('felt_enactment') or {}
            if (not experience.get('participated') or experience.get('status')!='PERFORMED' or
                    enacted.get('attempted_operation') not in operations):
                raise InvalidDevelopment('COMPOSITION_NEEDS_OWN_PERFORMED_ENCOUNTER')
            if not isinstance(c.get('hypothesized_end'),str) or not c['hypothesized_end']:
                raise InvalidDevelopment('COMPOSITION_END_UNSPECIFIED')
            locs=c.get('locations',[])
            if not isinstance(locs,list) or not all(isinstance(x,str) for x in locs):
                raise InvalidDevelopment('INVALID_COMPOSITION_SCOPE')
            ident=stable_id('method',{'actor':actor['id'],'event':event_ref,'index':idx,
              'forms':sorted(refs),'operations':operations,'end':c['hypothesized_end']})
            rule={'id':ident,'source_forms':copy(refs),'operations':copy(operations),
                'hypothesized_end':c['hypothesized_end'],'locations':copy(locs),
                'status':'ACTIVE','origin':[event_ref],'experience_ref':experience['ref'],
                'grade':GRADE,'meaning':'FICTIONAL_PROVISIONAL_ACQUIRED_METHOD',
                'no_inference_of_real_human_learning_law':True}
            actor.setdefault('composition_methods',[]).append(rule)
            report.append({'kind':op,'method':ident,'status':'ADMITTED_SOURCEFREE_FICTIONAL'})
        elif op=='CHANGE_RECRUITMENT_SCOPE':
            ident=c.get('form_id')
            if ident not in actor['forms']:raise InvalidDevelopment('UNKNOWN_FORM')
            new_scope=c.get('new_scope')
            if not isinstance(new_scope,dict):raise InvalidDevelopment('BAD_SCOPE')
            validate_tendencies({'scope':new_scope})
            form=actor['forms'][ident]
            form.setdefault('prior_scopes',[]).append({'scope':copy(form.get('scope',{})),'event':event_ref,
                'scope_present':'scope' in form,'new_scope':copy(new_scope),'experience_ref':experience['ref']})
            form['scope']=copy(new_scope)
            form.setdefault('changes',[]).append(evidence)
            report.append({'kind':op,'form':ident,'status':'ADMITTED_SOURCEFREE_FICTIONAL'})
        elif op=='CHANGE_STRENGTH':
            ident=c.get('form_id')
            if ident not in actor['forms']:raise InvalidDevelopment('UNKNOWN_FORM')
            delta=c.get('delta',0)
            if (isinstance(delta,bool) or not isinstance(delta,(int,float))
                    or not math.isfinite(delta) or abs(delta)>.35):
                raise InvalidDevelopment('UNBOUNDED_STRENGTH')
            f=actor['forms'][ident];f['strength']=round(min(1,max(0,f.get('strength',.4)+delta)),4)
            f.setdefault('changes',[]).append(evidence)
            report.append({'kind':op,'form':ident,'status':'ADMITTED_SOURCEFREE_FICTIONAL'})
        elif op in ('SET_DORMANT','REACTIVATE'):
            ident=c.get('form_id')
            if ident not in actor['forms']:raise InvalidDevelopment('UNKNOWN_FORM')
            actor['forms'][ident]['lifecycle']='DORMANT' if op=='SET_DORMANT' else 'ACTIVE'
            actor['forms'][ident].setdefault('changes',[]).append(evidence)
            report.append({'kind':op,'form':ident,'status':'ADMITTED_SOURCEFREE_FICTIONAL'})
        elif op=='ACQUIRE_SOCIAL_VOCAL_COORDINATION':
            try:
                report.append(admit_vocal_coordination(
                    actor,experience,event_ref,c,world=vocal_world))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='ACQUIRE_SITUATED_CULTURAL_REFERENCE':
            try:
                report.append(admit_cultural_reference(
                    actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='REVISE_SITUATED_CULTURAL_REFERENCE':
            try:
                report.append(admit_reference_revision(
                    actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='ACQUIRE_RECURRENT_ROUTINE':
            try:report.append(admit_recurrent_routine(actor,experience,event_ref,c))
            except ValueError as err:raise InvalidDevelopment(str(err)) from err
        elif op=='REVISE_RECURRENT_ROUTINE':
            try:report.append(admit_routine_revision(actor,experience,event_ref,c,issued_statement_method_applications=issued_statement_method_applications))
            except ValueError as err:raise InvalidDevelopment(str(err)) from err
        elif op=='REVISE_COSTLY_CARE_PRACTICE':
            try:
                report.append(admit_care_practice_revision(actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='ACQUIRE_COSTLY_CARE_PRACTICE':
            try:
                report.append(admit_care_commitment(
                    actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='ACQUIRE_CONDITIONAL_JOINT_PRACTICE':
            try:
                report.append(admit_joint_practice(
                    actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='ACQUIRE_GENETIC_POSSIBLE_END':
            try:
                report.append(admit_contrast_end(
                    actor,experience,event_ref,c,world=vocal_world))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='ACQUIRE_EXPRESSIVE_PRACTICE':
            try:
                report.append(admit_expressive_practice(actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='ACQUIRE_REPAIR_TECHNIQUE':
            try:
                report.append(admit_repair_technique(actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='NOTICE_PRIVATE_POSSIBLE_END':
            try:
                report.append(admit_private_possible_end(actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='NOTICE_POSSIBLE_END':
            # An experience can make a *previously unchosen* consequence
            # interesting without retroactively making it the purpose of the
            # first attempt. This is only a possible future end, not a motive.
            ref=c.get('perceived_cue_ref')
            received={q.get('id') for q in experience.get('perceived_cues',[])
                      if isinstance(q,dict) and type(q.get('id')) is str}
            if type(ref) is not str or ref not in received:
                raise InvalidDevelopment('POSSIBLE_END_MUST_DERIVE_FROM_ACTOR_RECEIVED_SIGN')
            obj=c.get('possible_object')
            if type(obj) is not str or not obj.strip() or len(obj)>512:
                raise InvalidDevelopment('INVALID_POSSIBLE_END_DESCRIPTION')
            possible=c.get('possible_means',[])
            if (type(possible) is not list or not 1<=len(possible)<=8
                    or any(type(x) is not str or x not in ACTIONS for x in possible)
                    or len(set(possible))!=len(possible)):
                raise InvalidDevelopment('POSSIBLE_END_MEANS_NOT_QUALIFIED')
            cues=c.get('cue_terms',[])
            _text_list(cues,'INVALID_POSSIBLE_END_CUES')
            if len(cues)>16:raise InvalidDevelopment('POSSIBLE_END_CUES_UNBOUNDED')
            end_id=stable_id('possible_end',{'actor':actor['id'],
                'event':event_ref,'cue':ref,'index':idx,'object':obj})
            if any(e['id']==end_id for e in actor.get('possible_ends',[])):
                raise InvalidDevelopment('DUPLICATE_POSSIBLE_END')
            origin_object=c.get('origin_material_object_ref')
            if origin_object is not None and (
                    type(origin_object) is not str or
                    not any(q.get('id')==ref and
                            q.get('material_object_ref')==origin_object
                            for q in experience.get('perceived_cues',[])
                            if type(q) is dict)):
                raise InvalidDevelopment(
                    'POSSIBLE_END_OBJECT_NOT_ACTOR_RECEIVED')
            end={'id':end_id,'possible_object':obj,
                 'origin_material_object_ref':origin_object,
                 'possible_means':copy(possible),'cue_terms':copy(cues),
                 'status':'POSSIBLE_NOT_ACQUIRED_MOTIVE',
                 'origin_event':event_ref,'experience_ref':experience['ref'],
                 'actor_perceived_cue_ref':ref,
                 'eliciting_actor_action':experience.get('own_action'),
                 'initial_event_intent_not_rewritten':True,
                 'actual_consequence_not_identified_by_actor_perception':True,
                 'meaning_hypothesis_not_empirical_learning_law':True,
                 'grade':GRADE}
            # BG23: explicit particular sensory genesis, not generic modality.
            ambient=c.get('origin_ambient_feature_ref')
            if ambient is not None:
                from .ambient_sensory import is_ambient_ref
                if (not is_ambient_ref(ambient) or origin_object is not None
                        or c.get('incidental_object_end_basis') is not None or possible!=['ORIENT']
                        or actor['body']['language']<.25 or experience.get('own_action')!='ORIENT'
                        or experience.get('status')!='PERFORMED' or not experience.get('participated')
                        or (experience.get('own_practical_selection') or {}).get('world_request',{}).get('material_object_ref')!=ambient
                        or len([q for q in experience.get('perceived_cues',[]) if q.get('id')==ref
                            and q.get('kind')=='performed_orient' and q.get('source_actor')==actor['id']
                            and q.get('ambient_feature_ref')==ambient])!=1):
                    raise InvalidDevelopment('POSSIBLE_END_AMBIENT_ORIGIN_NOT_QUALIFIED')
                end['origin_ambient_feature_ref']=ambient
            if c.get('incidental_object_end_basis') is not None:
                matches=[q['incidental_object_end_basis'] for q in
                    (possible_unintended_goods(actor,experience,
                        experience.get('own_practical_selection'),event_ref)
                     + possible_cross_object_significance(actor,experience,event_ref)
                     + (world_qualified_independent_directions(vocal_world,actor,experience,event_ref)
                        if vocal_world is not None else possible_independent_directions(actor,experience,event_ref)))
                    if q.get('incidental_object_end_basis')==c['incidental_object_end_basis']
                    and q['source_cue_ref']==ref
                    and q['world_material_object_ref']==origin_object]
                if len(matches)!=1 or any(x not in ('INSPECT','REPAIR') for x in possible):
                    raise InvalidDevelopment('INCIDENTAL_END_SOURCE_NOT_QUALIFIED')
                if is_direction_basis(matches[0]) and possible!=['INSPECT','REPAIR']:
                    raise InvalidDevelopment('NEW_DIRECTION_REQUIRES_QUALIFIED_EXPLORATORY_AND_PRACTICAL_MEANS')
                end['incidental_object_end_basis']=copy(matches[0])
            if c.get('ordinary_course_end_basis') is not None:
                from .ordinary_course_formation import ordinary_course_end_standing
                basis=c['ordinary_course_end_basis']
                if (basis not in issued_ordinary_course_end_bases or not ordinary_course_end_standing(actor,basis)
                        or basis.get('origin_event')!=event_ref or basis.get('origin_experience_ref')!=experience['ref']
                        or basis.get('perceived_cue_ref')!=ref or possible!=[basis['operation']]
                        or origin_object is not None or ambient is not None or c.get('incidental_object_end_basis') is not None):
                    raise InvalidDevelopment('ORDINARY_COURSE_END_NOT_ISSUED')
                end['ordinary_course_end_basis']=copy(basis)
                end['origin_clock']=basis['origin_clock']
            if 'material_play_end_basis' in c:
                from .material_investments import possible_material_play_end_bases,material_play_end_standing
                basis=c['material_play_end_basis']
                if (type(basis) is not dict or basis not in possible_material_play_end_bases(actor,experience,event_ref)
                        or any(c.get(k) is not None for k in ('ordinary_course_end_basis',
                            'incidental_object_end_basis','origin_ambient_feature_ref'))):
                    raise InvalidDevelopment('MATERIAL_PLAY_END_NOT_QUALIFIED')
                end['material_play_end_basis']=copy(basis)
                if not material_play_end_standing(actor,end):raise InvalidDevelopment('MATERIAL_PLAY_END_NOT_STANDING')
            # New direct-notice alternative: actual commons use cannot confer
            # an untried direct feeding means. Preserve other end families.
            from .prospective_horizon import COMMONS_CARE_FAMILY,commons_care_alternative_notice
            if commons_care_alternative_notice(end):
                end['care_alternative_family']=COMMONS_CARE_FAMILY
            actor.setdefault('possible_ends',[]).append(end)
            report.append({'kind':op,'possible_end':end_id,
                           'status':'ADMITTED_PROVISIONAL_END_NOT_YET_MOTIVE'})
        elif op in ('ACQUIRE_NOTICE_EXPECTATION','REVISE_NOTICE_EXPECTATION'):
            try:
                fn=admit_notice_expectation if op=='ACQUIRE_NOTICE_EXPECTATION' else admit_notice_revision
                report.append(fn(actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='ACQUIRE_SITUATED_PUBLIC_PROCEDURE_EXPECTATION':
            try:
                report.append(admit_public_procedure_expectation(
                    actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='REOPEN_CO_REGULATION_ORIENTATION':
            try:
                report.append(admit_reopening(actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='REVISE_CO_REGULATION_ORIENTATION':
            try:
                report.append(admit_co_regulation_revision(
                    actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='ACQUIRE_CO_REGULATION_ORIENTATION':
            try:
                report.append(admit_co_regulation(
                    actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='INVEST_MATERIAL_OBJECT':
            try:
                report.append(admit_material_investment(
                    actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='REVISE_FUNCTIONAL_CORRESPONDENCE':
            try:
                report.append(admit_functional_revision(actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='ACQUIRE_FUNCTIONAL_CORRESPONDENCE':
            try:
                report.append(admit_functional_correspondence(actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='RECORD_POSSIBLE_END_TRIAL':
            # A real trial is recorded even when no LLM wishes to declare an
            # acquired motive. The developmental owner retains its afterlife.
            try:
                report.append(record_possible_end_trial(actor,experience,event_ref,c,world=vocal_world))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='TAKE_UP_POSSIBLE_END':
            ref=c.get('possible_end_ref')
            ends=[e for e in actor.get('possible_ends',[])
                  if e.get('id')==ref]
            if len(ends)!=1:
                raise InvalidDevelopment('UNKNOWN_OR_AMBIGUOUS_POSSIBLE_END')
            end=ends[0]
            if (end.get('status')!='POSSIBLE_NOT_ACQUIRED_MOTIVE'
                    or end['origin_event']==event_ref):
                raise InvalidDevelopment('POSSIBLE_END_CANNOT_RETROACTIVELY_BECOME_INTENT')
            from .prospective_horizon import received_end_source_standing
            if not received_end_source_standing(actor,end):
                raise InvalidDevelopment('POSSIBLE_END_TAKEUP_ORIGIN_SOURCE_NOT_STANDING')
            # Ordinary expressive exploration does not require a project.
            # This typed end currently has only the exact preproject trial
            # consumer; generic project admission cannot substitute for a
            # distinct historically reinforced, operative later course.
            if 'material_play_end_basis' in end:
                raise InvalidDevelopment('MATERIAL_PLAY_END_DURABLE_TAKEUP_NOT_QUALIFIED')
            # The second episode must remain an independently experienced
            # event. An LLM may nominate WHICH actually received cue became
            # consequential, but cannot create or retrospectively access it.
            # Absence of an explicit sign remains qualified uncertainty, not
            # an instruction to invent a conscious explanation.
            later_received={cue.get('id') for cue in experience.get('perceived_cues',[])
                if isinstance(cue,dict) and type(cue.get('id')) is str}
            if end.get('genesis_family')=='SENSED_INTERRUPTION_THEN_RELIEF':
                # A mere third event is not enough: an acquired new concern
                # must be brought into an actually *relevant* later situation.
                # The old code would accept an unrelated singleton sign as
                # sufficient to manufacture a qualitatively new project.
                if (type(experience.get('clock')) is not int
                        or type(end.get('origin_clock')) is not int
                        or experience['clock']<=end['origin_clock']):
                    raise InvalidDevelopment('GENETIC_TAKEUP_NOT_LATER_EXPERIENCE')
                qualified_signs={cue.get('id') for cue in
                    experience.get('perceived_cues',[])
                    if type(cue) is dict
                    and type(cue.get('id')) is str
                    and bool({str(t).casefold() for t in
                        cue.get('tags',[]) if type(t) is str}
                        & {str(t).casefold() for t in
                           end.get('cue_terms',[]) if type(t) is str})}
                if not qualified_signs:
                    raise InvalidDevelopment('GENETIC_TAKEUP_NO_REENCOUNTERED_SIGN')
                if (c.get('later_perceived_cue_ref') is not None
                        and c['later_perceived_cue_ref'] not in qualified_signs):
                    raise InvalidDevelopment('GENETIC_TAKEUP_UNRELATED_SIGN')
                if c.get('later_perceived_cue_ref') is None:
                    # A sourcefree inference can abstain when multiple signs
                    # compete. It cannot choose arbitrary "first" as cause.
                    if len(qualified_signs)!=1:
                        raise InvalidDevelopment('GENETIC_TAKEUP_SIGN_AMBIGUOUS')
                    c=copy(c)
                    c['later_perceived_cue_ref']=next(iter(qualified_signs))
            private_takeup=None
            if end.get('genesis_family')=='ACTUAL_PRIVATE_REHEARSAL':
                ground=private_end_ground(actor.get('memories',[]),end,actor['id'],
                                           experience.get('location'),experience.get('clock',-1),history=actor)
                ordinary=bool(ground and ground.get('ordinary_affect_memory'))
                comparison=bool(ground and ground.get('comparison_sources'))
                trials=[t for t in end.get('trial_history',[])
                        if t.get('private_rehearsal_ref')==end.get('private_rehearsal_ref')
                        and t.get('actor_experienced_status')=='PERFORMED'
                        and t.get('event_ref')!=event_ref
                        and t.get('operation')==experience.get('own_action')
                        and (not (ordinary or comparison) or private_trial_path_matches(actor,t))]
                sel=experience.get('own_practical_selection') or {}
                if (not ground or not trials
                        or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
                        or sel.get('selected_project_refs')!=[]
                        or sel.get('possible_end_trial') is not None
                        or experience.get('status')!='PERFORMED'
                        or experience.get('own_action') not in [t['operation'] for t in trials]
                        or not later_received):
                    raise InvalidDevelopment('PRIVATE_END_TAKEUP_REQUIRES_LATER_LIVED_COURSE')
                private_takeup={'rehearsal_ref':ground['id'],'prior_trial_ref':trials[-1]['id'],
                                'later_event_ref':event_ref}
                if ordinary or comparison:
                    if c.get('means',end['possible_means'])!=[experience.get('own_action')]:
                        raise InvalidDevelopment('ORDINARY_PRIVATE_TAKEUP_REQUIRES_REINFORCED_MEANS')
                    if ordinary:private_takeup['ordinary_affect_memory']=copy(ground['ordinary_affect_memory'])
                    if comparison:private_takeup.update(comparison_sources=copy(ground['comparison_sources']),location=ground['location'])
            dependency_takeup=None
            if end.get('genesis_family')=='INTERRUPTED_ACQUIRED_SUPPORT_THEN_INDEPENDENT_RELIEF':
                matches=[p for p in possible_dependency_project_takeups(actor,experience,event_ref)
                         if p['possible_end_ref']==ref
                         and p['dependency_takeup_basis']==c.get('dependency_takeup_basis')
                         and p['later_perceived_cue_ref']==c.get('later_perceived_cue_ref')
                         and p['means']==c.get('means')]
                if len(matches)!=1:
                    raise InvalidDevelopment('DEPENDENCY_TAKEUP_NO_QUALIFIED_LATER_COURSE')
                dependency_takeup=copy(matches[0]['dependency_takeup_basis'])
            elif 'dependency_takeup_basis' in c:
                raise InvalidDevelopment('DEPENDENCY_TAKEUP_WRONG_END_FAMILY')
            productive_takeup=None
            if end.get('genesis_family')==PRODUCTIVE_VOCAL_FAMILY:
                matches=[p for p in possible_productive_vocal_takeups(actor,experience,event_ref,world=vocal_world)
                         if p['possible_end_ref']==ref
                         and p['productive_vocal_takeup_basis']==c.get('productive_vocal_takeup_basis')
                         and p['later_perceived_cue_ref']==c.get('later_perceived_cue_ref')
                         and p['means']==c.get('means')]
                if len(matches)!=1:
                    raise InvalidDevelopment('PRODUCTIVE_VOCAL_TAKEUP_NO_QUALIFIED_LATER_COURSE')
                productive_takeup=copy(matches[0]['productive_vocal_takeup_basis'])
            elif 'productive_vocal_takeup_basis' in c:
                raise InvalidDevelopment('PRODUCTIVE_VOCAL_TAKEUP_WRONG_END_FAMILY')
            course_takeup=None
            if end.get('ordinary_course_end_basis') is not None:
                from .ordinary_course_formation import qualify_ordinary_course_takeup
                course_takeup=qualify_ordinary_course_takeup(actor,experience,event_ref,end)
                matches=[p for p in issued_ordinary_course_takeups if p.get('possible_end_ref')==ref
                    and p.get('ordinary_course_takeup_basis')==course_takeup
                    and p.get('later_perceived_cue_ref')==c.get('later_perceived_cue_ref')
                    and p.get('means')==c.get('means')]
                if course_takeup is None or c.get('ordinary_course_takeup_basis')!=course_takeup or len(matches)!=1 or c!=matches[0]:
                    raise InvalidDevelopment('ORDINARY_COURSE_TAKEUP_NO_QUALIFIED_LATER_COURSE')
            elif 'ordinary_course_takeup_basis' in c:
                raise InvalidDevelopment('ORDINARY_COURSE_TAKEUP_WRONG_END_FAMILY')
            claimed_later_sign=c.get('later_perceived_cue_ref')
            if (claimed_later_sign is not None and
                    (type(claimed_later_sign) is not str or
                     claimed_later_sign not in later_received)):
                raise InvalidDevelopment('TAKEUP_SIGN_NOT_ACTOR_RECEIVED')
            if claimed_later_sign is None and len(later_received)==1:
                # One received sign is a *possible contextual anchor*, not
                # proof it caused the new concern or that the actor knows why.
                claimed_later_sign=next(iter(later_received))
            incidental=None
            if end.get('incidental_object_end_basis') is not None:
                direction=end['incidental_object_end_basis']
                if (vocal_world is not None and direction.get('relation_kind')==RELIEF_KIND
                        and not world_relief_direction_standing(vocal_world,actor,direction)):
                    raise InvalidDevelopment('RELIEF_DIRECTION_WORLD_ANCESTRY_SEVERED')
                incidental=qualify_incidental_object_takeup(actor,experience,event_ref,end)
                if (incidental is None or c.get('incidental_takeup_basis')!=incidental
                        or claimed_later_sign!=incidental['later_perceived_cue_ref']):
                    raise InvalidDevelopment('INCIDENTAL_END_NEEDS_DISTINCT_LIVED_TRIAL_AND_REENCOUNTER')
            takeup_evidence={
                'later_event':event_ref,'later_experience_ref':experience['ref'],
                'actual_received_sign_refs':sorted(later_received),
                'later_received_sign_ref':claimed_later_sign,
                'sign_selection_grade':(
                    'LLM_PROPOSED_ACTOR_RECEIVED_SIGN'
                    if 'later_perceived_cue_ref' in c else
                    'SINGLE_ACTOR_RECEIVED_SIGN_PROVISIONAL'
                    if claimed_later_sign else
                    'LATER_EXPERIENCE_SIGN_UNSPECIFIED'),
                'not_a_proven_causal_significance':True,
                'not_actor_self_account':True,
                'unobserved_alternatives':'UNKNOWN_NOT_OBSERVED',
            }
            if course_takeup is not None:takeup_evidence['ordinary_course_takeup_basis']=copy(course_takeup)
            if dependency_takeup is not None:
                takeup_evidence['dependency_takeup_basis']=dependency_takeup
            if private_takeup is not None:
                takeup_evidence['private_takeup_basis']=private_takeup
            if productive_takeup is not None:
                takeup_evidence['productive_vocal_takeup_basis']=productive_takeup
            requested=c.get('means',end['possible_means'])
            if (type(requested) is not list or not requested or
                    any(type(x) is not str or x not in end['possible_means']
                        for x in requested) or len(set(requested))!=len(requested)):
                raise InvalidDevelopment('UNLICENSED_TAKEUP_MEANS')
            from .prospective_horizon import COMMONS_CARE_FAMILY,COMMONS_CARE_OP,commons_care_takeup_basis
            if end.get('care_alternative_family')==COMMONS_CARE_FAMILY:
                if requested!=[COMMONS_CARE_OP]:raise InvalidDevelopment('COMMONS_CARE_UNEXERCISED_MEANS')
                basis=commons_care_takeup_basis(actor,end,c.get('selected_commons_trial_ref'),event_ref,experience['ref'],claimed_later_sign)
                if basis is None:raise InvalidDevelopment('COMMONS_CARE_TAKEUP_UNQUALIFIED_HISTORY')
                takeup_evidence['commons_care_takeup_basis']=basis
            if incidental and 'historical_direction_basis_ref' in incidental and requested!=['REPAIR']:
                raise InvalidDevelopment('NEW_DIRECTION_TAKEUP_REQUIRES_ACTUALLY_EXERCISED_REPAIR')
            source_product=None
            if 'MAKE_OBJECT' in requested and end.get('origin_material_object_ref') is not None:
                from .historical_productive_source import qualify_product_takeup
                source_product=qualify_product_takeup(actor,end,event_ref,experience['ref'],experience['clock'],experience['location'])
                if (source_product is None or requested!=['MAKE_OBJECT']
                        or c.get('source_product_takeup_basis_ref')!=source_product['id']
                        or claimed_later_sign!=source_product['later_inspection']['sign_ref']):
                    raise InvalidDevelopment('SOURCE_PRODUCT_TAKEUP_REQUIRES_DISTINCT_LIVED_PRODUCT_ENCOUNTER')
                takeup_evidence['source_product_takeup_basis']=copy(source_product)
            priority=c.get('priority',.35)
            validate_activity_priority(priority)
            project_id=stable_id('emergent_project',{
                'actor':actor['id'],'candidate':ref,'event':event_ref})
            if any(p['id']==project_id for p in actor['projects']):
                raise InvalidDevelopment('DUPLICATE_EMERGENT_PROJECT')
            project={'id':project_id,'object':end['possible_object'],
                     'motive':'EMERGENT_PROVISIONAL_END_NOT_INFERRED_FROM_INITIAL_ACT',
                     'means':copy(requested),'cue_terms':copy(end['cue_terms']),
                     'status':'active','priority':priority,
                     'contextual_only':False,
                     'origin':[end['origin_event'],event_ref],
                     'possible_end_ref':ref,
                     'takeup_evidence':copy(takeup_evidence),
                     'skill_mastery_not_inferred':True,
                     'original_attempt_purpose_not_rewritten':True,
                     'grade':GRADE}
            # A specifically experienced responder becomes an *addressed*
            # practical possibility, never an assumed beneficiary or consent.
            if end.get('addressed_party_ref') is not None:
                project['addressed_party_ref']=end['addressed_party_ref']
                project['other_future_conduct']='INDEPENDENT_NOT_PROMISED'
            if productive_takeup is not None and productive_takeup.get('ordinary_vocal_genesis_basis'):
                project['ordinary_vocal_genesis_basis']=copy(productive_takeup['ordinary_vocal_genesis_basis'])
                # An optional actor-relative anticipated difference is not an
                # outcome, pleasure or conscious self-description. Only the
                # personally received own-sign vocabulary may anchor it.
                if 'expected_difference' in c:
                    expected=validate_expected_difference(c['expected_difference'])
                    if (not expected or not expected.get('sign_tags')
                            or any(t.casefold() not in {x.casefold() for x in end['cue_terms']}
                                   for t in expected['sign_tags'])
                            or any(expected.get(k) not in (None,actor['id'])
                                   for k in ('affected_party_ref','beneficiary_ref'))):
                        raise InvalidDevelopment('ORDINARY_VOCAL_EXPECTATION_UNQUALIFIED')
                    project['expected_difference']=expected
            if incidental is not None:
                project['material_object_ref']=incidental['source_object_ref']
                project['incidental_takeup_basis']=copy(incidental)
                project['contextual_only']=True
                takeup_evidence['incidental_takeup_basis']=copy(incidental)
                project['takeup_evidence']=copy(takeup_evidence)
            if source_product is not None:project['source_product_takeup_basis']=copy(source_product)
            actor['projects'].append(project)
            end.setdefault('subsequent_takeup',[]).append({
                'event':event_ref,'experience_ref':experience['ref'],
                'takeup_evidence':copy(takeup_evidence),
                'project_ref':project_id,'grade':GRADE})
            end['status']='TAKEN_UP_AS_PRACTICAL_PROJECT'
            report.append({'kind':op,'project':project_id,'possible_end':ref,
                           'status':'ADMITTED_FICTIONAL_LATER_END_TAKEUP'})
        elif op=='ACQUIRE_PREPROJECT_ANTICIPATION':
            try:
                if "received_course_basis" in c or "interrupted_response_basis" in c:
                    from .preproject_agency import admit_received_course
                    report.append(admit_received_course(actor,experience,event_ref,c,issued_received_courses))
                else:report.append(admit_preproject_anticipation(actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='REVISE_PREPROJECT_ANTICIPATION':
            try:
                report.append(revise_preproject_anticipation(actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='ACQUIRE_REFLECTIVE_REGULATION':
            try:
                receipt=acquire_reflective_regulation(actor,experience,event_ref,c,ACTIONS,issued_statement_methods=issued_statement_methods)
                # The new practice is read by the EXISTING recruitment and
                # psychodynamic owners, not by a parallel will controller.
                validate_tendencies(actor['forms'][receipt['form']])
                report.append(receipt)
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='ACQUIRE_INTERACTIVITY_RELATION':
            try:
                report.append(admit_interactivity_relation(actor,experience,event_ref,c,issued_material_cultural_interactivity))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='ACQUIRE_ACTIVITY_AFFECT':
            try:
                if c.get('basis',{}).get('formation_source')=='LIVED_FORM_AFFECT':
                    from .expectation_afterlife import admit_lived_affect
                    report.append(admit_lived_affect(actor,experience,event_ref,c,issued_lived_affects))
                else:report.append(admit_activity_affect(actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='REVISE_ACTIVITY_AFFECT':
            from .expectation_afterlife import admit_course_affect_revision
            try:report.append(admit_course_affect_revision(actor,experience,event_ref,c,issued_course_affect_revisions))
            except ValueError as error:raise InvalidDevelopment(str(error)) from error
        elif op=='APPRAISE_EXPECTED_DIFFERENCE':
            try:
                report.append(appraise_expected_difference(actor,experience,event_ref,c))
            except ValueError as error:
                raise InvalidDevelopment(str(error)) from error
        elif op=='ADD_PROJECT':
            project=copy(c.get('project',{}))
            if 'ordinary_course_takeup_basis' in (project.get('takeup_evidence') or {}) or any(e.get('id')==project.get('possible_end_ref') and e.get('ordinary_course_end_basis') for e in actor.get('possible_ends',[])):
                raise InvalidDevelopment('ORDINARY_COURSE_PROJECT_REQUIRES_TYPED_TAKEUP')
            if not project.get('object') or not isinstance(project.get('means'),list):
                raise InvalidDevelopment('INVALID_NEW_PROJECT')
            if any(not isinstance(op,str) or op not in ACTIONS for op in project['means']):
                raise InvalidDevelopment('UNSUPPORTED_ACTIVITY_MEANS')
            validate_project_status(project.get('status','active'))
            validate_activity_priority(project.get('priority',.4))
            if 'contextual_only' in project and type(project['contextual_only']) is not bool:
                raise InvalidDevelopment('INVALID_PROJECT_CONTEXTUAL_FLAG')
            if 'expected_difference' in project:
                project['expected_difference']=validate_expected_difference(
                    project['expected_difference'])
            _text_list(project.get('cue_terms',[]),'INVALID_PROJECT_CUE_TERMS')
            ident=project.get('id') or stable_id('project',{'actor':actor['id'],'event':event_ref,'index':idx})
            if any(p['id']==ident for p in actor['projects']):
                raise InvalidDevelopment('DUPLICATE_PROJECT')
            project.update({'id':ident,'origin':[event_ref],'grade':GRADE})
            project.setdefault('motive','UNSPECIFIED_ACQUIRED_MOTIVE')
            project.setdefault('status','active')
            project.setdefault('priority',.4)
            project.setdefault('cue_terms',[])
            actor['projects'].append(project)
            report.append({'kind':op,'project':ident,'status':'ADMITTED_SOURCEFREE_FICTIONAL'})
        elif op=='REORGANIZE_PROJECT':
            ident=c.get('project_id')
            project=next((p for p in actor['projects'] if p['id']==ident),None)
            if project is None:raise InvalidDevelopment('UNKNOWN_PROJECT')
            if (project.get('takeup_evidence',{}).get('commons_care_takeup_basis') is not None
                    and any(k in c for k in ('means','addressed_party_ref','object'))):
                raise InvalidDevelopment('COMMONS_CARE_REORGANIZATION_REQUIRES_QUALIFIED_NEW_MEANS')
            dependency_basis=c.get('dependency_reorganization_basis')
            dependency_project=bool(project.get('takeup_evidence',{}).get('dependency_takeup_basis'))
            revision_basis=c.get('dependency_means_revision_basis')
            witness_basis=c.get('productive_witness_basis')
            provisioning_basis=c.get('provisioning_means_basis')
            commons_basis=c.get('commons_provisioning_basis')
            lexical_basis=c.get('lexical_revaluation_basis')
            if 'lexical_revaluation_basis' in c:
                # Exact basis issued by this actor's actual received sign and
                # previously lived course. Preserve the old project and its
                # history. No objective truth or new means are admitted.
                offered=possible_lexical_project_revaluations(actor,experience,event_ref)
                significance=c.get('personal_significance')
                if (set(c)!={'kind','project_id','lexical_revaluation_basis',
                            'priority','personal_significance'}
                        or not any(q['project_id']==ident
                                   and q['lexical_revaluation_basis']==lexical_basis for q in offered)
                        or type(significance) is not str or not significance.strip()
                        or len(significance)>512
                        or any(v.get('event')==event_ref and v.get('lexical_revaluation')
                               for v in project.get('history',[]))):
                    raise InvalidDevelopment('LEXICAL_PROJECT_REVALUATION_UNQUALIFIED')
                priority=validate_activity_priority(c['priority'])
                if priority==project.get('priority',.4):
                    raise InvalidDevelopment('LEXICAL_REVALUATION_NO_OPERATIVE_PRIORITY_CHANGE')
                evidence['lexical_revaluation']={
                    'basis':copy(lexical_basis),'personal_significance':significance,
                    'prior_priority':project.get('priority',.4),'new_priority':priority,
                    'fallible_semantic_hypothesis_not_actor_self_report':True}
            elif 'ordinary_vocal_context_transfer' in c:
                if c not in possible_ordinary_context_transfers(actor,experience,event_ref,world=vocal_world):
                    raise InvalidDevelopment('ORDINARY_VOCAL_CONTEXT_TRANSFER_UNQUALIFIED')
                project.setdefault('ordinary_vocal_context_transfers',[]).append(
                    copy(c['ordinary_vocal_context_transfer']))
            elif commons_basis is not None:
                if c not in possible_commons_provisioning_reorganizations(actor,experience,event_ref):
                    raise InvalidDevelopment('COMMONS_PROVISIONING_UNQUALIFIED_HISTORY')
                project['commons_provisioning_basis']=copy(commons_basis)
                project.setdefault('provisioning_means_history',[]).append({
                    'event_ref':event_ref,'previous_means':copy(project['means']),
                    'commons_basis':copy(commons_basis),'grade':GRADE})
            elif provisioning_basis is not None:
                if c not in possible_provisioning_reorganizations(actor,experience,event_ref):
                    raise InvalidDevelopment('PROVISIONING_REORGANIZATION_UNQUALIFIED')
                project['provisioning_means_basis']=copy(provisioning_basis)
                project.setdefault('provisioning_means_history',[]).append({
                    'event_ref':event_ref,'previous_means':copy(project['means']),
                    'basis':copy(provisioning_basis),'grade':GRADE})
            elif project.get('commons_provisioning_basis') and any(k in c for k in
                    ('means','addressed_party_ref','commons_provisioning_basis')):
                raise InvalidDevelopment('COMMONS_MEANS_REQUIRE_QUALIFIED_REVISION')
            elif project.get('provisioning_means_basis') and any(k in c for k in
                    ('means','addressed_party_ref','provisioning_means_basis')):
                raise InvalidDevelopment('PROVISIONING_MEANS_REQUIRE_QUALIFIED_REVISION')
            elif witness_basis is not None:
                if c not in possible_productive_witness_reorganizations(actor,experience,event_ref):
                    raise InvalidDevelopment('PRODUCTIVE_WITNESS_REORGANIZATION_UNQUALIFIED')
                project['productive_witness_means']=copy(witness_basis)
                project.setdefault('productive_witness_history',[]).append({
                    'event_ref':event_ref,'experience_ref':experience['ref'],
                    'previous_means':copy(project['means']),'basis':copy(witness_basis),'grade':GRADE})
            elif revision_basis is not None:
                if c not in possible_dependency_means_revisions(actor,experience,event_ref):
                    raise InvalidDevelopment('DEPENDENCY_MEANS_REVISION_UNQUALIFIED')
                bound=project['dependency_conditional_means']['SIGNAL']
                previous=bound.get('status','ACTIVE')
                bound['status']='SUSPENDED' if revision_basis['mode']=='SUSPEND' else 'ACTIVE'
                bound.setdefault('revision_history',[]).append({
                    'event_ref':event_ref,'experience_ref':experience['ref'],
                    'previous_status':previous,'new_status':bound['status'],
                    'basis':copy(revision_basis),'grade':GRADE})
            elif dependency_basis is not None:
                if c not in possible_dependency_project_reorganizations(actor,experience,event_ref):
                    raise InvalidDevelopment('DEPENDENCY_PROJECT_REORGANIZATION_UNQUALIFIED')
                prior={k:copy(project.get(k)) for k in ('means','object','motive')}
                project.setdefault('dependency_reorganization_history',[]).append({
                    'event_ref':event_ref,'experience_ref':experience['ref'],
                    'previous':prior,'basis':copy(dependency_basis),'grade':GRADE})
                project['dependency_conditional_means']={'SIGNAL':{
                    'counterpart_ref':dependency_basis['counterpart_ref'],
                    'location':dependency_basis['location'],
                    'practice_ref':dependency_basis['practice_ref'],
                    'origin_event_ref':event_ref}}
            elif project.get('productive_witness_means') and any(k in c for k in
                    ('means','object','motive','addressed_party_ref','productive_witness_means')):
                raise InvalidDevelopment('PRODUCTIVE_WITNESS_MEANS_REQUIRE_LIVED_REORGANIZATION')
            elif dependency_project and any(k in c for k in
                    ('means','object','motive','addressed_party_ref','dependency_conditional_means')):
                raise InvalidDevelopment('DEPENDENCY_PROJECT_MEANS_REQUIRE_LIVED_REORGANIZATION')
            if 'means' in c and (not isinstance(c['means'],list) or not all(isinstance(x,str) for x in c['means'])):
                raise InvalidDevelopment('INVALID_PROJECT_MEANS')
            if 'means' in c and any(x not in ACTIONS for x in c['means']):
                raise InvalidDevelopment('UNSUPPORTED_ACTIVITY_MEANS')
            if 'status' in c:validate_project_status(c['status'])
            if 'priority' in c:validate_activity_priority(c['priority'])
            if 'contextual_only' in c and type(c['contextual_only']) is not bool:
                raise InvalidDevelopment('INVALID_PROJECT_CONTEXTUAL_FLAG')
            if 'cue_terms' in c:_text_list(c['cue_terms'],'INVALID_PROJECT_CUE_TERMS')
            if 'expected_difference' in c:
                validate_expected_difference(c['expected_difference'])
            for field in ('priority','means','object','motive','status','cue_terms','contextual_only',
                          'expected_difference','addressed_party_ref'):
                if field in c:project[field]=copy(c[field])
            project.setdefault('history',[]).append(evidence)
            report.append({'kind':op,'project':ident,'status':'ADMITTED_SOURCEFREE_FICTIONAL'})
        elif op=='ACCESS_RESTORE':
            from .historical_memory_access import admit_memory_reaccess
            try:report.append(admit_memory_reaccess(actor,experience,event_ref,c))
            except ValueError as exc:raise InvalidDevelopment(str(exc)) from exc
        elif op=='ACCESS_DECREASE':
            if c not in possible_practice_memory_access_decrease(actor,experience,event_ref):
                raise InvalidDevelopment('MEMORY_ACCESS_DECREASE_UNQUALIFIED_HISTORY')
            basis=c['basis']
            memory=next(m for m in actor['memories'] if m['id']==basis['memory_ref'])
            # Preserve identity, content, original event and previous receipts.
            # Retained content is not licensed for actor retrieval or speech.
            memory.setdefault('accessibility_transitions',[]).append({
                'kind':'ACCESS_DECREASE','from':'ACCESSIBLE','to':'INACCESSIBLE',
                'basis':copy(basis),'experience_ref':experience['ref'],
                'event_ref':event_ref,'grade':GRADE})
            memory['status']='ACTOR_INACCESSIBLE'
            memory['retention_state']='RETAINED'
            memory['memory_accessibility_state']='INACCESSIBLE'
            report.append({'kind':op,'ref':memory['id'],'status':'ADMITTED_SOURCEFREE_FICTIONAL'})
        elif op in ('TRACE','MEMORY'):
            _text_list(c.get('cue_terms',[]),'INVALID_TRACE_CUES')
            ref=stable_id('trace' if op=='TRACE' else 'memory',{'actor':actor['id'],'event':event_ref,'index':idx})
            entry={'id':ref,'origin':[event_ref],'experience':experience['ref'],
                   'grade':GRADE,'status':'NONDECLARATIVE' if op=='TRACE' else 'ACTOR_ACCESSIBLE',
                   'cue_terms':c.get('cue_terms',[]),'content':c.get('content',''),
                   'manifestation':c.get('manifestation','uninterpreted')}
            if 'received_event_memory_ref' in c:
                from .reflective_regulation import qualify_received_event_memory
                try:qualify_received_event_memory(actor,experience,event_ref,entry,c)
                except ValueError as exc:raise InvalidDevelopment(str(exc)) from exc
            if 'private_product_ref' in c:
                from .reflective_regulation import qualify_private_product_memory
                try:qualify_private_product_memory(actor,experience,event_ref,entry,c)
                except ValueError as exc:raise InvalidDevelopment(str(exc)) from exc
            if 'ordinary_affect_memory_basis' in c:
                receipt=qualified_ordinary_affect_memory(actor,experience,event_ref,
                                                         c['ordinary_affect_memory_basis'])
                if (op!='MEMORY' or not receipt or type(entry['content']) is not str
                        or not entry['content'].strip() or len(entry['content'])>512
                        or any(m.get('ordinary_affect_memory',{}).get('affect_ref')==receipt['affect_ref']
                               for m in actor['memories'])):
                    raise InvalidDevelopment('ORDINARY_AFFECT_MEMORY_UNQUALIFIED')
                entry['ordinary_affect_memory']=copy(receipt)
            if 'undertaking_attention_ref' in c:
                receipt=received_undertaking_attention(actor,
                    experience.get('own_practical_selection'),experience)
                paths=[p for p in actor.get('evidence_paths',[])
                       if p.get('event')==event_ref and p.get('experience_ref')==experience['ref']
                       and p.get('undertaking_attention')==receipt]
                if (op!='MEMORY' or not receipt or receipt!=experience.get('undertaking_attention_receipt')
                        or c['undertaking_attention_ref']!=receipt['attention_id'] or len(paths)!=1
                        or type(entry['content']) is not str or not entry['content'].strip()
                        or len(entry['content'])>512
                        or any(m.get('undertaking_attention',{}).get('attention_id')==receipt['attention_id']
                               for m in actor['memories'])):
                    raise InvalidDevelopment('UNDERTAKING_MEMORY_UNQUALIFIED_ATTENTION')
                entry['undertaking_attention']=copy(receipt)
                entry['remembered_meaning_not_objective_future_truth']=True
            if 'correspondence_attention_ref' in c:
                receipt=received_correspondence_attention(actor,
                    experience.get('own_practical_selection'),experience)
                paths=[p for p in actor.get('evidence_paths',[])
                       if p.get('event')==event_ref and p.get('experience_ref')==experience['ref']
                       and p.get('correspondence_attention')==receipt]
                if (op!='MEMORY' or not receipt or receipt!=experience.get('correspondence_attention_receipt')
                        or c['correspondence_attention_ref']!=receipt['attention_id'] or len(paths)!=1
                        or type(entry['content']) is not str or not entry['content'].strip()
                        or len(entry['content'])>512
                        or any(m.get('correspondence_attention',{}).get('attention_id')==receipt['attention_id']
                               for m in actor['memories'])):
                    raise InvalidDevelopment('CORRESPONDENCE_MEMORY_UNQUALIFIED_ATTENTION')
                entry['correspondence_attention']=copy(receipt)
                entry['remembered_meaning_not_message_truth']=True
            if 'focal_encounter_ref' in c:
                receipt=received_focal_encounter(actor,
                    experience.get('own_practical_selection'),experience)
                paths=[p for p in actor.get('evidence_paths',[])
                       if p.get('event')==event_ref and p.get('experience_ref')==experience['ref']
                       and p.get('focal_encounter')==receipt]
                if (op!='MEMORY' or not receipt or receipt!=experience.get('focal_encounter_receipt')
                        or c['focal_encounter_ref']!=receipt['attention_id'] or len(paths)!=1
                        or receipt['cue_ref'] not in paths[0].get('received_cue_refs',[])
                        or type(entry['content']) is not str or not entry['content'].strip()
                        or len(entry['content'])>512
                        or any(m.get('focal_encounter',{}).get('attention_id')==receipt['attention_id']
                               for m in actor['memories'])):
                    raise InvalidDevelopment('FOCAL_MEMORY_UNQUALIFIED_ATTENTION')
                entry['focal_encounter']=copy(receipt)
                entry['remembered_meaning_not_other_mind']=True
            if 'private_motif_memory_basis_ref' in c:
                from .relational_metabolism import private_motif_memory_witness
                opts=[q for q in issued_affective_motifs if q['kind']=='ACQUIRE_RELATIONAL_MOTIF'
                      and q['basis_ref']==c['private_motif_memory_basis_ref'] and q['basis'].get('source_kind')=='NONDECLARATIVE_REPRESENTATION']
                if len(opts)!=1 or op!='MEMORY' or type(entry['content']) is not str or not entry['content'].strip() or len(entry['content'])>512 or entry['cue_terms']:
                    raise InvalidDevelopment('PRIVATE_MOTIF_MEMORY_UNQUALIFIED_SOURCE')
                ms=[m for m in actor.get('relational_motifs',[]) if m.get('affective_motif_origin',{}).get('basis')==opts[0]['basis'] and m.get('origin')==[event_ref]]
                if len(ms)!=1 or not (w:=private_motif_memory_witness(actor,entry,ms[0]['id'])) or any(m.get('private_motif_memory',{}).get('motif_ref')==ms[0]['id'] for m in actor['memories']):
                    raise InvalidDevelopment('PRIVATE_MOTIF_MEMORY_UNQUALIFIED_SOURCE')
                entry['private_motif_memory']=w
            if 'nondeclarative_form_ref' in c or 'nondeclarative_cue_ref' in c:
                from .reflective_regulation import qualify_nondeclarative_trace
                qualify_nondeclarative_trace(actor,entry,c)
            actor['traces' if op=='TRACE' else 'memories'].append(entry)
            report.append({'kind':op,'ref':ref,'status':'ADMITTED_SOURCEFREE_FICTIONAL'})
        elif op=='CHANGE_OTHER_MODEL':
            # A person may encounter an Other *directly*, or witness that
            # Other's actually performed act toward a third person. These
            # are different evidence paths, neither a license to know minds.
            other=c.get('other_ref')
            if type(other) is not str or not other or other==actor['id']:
                raise InvalidDevelopment('INVALID_OTHER_REFERENCE')
            hypothesis=c.get('hypothesis')
            if type(hypothesis) is not str or not hypothesis:
                raise InvalidDevelopment('EMPTY_RELATIONAL_HYPOTHESIS')
            about=c.get('about_relation_with_ref')
            cited=c.get('witnessed_cue_ref')
            entry={'hypothesis':hypothesis,'event':event_ref,
                   'confidence':c.get('confidence','tentative'),
                   'grade':GRADE,'not_other_objective_truth':True}
            if about is None:
                # Retain original direct reciprocal encounter gate.
                if cited is not None:
                    raise InvalidDevelopment('UNQUALIFIED_OTHER_MODEL_CUE')
                if experience.get('reciprocated_partner')!=other:
                    raise InvalidDevelopment('OTHER_NOT_ENCOUNTERED_IN_THIS_EXPERIENCE')
            else:
                if (type(about) is not str or not about or
                        about in (other,actor['id']) or
                        type(cited) is not str or not cited):
                    raise InvalidDevelopment('INVALID_THIRD_PARTY_RELATION_REFERENCE')
                observed=any(
                    type(cue) is dict and cue.get('id')==cited
                    and cue.get('source_actor')==other
                    and cue.get('actor_accessible_target_ref')==about
                    and cue.get('kind') in (
                        'performed_care','performed_feed','performed_impose')
                    and cue.get(
                        'public_person_directed_act_not_private_intention') is True
                    for cue in experience.get('perceived_cues',[]))
                if not observed:
                    raise InvalidDevelopment('THIRD_PARTY_RELATION_NOT_ACTOR_WITNESSED')
                entry.update({
                    'about_relation_with_ref':about,
                    'witnessed_cue_ref':cited,
                    'only_actor_local_interpretation_of_witnessed_act':True,
                    'not_other_private_state_or_target_consent':True})
            if 'operative_model_ref' in c:
                from .historical_relational_formation import qualify_model
                try:entry['operative_witness']=qualify_model(actor,experience,event_ref,c)
                except ValueError as exc:raise InvalidDevelopment(str(exc)) from exc
            actor['other_models'].setdefault(other,[]).append(entry)
            report.append({'kind':op,'other_ref':other,
                           'about_relation_with_ref':about,
                           'status':'ADMITTED_SOURCEFREE_FICTIONAL'})
        elif op=='ACQUIRE_HISTORICAL_ORIENTATION':
            try:report.append(acquire_orientation(actor,experience,event_ref,c))
            except ValueError as err:raise InvalidDevelopment(str(err)) from err
        elif op=='ACQUIRE_LIVED_DIRECTIONAL_ORIENTATION':
            try:report.append(admit_lived_directional_orientation(
                actor,experience,event_ref,c))
            except ValueError as err:raise InvalidDevelopment(str(err)) from err
        elif op=='REVISE_HISTORICAL_ORIENTATION':
            try:report.append(revise_orientation(actor,experience,event_ref,c))
            except ValueError as err:raise InvalidDevelopment(str(err)) from err
        elif op=='REVISE_OPERATIVE_SELF_ORGANIZATION':
            try:report.append(revise_operative_self(actor,experience,event_ref,c,issued_related_self))
            except ValueError as err:raise InvalidDevelopment(str(err)) from err
        elif op=='ACTOR_SELF_MODEL':
            if 'cross_context_self_basis' in c and 'operative_action' not in c:raise InvalidDevelopment('CROSS_CONTEXT_SELF_REQUIRES_OPERATIVE_ADMISSION')
            if actor['body']['language']<.25:raise InvalidDevelopment('NO_REFLECTIVE_SELF_MODEL_CAPACITY')
            if 'operative_action' in c:
                qualified=copy(c);qualified['operation']=c['operative_action']
                try:report.append(acquire_operative_self(actor,experience,event_ref,qualified))
                except ValueError as err:raise InvalidDevelopment(str(err)) from err
            else:
                actor['self_model'].setdefault('hypotheses',[]).append({'claim':c.get('claim',''),
                    'confidence':c.get('confidence','uncertain'), 'origin':[event_ref],
                    'grade':GRADE,'does_not_operate_without_practice':True})
                report.append({'kind':op,'status':'ADMITTED_SOURCEFREE_FICTIONAL',
                               'operative':False,'not_practice_qualified':True})
    actor.setdefault('history_refs',[]).append(event_ref)
    return report


def recurring_provisional_growth(actor,period_ref,processes):
    """Admit only actor-addressed coarse-life effects, all-or-nothing.

    Modelled coverage is NOT an individual experience and may not rewrite a
    different actor merely because they possess the same reusable form ID.
    A modeled scope generalization is not an observed microepisode or a law.
    """
    staged=copy(actor)
    outputs=[]
    if not isinstance(processes,list):
        raise InvalidDevelopment('INVALID_PERIOD_PROCESSES')
    for proc in processes:
        if not isinstance(proc,dict):
            raise InvalidDevelopment('INVALID_PERIOD_PROCESS')
        if proc.get('kind')!='practice_access' or proc.get('coverage')!='AGGREGATE_MODELED':
            continue
        if proc.get('warrants_scope_change') is not True:
            continue
        # A global, unqualified activity-coverage capsule is not a licence to
        # generalize every similarly named learned form in all family members.
        claimed_actor=proc.get('actor_id')
        if not isinstance(claimed_actor,str) or not claimed_actor:
            raise InvalidDevelopment('PERIOD_PRACTICE_REQUIRES_ACTOR')
        if claimed_actor!=staged['id']:
            continue
        fid=proc.get('form_id')
        if not isinstance(fid,str) or not fid:
            raise InvalidDevelopment('INVALID_PERIOD_FORM_REF')
        if fid not in staged['forms']:
            # Evidence for an unowned form does not fabricate that form.
            continue
        locations=proc.get('locations',[])
        if (not isinstance(locations,list) or
                any(not isinstance(place,str) or not place for place in locations)):
            raise InvalidDevelopment('INVALID_PERIOD_LOCATIONS')
        form=staged['forms'][fid]
        old=copy(form.get('scope',{}))
        try:
            validate_tendencies({'scope':old})
        except ValueError as exc:
            raise InvalidDevelopment('INVALID_PRIOR_FORM_SCOPE') from exc
        old_locations=old.get('locations',[])
        novel=sorted(set(old_locations)|set(locations))
        if set(novel)==set(old_locations):
            # Period occurred, but the actor's recruitment did not change.
            continue
        form['scope']={**old,'locations':novel}
        form.setdefault('changes',[]).append({'period':period_ref,'grade':GRADE,
            'type':'AGGREGATE_MODELED_SCOPE_GENERALIZATION'})
        outputs.append({'kind':'PERIOD_SCOPE_CHANGE','form':fid})
    actor.clear()
    actor.update(staged)
    return outputs
