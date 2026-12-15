"""UM-SOROK integrated provisional living computational organism R2.

One continuing world, distinct actors and bodies, acquired variable functional
psychology, contextual recruitment, independent coactivity, objective outcomes,
actor-specific experience, fictional psychological afterlife, compressed time,
and bounded public expression. NOT the protected SOROK owner implementation.
"""
from dataclasses import asdict
from pathlib import Path
from .preproject_agency import possible_received_course_anticipations
from .types import newborn, blank_world, Attempt, copy, GRADE, digest, stable_id
from .storage import ResearchLedger
from .constitution import materialize, actor_access, compose
from .material_objects import ARTIFACT_LOAN_ACTIONS, ORDINARY_OBJECT_ACTIONS
from .material_succession import OPERATIONS as TITLE_OPERATIONS
from .material_afterlife import RECYCLE
from .ordinary_occasions import OPERATIONS as OCCASION_OPERATIONS, ACTIVITIES as OCCASION_ACTIVITIES, occasion_alternatives, preproject_occasion_alternatives
from .ambient_sensory import is_ambient_ref
from .organism import eligible, apply_body
from .development import admit, recurring_provisional_growth, possible_practice_memory_access_decrease
from .historical_memory_access import possible_memory_reaccess
from .historical_collective_formation import received_collective_opening, possible_collective_formation
from .historical_recovery_formation import received_resumed_care, possible_recovery_formation
from .historical_witnessed_autonomy import received_witnessed_autonomy, possible_autonomy_formation
from .historical_cross_setting import possible_cross_setting_concerns
from .historical_work_care import possible_work_care_concerns, possible_recurrent_work_care_concerns, issue_world_recurrent_work_care, issue_world_remunerated_work_care, issue_world_work_care_obstructions, work_care_obstruction_offers
from .reflective_regulation import offer_private_rehearsals, perform_private_rehearsal, offer_private_comparisons
from .historical_routine_reorganization import statement_method_world_view
from .historical_routine_reorganization import possible_exercised_method_sources, possible_regulatory_methods,statement_method_issuers
from .historical_formation import annotate_project_free_formation_exercises, possible_exercised_material_concern_sources, freeze_formation_courses, world_qualified_exercised_formation_sources, require_world_qualified_formation_ancestry, possible_changed_formed_encounters, issue_world_backed_aggregate_practice_formations, possible_coenactment_formations
from .expectation_afterlife import freeze_exercised_affect_candidates, possible_exercised_affect_sources
from .historical_productive_source import possible_product_takeups
from .historical_productive_reciprocity import possible_reciprocal_material_meanings, possible_own_product_reencounters
from .functional_correspondence import possible_open_material_meanings
from .attention_field import (offer_undertaking_attention, received_undertaking_attention,
    offer_correspondence_attention, settle_correspondence_attention, received_correspondence_attention,
    offer_focal_encounters, received_focal_encounter, personally_received_directed_act,
    possible_monitoring_changes)
from .ordinary_life import passage
from .activity import received_local_vocal_context, possible_ordinary_context_transfers
from .activity import (record_activity_afterlife, register_lived_activity_attempt,
                        possible_productive_witness_reorganizations,
                        own_provisioning_receipt, possible_provisioning_reorganizations,
                        own_commons_receipt, possible_commons_provisioning_reorganizations,
                       possible_dependency_project_reorganizations,
                       possible_dependency_means_revisions, qualify_interactivity_deferral,
                       possible_lexical_project_revaluations,
                       possible_interactivity_relations)
from .practical_difference import (start_selected_expectations, offer_addressed_lexical_alternatives,
    offer_historically_situated_object_invitations)
from .lived_genesis import proposals_from_bodily_history
from .historical_self_organization import (possible_lived_directional_orientation,
                                           possible_dependency_ambivalence,
                                           possible_counterhistory_release,
                                           possible_retrospective_orientation_revisions,
                                           possible_related_self_reconstitutions,
                                           freeze_historical_pressure_context,possible_cross_context_self_organizations)
from .distributed_power import record_actor_participation
from .practical_powers import retain_exercised_power, possible_repair_technique
from .historical_symbolic_means import symbolic_formation_sources
from .practical_inquiry import retain_personal_notice_exposure
from .material_investments import (
    retain_personal_object_encounter, possible_object_investments, freeze_open_material_exercise, possible_open_material_revisions)
from .historical_new_direction import world_qualified_independent_directions, require_world_direction_candidates, RELIEF_KIND, world_relief_direction_standing
from .unintended_goods import (possible_unintended_goods, qualify_incidental_object_takeup,
                               possible_cross_object_significance)
from .expectation_afterlife import (source_qualified_appraisal_candidates,
                                    possible_activity_affects, possible_course_affect_revisions, own_vocal_reception,
                                    possible_expressive_practices, possible_self_expression_affects)
from .routine_sources import (register_sourcefree_period_envelope, routine_exercise_receipt,
    possible_recurrent_routines, register_admitted_routine,
    possible_routine_revisions, register_routine_revision)
from .caregiving_practice import retain_performed_material_feeding
from .material_provisioning import offer_feeding_source_alternatives, offer_self_meal_source_alternatives
from .food_access_struggle import configure_food_power
from .food_power_reproduction import register_concession, received_enacted_food_power
from .institutional_procedure_learning import (
    possible_institutional_learning, possible_lived_institutional_differences,
    possible_notice_expectations, possible_notice_revisions,
)
from .material_dependency_history import conserve_sensed_material_nonperformance
from .livelihood_history import (
    conserve_incomplete_work, possible_recurrent_work_orientation, possible_relief_reconstitution,
)
from .psychic_genesis import (
    conserve_lived_episode,possible_contrast_end,possible_dependency_project_takeups,
    possible_productive_vocal_takeups)
from .joint_practice_genesis import possible_joint_practice
from .care_commitment_genesis import (
    conserve_costly_offered_care,candidate_care_commitment,possible_all_care_practice_revisions)
from .cultural_mediation import (
    conserve_personally_heard_reference,
    possible_cultural_object_inquiry,possible_reference_revision,
    freeze_exercised_cultural_inquiry,possible_exercised_cultural_inquiry_sources)
from .social_vocal_development import (
    conserve_reciprocated_vocal_turn,possible_vocal_coordination)
from .labor_dependency import register_work_regime
from .co_regulation_history import (
    possible_acquired_regulation, record_lived_co_regulation_response,
    possible_revision_after_nonresponse, possible_exercised_coregulation_sources)
from .plural_care_paths import (
    conserve_lived_high_resolution_care, plural_acquisition_candidate,
    sourcequalified_reopening)
from .functional_correspondence import (propose_actor_lived_correspondences,
                                        possible_functional_revisions)
from .initiative import continue_life
from .continuity_clock import (continue_to_discontinuity, continue_pre_encounter,
    qualify_contingent_world_notice, continue_mixed_history)
from .historical_parent_bridge import (render_blind_interview, qualify_family_pathways,
    family_encounter_evidence, FAMILY_SOURCE, FAMILY_GRADE, existing_family_binding)
from .material_conjunction import admit_authored_structural_history
from .operative_witness import freeze_operative_witness
from .parents import construct_parent, interview_readout, select_staged_counterpart
from .semantics import ValidatingSemanticService
from .historical_relational_formation import witnessed_receipts
from .relational_metabolism import (
    possible_witnessed_third_party_relation,
    possible_lived_cross_context_revaluations, possible_care_authority_revaluations,
    possible_care_authority_lifecycle_reorganizations)
from .world import (IndependentWorldAuthority, COOPERATIVE, add_cue,
                    register_recursive_encounter_paths, qualified_human_vocal_receipt, select_committed_human_event)

def actor_received_sign_surface(cue):
    """Restrict an already actor-qualified native sign to its lived surface.

    Preserve finite *received* qualities and symbolic terms, not the native
    referent, its source history, the authority's rule or another psyche.
    Availability remains distinct from attention, comprehension and value.
    """
    from .material_objects import _SURFACE_DOMAINS, MARK_FORMS
    if not isinstance(cue,dict) or cue.get('kind')=='opened_correspondence' or cue.get('modality')=='practical':
        return None
    row={k:copy(cue[k]) for k in ('kind','modality','description',
        'lexical_comprehension','vocal_cadence','source_actor',
        'speaker_identity_visually_eligible_not_recognition',
        'source_identity_visually_eligible_not_recognition',
        'lexical_acquisition_route') if k in cue}
    for k in ('not_actor_attention_or_understanding','recognition_not_established',
              'source_identification_not_established','not_affection_or_causal_comprehension',
              'not_lexical_comprehension_or_subjective_value','not_a_performed_experience',
              'public_content_not_yet_experienced','world_rule_truth_not_inferred_from_public_text',
              'ownership_and_private_history_not_perceived','public_appearance_not_complete_object_history',
              'address_does_not_establish_trust_or_confidentiality','not_acceptance_or_private_motive'):
        if cue.get(k) is True:row[k]=True
    if (cue.get('source_identification_not_established') is True or
            cue.get('speaker_identity_visually_eligible_not_recognition') is False or
            cue.get('source_identity_visually_eligible_not_recognition') is False):
        row['source_actor']=None
    if cue.get('lexical_comprehension')=='SOURCEFREE_CAPACITY_ELIGIBLE' and isinstance(cue.get('spoken_text'),str):
        row['spoken_text']=cue['spoken_text']
        row['utterance_claim_truth']='NOT_ESTABLISHED'
    features=cue.get('material_surface_features')
    if cue.get('modality')=='visual' and isinstance(features,dict):
        surface={k:features[k] for k,domain in _SURFACE_DOMAINS.items()
                 if isinstance(features.get(k),str) and features[k] in domain}
        if features.get('marked') in ('yes','no'):surface['marked']=features['marked']
        for i in range(1,9):
            k='mark_'+str(i)
            if isinstance(features.get(k),str) and features[k] in MARK_FORMS:surface[k]=features[k]
        if surface:row['material_surface_features']=surface
    arrangement=cue.get('ordinary_material_arrangement')
    if cue.get('modality')=='visual' and type(arrangement) is dict:
        count=arrangement.get('visible_count');counts=arrangement.get('feature_counts')
        allowed={k+':'+v for k in ('hue','contour') for v in _SURFACE_DOMAINS[k]}|{'marked:yes'}
        if (type(count) is int and 0<=count<=64 and type(counts) is dict and
                all(k in allowed and type(v) is int and 1<=v<=count for k,v in counts.items()) and
                all(sum(v for k,v in counts.items() if k.startswith(d+':'))<=count for d in ('hue','contour'))):
            row['ordinary_material_arrangement']={'visible_count':count,'feature_counts':copy(counts)}
            row['arrangement_not_individual_attention_or_meaning']=True
    if cue.get('kind') in ('ambient_feature_present','performed_orient') and cue.get('modality') in ('visual','auditory','tactile','olfactory'):
        quality=cue.get('ambient_quality')
        if isinstance(quality,str) and quality.strip() and len(quality)<=160:
            row['ambient_quality']=quality
    if cue.get('kind')=='care_bodily_contact' and cue.get('modality')=='tactile' and cue.get('source_identification_not_established') is True:
        quality=cue.get('contact_quality')
        if isinstance(quality,str) and quality and len(quality)<=64:row['contact_quality']=quality
    # The owner has already qualified these symbolic terms for this recipient.
    # Retain the received activity and temporal interval, not the object ref,
    # charter, counteroffer ancestry, other person's calendar or actual assent.
    terms_key=('occasion_terms' if cue.get('kind')=='addressed_ordinary_occasion_offer' else
               'public_occasion_terms' if cue.get('kind')=='performed_inspect' and cue.get('world_rule_truth_not_inferred_from_public_text') is True else None)
    terms=cue.get(terms_key) if terms_key else None
    if type(terms) is dict and terms.get('activity') in ('SING','REST','INSPECT'):
        start,end=terms.get('start'),terms.get('end')
        if type(start) is int and type(end) is int and 1<=start<end<=1000000:
            row[terms_key]={'activity':terms['activity'],'start':start,'end':end}
    if cue.get('kind')=='addressed_ordinary_occasion_response' and cue.get('occasion_response') in ('ACCEPT_ORDINARY_OCCASION','DECLINE_ORDINARY_OCCASION'):
        row['occasion_response']=cue['occasion_response']
    # These are already recipient-filtered actual material signs. Keep
    # only the personally presented amount/terms, not the other account,
    # source wage claim, escrow identity or analyst settlement.
    if cue.get('kind')=='own_contribution_payment' and cue.get('modality')=='visual':
        from decimal import Decimal
        from math import isfinite
        amounts=cue.get('own_contribution_amounts')
        if (type(amounts) is dict and set(amounts)=={'paid','due','unpaid'}
                and all(type(v) in (int,float) and isfinite(v) and 0<=v<1e12 for v in amounts.values())
                and Decimal(str(amounts['paid']))+Decimal(str(amounts['unpaid']))==Decimal(str(amounts['due']))):
            row['own_contribution_amounts']=copy(amounts)
    if cue.get('kind')=='own_detailed_wage_payment' and cue.get('modality')=='visual':
        amount=cue.get('paid_amount')
        if type(amount) in (int,float) and 0<amount<1e12:row['own_paid_amount']=amount
    if cue.get('kind')=='own_earned_household_settlement_review' and cue.get('modality')=='visual':
        sources=cue.get('reviewed_settlements')
        if isinstance(sources,list) and len(sources)<=12:
            row['own_standing_contribution_results']=[{k:copy(s[k]) for k in ('clock','requested','paid','unfunded')}
                for s in sources if isinstance(s,dict) and all(k in s for k in ('clock','requested','paid','unfunded'))]
    if cue.get('kind')=='own_earned_payments_review' and cue.get('modality')=='visual':
        sources=cue.get('reviewed_sources')
        if isinstance(sources,list) and len(sources)<=24:
            row['reviewed_own_payment_amounts']=[{k:copy(s[k]) for k in ('source_kind','paid','due','unpaid') if k in s}
                for s in sources if isinstance(s,dict) and s.get('source_kind') in ('AGGREGATE_WAGE','ACTUAL_ARREARS_REPAYMENT')]
    if cue.get('kind')=='addressed_earned_household_terms' and cue.get('modality')=='visual':
        amount=cue.get('amount');expiry=cue.get('expires_at')
        if (type(amount) in (int,float) and 0<amount<1e12 and type(expiry) is int
                and cue.get('operation') in ('REQUEST_HOUSEHOLD_CASH','OFFER_EARNED_HOUSEHOLD_CASH')):
            row['received_cash_terms']={'operation':cue['operation'],'amount':amount,'expires_at':expiry}
    return row


def retrospective_expression_packet(actor_id, observed):
    """One finite actor-perspectival surface, not a projection of the iceberg.

    `observed` comes from the actual actor-specific experiential receipt.
    Its analytic fields also serve developmental owners, so simply copying
    the receipt (even with a blacklist) leaks operative histories. Keep the
    personally available sign surface separate from the native audit.
    This is deliberately not a model of conscious recall or an expression
    admissibility test: self-articulation may be partial or mistaken.
    """
    if not isinstance(observed,dict) or observed.get('actor')!=actor_id:
        raise ValueError('EXPRESSION_FOREIGN_OR_ABSENT_RECEIPT')
    access={k:copy(observed[k]) for k in (
        'location','own_action','status','participated','felt_effect') if k in observed}
    access['actor']=actor_id
    # Do not forward even a valid private operation, trial, selected motive,
    # expectation, recruitment witness, world request or causal source ref.
    # All remain in the separate exact native experience and audit records.
    felt=observed.get('felt_enactment')
    access['felt_enactment']=({k:copy(felt[k]) for k in (
        'attempted_operation','body_access','objective_result_not_inferred') if k in felt}
        if isinstance(felt,dict) else None)
    signs=[row for cue in observed.get('perceived_cues',[])
           if (row:=actor_received_sign_surface(cue)) is not None]
    access['perceived_cues']=signs
    action=access.get('own_action') or (access['felt_enactment'] or {}).get('attempted_operation') or 'UNKNOWN_TO_ACTOR'
    # Outcome is a received sign of own activity, not the actual objective
    # world reason or another participant's result. Other perceived signs
    # remain available independently in the actor's sensory receipt.
    own_sign=next((c.get('description','EVENT_PERCEIVED') for c in signs
                  if c.get('source_actor')==actor_id and c.get('kind')=='performed_'+str(action).lower()),
                  'UNKNOWN_TO_ACTOR')
    return {'actor_id':actor_id,'actual':{'action':action,'outcome':own_sign,
                'status':access.get('status','UNKNOWN_TO_ACTOR')},
            'actor_accessible':access,'restriction':'NO_INNER_PSYCHIC_OMNISCIENCE',
            'expression_phase':'RETROSPECTIVE_ACTOR_SURFACE',
            'surface_is_fallible_not_operative_history_or_new_world_act':True}


def _bind_actor_trial_particular_object(alternatives, trial):
    """Choose one perceived thing, not one asserted explanation for perceiving it.

    One objective material object can be represented by an ordinary visible
    object option AND an independently acquired cultural or historical option.
    Their shared world referent is not an ambiguous physical object. For a
    source-object trial, retain the neutral visible-object binding, leaving
    the cultural alternative unselected rather than laundering its meaning
    into the actor's provisional purpose.
    """
    object_ref=trial.get('source_material_object_ref')
    if type(object_ref) is not str or not object_ref:
        raise ValueError('TRIAL_MATERIAL_OBJECT_NOT_UNIQUELY_BINDABLE')
    operation=trial.get('operation')
    if operation=='MAKE_OBJECT':
        # Formative object is not the not-yet-existing product. The ordinary
        # production course leaves exact borrowed means to the world rule.
        # This is not a caller-selected substitute tool or grant of use.
        rows=[a for a in alternatives if a.get('operation')==operation
              and a.get('project_id') is None
              and a.get('binding_status')=='UNATTRIBUTED_OPERATION'
              and a.get('grounds_status')=='EXPLORATORY_OR_UNRESOLVED_PROJECT_END'
              and a.get('world_request')=={'operation':operation,
                  'addressed_party_ref':None,'material_object_ref':None}]
        if len(rows)==1:return rows[0]
        raise ValueError('TRIAL_MATERIAL_OBJECT_NOT_UNIQUELY_BINDABLE')
    matches=[a for a in alternatives if
             type(a) is dict and a.get('operation')==operation
             and a.get('project_id') is None
             and type(a.get('world_request')) is dict
             and a['world_request'].get('material_object_ref')==object_ref]
    neutral=[a for a in matches if
             a.get('grounds_status')=='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE'
             and a.get('binding_status')=='OBJECT_CURRENTLY_VISIBLE_NOT_EVIDENCE_OF_RIGHTS']
    if len(neutral)==1:
        return neutral[0]
    if len(matches)==1:
        return matches[0]
    raise ValueError('TRIAL_MATERIAL_OBJECT_NOT_UNIQUELY_BINDABLE')


class ConstitutiveRuntime:
    def __init__(self,db,semantic=None,world_id='w1'):
        self.ledger=ResearchLedger(db)
        self.semantic=semantic or ValidatingSemanticService()
        self.world_id=world_id
        self.authority=IndependentWorldAuthority(self._independent_coactor_plan)

    @classmethod
    def with_explicit_json_llm(cls,db,*,endpoint,model,api_key,
                               allow_private_actor_data=False,
                               world_id='w1',transport=None):
        """Real opt-in semantic machinery; no implicit remote disclosure.

        This only selects a model provider. Psychic development still
        requires an actual world experience and the existing typed owner.
        """
        from .live_psychological_llm import ExplicitJSONLLMProvider
        provider=ExplicitJSONLLMProvider(
            endpoint=endpoint,model=model,api_key=api_key,
            allow_private_actor_data=allow_private_actor_data,
            transport=transport)
        return cls(db,semantic=ValidatingSemanticService(provider),
                   world_id=world_id)

    def initialize(self,parent_packets=None,child_id='nadia',child_name='Nadia',
                   *, authored_structural_history=None):
        world=blank_world(self.world_id)
        parent_packets=list(parent_packets or [])
        # World source is independent of the semantic construction of adults.
        # Validate before asking a model to construct anyone.
        if authored_structural_history is not None:
            admit_authored_structural_history(
                world,{a for a,_,_ in parent_packets}|{child_id},
                authored_structural_history)
        parents=[]
        for actor_id,name,packet in (parent_packets or []):
            person=construct_parent(actor_id,name,packet,self.semantic)
            parents.append(person)
        child=newborn(child_id,child_name)
        world['institutions']['hall_board']['members']=[parents[0]['id']] if parents else []
        # Source conditioning and fictional initialization share one transaction
        # and one immutable event-chain envelope. There must never be a committed
        # person with missing or unanchored source qualification.
        source_seals=[('fictional_source:'+a,'CONDITIONING_NOT_REAL_PERSON',packet)
                      for a,_,packet in (parent_packets or [])]
        if authored_structural_history is not None:
            source_seals.append(('authored_structural_history','FICTIONAL_WORLD_CONDITIONING',
                                 authored_structural_history))
        self.ledger.initialize(world,parents+[child],source_seals=source_seals)
        return {'world':self.world_id,'actors':[a['id'] for a in parents+[child]],'grade':GRADE}

    def initialize_antecedent_adult(self,actor_id,name,packet,*,authored_structural_history=None,
                                    other_adults=(),originary_material_setting=None):
        """Antecedent adult life, optionally with independently constructed adults.
        No precreated child or inferred relationship between the adults.
        """
        if originary_material_setting is not None:
            from .originary_world import initialize_originary_antecedent
            return initialize_originary_antecedent(self,[(actor_id,name,packet),*other_adults],
                originary_material_setting,authored_structural_history)
        world=blank_world(self.world_id)
        entries=[(actor_id,name,packet),*other_adults]
        ids=[a for a,_,_ in entries]
        if len(set(ids))!=len(ids):raise ValueError('DUPLICATE_ANTECEDENT_ACTOR')
        if authored_structural_history is not None:
            admit_authored_structural_history(world,set(ids),authored_structural_history)
        people=[construct_parent(a,n,p,self.semantic) for a,n,p in entries]
        seals=[('fictional_source:'+a,'CONDITIONING_NOT_REAL_PERSON',p) for a,_,p in entries]
        if authored_structural_history is not None:
            seals.append(('authored_structural_history','FICTIONAL_WORLD_CONDITIONING',authored_structural_history))
        self.ledger.initialize(world,people,source_seals=seals)
        return {'world':self.world_id,'actors':ids,'grade':GRADE}

    def register_family_pathways(self,mother_id,candidates):
        version,world=self.ledger.world(self.world_id)
        mother=self.ledger.actor(mother_id)[1]
        actors={a:self.ledger.actor(a)[1] for a in world['positions']}
        source=qualify_family_pathways(world,mother,candidates,actors,allow_birth_body_model=True,allow_birth_care_authority=True)
        sid='family_pathways:'+mother_id
        self.ledger.seal_source(sid,FAMILY_SOURCE,source,expected_world=version)
        return {'source_seal_id':sid,'proposal_clock':source['proposal_clock'],
                'candidate_ids':[x['id'] for x in source['candidates']], 'grade':FAMILY_GRADE}

    def _family_source(self,sid):
        row=self.ledger.source(sid)
        if not row or row['category']!=FAMILY_SOURCE:raise ValueError('FAMILY_SOURCE_NOT_SEALED')
        return row['content'],digest(row)

    def _admit_family_actor(self,version,world,actor,family,kind,sid,sha):
        aid=actor['id']
        if aid in world['positions']:raise ValueError('FAMILY_ACTOR_ALREADY_PRESENT')
        world['positions'][aid]=actor['location']
        world.setdefault('accounts',{})[aid]=0.0
        world.setdefault('holdings',{})[aid]={'food':0}
        world['family_genesis']=copy(family)
        if kind=='FAMILY_CHILD_BORN':
            from .historical_parent_bridge import apply_birth_care_authority
            apply_birth_care_authority(world,family)
        result=self.ledger.commit(self.world_id,version,world,{}, {},kind,aid,
                {'admitted_actor':aid,'source_seal_id':sid,'source_digest':sha,
                 'family_genesis':family,'no_automatic_actor_experience':True,'grade':FAMILY_GRADE},
                _family_actor=actor)
        return {'receipt':result['id'],'actor':aid,'stage':family['stage'],'grade':FAMILY_GRADE}

    def select_family_intersection(self,source_seal_id):
        version,world=self.ledger.world(self.world_id)
        source,sha=self._family_source(source_seal_id)
        mother=self.ledger.actor(source['mother'])[1]
        actors={a:self.ledger.actor(a)[1] for a in world['positions']}
        selected=select_staged_counterpart(world,mother,source,self.semantic,actors)
        if selected is None:return {'status':'ABSTAINED','grade':FAMILY_GRADE}
        path,father=selected
        if path['prior_shared_effects']=='RETAIN_EXISTING_ACTUAL_HISTORY':
            family=existing_family_binding(world,mother,source,path,actors,source_seal_id,sha)
            world['family_genesis']=copy(family)
            result=self.ledger.commit(self.world_id,version,world,{}, {},
                    'FAMILY_EXISTING_COUNTERPART_BOUND',father['id'],
                    {'family_genesis':family,'no_automatic_actor_experience':True,'grade':FAMILY_GRADE})
            return {'receipt':result['id'],'actor':father['id'],
                    'stage':family['stage'],'grade':FAMILY_GRADE}
        row={k:copy(path[k]) for k in ('id','source_ref','intersection_clock','intersection_site',
                 'conception_clock','birth_clock','child_id','child_name')}
        row.update({'mother':mother['id'],'counterpart':father['id'],'admitted_clock':world['clock'],
                    'proposal_clock':source['proposal_clock'],
                    'maternal_proposal_state_digest':source['maternal_proposal_state_digest'],
                    'maternal_selection_state_digest':stable_id('maternal_proposal',mother),
                    'prior_shared_effects':'UNKNOWN_NOT_ADMITTED'})
        family={'stage':'COUNTERPART_ADMITTED','source_seal_id':source_seal_id,
                'source_digest':sha,'selected_pathway':row,
                'not_relationship_household_consent_or_conception':True}
        return self._admit_family_actor(version,world,father,family,'FAMILY_COUNTERPART_ADMITTED',
                                        source_seal_id,sha)

    def admit_family_conception(self):
        """Explicit branch premise, not a deduction from social conduct."""
        version,world=self.ledger.world(self.world_id)
        family=world.get('family_genesis',{})
        if family.get('stage')!='COUNTERPART_ADMITTED':raise ValueError('FAMILY_NO_SELECTED_COUNTERPART')
        path=family['selected_pathway'];source,sha=self._family_source(family['source_seal_id'])
        if sha!=family['source_digest'] or world['clock']!=path['conception_clock']:
            raise ValueError('FAMILY_CONCEPTION_WRONG_SOURCE_OR_CLOCK')
        if not all(world['positions'].get(a)==path['intersection_site'] for a in (path['mother'],path['counterpart'])):
            raise ValueError('FAMILY_CONCEPTION_LOCATION_UNQUALIFIED')
        encounters=family_encounter_evidence(world,path)
        if not encounters:raise ValueError('FAMILY_NO_ACTUAL_DIRECTED_ENCOUNTER')
        family['stage']='CONCEPTION_ADMITTED'
        family['conception']={'id':stable_id('conditional_conception',path),
             'clock':world['clock'],'encounter_evidence':encounters[-1],
             'sourcefree_branch_premise_not_biological_or_consent_inference':True,
             'no_child_actor_yet':True,'grade':FAMILY_GRADE}
        result=self.ledger.commit(self.world_id,version,world,{}, {},
                'FAMILY_CONCEPTION',None,{'family_genesis':copy(family),'grade':FAMILY_GRADE})
        return {'receipt':result['id'],'stage':family['stage'],'grade':FAMILY_GRADE}

    def realize_family_birth(self):
        version,world=self.ledger.world(self.world_id)
        family=world.get('family_genesis',{})
        if family.get('stage')!='CONCEPTION_ADMITTED':raise ValueError('FAMILY_NO_ADMITTED_CONCEPTION')
        path=family['selected_pathway'];source,sha=self._family_source(family['source_seal_id'])
        if sha!=family['source_digest'] or world['clock']!=path['birth_clock']:
            raise ValueError('FAMILY_BIRTH_WRONG_SOURCE_OR_CLOCK')
        from .historical_parent_bridge import birth_from_gestational_course
        child,family=birth_from_gestational_course(world,source,sha,self.ledger.events(),actors=self.ledger.actors())
        return self._admit_family_actor(version,world,child,family,'FAMILY_CHILD_BORN',
                                        family['source_seal_id'],sha)

    def snapshot(self,actor_id):
        _,world=self.ledger.world(self.world_id)
        _,person=self.ledger.actor(actor_id)
        return asdict(materialize(person,world))

    def see(self,actor_id):
        _,world=self.ledger.world(self.world_id)
        _,person=self.ledger.actor(actor_id)
        return asdict(actor_access(person,world))

    def situated(self,actor_id):
        _,world=self.ledger.world(self.world_id)
        _,person=self.ledger.actor(actor_id)
        const=materialize(person,world)
        access=actor_access(person,world)
        return asdict(compose(const,access))

    def cue(self,actor_id=None,kind='ordinary_contact',tags=None,location='home',
            description='',modality='visual',private_to=None,lasting_ticks=0):
        """External world fixture change, not an actor psychological event."""
        wv,world=self.ledger.world(self.world_id)
        if actor_id is not None:self.ledger.actor(actor_id)
        # R13/P073: an explicit empty set of signs is not a missing value.
        # False, empty text, tuples and mixed types cannot be coerced into
        # a new analyst tag, thereby inventing actor-receivable evidence.
        if tags is None:
            terms=[kind]
        elif type(tags) is not list or any(type(t) is not str for t in tags):
            raise ValueError('INVALID_CUE_TAGS')
        else:
            terms=tags
        cue=add_cue(world,kind,terms,location=location,description=description,
                    modality=modality,private_to=private_to,source_actor=actor_id,
                    clock_offset=1,lasting_ticks=lasting_ticks)
        world['clock']+=1
        from .continuity_clock import settle_external_notice_boundary
        settle_external_notice_boundary(world)
        receipt=self.ledger.commit(self.world_id,wv,world,{}, {},'OBJECTIVE_CUE',actor_id,
            {'cue_ref':cue['id'],'issuer':'EXTERNAL_RESEARCH_FIXTURE','not_actor_memory':True})
        return {'receipt':receipt['id'],'cue':cue,'grade':GRADE}

    def post_sourcefree_own_course_desk(self,spec):
        """Present institutional service, not an autobiographical event."""
        from .prospective_course_statement import post_sourcefree_own_course_desk
        v,world=self.ledger.world(self.world_id)
        result=post_sourcefree_own_course_desk(world,spec)
        if result['status']=='ALREADY_POSTED':return result
        committed=self.ledger.commit(self.world_id,v,world,{}, {},
            'SOURCEFREE_PROSPECTIVE_OWN_COURSE_DESK',None,{
                **result,'world_only_not_actor_experience':True,
                'no_backfilled_reports_or_course_election':True,'grade':GRADE})
        return {**result,'receipt':committed['id'],'grade':GRADE}

    def post_sourcefree_stock_means(self,spec):
        """Install present sourcefree conversion terms, not a person's acts."""
        from .material_provisioning import post_sourcefree_stock_means
        v,world=self.ledger.world(self.world_id)
        result=post_sourcefree_stock_means(world,spec)
        if result['status']=='ALREADY_POSTED':return result
        committed=self.ledger.commit(self.world_id,v,world,{}, {},
            'SOURCEFREE_PROSPECTIVE_STOCK_MEANS',None,{
                **result,'world_only_not_actor_experience':True,
                'no_material_delivery_or_election_inferred':True,'grade':GRADE})
        return {**result,'receipt':committed['id'],'grade':GRADE}

    def post_sourcefree_destination_notice(self,spec):
        """A present world-only fixture, not an actor's act or experience."""
        from .practical_inquiry import post_sourcefree_destination_notice
        v,world=self.ledger.world(self.world_id)
        result=post_sourcefree_destination_notice(world,spec)
        if result['status']=='ALREADY_POSTED':return result
        committed=self.ledger.commit(self.world_id,v,world,{}, {},
            'SOURCEFREE_PROSPECTIVE_PUBLIC_DESTINATION',None,{
                **result,'world_only_not_actor_experience':True,
                'no_route_or_permission_or_perception_inferred':True,'grade':GRADE})
        return {**result,'receipt':committed['id'],'grade':GRADE}

    def post_sourcefree_stock_input_notice(self,spec):
        """Current world-only inscription, not inspection or production."""
        from .practical_inquiry import post_sourcefree_stock_input_notice
        v,world=self.ledger.world(self.world_id)
        result=post_sourcefree_stock_input_notice(world,spec)
        if result['status']=='ALREADY_POSTED':return result
        committed=self.ledger.commit(self.world_id,v,world,{}, {},
            'SOURCEFREE_PROSPECTIVE_STOCK_INPUT_NOTICE',None,{
                **result,'world_only_not_actor_experience':True,
                'no_input_delivery_or_election_inferred':True,'grade':GRADE})
        return {**result,'receipt':committed['id'],'grade':GRADE}

    def post_sourcefree_stock_circulation(self,spec):
        """Current-cut admission, with all future deliveries independently settled."""
        from .material_provisioning import post_sourcefree_stock_circulation
        v,world=self.ledger.world(self.world_id)
        result=post_sourcefree_stock_circulation(world,spec)
        if result['status']=='ALREADY_POSTED':return result
        committed=self.ledger.commit(self.world_id,v,world,{}, {},
            'SOURCEFREE_PROSPECTIVE_STOCK_CIRCULATION',None,{
                **result,'world_only_not_actor_experience':True,
                'no_delivery_title_or_wage_inferred':True,'grade':GRADE})
        return {**result,'receipt':committed['id'],'grade':GRADE}

    def post_sourcefree_food_production(self,spec):
        """Current-cut independent food conversion, no production or price write."""
        from .material_provisioning import post_sourcefree_food_production
        v,world=self.ledger.world(self.world_id)
        result=post_sourcefree_food_production(world,spec)
        if result['status']=='ALREADY_POSTED':return result
        committed=self.ledger.commit(self.world_id,v,world,{}, {},
            'SOURCEFREE_PROSPECTIVE_FOOD_PRODUCTION',None,{
                **result,'world_only_not_actor_experience':True,
                'no_inventory_or_actor_action_inferred':True,'grade':GRADE})
        return {**result,'receipt':committed['id'],'grade':GRADE}

    def post_sourcefree_stock_interruption(self,spec):
        """World-only current-cut interruption of future circulation."""
        from .material_provisioning import post_sourcefree_stock_interruption
        v,world=self.ledger.world(self.world_id)
        result=post_sourcefree_stock_interruption(world,spec)
        if result['status']=='ALREADY_POSTED':return result
        committed=self.ledger.commit(self.world_id,v,world,{}, {},
            'SOURCEFREE_PROSPECTIVE_STOCK_INTERRUPTION',None,{
                **result,'world_only_not_actor_experience':True,
                'no_immediate_inventory_or_actor_effect':True,'grade':GRADE})
        return {**result,'receipt':committed['id'],'grade':GRADE}

    def post_sourcefree_route_interruption(self,spec):
        """Independent prospective carrier interruption; no actor event."""
        from .ordinary_route_interruptions import post_sourcefree_route_interruption
        v,world=self.ledger.world(self.world_id)
        result=post_sourcefree_route_interruption(world,spec)
        if result['status']=='ALREADY_POSTED':return result
        committed=self.ledger.commit(self.world_id,v,world,{}, {},
            'SOURCEFREE_PROSPECTIVE_ROUTE_INTERRUPTION',None,{
                **result,'world_only_not_actor_experience':True,
                'no_crossing_or_fare_or_actor_awareness':True,'grade':GRADE})
        return {**result,'receipt':committed['id'],'grade':GRADE}

    def post_sourcefree_carrier_route(self,spec):
        """Independent prospective carrier service; no actor event."""
        from .ordinary_route_interruptions import post_sourcefree_carrier_route
        v,world=self.ledger.world(self.world_id)
        result=post_sourcefree_carrier_route(world,spec)
        if result['status']=='ALREADY_POSTED':return result
        committed=self.ledger.commit(self.world_id,v,world,{}, {},
            'SOURCEFREE_PROSPECTIVE_CARRIER_ROUTE',None,{
                **result,'world_only_not_actor_experience':True,
                'no_crossing_or_fare_or_actor_awareness':True,'grade':GRADE})
        return {**result,'receipt':committed['id'],'grade':GRADE}

    def post_sourcefree_stock_result_notice(self,spec):
        """Release actual local material terms, not anyone's reception."""
        from .practical_inquiry import post_sourcefree_stock_result_notice
        v,world=self.ledger.world(self.world_id)
        result=post_sourcefree_stock_result_notice(world,spec)
        if result['status']=='ALREADY_POSTED':return result
        committed=self.ledger.commit(self.world_id,v,world,{}, {},
            'SOURCEFREE_PUBLIC_STOCK_CIRCULATION_RESULT',None,{
                **result,'world_only_not_actor_experience':True,
                'no_actor_awareness_or_assent_inferred':True,'grade':GRADE})
        return {**result,'receipt':committed['id'],'grade':GRADE}

    def offer_contingent_world_notice(self,proposal):
        """Offer a common event *candidate* into this branch's existing world.

        A system-wide calendar or live-news service can propose the same
        sourcefree notice to multiple separate continuities. No such service
        is implemented by this method. Each branch independently checks its
        present world; eligibility admits ONLY a public sensory sign, not
        scripted physical consequences, actor assent, knowledge, or emotion.
        """
        v,world=self.ledger.world(self.world_id)
        actors=self.ledger.actors()
        verdict=qualify_contingent_world_notice(world,actors,proposal)
        offer_hash=digest(proposal)
        prior=[c for c in world['cues']
               if c.get('contingent_offer_id')==proposal['offer_id']]
        if prior:
            if (len(prior)!=1 or prior[0].get('contingent_offer_hash')!=offer_hash):
                raise ValueError('CONTINGENT_NOTICE_CONFLICTING_REPLAY')
            return {'status':'ALREADY_ADMITTED_IN_THIS_WORLD',
                    'offer_id':proposal['offer_id'],'cue_ref':prior[0]['id'],
                    'clock':world['clock'],'no_second_world_event':True,
                    'grade':GRADE}
        if verdict['status']!='ELIGIBLE_SOURCEFREE_NOTICE_ONLY':
            return {**verdict,'no_world_write':True,'grade':GRADE}
        from .continuity_clock import contingent_notice_context_receipt
        context_receipt=contingent_notice_context_receipt(proposal,verdict)
        cue=add_cue(world,proposal['kind'],proposal['tags'],
                    location=proposal['location'],
                    description=proposal['description'],
                    modality='auditory',source_actor=None,
                    clock_offset=1,lasting_ticks=0)
        cue['contingent_offer_id']=proposal['offer_id']
        cue['contingent_offer_hash']=offer_hash
        cue['external_sign_only_not_verified_news_or_world_damage']=True
        world['clock']+=1
        from .continuity_clock import settle_external_notice_boundary
        settle_external_notice_boundary(world)
        committed=self.ledger.commit(self.world_id,v,world,{}, {},
             'SOURCEFREE_CONTINGENT_WORLD_NOTICE',None,{
                'offer_id':proposal['offer_id'],
                'proposal_hash':offer_hash,
                'cue_ref':cue['id'],
                'independent_branch_eligibility':verdict['status'],
                **context_receipt,
                'world_life_not_user_or_model_autocompleted':True,
                'not_proof_of_current_real_world_event':True,
                'not_actor_perception_memory_emotion_or_consent':True,
                'grade':GRADE})
        return {'status':'ADMITTED_SOURCEFREE_NOTICE_ONLY',
                'receipt':committed['id'],'cue_ref':cue['id'],
                'clock':world['clock'],'offer_id':proposal['offer_id'],
                'no_material_consequence_inferred':True,'grade':GRADE}

    def _actor_plan(self,actor_id,world,actors,requested_action=None,requesting_actor=None,requesting_action=None,*,_principal_projection=None):
        actor=actors[actor_id]
        # Internal same-stack, same-phase result from step's pre-event audit.
        # Public plan and the independent coactor planner always read afresh.
        if _principal_projection is None:
            c=materialize(actor,world);e=actor_access(actor,world);situated=asdict(compose(c,e))
        else:
            e,situated=_principal_projection
        options=copy(situated['candidate_actions'])
        from .earned_household_cash import OPERATIONS as EARNED_CASH_OPERATIONS, alternatives as earned_cash_alternatives
        if requested_action is None and requesting_actor is None:
            for o in options:
                if o['action'] in EARNED_CASH_OPERATIONS:
                    from .standing_earned import particular_currents
                    alts=earned_cash_alternatives(world,actor,e,o['action'])
                    alts,suspended,opposed=particular_currents(situated,alts)
                    o['practical_alternatives']=alts
                    if suspended or opposed:
                        o['particular_shortfall_suspended']=suspended
                        o['particular_shortfall_antagonisms']=opposed
                        situated.setdefault('particular_shortfall_suspended',[]).extend(suspended)
                        situated.setdefault('particular_shortfall_antagonisms',[]).extend(opposed)
                    o['project_courses']=[]
            options=[o for o in options if o['action'] not in EARNED_CASH_OPERATIONS or o.get('practical_alternatives')]
        if requested_action is None and requesting_actor is None:
            from .residential_tenure import OPERATIONS as RESIDENCE_OPERATIONS,residence_practical_alternatives
            for o in options:
                if o['action'] in RESIDENCE_OPERATIONS:
                    o['practical_alternatives']=residence_practical_alternatives(world,actor,e,o)
            options=[o for o in options if o['action'] not in RESIDENCE_OPERATIONS or o['practical_alternatives']]
        if requested_action is None and requesting_actor is None:
            from .household_reproduction import OPERATIONS,household_practical_alternatives
            for o in options:
                if o['action'] in OPERATIONS:
                    o['practical_alternatives']=household_practical_alternatives(world,actor,e,o)
            options=[o for o in options if o['action'] not in OPERATIONS or o['practical_alternatives']]
        if requested_action is None and requesting_actor is None:
            from .practical_inquiry import public_destination_alternatives
            for o in options:
                if o['action']=='MOVE':
                    o.setdefault('practical_alternatives',[]).extend(public_destination_alternatives(world,actor,e))
        if requested_action is None and requesting_actor is None:
            from .ordinary_mobility import dependent_carry_alternatives
            from .practical_difference import familiar_destination_rows
            # Only a personally experienced destination and a presently
            # accessible child can enter the actor's prospective care course.
            # The M2 world separately settles route, authority and bodily cost.
            options=[o for o in options if o['action']!='CARRY_CHILD']
            care=next((o for o in options if o['action']=='CARE'),None)
            if care is not None:
                alternatives=dependent_carry_alternatives(world,actors,actor,e,
                    familiar_destination_rows(materialize(actor,world),e),care)
                if alternatives and eligible(actor['body'],'CARRY_CHILD')[0]:
                    options.append({'action':'CARRY_CHILD','score':care['score'],
                        'basis':['PRESENT_DEPENDENT_AND_PERSONALLY_LIVED_DESTINATION'],
                        'project_courses':copy(care.get('project_courses',[])),
                        'practical_alternatives':alternatives})
        if requested_action is None and requesting_actor is None:
            from .dependent_care import OPERATIONS as CARE_OPERATIONS,care_arrangement_alternatives
            for o in options:
                if o['action'] in CARE_OPERATIONS:
                    # H100 receives H66 before current inhibition. Only surviving
                    # exact options may enter, with named courses taking precedence
                    # over duplicate project-free requests, never over distinct ones.
                    entrance=[q for q in o.get('practical_alternatives',[]) if q.get('binding_status') in
                        ('OWN_INSPECTED_PUBLIC_CARE_TERMS_NOT_ASSENT','RECEIVED_CARE_TERMS_NOT_ASSENT_OR_FUNDING')]
                    named=care_arrangement_alternatives(world,actor,e,o)
                    named_requests=[q['world_request'] for q in named if q.get('project_id') is not None]
                    ids={q['option_id'] for q in named}
                    o['practical_alternatives']=named+[q for q in entrance if q['option_id'] not in ids and q['world_request'] not in named_requests]
            options=[o for o in options if o['action'] not in CARE_OPERATIONS or o['practical_alternatives']]
        if requested_action is None and requesting_actor is None and (world['sites'].get(e.location,{}).get('ordinary_product_forms') is not None or any(p.get('material_product_form_ref') is not None for p in actor.get('projects',[]))):
            from .material_objects import ordinary_product_alternatives
            for o in options:
                if o['action']=='MAKE_OBJECT':
                    # Preserve unrelated and project-free existing alternatives.
                    old=o['practical_alternatives'];o['practical_alternatives']=[q for q in old if q.get('project_id') is None]+ordinary_product_alternatives(world,actor,e,o)
            options=[o for o in options if o['action']!='MAKE_OBJECT' or o.get('practical_alternatives')]
        if requested_action is None:
            # H51/H52 owns finite arrangements, actual receipt and independent
            # settlement. BG21 additionally receives a project-free entrance.
            # Preserve unrelated SING/REST, including ordinary solo activity.
            named={p['id'] for p in actor.get('projects',[])
                   if p.get('ordinary_occasion_program_ref') is not None}
            for o in options:
                op=o['action']
                if op not in OCCASION_OPERATIONS|OCCASION_ACTIVITIES|{'INSPECT'}:continue
                original=o.get('practical_alternatives',[])
                qualified=(occasion_alternatives(world,actor,e,o)+preproject_occasion_alternatives(world,actor,e,op)) if requesting_actor is None else []
                # H57: INSPECT may be a particular agreed activity as well
                # as a solitary inquiry. Filter only the named occasion
                # project courses; retain all unrelated inspection options.
                if op in OCCASION_OPERATIONS:
                    o['practical_alternatives']=qualified
                else:
                    o['practical_alternatives']=[q for q in original
                        if q.get('project_id') not in named]+qualified
                retained={q.get('project_id') for q in o['practical_alternatives']}
                o['project_courses']=[q for q in o.get('project_courses',[])
                    if q['project_id'] in retained or (op in OCCASION_ACTIVITIES
                        and q['project_id'] not in named)]
                # An unavailable named course remains a possible psychic
                # pressure in the pre-event audit, not an executable purpose.
            options=[o for o in options if o['action'] not in OCCASION_OPERATIONS
                     or o.get('practical_alternatives')]
            from .prospective_horizon import bind_ordinary_offer_trials
            for o in options:bind_ordinary_offer_trials(o)
        if requested_action is None and requesting_actor is None:
            from .world import general_visible_notice_alternatives
            rows=general_visible_notice_alternatives(world,actor,e)
            option=next((o for o in options if o['action']=='INSPECT'),None)
            # Do not recreate an action after composition has withheld it.
            # The exact same objective opportunity entered actor_access
            # before psychodynamic composition; the packet binds only the
            # surviving action, including a genuinely recruited old form.
            if rows and option is not None:
                option.setdefault('practical_alternatives',[]).extend(rows)
                from .household_reproduction import procurement_formed_inquiry_alternatives
                option['practical_alternatives'].extend(
                    procurement_formed_inquiry_alternatives(world,actor,e,situated,rows))
        if requesting_actor is not None:
            valid=COOPERATIVE.get(requesting_action,set())
            opts=[o for o in options if o['action'] in valid]
            allowed,_=eligible(actor['body'],'REFUSE')
            if allowed:opts.append({'action':'REFUSE','score':.07,'basis':['independent_actor_refusal'],
                                    'opportunity':'ACTOR_RIGHT'})
            # Neutral nonparticipation is a prospective Other-owned choice, not an act.
            opts.append({'action':'WAIT','score':.0,'basis':['independent_neutral_nonparticipation'],
                         'opportunity':'NO_PERFORMED_RESPONSE'})
            options=sorted(opts,key=lambda x:(-x['score'],x['action']))
        if requested_action is not None:
            # Injected actor conduct is disclosed, never called self-generated.
            ok,why=eligible(actor['body'],requested_action)
            if not ok: raise ValueError('ACTOR_ACTION_BODILY_INELIGIBLE:'+why)
            action=requested_action
            basis=['EXTERNAL_RESEARCH_ACTION_INJECTION']
            purpose={'status':'EXTERNALLY_INJECTED_NO_ATTESTED_ACTOR_PURPOSE',
                     'project_id':None,'selection_grade':'EXTERNAL_INJECTION',
                     'other_available_projects_not_claimed':True}
            authority='INJECTED_NOT_NATIVE_ACTOR_CHOICE'
            practical={'status':'EXTERNAL_RESEARCH_OPERATION',
                       'option_id':None,'project_id':None,
                       'anticipated_difference':None,
                       'actor_has_explicit_reason':'NOT_ESTABLISHED',
                       'conscious_availability':'NOT_INFERRED',
                       'operative_selection_witness':{
                           'policy_path':'EXTERNAL_INJECTION_NOT_ACTOR_INITIATIVE',
                           'source_grade':GRADE,
                           'historical_motive':'NOT_INFERRED'}}
            bound_target=None
        else:
            # The new selection interface offers actor-scoped *practical*
            # alternatives, not merely operation names. It also accepts the
            # older action-only policy with explicitly unresolved purposes.
            # A model policy is NOT a conscious iceberg manager.
            ensemble_options=[]
            for o in options:
                if o.get('action')=='FEED':
                    # Same actor-owned practical selector; no new semantic call.
                    source_options=offer_feeding_source_alternatives(world,e,o)
                    if requesting_actor is not None:
                        source_options=[v for v in source_options
                            if v['world_request']['addressed_party_ref']==requesting_actor]
                    o.setdefault('practical_alternatives',[]).extend(source_options)
                elif o.get('action')=='SING' and requesting_actor is None:
                    from .labor_dependency import remunerated_contribution_alternatives
                    new_paid=remunerated_contribution_alternatives(world,actor,o)
                    if new_paid:
                        from .expectation_afterlife import annotate_singing_context
                        for q in new_paid:annotate_singing_context(actor,q,e.location)
                    o.setdefault('practical_alternatives',[]).extend(new_paid)
                    # Explicit invitation to a bounded ensemble of actually
                    # perceived actors, never inferred participation.
                    present=sorted({c['source_actor'] for c in e.cues
                                    if c.get('kind')=='coactor_present'
                                    and c.get('source_actor') in actors})
                    if 2<=len(present)<=4:
                        alternatives=o.setdefault('practical_alternatives',[])
                        for q in list(alternatives):
                            if (q.get('grounds_status')!='AVAILABLE_SINGLE_PROJECT_COURSE'
                                    or q.get('binding_status')!='NO_ADDRESSED_PARTY'
                                    or q.get('project_id') is None
                                    or q['world_request'].get('material_object_ref') is not None):
                                continue
                            row=copy(q);row.update(
                                option_id=stable_id('ensemble_invitation',{'base':q['option_id'],'members':present}),
                                grounds_status='CURRENT_PLURAL_VOCAL_INVITATION',
                                binding_status='EXACT_PRESENT_OTHERS_NOT_ASSENT',
                                invited_actor_refs=present)
                            ensemble_options.append(row)
                    o.setdefault('practical_alternatives',[]).extend(
                        offer_historically_situated_object_invitations(actor,e,o,
                            [a for opt in options if opt.get('action')=='INSPECT'
                             for a in opt.get('practical_alternatives',[])]))
                elif o.get('action')=='EAT' and requesting_actor is None:
                    o.setdefault('practical_alternatives',[]).extend(
                        offer_self_meal_source_alternatives(world,e,o))
            if requesting_actor is not None:
                # A possible invitation cannot appropriate a course bound to
                # an unrelated Other. Keep the response itself independent.
                for o in options:
                    if o['action'] not in COOPERATIVE.get(requesting_action,set()):
                        continue
                    original=o.get('practical_alternatives',[])
                    compatible=[a for a in original if
                        a.get('binding_status')!='UNBOUND_PARTY_NOT_PRESENT' and
                        a.get('world_request',{}).get('addressed_party_ref') in (None,requesting_actor)]
                    o['practical_alternatives']=compatible
                    retained={a['project_id'] for a in compatible if a.get('project_id') is not None}
                    o['project_courses']=[c for c in o.get('project_courses',[])
                                          if c['project_id'] in retained]
                    o['basis']=[b for b in o.get('basis',[]) if not
                        (isinstance(b,str) and b.startswith('project:') and b[8:] not in retained)]
            # Keep the ordinary practical roster exact. An addressed lexical
            # refinement is offered separately, but uses the same option ID
            # selection and qualification path when explicitly selected.
            addressed_options=[alt for o in options
                for alt in offer_addressed_lexical_alternatives(e,o,set(situated.get(
                    'attention_frame',{}).get('focally_eligible_cue_refs',[])))]
            if requesting_actor is not None:addressed_options=[]
            # The solo course's differentiated significance cannot be copied
            # into ensemble, addressed or independently responding refinements.
            from .expectation_afterlife import remove_singing_context
            for q in [*ensemble_options,*addressed_options,*[a for o in options for a in o.get('practical_alternatives',[])]]:
                if q.get('singing_course_context') is not None and (requesting_actor is not None or q.get('grounds_status') not in ('AVAILABLE_SINGLE_PROJECT_COURSE','ACTOR_LOCAL_REMUNERATED_CONTRIBUTION')):
                    remove_singing_context(q)
            from .historical_work_care import apply_remunerated_care_currents
            apply_remunerated_care_currents(situated,options)
            if requesting_actor is None:annotate_project_free_formation_exercises(actor,situated,options,e.location)
            flat_alternatives=[copy(alt) for o in options
                               for alt in o.get('practical_alternatives',[])]
            flat_trials=[copy(t) for o in options for t in o.get('possible_end_trials',[])]
            private_options=(offer_private_rehearsals(actor,world['clock'],e.location,
                [o['action'] for o in options]) if requesting_actor is None else [])
            from .reflective_regulation import offer_nondeclarative_representations,offer_mature_nondeclarative_companions
            mature_companions=(offer_mature_nondeclarative_companions(actor,world['clock'],e.location,[o['action'] for o in options]) if requesting_actor is None else [])
            nondeclarative_options=(offer_nondeclarative_representations(actor,world['clock'],e.location,[o['action'] for o in options]) if requesting_actor is None else [])
            from .private_activity_carrier import rest_carrier_available,attach_rest_options
            rest_nondeclarative_options=(offer_nondeclarative_representations(actor,world['clock'],e.location,[o['action'] for o in options],carrier_operation='REST') if requesting_actor is None and rest_carrier_available(options) else [])
            comparison_options=(offer_private_comparisons(actor,world['clock'],e.location,[o['action'] for o in options]) if requesting_actor is None else [])
            from .reflective_regulation import private_language_speech_sources
            # Exact retained articulation may supply a particular voluntary
            # speech opportunity; presence supplies no assent or reception.
            operations=[o['action'] for o in options]
            product_entrance=('SPEAK' not in operations and requesting_actor is None
                and eligible(actor['body'],'SPEAK')[0]
                and any(c.get('kind')=='coactor_present' and c.get('source_actor')!=actor_id for c in e.cues))
            speech_product_options=(private_language_speech_sources(actor,world['clock'],e.location,
                operations+(['SPEAK'] if product_entrance else []),comparison_options) if requesting_actor is None else [])
            product_only_speech=bool(product_entrance and speech_product_options)
            if product_only_speech:
                from .practical_difference import practical_alternatives
                option={'action':'SPEAK','score':0.0,'basis':['PRESENT_OTHER_AND_ACCESSIBLE_PRIVATE_LANGUAGE_PRODUCT'],
                        'project_courses':[],'opportunity':'EXACT_SELECTED_PRIVATE_LANGUAGE_SOURCE_REQUIRED'}
                option['practical_alternatives']=practical_alternatives(materialize(actor,world),e,option)
                options.append(option)
                flat_alternatives.extend(copy(option['practical_alternatives']))
                addressed_options.extend(offer_addressed_lexical_alternatives(e,option,set(situated.get(
                    'attention_frame',{}).get('focally_eligible_cue_refs',[]))))
            # Only now are all exact recipient refinements present. The
            # particular history must not be copied from an unaddressed base
            # or generalized to another Other sharing the same project.
            from .particular_expectation import annotate_options,annotate_affects
            particular_alternatives=[*addressed_options,*flat_alternatives,
                *[a for o in options for a in o.get('practical_alternatives',[])]]
            annotate_options(actor,particular_alternatives)
            annotate_affects(actor,particular_alternatives,e.location)
            from .particular_interactivity import annotate as annotate_particular_interactivity
            native_alternatives=[a for o in options for a in o.get('practical_alternatives',[])]
            annotate_particular_interactivity(actor,[*addressed_options,*native_alternatives],e.location)
            # Match the exact packet copies to the native selected alternatives.
            from .particular_interactivity import KIND as PARTICULAR_INTERACTIVITY
            by_option={}
            for a in native_alternatives:by_option.setdefault(a['option_id'],[]).append(a)
            for a in flat_alternatives:
                rows=by_option.get(a['option_id'],[])
                if len(rows)!=1:continue
                currents=[q for q in rows[0].get('interactivity_currents',[]) if q.get('course_relation_kind')==PARTICULAR_INTERACTIVITY]
                if currents:a.setdefault('interactivity_currents',[]).extend(copy(currents))
            undertaking_options=(offer_undertaking_attention(actor,world,e,
                situated.get('attention_frame',{}).get('focally_eligible_cue_refs',[]))
                if requesting_actor is None and any(o['action']=='ORIENT' for o in options) else [])
            correspondence_options=(offer_correspondence_attention(actor,world,e)
                if requesting_actor is None and any(o['action']=='ORIENT' for o in options) else [])
            # Query one committed tail row only for a potentially receivable
            # directed human utterance; no whole-history hydration per beat.
            focal_options=(offer_focal_encounters(actor,e,
                situated.get('attention_frame',{}).get('focally_eligible_cue_refs',[]),
                world=world,ledger_event=(self.ledger.latest_event()
                    if any(c.get('visitor_speech_addressed_to_recipient') is True
                           for c in e.cues) else None))
                if requesting_actor is None and any(o['action']=='ORIENT' for o in options) else [])
            actor_packet={'actor':{'id':actor_id,'role':actor['role'],
                'body':copy(actor['body'])},
                'accessible':{k:v for k,v in asdict(e).items() if k!='inaccessible_count'},
                'situated':situated,'options':options,
                'practical_options':flat_alternatives,
                **({'ensemble_options':copy(ensemble_options)} if ensemble_options else {}),
                **({'addressed_lexical_options':copy(addressed_options)} if addressed_options else {}),
                'possible_end_trials':flat_trials,
                'private_rehearsal_options':copy(private_options),
                **({'nondeclarative_representation_options':copy(nondeclarative_options)} if nondeclarative_options else {}),
                **({'mature_nondeclarative_companion_options':copy(mature_companions)} if mature_companions else {}),
                **({'private_comparison_options':copy(comparison_options)} if comparison_options else {}),
                **({'private_language_speech_options':copy(speech_product_options)} if speech_product_options else {}),
                'undertaking_attention_options':copy(undertaking_options),
                **({'correspondence_attention_options':correspondence_options} if correspondence_options else {}),
                **({'focal_encounter_options':focal_options} if focal_options else {}),
                'possible_end_trial_does_not_establish_motive':True,
                'selected_option_is_not_conscious_intent':True,
                'requesting_actor':requesting_actor,'requesting_action':requesting_action}
            actor_packet=attach_rest_options(actor_packet,rest_nondeclarative_options)
            rest_nondeclarative_options=actor_packet.get('nondeclarative_rest_options',[])
            proposed=self.semantic.proposal('actor_attempt',actor_packet)
            private_choice=None
            if any(k in proposed for k in ('private_rehearsal_id','private_rehearsal_content','private_rehearsal_companion_id','private_rehearsal_realization')):
                paired='private_rehearsal_companion_id' in proposed
                rows=[o for o in (comparison_options if paired else private_options) if o['rehearsal_id']==proposed.get('private_rehearsal_id')]
                content=proposed.get('private_rehearsal_content')
                deferred=proposed.get('private_rehearsal_realization')=='ACTOR_LIMITED_SELF_LANGUAGE'
                if (len(rows)!=1 or proposed.get('action')!='WAIT'
                        or any(proposed.get(k) is not None for k in
                               ('project_id','project_ids','practical_option_id','possible_end_trial_id'))
                        or ('private_rehearsal_realization' in proposed and not deferred)
                        or (deferred and (not paired or 'private_rehearsal_content' in proposed or actor_id!=actor.get('id') or requesting_actor is not None))
                        or (not deferred and (type(content) is not str or not content.strip() or len(content)>512))):
                    raise ValueError('PRIVATE_REHEARSAL_UNISSUED_OR_CONFLICTING_SELECTION')
                private_choice={'option':copy(rows[0]),**({'realization':'ACTOR_LIMITED_SELF_LANGUAGE'} if deferred else {'imagined_content':content})}
                if paired:
                    companions=[q for q in comparison_options if q['rehearsal_id']==proposed['private_rehearsal_companion_id']]
                    if (len(companions)!=1 or companions[0]['memory_ref']==rows[0]['memory_ref']
                            or companions[0]['memory_event_ref']==rows[0]['memory_event_ref']):
                        raise ValueError('PRIVATE_COMPARISON_UNISSUED_OR_SAME_SOURCE')
                    private_choice['companion']=copy(companions[0])
            if any(k in proposed for k in ('nondeclarative_rehearsal_id','nondeclarative_companion_id','mature_nondeclarative_companion_id')):
                refs=[proposed.get('nondeclarative_rehearsal_id')]+([proposed['nondeclarative_companion_id']] if 'nondeclarative_companion_id' in proposed else [])
                from .private_activity_carrier import rest_nomination
                rest_carrier=proposed.get('action')=='REST'
                pool=rest_nondeclarative_options if rest_carrier else nondeclarative_options
                rows=[q for ref in refs for q in pool if q['rehearsal_id']==ref]
                if (len(rows)!=len(refs) or len({q['source']['event_ref'] for q in rows})!=len(rows) or private_choice is not None or proposed.get('action') not in ('WAIT','REST')
                        or (rest_carrier and not rest_nomination(proposed))
                        or any(proposed.get(k) is not None for k in ('project_id','project_ids','practical_option_id','possible_end_trial_id','private_rehearsal_content','private_rehearsal_realization','focal_encounter_id','undertaking_attention_id','correspondence_attention_id','notice_expectation_ref','defer_course_option_id'))):
                    raise ValueError('NONDECLARATIVE_UNISSUED_OR_CONFLICTING_SELECTION')
                private_choice={'nondeclarative_options':copy(rows)}
                if 'mature_nondeclarative_companion_id' in proposed:
                    cs=[q for q in mature_companions if q['companion_id']==proposed['mature_nondeclarative_companion_id']]
                    if len(rows)!=1 or len(cs)!=1:raise ValueError('MATURE_NONDECLARATIVE_UNISSUED_OR_CONFLICTING_COMPANION')
                    private_choice['mature_memory_companion']=copy(cs[0])
            undertaking_choice=None
            if 'undertaking_attention_id' in proposed:
                rows=[o for o in undertaking_options
                      if o['attention_id']==proposed.get('undertaking_attention_id')]
                if (len(rows)!=1 or proposed.get('action')!='ORIENT' or private_choice is not None
                        or any(proposed.get(k) is not None for k in
                               ('project_id','project_ids','practical_option_id','possible_end_trial_id'))):
                    raise ValueError('UNDERTAKING_ATTENTION_UNISSUED_OR_CONFLICTING')
                undertaking_choice=copy(rows[0])
            correspondence_choice=None
            if 'correspondence_attention_id' in proposed:
                rows=[o for o in correspondence_options
                      if o['attention_id']==proposed['correspondence_attention_id']]
                if (len(rows)!=1 or proposed.get('action')!='ORIENT'
                        or private_choice is not None or undertaking_choice is not None
                        or any(proposed.get(k) is not None for k in
                               ('project_id','project_ids','practical_option_id','possible_end_trial_id',
                                'notice_expectation_ref','defer_course_option_id','interactivity_relation_ref'))):
                    raise ValueError('CORRESPONDENCE_UNISSUED_OR_CONFLICTING_SELECTION')
                correspondence_choice=copy(rows[0])
            focal_choice=None
            if 'focal_encounter_id' in proposed:
                rows=[o for o in focal_options if o['attention_id']==proposed['focal_encounter_id']]
                if (len(rows)!=1 or proposed.get('action')!='ORIENT'
                        or private_choice is not None or undertaking_choice is not None
                        or correspondence_choice is not None
                        or any(proposed.get(k) is not None for k in
                               ('project_id','project_ids','practical_option_id','possible_end_trial_id',
                                'notice_expectation_ref','defer_course_option_id','interactivity_relation_ref'))):
                    raise ValueError('FOCAL_ENCOUNTER_UNISSUED_OR_CONFLICTING_SELECTION')
                focal_choice=copy(rows[0])
            requested_option=proposed.get('practical_option_id')
            requested_trial=proposed.get('possible_end_trial_id')
            trial_choice=None
            if requested_trial is not None:
                if type(requested_trial) is not str or requested_option is not None:
                    raise ValueError('POSSIBLE_END_TRIAL_SELECTION_CONFLICT')
                matches=[t for t in flat_trials if t.get('trial_id')==requested_trial]
                if len(matches)!=1:
                    raise ValueError('UNISSUED_OR_AMBIGUOUS_POSSIBLE_END_TRIAL')
                trial_choice=matches[0]
            if requested_option is not None:
                if type(requested_option) is not str:
                    raise ValueError('INVALID_PRACTICAL_OPTION_ID')
                matches=[a for a in flat_alternatives+addressed_options+ensemble_options
                         if a['option_id']==requested_option]
                if len(matches)!=1:
                    raise ValueError('UNKNOWN_OR_AMBIGUOUS_PRACTICAL_OPTION_ID')
                action=matches[0]['operation']
                if 'action' in proposed and proposed['action']!=action:
                    raise ValueError('PRACTICAL_OPTION_OPERATION_CONFLICT')
            elif trial_choice is not None:
                action=trial_choice['operation']
                if 'action' in proposed and proposed['action']!=action:
                    raise ValueError('POSSIBLE_END_TRIAL_OPERATION_CONFLICT')
            else:
                action=proposed['action']
            if 'relational_coenactment_ref' in proposed and requesting_actor is not None:
                raise ValueError('RELATIONAL_COENACTMENT_NOT_UNADDRESSED_RESPONSE')
            opt=next((o for o in options if o['action']==action),None)
            if opt is None:raise ValueError('MODEL_ATTEMPT_NOT_ACTOR_ELIGIBLE')
            notice_choice=None
            if 'notice_expectation_ref' in proposed:
                rows=[x for x in opt.get('fallible_notice_expectations',[])
                      if x['expectation_ref']==proposed.get('notice_expectation_ref')]
                if (len(rows)!=1 or requesting_actor is not None or private_choice is not None
                        or undertaking_choice is not None or trial_choice is not None):
                    raise ValueError('NOTICE_EXPECTATION_UNISSUED_SELECTION')
                notice_choice=copy(rows[0])
            ok,why=eligible(actor['body'],action)
            if not ok:raise ValueError('MODEL_ACTION_BODILY_INELIGIBLE:'+why)
            # A single operation may genuinely serve SEVERAL projects, but
            # only when the actor policy explicitly selects the particular
            # subset. Never infer multi-intent from the pooled opportunity.
            # Omission is meaningful: an exploratory act with no known end.
            raw=proposed.get('project_ids')
            if raw is not None and proposed.get('project_id') is not None:
                raise ValueError('AMBIGUOUS_SINGLE_AND_MULTI_PURPOSE_SELECTION')
            if raw is None:
                one=proposed.get('project_id')
                selected_refs=[] if one is None else [one]
            else:
                if (type(raw) is not list or not raw
                        or len(raw)>8 or len(set(map(str,raw)))!=len(raw)):
                    raise ValueError('INVALID_MULTIPLE_PROJECT_SELECTION')
                selected_refs=raw
            if any(type(ref) is not str or not ref for ref in selected_refs):
                raise ValueError('MODEL_SELECTED_PURPOSE_NOT_TEXT')
            available={p['project_id']:p for p in opt.get('project_courses',[])}
            if any(ref not in available for ref in selected_refs):
                raise ValueError('MODEL_SELECTED_PURPOSE_NOT_SITUATED_ELIGIBLE')
            if trial_choice is not None:
                if selected_refs:
                    raise ValueError('PROVISIONAL_TRIAL_CANNOT_ASSERT_ESTABLISHED_PROJECT')
                if not any(t.get('trial_id')==trial_choice['trial_id']
                           for t in opt.get('possible_end_trials',[])):
                    raise ValueError('PROVISIONAL_TRIAL_NOT_IN_SELECTED_OPERATION')
            alternatives=opt.get('practical_alternatives',[])
            option_id=proposed.get('practical_option_id')
            if action=='SPEAK' and option_id is not None:
                alternatives=alternatives+addressed_options
            if action=='SING' and option_id is not None:
                alternatives=alternatives+ensemble_options
            if option_id is not None:
                if type(option_id) is not str:
                    raise ValueError('INVALID_PRACTICAL_OPTION_ID')
                match=[a for a in alternatives if a['option_id']==option_id]
                if len(match)!=1:
                    raise ValueError('UNKNOWN_OR_AMBIGUOUS_PRACTICAL_OPTION_ID')
                selected_alternative=match[0]
                alternate_project=selected_alternative['project_id']
                if not selected_refs and alternate_project is not None:
                    selected_refs=[alternate_project]
                elif selected_refs != ([alternate_project] if alternate_project else []):
                    raise ValueError('PRACTICAL_OPTION_PURPOSE_CONFLICT')
            else:
                if len(selected_refs)==1:
                    selected_alternative=next((a for a in alternatives
                        if a['project_id']==selected_refs[0]),None)
                elif not selected_refs:
                    selected_alternative=next((a for a in alternatives
                        if a['project_id'] is None),None)
                else:
                    selected_alternative=None
            if selected_alternative and selected_alternative.get('grounds_status')=='PERSONALLY_INSPECTED_PUBLIC_DESTINATION':
                from .practical_inquiry import qualifies_public_destination_selection
                if not qualifies_public_destination_selection(world,actor,e,action,selected_alternative,option_id,selected_refs,trial_choice,requesting_actor):
                    raise ValueError('PUBLIC_DESTINATION_EXACT_ACTOR_OPTION_REQUIRED')
            if (selected_alternative and selected_alternative.get('grounds_status') in ('ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE','ACTOR_ACCESSIBLE_COURSE_STATEMENT_DESK','ACTOR_LOCAL_CARE_NOTICE_ENTRANCE','RECRUITED_PROCUREMENT_FORM_AND_PRESENT_PUBLIC_NOTICE')
                    and option_id is None):selected_alternative=None
            from .residential_tenure import OPERATIONS as RESIDENCE_OPERATIONS
            if action=='USE_BODILY_SUPPORT' and (option_id is None or selected_alternative is None
                    or selected_refs or requesting_actor is not None or trial_choice is not None
                    or selected_alternative.get('grounds_status')!='ACTOR_LOCAL_PRESENT_BODILY_SUPPORT'):
                raise ValueError('BODILY_SUPPORT_EXACT_ACTOR_OPTION_REQUIRED')
            if action in RESIDENCE_OPERATIONS and (option_id is None or selected_alternative is None
                    or selected_alternative.get('grounds_status')!='ACTOR_LOCAL_NAMED_RESIDENTIAL_COURSE'):
                raise ValueError('RESIDENCE_EXACT_ACTOR_OPTION_REQUIRED')
            from .household_reproduction import (OPERATIONS as HOUSEHOLD_OPERATIONS,
                                                 qualifies_own_cargo_selection,qualifies_own_purchase_selection)
            if action in HOUSEHOLD_OPERATIONS:
                named=(option_id is not None and selected_alternative is not None
                       and selected_alternative.get('grounds_status')=='ACTOR_LOCAL_NAMED_HOUSEHOLD_COURSE')
                gate=qualifies_own_purchase_selection if action=='BUY_HOUSEHOLD_FOOD' else qualifies_own_cargo_selection
                if not named and not gate(world,actor,e,action,selected_alternative,option_id,
                        selected_refs,trial_choice,requesting_actor):
                    raise ValueError('HOUSEHOLD_EXACT_ACTOR_OPTION_REQUIRED')
            if action in EARNED_CASH_OPERATIONS and (option_id is None or selected_alternative is None
                    or selected_refs or requesting_actor is not None or trial_choice is not None
                    or selected_alternative.get('grounds_status')!='ACTOR_LOCAL_EARNED_HOUSEHOLD_COURSE'):
                raise ValueError('EARNED_CASH_EXACT_ACTOR_OPTION_REQUIRED')
            if action=='CARRY_CHILD' and (option_id is None or selected_alternative is None
                    or selected_alternative.get('grounds_status')!='PERSONALLY_SITUATED_DEPENDENT_CARE_TRAVEL'):
                raise ValueError('DEPENDENT_CARRY_EXACT_ACTOR_OPTION_REQUIRED')
            from .dependent_care import OPERATIONS as CARE_OPERATIONS
            if action in CARE_OPERATIONS and (option_id is None or selected_alternative is None
                    or selected_alternative.get('grounds_status')!='ACTOR_LOCAL_DEPENDENT_CARE_COURSE'):
                raise ValueError('CARE_ARRANGEMENT_EXACT_ACTOR_OPTION_REQUIRED')
            # A possible end and a personally read play occasion may
            # jointly constitute one optional attempt. Bind before the
            # ordinary object gate, preserving exact material settlement.
            from .ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
            bound_material_play_trial=False
            if trial_choice is not None and action in MATERIAL_PLAY_ACTIVITIES:
                from .prospective_horizon import ordinary_material_play_trial_shape
                if (not ordinary_material_play_trial_shape(trial_choice)
                        or option_id is not None or selected_refs or requesting_actor is not None):
                    raise ValueError('MATERIAL_PLAY_TRIAL_NOT_QUALIFIED')
                matches=[q for q in alternatives
                    if q.get('option_id')==trial_choice['selected_occasion_option_ref']
                    and q.get('actor')==actor_id and q.get('as_of_clock')==world['clock']
                    and q.get('operation')==action and q.get('project_id') is None
                    and q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION'
                    and q.get('occasion_basis')=='OWN_INSPECTED_PUBLIC_TERMS'
                    and q.get('world_request')==trial_choice['selected_occasion_world_request']
                    and q.get('occasion_terms')==trial_choice['selected_occasion_terms']]
                if len(matches)!=1:raise ValueError('MATERIAL_PLAY_TRIAL_OPTION_LOST')
                selected_alternative=matches[0];bound_material_play_trial=True
            if action in ORDINARY_OBJECT_ACTIONS:
                # Same incumbent material settlement, two exact actor-local
                # entrances: direct object use or a personally read play window.
                # Material play can use the latter and still must pass the
                # existing occasion-specific and independent material gates.
                physical_occasion=(action in MATERIAL_PLAY_ACTIVITIES and selected_alternative is not None
                    and selected_alternative.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION'
                    and selected_alternative.get('occasion_terms',{}).get('activity')==action
                    and requesting_actor is None and (trial_choice is None or bound_material_play_trial))
                # Acquired continuation is an optional second description of
                # a freshly issued physical alternative, never a material grant.
                received_course=(selected_alternative or {}).get('received_course_continuation')
                historical_course=False
                if action=='TURN_OBJECT' and received_course and requesting_actor is None and trial_choice is None:
                    from .preproject_agency import _course_option_id
                    request=selected_alternative.get('world_request')
                    direct=[q for q in alternatives if q.get('grounds_status')=='ACTOR_ACCESSIBLE_ORDINARY_OBJECT_COURSE'
                            and q.get('project_id') is None and q.get('world_request')==request]
                    historical_course=(len(direct)==1 and selected_alternative.get('grounds_status')=='ACQUIRED_RECEIVED_COURSE_CONTINUATION'
                        and option_id==_course_option_id(received_course)
                        and (received_course.get('actor'),received_course.get('as_of_clock'),received_course.get('location'),received_course.get('operation'))==(actor_id,world['clock'],e.location,action)
                        and request=={'operation':action,'addressed_party_ref':None,'material_object_ref':received_course.get('object_ref')})
                if ((option_id is None and not bound_material_play_trial) or selected_alternative is None or selected_refs
                        or not (selected_alternative.get('grounds_status')=='ACTOR_ACCESSIBLE_ORDINARY_OBJECT_COURSE'
                                or physical_occasion or historical_course)):
                    raise ValueError('ORDINARY_OBJECT_EXACT_ACTOR_OPTION_REQUIRED')
            if action=='MAKE_OBJECT' and any(p.get('material_product_form_ref') is not None
                    for p in actor.get('projects',[]) if p['id'] in selected_refs):
                if (option_id is None or selected_alternative is None
                        or selected_alternative.get('grounds_status')!='ACTOR_LOCAL_NAMED_PRODUCTIVE_FORM'):
                    raise ValueError('EXACT_NAMED_PRODUCT_FORM_REQUIRED')
            if action in ARTIFACT_LOAN_ACTIONS and (option_id is None
                    or selected_alternative is None or selected_refs
                    or selected_alternative.get('grounds_status')!='ACTOR_ACCESSIBLE_ARTIFACT_CUSTODY_COURSE'):
                raise ValueError('ARTIFACT_CUSTODY_EXACT_ACTOR_OPTION_REQUIRED')
            if action in TITLE_OPERATIONS and (option_id is None or selected_alternative is None
                    or selected_refs or requesting_actor is not None or trial_choice is not None
                    or selected_alternative.get('grounds_status')!='ACTOR_ACCESSIBLE_OBJECT_TITLE_COURSE'):
                raise ValueError('TITLE_EXACT_ACTOR_OPTION_REQUIRED')
            if action==RECYCLE and (option_id is None or selected_alternative is None
                    or selected_refs or requesting_actor is not None or trial_choice is not None
                    or selected_alternative.get('grounds_status')!='ACTOR_ACCESSIBLE_OBJECT_RECOVERY_COURSE'):
                raise ValueError('RECOVERY_EXACT_ACTOR_OPTION_REQUIRED')
            named_occasion=any(p.get('ordinary_occasion_program_ref') is not None
                for p in actor.get('projects',[]) if p['id'] in selected_refs)
            bound_occasion_trial=bound_material_play_trial
            if (trial_choice is not None and trial_choice.get('selected_occasion_option_ref') is not None
                    and not bound_material_play_trial):
                matches=[q for q in alternatives if q.get('option_id')==trial_choice['selected_occasion_option_ref']
                    and q.get('project_id') is None and q.get('grounds_status') in ('ACTOR_LOCAL_ORDINARY_OCCASION_COURSE','ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION')
                    and q.get('world_request')==trial_choice.get('selected_occasion_world_request')
                    and q.get('occasion_terms')==trial_choice.get('selected_occasion_terms')]
                if (len(matches)!=1 or action!='OFFER_ORDINARY_OCCASION'
                        or option_id is not None or selected_refs or requesting_actor is not None
                        or trial_choice.get('selected_offer_option_ref') is not None
                        or trial_choice.get('source_material_object_ref') is not None):
                    raise ValueError('POSSIBLE_END_TRIAL_ORDINARY_OFFER_NO_LONGER_QUALIFIED')
                selected_alternative=matches[0];bound_occasion_trial=True
            exact_occasion=bool(selected_alternative and selected_alternative.get('grounds_status')
                in ('ACTOR_LOCAL_ORDINARY_OCCASION_COURSE','ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION'))
            bound_ambient_trial=False
            if trial_choice is not None and trial_choice.get('selected_ambient_option_ref') is not None:
                matches=[q for q in alternatives if q.get('option_id')==trial_choice['selected_ambient_option_ref']
                    and q.get('grounds_status')=='ACTOR_ACCESSIBLE_AMBIENT_ORIENTATION' and q.get('project_id') is None
                    and q.get('ambient_feature_ref')==trial_choice.get('selected_ambient_feature_ref')]
                if (action!='ORIENT' or len(matches)!=1 or option_id is not None or selected_refs
                        or requesting_actor is not None or bound_occasion_trial
                        or trial_choice.get('selected_offer_option_ref') is not None
                        or trial_choice.get('source_material_object_ref') is not None):
                    raise ValueError('AMBIENT_TRIAL_NO_LONGER_QUALIFIED')
                selected_alternative=matches[0];bound_ambient_trial=True
            if (selected_alternative and selected_alternative.get('grounds_status')=='ACTOR_ACCESSIBLE_AMBIENT_ORIENTATION'
                    and ((option_id is None and not bound_ambient_trial) or selected_refs
                         or (trial_choice is not None and not bound_ambient_trial))):
                raise ValueError('AMBIENT_ORIENTATION_EXACT_ACTOR_OPTION_REQUIRED')
            if action in OCCASION_OPERATIONS or exact_occasion or (action in OCCASION_ACTIVITIES and named_occasion):
                pid=selected_alternative.get('project_id') if selected_alternative else None
                if ((option_id is None and not bound_occasion_trial) or not exact_occasion
                        or selected_refs!=([pid] if pid is not None else [])
                        or requesting_actor is not None or (trial_choice is not None and not bound_occasion_trial)):
                    raise ValueError('OCCASION_EXACT_ACTOR_OPTION_REQUIRED')
            plural_courses=[]
            if len(selected_refs)>1 and action in ('CARE','FEED'):
                for pid in selected_refs:
                    rows=[a for a in alternatives if a.get('project_id')==pid
                          and a.get('grounds_status')=='AVAILABLE_SINGLE_PROJECT_COURSE'
                          and a.get('binding_status') in ('QUALIFIED_AS_PRESENT','NO_ADDRESSED_PARTY')
                          and a.get('world_request',{}).get('material_object_ref') is None
                          and not a.get('dependency_conditional_means_ref')]
                    if len(rows)!=1:
                        raise ValueError('PLURAL_CARE_EXACT_PROJECT_ALTERNATIVE_REQUIRED')
                    plural_courses.append(rows[0])
                recipients={a['world_request']['addressed_party_ref'] for a in plural_courses}
                if len(recipients)!=1:
                    raise ValueError('PLURAL_CARE_INCOMPATIBLE_RECIPIENTS')
                if recipients=={None} and requesting_actor is None:
                    raise ValueError('PLURAL_CARE_NO_INDEPENDENTLY_BOUND_RECIPIENT')
            # An unintended material consequence can become a later trial
            # concerning that *particular continuing object*. Never let an
            # action-only fallback silently substitute a site-wide generic
            # repair for the actor's historically identified practical thing.
            if trial_choice is not None and trial_choice.get('selected_offer_option_ref') is not None:
                qualified=[a for a in alternatives
                    if a.get('option_id')==trial_choice['selected_offer_option_ref']
                    and a.get('binding_status')=='CURRENT_HELD_FOOD_OFFER_ACCEPTANCE'
                    and a.get('human_food_offer_ref')==trial_choice['selected_human_food_offer_ref']
                    and a['world_request']['addressed_party_ref']==trial_choice['offered_by_ref']]
                if len(qualified)!=1:
                    raise ValueError('POSSIBLE_END_TRIAL_OFFER_NO_LONGER_QUALIFIED')
                selected_alternative=qualified[0]
            if trial_choice is not None and trial_choice.get('open_situated_correspondence_basis') is not None:
                b=trial_choice['open_situated_correspondence_basis']
                if 'current_other_ref' in b:
                    qualified=[a for a in alternatives if a.get('option_id')==b['current_option_ref']
                        and a.get('grounds_status')=='PREPROJECT_ORDINARY_VOCAL_EXPLORATION'
                        and a.get('binding_status')=='QUALIFIED_AS_PRESENT'
                        and a.get('source_aggregate_ref')==b['current_ordinary_basis_ref']
                        and a.get('world_request')=={'operation':'SIGNAL','addressed_party_ref':b['current_other_ref'],'material_object_ref':None}]
                    if len(qualified)!=1:raise ValueError('OPEN_SITUATED_SOCIAL_OPTION_LOST')
                    selected_alternative=qualified[0]
                else:
                    selected_alternative=_bind_actor_trial_particular_object(alternatives,
                        {**trial_choice,'source_material_object_ref':b['current_material_object_ref']})
                if selected_alternative['option_id']!=b['current_option_ref']:
                    raise ValueError('OPEN_SITUATED_CORRESPONDENCE_OPTION_LOST')
            if (trial_choice is not None and trial_choice.get('source_material_object_ref') is not None
                    and not bound_material_play_trial):
                selected_alternative=_bind_actor_trial_particular_object(
                    alternatives,trial_choice)
            # A project-specific addressed means may not be selected via
            # generic or multi-project dispatch when its bound option was
            # absent from focal practical alternatives.
            conditional_projects=[p for p in actor.get('projects',[])
                if p['id'] in selected_refs and action in p.get('dependency_conditional_means',{})]
            if conditional_projects and (len(selected_refs)!=1 or selected_alternative is None
                    or not selected_alternative.get('dependency_conditional_means_ref')
                    or selected_alternative.get('project_id')!=conditional_projects[0]['id']):
                raise ValueError('DEPENDENCY_MEANS_REQUIRES_BOUND_PROJECT_OPTION')
            if selected_alternative and selected_alternative.get('binding_status')=='UNBOUND_PARTY_NOT_PRESENT':
                raise ValueError('ACTOR_SELECTED_UNAVAILABLE_ADDRESSED_PARTY')
            # The selected object-specific project may not silently fall
            # back to a generic site operation, even in a multi-course act.
            object_courses=[p for p in actor.get('projects',[])
                            if p['id'] in selected_refs
                            and (p.get('incidental_takeup_basis') is not None or p.get('symbolic_means_basis') is not None)]
            if object_courses and (len(selected_refs)!=1
                    or not selected_alternative
                    or selected_alternative.get('project_id')!=object_courses[0]['id']
                    or selected_alternative['world_request'].get('material_object_ref')!=object_courses[0]['material_object_ref']):
                raise ValueError('INCIDENTAL_PROJECT_EXACT_OBJECT_SELECTION_REQUIRED')
            conditional_courses=[p for p in actor.get('projects',[])
                if p['id'] in selected_refs and action in p.get('dependency_conditional_means',{})]
            if conditional_courses and (len(selected_refs)!=1
                    or not selected_alternative
                    or selected_alternative.get('project_id')!=conditional_courses[0]['id']
                    or selected_alternative.get('dependency_conditional_means_ref')!=
                       conditional_courses[0]['dependency_conditional_means'][action]['origin_event_ref']
                    or selected_alternative['world_request'].get('addressed_party_ref')!=
                       conditional_courses[0]['dependency_conditional_means'][action]['counterpart_ref']):
                raise ValueError('DEPENDENCY_PROJECT_EXACT_CONDITIONAL_MEANS_REQUIRED')
            witness_courses=[p for p in actor.get('projects',[])
                if p['id'] in selected_refs and action=='ORIENT' and p.get('productive_witness_means')]
            if witness_courses and (len(selected_refs)!=1 or option_id is None
                    or not selected_alternative or not selected_alternative.get('productive_witness_attention')
                    or selected_alternative.get('project_id')!=witness_courses[0]['id']
                    or private_choice is not None or undertaking_choice is not None):
                raise ValueError('PRODUCTIVE_WITNESS_EXACT_RECEPTIVE_OPTION_REQUIRED')
            selected=[available[ref] for ref in selected_refs]
            selection_grade=proposed.get(
                'purpose_selection_grade',
                'MODEL_CHOSEN_COURSE_FICTIONAL_NOT_OBSERVED_CONSCIOUS_MOTIVE')
            if selected:
                purpose={
                    'status':('ACTOR_POLICY_SELECTED_PROJECT_COURSE'
                              if len(selected)==1
                              else 'ACTOR_POLICY_SELECTED_MULTIPLE_PROJECT_COURSES'),
                    'project_id':selected[0]['project_id'] if len(selected)==1 else None,
                    'project_ids':copy(selected_refs),
                    'practical_objects':[p['object'] for p in selected],
                    'motive_hypotheses':[p['motive_hypothesis'] for p in selected],
                    'selection_grade':selection_grade,
                    'not_claimed_fulfillment':True,
                    'other_available_projects_not_claimed':True}
                if len(selected)==1:
                    purpose['practical_object']=selected[0]['object']
                    purpose['motive_hypothesis']=selected[0]['motive_hypothesis']
            else:
                purpose={'status':'ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE',
                         'project_id':None,'project_ids':[],
                         'selection_grade':'EXPLORATORY_OR_UNRESOLVED_END_NOT_INFERRED',
                         'other_available_projects_not_claimed':True}
            if trial_choice is not None:
                purpose={
                    'status':'ACTOR_POLICY_PROVISIONAL_END_TRIAL_NOT_DURABLE_MOTIVE',
                    'possible_end_ref':trial_choice['possible_end_ref'],
                    'original_event':trial_choice['origin_event'],
                    'project_id':None,'project_ids':[],
                    'selection_grade':
                        'HISTORICALLY_GROUNDED_POSSIBILITY_NOT_CONSCIOUS_REASON',
                    'object_fulfillment':'NOT_INFERRED',
                    'other_available_projects_not_claimed':True,
                }
            # Preserve only explicitly selected projects on Attempt; all
            # unselected courses remain in the situation, not the act's past.
            basis=[ref for ref in opt.get('basis',[])
                   if not (isinstance(ref,str) and ref.startswith('project:'))]
            basis+=['project:'+ref for ref in selected_refs]
            bound_target=(selected_alternative['world_request']['addressed_party_ref']
                          if selected_alternative else
                          plural_courses[0]['world_request']['addressed_party_ref'] if plural_courses else None)
            if trial_choice is not None and trial_choice.get(
                    'source_qualified_addressee_ref') is not None and not bound_occasion_trial:
                end_target=trial_choice['source_qualified_addressee_ref']
                if (bound_target not in (None,end_target)
                        or action not in COOPERATIVE):
                    raise ValueError('GENETIC_TRIAL_ADDRESSEE_NOT_BINDABLE')
                if not any(c.get('kind')=='coactor_present'
                       and c.get('source_actor')==end_target
                       for c in e.cues):
                    raise ValueError('GENETIC_TRIAL_OTHER_NOT_PRESENT')
                bound_target=end_target
            bound_object=(selected_alternative['world_request'].get('material_object_ref')
                          if selected_alternative else None)
            practical={'status':'ACTOR_POLICY_PRACTICAL_ATTEMPT',
                       'option_id':(selected_alternative['option_id']
                           if selected_alternative else stable_id(
                               'joint_practical_option',{'actor':actor_id,
                                'clock':world['clock'],'action':action,
                                'projects':sorted(selected_refs)})),
                       'as_of_clock':world['clock'],'actor':actor_id,
                       'selected_project_refs':copy(selected_refs),
                       'project_id':(selected_refs[0] if len(selected_refs)==1 else None),
                       'anticipated_difference':(
                           copy(selected_alternative.get('anticipated_difference'))
                           if selected_alternative else None),
                       'anticipated_differences':([
                           copy(a.get('anticipated_difference')) for a in (plural_courses or alternatives)
                           if a['project_id'] in selected_refs]
                           if len(selected_refs)>1 else []),
                       # Preserve per-purpose identity, not an unlabelled
                       # bag of projected anticipated differences. This bounded
                       # multi-course entrance admits unaddressed acts and
                       # H01 same-recipient CARE/FEED, never conflicting
                       # recipients or arbitrary object-bound alternatives.
                       'selected_expectation_courses':([
                           {'project_id':a['project_id'],'option_id':a['option_id'],
                            'anticipated_difference':copy(a['anticipated_difference'])}
                           for a in plural_courses if a.get('anticipated_difference') is not None]
                           if plural_courses else [
                           {'project_id':pid,'option_id':matches[0]['option_id'],
                            'anticipated_difference':copy(matches[0]['anticipated_difference'])}
                           for pid in selected_refs
                           for matches in [[a for a in alternatives
                               if a.get('project_id')==pid
                               and a.get('grounds_status')=='AVAILABLE_SINGLE_PROJECT_COURSE'
                               and a.get('binding_status')=='NO_ADDRESSED_PARTY'
                               and a.get('world_request',{}).get('material_object_ref') is None]]
                           if len(matches)==1 and matches[0].get('anticipated_difference') is not None]
                           if len(selected_refs)>1 else []),
                       **({'selected_addressed_courses':[{'project_id':a['project_id'],
                                'option_id':a['option_id'], 'addressed_party_ref':a['world_request']['addressed_party_ref']}
                               for a in plural_courses]} if plural_courses else {}),
                       'actor_has_explicit_reason':'NOT_ESTABLISHED',
                       'conscious_availability':'NOT_INFERRED',
                       'not_premature_fulfillment':True,
                       'world_request':{
                           'operation':action,
                           'addressed_party_ref':bound_target,
                           'material_object_ref':bound_object},
                       'selected_material_object_ref':bound_object,
                       **({'symbolic_means_basis_ref':selected_alternative['symbolic_means_basis_ref']}
                          if selected_alternative and selected_alternative.get('symbolic_means_basis_ref') else {}),
                       'source_co_regulation_orientation_ref':(
                           selected_alternative.get('origin_orientation_ref')
                           if selected_alternative else None),
                       'material_object_not_automatically_owned_by_actor':True}
            if selected_alternative and selected_alternative.get('operation')=='SUPPLEMENT_OWN_EARNED_SHORTFALL' and selected_alternative.get('grounds_status')=='ACTOR_LOCAL_EARNED_HOUSEHOLD_COURSE':
                practical['selected_shortfall_response_analytic_only']=copy(selected_alternative)
            if (selected_alternative and selected_alternative.get('grounds_status')==
                    'OWN_LIVED_HOUSEHOLD_PURCHASE_CONTINUATION'):
                # The exact H223 gate has already requalified this election.
                # Preserve only its own actor-local basis, not a purse balance
                # or a claim that the actor consciously recalled the purchase.
                practical['selected_own_cargo_course_analytic_only']=copy(selected_alternative)
            if (selected_alternative and selected_alternative.get('grounds_status')==
                    'OWN_LIVED_HOUSEHOLD_MARKET_PURCHASE_RECURRENCE'):
                practical['selected_own_purchase_recurrence_analytic_only']=copy(selected_alternative)
            if (selected_alternative and selected_alternative.get('grounds_status')==
                    'OWN_LIVED_BLOCKED_PURCHASE_AND_INSPECTED_MARKET_NOTICE'):
                practical['selected_own_market_notice_course_analytic_only']=copy(selected_alternative)
            if selected_alternative and selected_alternative.get('received_course_continuation'):
                if proposed.get('practical_option_id')!=selected_alternative['option_id'] or selected_refs or trial_choice or requesting_actor:
                    raise ValueError('RECEIVED_COURSE_REQUIRES_EXACT_ELECTED_OPTION')
                practical['selected_received_course_analytic_only']=copy(selected_alternative['received_course_continuation'])
            explicit_material='material_exercise_investment_ref' in proposed
            material_context=(selected_alternative is not None
                    and proposed.get('practical_option_id')==selected_alternative['option_id']
                    and trial_choice is None and not selected_refs and requesting_actor is None)
            selected_material=proposed.get('material_exercise_investment_ref')
            if explicit_material and (not material_context or type(selected_material) is not str
                    or not selected_material or any(proposed.get(k) is not None for k in (
                       'relational_coenactment_ref','private_rehearsal_id','private_rehearsal_companion_id',
                       'nondeclarative_representation_id','private_comparison_id','undertaking_attention_id',
                       'correspondence_attention_id','focal_encounter_id','notice_expectation_ref',
                       'defer_course_option_id','interactivity_relation_ref','speech_intent'))):
                raise ValueError('MATERIAL_EXERCISE_REQUIRES_EXACT_UNADDRESSED_OPTION')
            if material_context:
                if explicit_material and action in MATERIAL_PLAY_ACTIVITIES:
                    from .material_investments import freeze_material_play_exercise
                    b=freeze_material_play_exercise(actor,selected_alternative,e.location,world['clock'],
                        selected_investment_ref=selected_material)
                    if not b:raise ValueError('UNISSUED_MATERIAL_EXERCISE_INVESTMENT')
                    practical['selected_material_play_exercise_analytic_only']=b
                else:
                    b=freeze_open_material_exercise(actor,selected_alternative,e.location,world['clock'],
                        selected_investment_ref=selected_material)
                    if explicit_material and not b:raise ValueError('UNISSUED_MATERIAL_EXERCISE_INVESTMENT')
                    if b:practical['selected_open_material_exercise_analytic_only']=b
            if action in TITLE_OPERATIONS:
                practical['selected_title_course']={k:copy(selected_alternative[k])
                    for k in ('option_id','binding_status','qualified_own_source_cue_ref','offered_price')
                    if k in selected_alternative}
            if action==RECYCLE:
                practical['selected_recovery_course']={k:copy(selected_alternative[k])
                    for k in ('option_id','binding_status','opportunity_ref')}
            if exact_occasion:
                practical['selected_ordinary_occasion_course']={
                    'grounds_status':selected_alternative['grounds_status'],
                    'option_id':selected_alternative['option_id'],
                    'project_id':selected_alternative['project_id'],
                    'binding_status':selected_alternative['binding_status'],
                    'occasion_ref':bound_object,
                    'occasion_terms':copy(selected_alternative.get('occasion_terms')),
                    'occasion_basis':selected_alternative.get('occasion_basis'),
                    'occasion_notice_ref':selected_alternative.get('occasion_notice_ref'),
                    'occasion_predecessor_ref':selected_alternative.get('occasion_predecessor_ref'),
                    **({'personally_received_singing_contexts':copy(selected_alternative['personally_received_singing_contexts'])}
                       if selected_alternative.get('personally_received_singing_contexts') else {}),
                    **({'received_singing_memory_choice':copy(selected_alternative['received_singing_memory_choice'])}
                       if selected_alternative.get('received_singing_memory_choice') else {})}
            if selected_alternative and selected_alternative.get('grounds_status')=='PERSONALLY_INSPECTED_PUBLIC_DESTINATION':
                practical['selected_public_destination_analytic_only']=copy(selected_alternative)
            if selected_alternative and selected_alternative.get('grounds_status') in (
                    'ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE','RECRUITED_PROCUREMENT_FORM_AND_PRESENT_PUBLIC_NOTICE'):
                if (action!='INSPECT' or option_id!=selected_alternative['option_id'] or selected_refs or trial_choice is not None or requesting_actor is not None):
                    raise ValueError('PUBLIC_NOTICE_EXACT_ACTOR_OPTION_REQUIRED')
                practical['selected_public_notice_presence_ref']=selected_alternative['notice_presence_ref']
                if selected_alternative['grounds_status']=='RECRUITED_PROCUREMENT_FORM_AND_PRESENT_PUBLIC_NOTICE':
                    practical['selected_procurement_formed_inquiry_analytic_only']=copy(selected_alternative)
            if selected_alternative and selected_alternative.get('grounds_status') in ('ACTOR_ACCESSIBLE_COURSE_STATEMENT_DESK','ACTOR_LOCAL_CARE_NOTICE_ENTRANCE'):
                desk=selected_alternative['grounds_status']=='ACTOR_ACCESSIBLE_COURSE_STATEMENT_DESK'
                if action!='INSPECT' or option_id!=selected_alternative['option_id'] or selected_refs or trial_choice is not None:
                    raise ValueError('COURSE_STATEMENT_EXACT_OPTION_REQUIRED' if desk else 'CARE_NOTICE_EXACT_OPTION_REQUIRED')
                practical['selected_course_statement_presence_ref' if desk else 'selected_care_notice_presence_ref']=selected_alternative['notice_presence_ref']
            # A particular learned cultural reference is a historical course,
            # not the object itself. Preserve only an explicitly selected,
            # issued inquiry alternative, before independent world settlement.
            if (action=='INSPECT' and selected_alternative
                    and selected_alternative.get('grounds_status')=='ACTOR_ACQUIRED_SITUATED_CULTURAL_REFERENCE'
                    and proposed.get('practical_option_id')==selected_alternative['option_id']
                    and trial_choice is None and not selected_refs):
                practical['cultural_reference_ref']=selected_alternative['cultural_reference_ref']
            if product_only_speech and action=='SPEAK' and 'speech_private_product_id' not in proposed:
                raise ValueError('PRIVATE_LANGUAGE_SPEECH_EXACT_SOURCE_REQUIRED')
            if 'speech_private_product_id' in proposed:
                from .reflective_regulation import selected_private_language_for_speech
                rows=[q for q in speech_product_options if q['option_id']==proposed['speech_private_product_id']]
                if (len(rows)!=1 or action!='SPEAK' or requesting_actor is not None
                        or 'speech_intent' in proposed or private_choice is not None or trial_choice is not None):
                    raise ValueError('PRIVATE_LANGUAGE_SPEECH_UNISSUED_OR_CONFLICTING')
                source={k:copy(v) for k,v in rows[0].items() if k!='remembered_content'}
                if selected_private_language_for_speech(actor,source)!=rows[0]['remembered_content']:
                    raise ValueError('PRIVATE_LANGUAGE_SPEECH_SOURCE_NOT_STANDING')
                practical['selected_speech_private_product']=source
                practical['prospective_speech_intent']='Speak from the selected remembered articulation, not necessarily verbatim.'
            if 'speech_intent' in proposed:
                intent=proposed['speech_intent']
                if (action!='SPEAK' or requesting_actor is not None
                        or type(intent) is not str or not intent.strip() or len(intent)>500):
                    raise ValueError('SPEECH_INTENT_NOT_QUALIFIED_PRINCIPAL_SPEAK')
                practical['prospective_speech_intent']=intent
            if (selected_alternative and selected_alternative.get('binding_status')
                    =='EXACT_CURRENT_VOLUNTARY_SPEECH_ADDRESS'):
                if (proposed.get('practical_option_id')!=selected_alternative['option_id']
                        or not practical.get('prospective_speech_intent')
                        or requesting_actor is not None or trial_choice is not None):
                    raise ValueError('VOLUNTARY_ADDRESS_REQUIRES_EXACT_LEXICAL_CHOICE')
                practical['selected_speech_address']={'recipient':bound_target,
                    'presence_cue_ref':selected_alternative['speech_address_presence_ref'],
                    'option_ref':selected_alternative['option_id']}
            if selected_alternative and selected_alternative.get('grounds_status')=='HISTORICALLY_SITUATED_OBJECT_INVITATION':
                if (action!='SING' or requesting_actor is not None or trial_choice is not None
                        or proposed.get('practical_option_id')!=selected_alternative['option_id']
                        or len(selected_refs)!=1 or bound_target is None or bound_object is None):
                    raise ValueError('OBJECT_INVITATION_REQUIRES_EXACT_ACTOR_SELECTION')
                practical['selected_historical_object_invitation']=copy(selected_alternative['historical_object_invitation_basis'])
            if selected_alternative and selected_alternative.get('grounds_status')=='ACTOR_LOCAL_REMUNERATED_CONTRIBUTION':
                if (action!='SING' or requesting_actor is not None or trial_choice is not None
                        or proposed.get('practical_option_id')!=selected_alternative['option_id']
                        or len(selected_refs)!=1 or bound_target is not None or bound_object is not None):
                    raise ValueError('REMUNERATED_CONTRIBUTION_EXACT_SELECTION_REQUIRED')
                practical['selected_remunerated_contribution']=copy(selected_alternative['remunerated_contribution_basis'])
            if selected_alternative and selected_alternative.get('grounds_status')=='CURRENT_PLURAL_VOCAL_INVITATION':
                if (action!='SING' or requesting_actor is not None or trial_choice is not None
                        or proposed.get('practical_option_id')!=selected_alternative['option_id']
                        or len(selected_refs)!=1 or bound_target is not None or bound_object is not None):
                    raise ValueError('ENSEMBLE_EXACT_INVITATION_REQUIRED')
                practical['selected_ensemble_invitation']={
                    'invited_actor_refs':copy(selected_alternative['invited_actor_refs']),
                    'option_ref':selected_alternative['option_id'],
                    'clock':world['clock'],'location':e.location}
            if action in ('ACCEPT_MEETING','COUNTER_MEETING','MEET_VISITOR'):
                if (trial_choice is not None or not selected_alternative
                        or selected_alternative.get('binding_status')!='EXACT_CURRENT_HUMAN_MEETING_SIGN'
                        or proposed.get('practical_option_id')!=selected_alternative['option_id']):
                    raise ValueError('MEETING_REQUIRES_EXACT_ACTOR_SELECTED_OPTION')
                practical['selected_meeting']={k:copy(selected_alternative[k]) for k in (
                    'meeting_ref','meeting_source_user_event_ref','meeting_source_cue_ref')}
                if action=='COUNTER_MEETING':
                    practical['selected_meeting']['counter_due_clock']=selected_alternative['counter_due_clock']
            if (action=='EAT' and selected_alternative
                    and selected_alternative.get('selected_self_meal_source')
                    and proposed.get('practical_option_id')==selected_alternative['option_id']
                    and trial_choice is None):
                practical['selected_self_meal_source']=selected_alternative['selected_self_meal_source']
                practical['selected_self_meal_source_option_ref']=selected_alternative['option_id']
            if (selected_alternative and selected_alternative.get('selected_feeding_source')
                    and proposed.get('practical_option_id')==selected_alternative['option_id']
                    and trial_choice is None):
                practical['selected_feeding_source']=selected_alternative['selected_feeding_source']
                practical['selected_feeding_source_option_ref']=selected_alternative['option_id']
            if (selected_alternative and selected_alternative.get('human_food_offer_ref')
                    and (proposed.get('practical_option_id')==selected_alternative['option_id']
                         or (trial_choice is not None and trial_choice.get('selected_offer_option_ref')==selected_alternative['option_id']))):
                practical['selected_human_food_offer_ref']=selected_alternative['human_food_offer_ref']
            if 'defer_course_option_id' in proposed:
                if (len(selected_refs)!=1 or requesting_actor is not None or trial_choice is not None
                        or private_choice is not None or undertaking_choice is not None):
                    raise ValueError('INTERACTIVITY_CONFLICTING_SELECTION')
                practical['interactivity_deferral']=qualify_interactivity_deferral(
                    [*flat_alternatives,*addressed_options],selected_alternative,proposed['defer_course_option_id'],e.location)
            if (selected_alternative and proposed.get('practical_option_id')==
                    selected_alternative['option_id'] and trial_choice is None
                    and selected_alternative.get('cross_object_attention_analytic_only')):
                practical['cross_object_attention_analytic_only']=copy(
                    selected_alternative['cross_object_attention_analytic_only'])
            if selected_alternative and selected_alternative.get('productive_witness_attention'):
                practical['productive_witness_attention']=copy(selected_alternative['productive_witness_attention'])
            if 'interactivity_relation_ref' in proposed:
                rows=[x for x in (selected_alternative or {}).get('interactivity_currents',[])
                      if x['relation_ref']==proposed['interactivity_relation_ref']]
                if len(rows)!=1 or len(selected_refs)!=1:
                    raise ValueError('INTERACTIVITY_UNISSUED_RELATION')
                practical['interactivity_relation_analytic_only']=copy(rows[0])
            if selected_alternative and selected_alternative.get('particular_care_affective_currents_analytic_only'):
                practical['particular_care_affective_currents_analytic_only']=copy(selected_alternative['particular_care_affective_currents_analytic_only'])
            if selected_alternative and selected_alternative.get('grounds_status')=='PARTICULAR_CARE_RESPONSE_AFFECT_COURSE':
                if (proposed.get('practical_option_id')!=selected_alternative['option_id'] or requesting_actor is not None or trial_choice is not None or selected_refs):
                    raise ValueError('PARTICULAR_CARE_RESPONSE_REQUIRES_EXACT_VOLUNTARY_SELECTION')
                practical['particular_care_response_currents_analytic_only']=copy(selected_alternative['particular_care_response_currents_analytic_only'])
            if selected_alternative and selected_alternative.get('care_contradictions_analytic_only'):
                practical['care_contradictions_analytic_only']=copy(selected_alternative['care_contradictions_analytic_only'])
            if selected_alternative and selected_alternative.get('course_historical_currents'):
                practical['course_historical_currents_analytic_only']=copy(
                    selected_alternative['course_historical_currents'])
            if selected_alternative and selected_alternative.get('singing_course_context') is not None:
                practical['singing_course_context']=copy(selected_alternative['singing_course_context'])
            if selected_alternative and selected_alternative.get('particular_address_appraisals'):
                practical['selected_particular_address_appraisals_analytic_only']=copy(
                    selected_alternative['particular_address_appraisals'])
            if selected_alternative and selected_alternative.get('particular_address_affective_organizations'):
                practical['selected_particular_address_affects_analytic_only']=copy(
                    selected_alternative['particular_address_affective_organizations'])
            # Retain the exact private affective alternatives offered, not a
            # causal assertion about which affect actually decided the attempt.
            affect_courses=[{'project_id':a['project_id'],'option_id':a['option_id'],
                             'affects':copy(a['course_affective_organizations'])}
                            for a in alternatives if a.get('project_id') in selected_refs
                            and a.get('course_affective_organizations')
                            and (not a.get('singing_course_context') or (selected_alternative and a['option_id']==selected_alternative['option_id']))]
            if affect_courses:
                practical['selected_course_affects_analytic_only']=affect_courses
            if notice_choice is not None:
                practical['notice_expectation']=notice_choice
            if private_choice is not None:
                if action=='REST':
                    from .private_activity_carrier import rest_selection
                    if not rest_selection(practical):raise ValueError('CONCURRENT_REST_INVALID_SELECTION')
                practical['private_rehearsal']=private_choice
            if undertaking_choice is not None:
                practical['undertaking_attention']=undertaking_choice
            if correspondence_choice is not None:
                practical['correspondence_attention']=correspondence_choice
            if focal_choice is not None:
                practical['focal_encounter']=focal_choice
            if trial_choice is not None:
                # Freeze actor's already issued option before the world settles.
                practical['possible_end_trial']=copy(trial_choice)
                practical['selected_trial_is_not_conscious_intention']=True
            # Freeze the exact historically acquired grounds a SOURCEFREE
            # action policy actually used, or explicitly leave it unknown.
            # The old machinery retained currents but could not say which
            # affected this occasion once the world had already settled.
            practical['operative_selection_witness']=freeze_operative_witness(
                actor_id,world['clock'],options,action,proposed,
                getattr(self.semantic.provider,'grade','INJECTED_EXTERNAL_PROVIDER'),
                selected_refs)
            authority='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
        return Attempt(actor_id,action,target=bound_target,
                       object_ref=(bound_object if requested_action is None else None),
                       means=[],basis=basis,
                       intention=authority,purpose_selection=purpose,
                       practical_selection=practical,
                       scene_hash=digest({'world':world,'actor':actor_id})),

    def plan(self,actor_id,requested_action=None,target=None,object_ref=None):
        _,world=self.ledger.world(self.world_id)
        actors=self.ledger.actors()
        if actor_id not in actors:raise ValueError('UNREGISTERED_ACTOR')
        attempt=self._actor_plan(actor_id,world,actors,requested_action)[0]
        if requested_action is None and attempt.action=='INSPECT' and (target is not None or object_ref is not None):
            if attempt.practical_selection.get('selected_course_statement_presence_ref') or (type(object_ref) is str and any(site.get('prospective_course_statement_notice_ref')==object_ref for site in world['sites'].values())):
                raise ValueError('COURSE_STATEMENT_CANNOT_BE_EXTERNALLY_REBOUND')
            if attempt.practical_selection.get('selected_care_notice_presence_ref') or any(n.get('id')==object_ref and 'public_dependent_care' in n.get('public_terms',[]) for n in world.get('public_notices',[])):
                raise ValueError('CARE_NOTICE_CANNOT_BE_EXTERNALLY_REBOUND')
        from .world import is_posted_notice_ref
        if requested_action is None and attempt.action=='INSPECT' and (target is not None or object_ref is not None) and (
                attempt.practical_selection.get('selected_public_notice_presence_ref') or is_posted_notice_ref(world,object_ref)):
            raise ValueError('PUBLIC_NOTICE_CANNOT_BE_EXTERNALLY_REBOUND')
        if attempt.practical_selection.get('selected_public_destination_analytic_only') and (target is not None or object_ref is not None):
            raise ValueError('PUBLIC_DESTINATION_CANNOT_BE_EXTERNALLY_REBOUND')
        if (attempt.practical_selection.get('operative_selection_witness') or {}).get('historical_form_exercise') and (target is not None or object_ref is not None):
            raise ValueError('PROJECT_FREE_FORM_EXERCISE_CANNOT_BE_EXTERNALLY_REBOUND')
        if attempt.practical_selection.get('selected_historical_object_invitation') and (target is not None or object_ref is not None):
            raise ValueError('OBJECT_INVITATION_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and attempt.action=='MAKE_OBJECT' and world['sites'].get(world['positions'].get(actor_id),{}).get('ordinary_product_forms') is not None and object_ref is not None and object_ref!=attempt.object_ref:
            raise ValueError('PRODUCTIVE_FORM_CANNOT_BE_EXTERNALLY_REBOUND')
        from .household_reproduction import OPERATIONS as HOUSEHOLD_OPERATIONS
        from .earned_household_cash import OPERATIONS as EARNED_CASH_OPERATIONS
        if requested_action is None and attempt.action in EARNED_CASH_OPERATIONS and (target is not None or object_ref is not None):
            raise ValueError('EARNED_CASH_COURSE_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and attempt.action in HOUSEHOLD_OPERATIONS and (target is not None or object_ref is not None):
            raise ValueError('HOUSEHOLD_COURSE_CANNOT_BE_EXTERNALLY_REBOUND')
        from .residential_tenure import OPERATIONS as RESIDENCE_OPERATIONS
        if requested_action is None and attempt.action=='USE_BODILY_SUPPORT' and (target is not None or object_ref is not None):
            raise ValueError('BODILY_SUPPORT_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and attempt.action in RESIDENCE_OPERATIONS and (target is not None or object_ref is not None):
            raise ValueError('RESIDENCE_COURSE_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and attempt.action=='CARRY_CHILD' and (target is not None or object_ref is not None):
            raise ValueError('DEPENDENT_CARRY_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and attempt.action in (ARTIFACT_LOAN_ACTIONS|ORDINARY_OBJECT_ACTIONS) and (target is not None or object_ref is not None):
            if (attempt.practical_selection.get('selected_ordinary_occasion_course') or {}).get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION':
                raise ValueError('OCCASION_COURSE_CANNOT_BE_EXTERNALLY_REBOUND')
            raise ValueError('ARTIFACT_CUSTODY_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and attempt.action in TITLE_OPERATIONS and (target is not None or object_ref is not None):
            raise ValueError('TITLE_COURSE_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and attempt.action==RECYCLE and (target is not None or object_ref is not None):
            raise ValueError('RECOVERY_COURSE_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and attempt.action=='ORIENT' and (is_ambient_ref(attempt.object_ref) or is_ambient_ref(object_ref)) and (target is not None or object_ref is not None):
            raise ValueError('AMBIENT_ORIENTATION_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and (attempt.practical_selection.get('selected_ordinary_occasion_course') or {}).get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION' and (target is not None or object_ref is not None):
            raise ValueError('ORDINARY_OCCASION_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and ( attempt.action in OCCASION_OPERATIONS
                or attempt.practical_selection.get('selected_ordinary_occasion_course')
                or (attempt.action in OCCASION_ACTIVITIES and isinstance(object_ref,str)
                    and object_ref.startswith(('ordinary_occasion_','ordinary-drop-in:')))) and (target is not None or object_ref is not None):
            raise ValueError('OCCASION_COURSE_CANNOT_BE_EXTERNALLY_REBOUND')
        if attempt.practical_selection.get('selected_remunerated_contribution') and (target is not None or object_ref is not None):
            raise ValueError('REMUNERATED_CONTRIBUTION_CANNOT_BE_EXTERNALLY_REBOUND')
        if target is not None and attempt.target not in (None,target):
            raise ValueError('CALLER_TARGET_CONFLICTS_WITH_ACTOR_PRACTICAL_ALTERNATIVE')
        if (requested_action is None and attempt.action in ('CARE','FEED') and target is not None
                and attempt.target!=target):
            raise ValueError('CARE_CALLER_CANNOT_SUPPLY_UNSELECTED_RECIPIENT')
        if target is not None:attempt.target=target
        if object_ref is not None and attempt.object_ref not in (None,object_ref):
            raise ValueError('CALLER_OBJECT_CONFLICTS_WITH_ACTOR_SELECTION')
        if object_ref is not None:attempt.object_ref=object_ref
        return attempt

    def _independent_coactor_plan(self,principal,world,actors):
        """The other actor reads their OWN acquired organization and policy.
        A requested joint activity supplies a possible invitation, not consent.
        """
        other=self._actor_plan(principal.target,world,actors,None,
                      principal.actor,principal.action)[0]
        if other.target not in (None,principal.actor):
            raise ValueError('INDEPENDENT_RESPONSE_ADDRESSEE_CONFLICT')
        if other.action=='WAIT':
            if other.target is not None or other.object_ref is not None or other.practical_selection.get('selected_project_refs'):
                raise ValueError('NEUTRAL_RESPONSE_NOT_AN_UNDERTAKING')
            return other
        other.target=principal.actor
        return other

    def step(self,actor_id,requested_action=None,target=None,object_ref=None,
             coactor_override=None,research_plan_context=None):
        """One atomic joined life transition. Coactor always uses own plan.

        coactor_override is deliberately prohibited; original R0 consent bug
        is repaired in this research implementation at the public transaction.
        """
        if coactor_override is not None:raise ValueError('FORGED_COACTOR_OVERRIDE_REFUSED')
        if research_plan_context is not None:
            if (requested_action is None
                    or not isinstance(research_plan_context,dict)
                    or type(research_plan_context.get('plan_id')) is not str
                    or type(research_plan_context.get('hypothesized_object')) is not str
                    or research_plan_context.get('authority')!='EXTERNAL_RESEARCH_PLAN'):
                raise ValueError('UNQUALIFIED_EXTERNAL_PLAN_CONTEXT')
        wv,world=self.ledger.world(self.world_id)
        actor_versions,actors=self.ledger.actors_with_versions()
        # Preserve a private read of the operative psychological organization
        # BEFORE the independent world result. Even an externally injected
        # action cannot retroactively manufacture the actor's motives.
        pre_event_psychodynamics={}
        pre_event_formed_courses={}
        pre_event_symbolic_edges={}
        from .slow_recurrence import freeze_symbolic_course_edges
        principal_projection=None
        # Optional in-process owner read, only for the principal plan stack.
        # No serialized peer context or new state enters the semantic packet.
        peer_reader=getattr(getattr(self.semantic,"provider",None),"_owner_current_peer_read",None)
        peer_projections={} if callable(peer_reader) else None
        for aid,person in actors.items():
            constitution=materialize(person,world)
            encounter=actor_access(person,world)
            prior=asdict(compose(constitution,encounter))
            if aid==actor_id:
                # All audit fields below are independently copied. No world
                # or actor write, semantic call or phase transition intervenes.
                principal_projection=(encounter,prior)
            if peer_projections is not None:
                peer_projections[aid]=(encounter,prior)
            if any(f.get('historical_formation') for f in person['forms'].values()):
                pre_event_formed_courses[aid]=freeze_formation_courses(person,prior)
            if any((f.get('historical_formation') or {}).get('symbolic_recognition_basis')
                   for f in prior['recruited']):
                pre_event_symbolic_edges[aid]=freeze_symbolic_course_edges(constitution,prior,encounter.location)
            pre_event_psychodynamics[aid]={
                'readset':copy(prior['readset']),
                'recruited_form_refs':[x['id'] for x in prior['recruited']],
                'inhibited_refs':copy(prior['inhibited']),
                'reached_inhibited_form_refs':copy(prior['reached_inhibited_form_refs']),
                'location':encounter.location,'clock':encounter.world_clock,
                'currents':copy(prior['currents']),
                'antagonisms':copy(prior['antagonisms']),
                'sourcefree_grade':GRADE,
                'not_an_actor_self_account':True,
            }
        # Snapshot physical state before independently authorized world settlement;
        # later psychic inference cannot retcon what this body had undergone.
        bodily_before={aid:copy(person['body']) for aid,person in actors.items()}
        if peer_projections is None:
            principal=self._actor_plan(actor_id,world,actors,requested_action,
                                       _principal_projection=principal_projection)[0]
        else:
            # Do not lend mutable native bodies to a semantic adapter.
            positions=copy(world["positions"])
            people={aid:{"role":p["role"],"body":copy(p["body"])}
                    for aid,p in actors.items()}
            def read_projection(aid):
                if aid not in peer_projections:raise ValueError("LIVE_PEER_PROJECTION_NOT_CURRENT")
                access,tip=peer_projections[aid]
                return asdict(access),copy(tip)
            try:
                with peer_reader(positions,people,read_projection):
                    principal=self._actor_plan(actor_id,world,actors,requested_action,
                                               _principal_projection=principal_projection)[0]
            finally:peer_projections.clear()
        # A selected lexical act may use the already available actor-local
        # encounter. No new read of another psyche or visitor's private MII.
        speech_intent=principal.practical_selection.get('prospective_speech_intent')
        speech_access=None
        if speech_intent is not None:
            if target is not None or object_ref is not None:
                raise ValueError('LEXICAL_ACT_CANNOT_BE_EXTERNALLY_REBOUND')
            speech_access=principal_projection[0]
        # No cross-phase, cross-beat or persisted projection cache.
        del principal_projection
        if principal.practical_selection.get('productive_witness_attention') is not None and (target is not None or object_ref is not None):
            raise ValueError('PRODUCTIVE_WITNESS_CANNOT_BE_EXTERNALLY_ADDRESSED')
        if principal.practical_selection.get('correspondence_attention') is not None and (target is not None or object_ref is not None):
            raise ValueError('CORRESPONDENCE_CANNOT_BE_EXTERNALLY_ADDRESSED')
        if principal.practical_selection.get('undertaking_attention') is not None and (target is not None or object_ref is not None):
            raise ValueError('UNDERTAKING_ATTENTION_CANNOT_BE_EXTERNALLY_ADDRESSED')
        if principal.practical_selection.get('focal_encounter') is not None and (target is not None or object_ref is not None):
            raise ValueError('FOCAL_ENCOUNTER_CANNOT_BE_EXTERNALLY_ADDRESSED')
        if principal.practical_selection.get('private_rehearsal') is not None and (target is not None or object_ref is not None):
            raise ValueError('PRIVATE_REHEARSAL_CANNOT_BE_EXTERNALLY_ADDRESSED')
        if requested_action is None and principal.action=='INSPECT' and (target is not None or object_ref is not None):
            if principal.practical_selection.get('selected_course_statement_presence_ref') or (type(object_ref) is str and any(site.get('prospective_course_statement_notice_ref')==object_ref for site in world['sites'].values())):
                raise ValueError('COURSE_STATEMENT_CANNOT_BE_EXTERNALLY_REBOUND')
            if principal.practical_selection.get('selected_care_notice_presence_ref') or any(n.get('id')==object_ref and 'public_dependent_care' in n.get('public_terms',[]) for n in world.get('public_notices',[])):
                raise ValueError('CARE_NOTICE_CANNOT_BE_EXTERNALLY_REBOUND')
        from .world import is_posted_notice_ref
        if requested_action is None and principal.action=='INSPECT' and (target is not None or object_ref is not None) and (
                principal.practical_selection.get('selected_public_notice_presence_ref') or is_posted_notice_ref(world,object_ref)):
            raise ValueError('PUBLIC_NOTICE_CANNOT_BE_EXTERNALLY_REBOUND')
        if principal.practical_selection.get('selected_public_destination_analytic_only') and (target is not None or object_ref is not None):
            raise ValueError('PUBLIC_DESTINATION_CANNOT_BE_EXTERNALLY_REBOUND')
        if (principal.practical_selection.get('operative_selection_witness') or {}).get('historical_form_exercise') and (target is not None or object_ref is not None):
            raise ValueError('PROJECT_FREE_FORM_EXERCISE_CANNOT_BE_EXTERNALLY_REBOUND')
        if principal.practical_selection.get('selected_historical_object_invitation') and (target is not None or object_ref is not None):
            raise ValueError('OBJECT_INVITATION_CANNOT_BE_EXTERNALLY_REBOUND')
        from .household_reproduction import OPERATIONS as HOUSEHOLD_OPERATIONS
        from .earned_household_cash import OPERATIONS as EARNED_CASH_OPERATIONS
        if requested_action is None and principal.action in EARNED_CASH_OPERATIONS and (target is not None or object_ref is not None):
            raise ValueError('EARNED_CASH_COURSE_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and principal.action in HOUSEHOLD_OPERATIONS and (target is not None or object_ref is not None):
            raise ValueError('HOUSEHOLD_COURSE_CANNOT_BE_EXTERNALLY_REBOUND')
        from .residential_tenure import OPERATIONS as RESIDENCE_OPERATIONS
        if requested_action is None and principal.action=='USE_BODILY_SUPPORT' and (target is not None or object_ref is not None):
            raise ValueError('BODILY_SUPPORT_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and principal.action in RESIDENCE_OPERATIONS and (target is not None or object_ref is not None):
            raise ValueError('RESIDENCE_COURSE_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and principal.action=='CARRY_CHILD' and (target is not None or object_ref is not None):
            raise ValueError('DEPENDENT_CARRY_CANNOT_BE_EXTERNALLY_REBOUND')
        from .dependent_care import OPERATIONS as CARE_OPERATIONS
        if requested_action is None and principal.action in CARE_OPERATIONS and (target is not None or object_ref is not None):
            raise ValueError('CARE_ARRANGEMENT_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and principal.action=='MAKE_OBJECT' and world['sites'].get(world['positions'].get(actor_id),{}).get('ordinary_product_forms') is not None and object_ref is not None and object_ref!=principal.object_ref:
            raise ValueError('PRODUCTIVE_FORM_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and principal.action in (ARTIFACT_LOAN_ACTIONS|ORDINARY_OBJECT_ACTIONS) and (target is not None or object_ref is not None):
            if (principal.practical_selection.get('selected_ordinary_occasion_course') or {}).get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION':
                raise ValueError('OCCASION_COURSE_CANNOT_BE_EXTERNALLY_REBOUND')
            raise ValueError('ARTIFACT_CUSTODY_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and principal.action in TITLE_OPERATIONS and (target is not None or object_ref is not None):
            raise ValueError('TITLE_COURSE_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and principal.action==RECYCLE and (target is not None or object_ref is not None):
            raise ValueError('RECOVERY_COURSE_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and principal.action=='ORIENT' and (is_ambient_ref(principal.object_ref) or is_ambient_ref(object_ref)) and (target is not None or object_ref is not None):
            raise ValueError('AMBIENT_ORIENTATION_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and (principal.practical_selection.get('selected_ordinary_occasion_course') or {}).get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION' and (target is not None or object_ref is not None):
            raise ValueError('ORDINARY_OCCASION_CANNOT_BE_EXTERNALLY_REBOUND')
        if requested_action is None and ( principal.action in OCCASION_OPERATIONS
                or principal.practical_selection.get('selected_ordinary_occasion_course')
                or (principal.action in OCCASION_ACTIVITIES and isinstance(object_ref,str)
                    and object_ref.startswith(('ordinary_occasion_','ordinary-drop-in:')))) and (target is not None or object_ref is not None):
            raise ValueError('OCCASION_COURSE_CANNOT_BE_EXTERNALLY_REBOUND')
        if principal.practical_selection.get('selected_remunerated_contribution') and (target is not None or object_ref is not None):
            raise ValueError('REMUNERATED_CONTRIBUTION_CANNOT_BE_EXTERNALLY_REBOUND')
        if target is not None and principal.target not in (None,target):
            raise ValueError('CALLER_TARGET_CONFLICTS_WITH_ACTOR_PRACTICAL_ALTERNATIVE')
        if (requested_action is None and principal.action in ('CARE','FEED') and target is not None
                and principal.target!=target):
            raise ValueError('CARE_CALLER_CANNOT_SUPPLY_UNSELECTED_RECIPIENT')
        if target is not None:principal.target=target
        if object_ref is not None and principal.object_ref not in (None,object_ref):
            raise ValueError('CALLER_OBJECT_CONFLICTS_WITH_ACTOR_SELECTION')
        if object_ref is not None:principal.object_ref=object_ref
        if principal.practical_selection.get('selected_ensemble_invitation') and (target is not None or object_ref is not None):
            raise ValueError('ENSEMBLE_CANNOT_BE_EXTERNALLY_REBOUND')
        # A caller never supplies another actor's response. The world owner
        # obtains it from the installed independently constituted actor policy.
        human_vocal = None
        committed_human_event = None
        if (principal.action in ('SING','SIGNAL','REFUSE','ACCEPT_MEETING','COUNTER_MEETING','MEET_VISITOR') and principal.target in
                world.get('neighbor_users', {}) and requested_action is None):
            history = self.ledger.events()
            committed_human_event = select_committed_human_event(world, actors[actor_id], principal, history)
            human_vocal = qualified_human_vocal_receipt(
                world, actors[actor_id], principal, committed_human_event) if committed_human_event else None
        if human_vocal is None:
            actual,partner,coactor_policy_receipt=self.authority.resolve(world,actors,principal)
        else:
            actual,partner,coactor_policy_receipt=self.authority.resolve(
                world,actors,principal,committed_human_event=committed_human_event)
        ensemble_plans={}
        if coactor_policy_receipt and 'ensemble_attempts' in coactor_policy_receipt:
            ensemble_plans={x['actor']:Attempt(**x) for x in coactor_policy_receipt['ensemble_attempts']}
        resolved=asdict(actual)
        summary=resolved['world_delta']['event']
        primary_cue_ref=summary['primary_occurrence_cue_ref']
        if sum(x.get('id')==primary_cue_ref for x in world['cues'])!=1:
            raise ValueError('PRIMARY_OCCURRENCE_CUE_NOT_UNIQUE')
        # Use the existing expression task ONCE, at the point where the
        # actual SPEAK is locally settled but no event/experience committed.
        # This is lexical realization, not post-hoc narration or a new act.
        lexical_expression=None
        if speech_intent is not None and summary['status']=='PERFORMED':
            # Finite outward/access-qualified encounter only. Do not forward
            # the selected constitution, private correspondence or analyst
            # state. The actor's selected communicative aim is not fact.
            selected_cues=[]
            for cue in speech_access.cues:
                row=actor_received_sign_surface(cue)
                if row is None:continue
                # Preserve the inherited omission of general source identities
                # in this lexical prompt. Only the independently selected
                # exact address below names a particular addressee.
                row.pop('source_actor',None)
                selected_cues.append(row)
            speech_source=principal.practical_selection.get('selected_speech_private_product')
            selected_product=None
            if speech_source is not None:
                from .reflective_regulation import selected_private_language_for_speech
                selected_product=selected_private_language_for_speech(actors[actor_id],speech_source)
                if selected_product is None:
                    raise ValueError('PRIVATE_LANGUAGE_SPEECH_SOURCE_NOT_STANDING')
            lexical_expression=self.semantic.proposal('expression',{
                'actor_id':actor_id,
                'actual':{'action':'SPEAK','status':'PERFORMED',
                          'outcome':'SPEECH_ACT_LOCALLY_SETTLED'},
                'actor_accessible':{'location':speech_access.location,
                    'perceived_cues':selected_cues,
                    'scope':'ACCESSIBLE_AT_SELECTION_NOT_ALL_RECEIVED_OR_ATTENDED',
                    **({'selected_remembered_articulation':selected_product,
                        'remembered_articulation_not_world_fact':True} if selected_product is not None else {})},
                'prospective_speech_intent':speech_intent,
                **({'addressed_party_ref':principal.target,
                    'address_is_not_privacy_or_recipient_assent':True}
                   if principal.practical_selection.get('selected_speech_address') else {}),
                'expression_phase':'LEXICAL_REALIZATION_BEFORE_EXPERIENCE',
                'restriction':'ONLY_SPOKEN_WORDS_NO_NEW_ACTS_OR_WORLD_FACTS; CLAIMS_NOT_TRUTH'})
            from .world import attach_actual_utterance
            attach_actual_utterance(world,principal,summary,lexical_expression.get('speech'))
        correspondence_cue=None
        chosen_correspondence=principal.practical_selection.get('correspondence_attention')
        if chosen_correspondence is not None and summary['status']=='PERFORMED':
            correspondence_cue=settle_correspondence_attention(
                world,actors[actor_id],chosen_correspondence,summary)
            # Keep the primary public sign last for existing MII readers.
            private_cue=world['cues'].pop()
            world['cues'].insert(len(world['cues'])-1,private_cue)
        objective_ref=stable_id('objective',{'world':self.world_id,'summary':summary})
        affected=set(a['actor'] for a in resolved['performed'])
        for aid,effect in resolved['personal_effects'].items():
            affected.add(aid)
        for row in resolved['performed']:
            apply_body(actors[row['actor']],row['action'],row['status'])
        # Target of care or coercion does not become a voluntary co-performer.
        for aid in affected:
            if aid not in {r['actor'] for r in resolved['performed']}:
                apply_body(actors[aid],'WAIT','IMPOSED' if summary['action']=='IMPOSE' else 'PARTIAL')
        activity_effects={}
        for row in resolved['performed']:
            chosen=principal if row['actor']==actor_id else ensemble_plans.get(row['actor'],partner)
            if chosen is None:continue
            activity_effects[row['actor']]=record_activity_afterlife(actors[row['actor']],
                row['action'],row['status'],summary['outcome'],chosen.basis,objective_ref,
                {'material_claim_ref':summary.get('material_claim_ref'),
                 **({'participant_settlement':{'actor':row['actor'],'operation':row['action'],
                        'status':row['status'],'recipient':chosen.target,
                        'world_audit_not_actor_knowledge':True}}
                    if row['action'] in ('CARE','FEED') else {}),
                 **({'controllerless_stock_group_ref':summary['controllerless_stock_group_ref']}
                    if row['actor']==actor_id and summary.get('controllerless_stock_group_ref') else {}),
                 **({'material_purchase_basis':copy(summary['material_purchase_basis'])}
                    if row['actor']==actor_id and summary.get('material_purchase_basis') else {})},
                purpose_selection=chosen.purpose_selection)
        developmental={};subjective={};post_event_psychodynamics={}
        private_expression_consumed=False
        for aid in actors:
            # Separate actor-specific view, no analyst world description in LLM input.
            access=actor_access(actors[aid],world)
            personally_done=next((r for r in resolved['performed'] if r['actor']==aid),None)
            participated=aid in affected
            if not participated and not access.cues:continue
            personal_cues=[x for x in access.cues
                           if x['id']==primary_cue_ref or (correspondence_cue is not None
                               and aid==actor_id and x['id']==correspondence_cue['id'])]
            # M2's independent world settlement produces source-specific
            # contribution signs. No analyst material receipt is copied.
            contribution_refs=set(summary.get('coactor_contribution_cue_refs',[]))
            if summary.get('care_contact_cue_ref'):contribution_refs.add(summary['care_contact_cue_ref'])
            # Ordinary invitation/response has its own addressed secondary
            # sign, distinct from the primary performed-act cue. Only the
            # actual recipient's independently filtered access may retain it.
            # The passage of time must not turn received assent into either
            # omniscient knowledge or a lost historical opportunity.
            for field in ('occasion_offer_cue_ref','occasion_response_cue_ref','own_contribution_payment_cue_ref','own_arrival_cue_ref','earned_payment_cue_ref','earned_terms_cue_ref','earned_review_cue_ref','earned_standing_review_cue_ref'):
                if summary.get(field) is not None:contribution_refs.add(summary[field])
            personal_cues += [x for x in access.cues if x['id'] in contribution_refs
                              and x['id'] not in {c['id'] for c in personal_cues}]
            if summary.get('ensemble_occurrence_ref'):
                # Each source emits its own outward sign; sensory filtering
                # belongs to actor_access. No privileged group roster.
                personal_cues += [x for x in access.cues
                    if x.get('ensemble_occurrence_ref')==summary['ensemble_occurrence_ref']
                    and x['id']!=primary_cue_ref]
            # A passive witness to a personally received directed act can
            # also receive the actually visible source/target co-presence.
            # Do not widen reception to unrelated people or invisible roles.
            if not participated:
                witnessed_people={person for c in personal_cues
                    if c.get('public_person_directed_act_not_private_intention') is True
                    and c.get('kind') in ('performed_care','performed_feed','performed_impose')
                    and c.get('source_actor')!=aid and c.get('actor_accessible_target_ref')!=aid
                    for person in (c.get('source_actor'),c.get('actor_accessible_target_ref'))}
                # A directly visible meal can likewise carry its visible
                # eater's co-presence, not the eater's private food source.
                if summary.get('action')=='EAT' and summary.get('status')=='PERFORMED':
                    witnessed_people.update(c.get('source_actor') for c in personal_cues
                        if c.get('id')==primary_cue_ref and c.get('kind')=='performed_eat'
                        and c.get('source_actor')==summary.get('actor')
                        and c.get('modality')=='visual' and c.get('private_to') is None)
                personal_cues += [c for c in access.cues if c.get('kind')=='coactor_present'
                    and c.get('source_actor') in witnessed_people]
            if participated:
                # The presently co-situated other can be sensed without
                # revealing their motives or private biography. The earlier
                # projection omitted this mundane evidence even from actors
                # whose living encounter just occurred in the same room.
                # Retain no cue whose sensory eligibility actor_access denied.
                personal_cues += [x for x in access.cues
                    if x.get('kind')=='coactor_present'
                    and x.get('source_actor')!=aid]
            # A deliberately selected, source-checked prior sign can have
            # been received during this orienting interval even if its
            # transient world cue expired at settlement. Never retain it
            # for a passive observer, an injected ORIENT or an unsuccessful act.
            if (aid==actor_id and requested_action is None and personally_done
                    and personally_done['action']=='ORIENT' and personally_done['status']=='PERFORMED'):
                chosen=principal.practical_selection.get('undertaking_attention')
                if chosen is not None:
                    cue=copy(chosen['outward_sign'])
                    if not any(c['id']==cue['id'] for c in personal_cues):
                        personal_cues.append(cue)
            if (aid==actor_id and requested_action is None and personally_done
                    and personally_done['action']=='ORIENT' and personally_done['status']=='PERFORMED'):
                chosen=principal.practical_selection.get('productive_witness_attention')
                if chosen is not None:
                    cue=copy(chosen['outward_sign'])
                    if not any(c['id']==cue['id'] for c in personal_cues):
                        personal_cues.append(cue)
            if (aid==actor_id and requested_action is None and personally_done
                    and personally_done['action']=='ORIENT' and personally_done['status']=='PERFORMED'):
                chosen=principal.practical_selection.get('focal_encounter')
                if chosen is not None:
                    cue=copy(chosen['outward_sign'])
                    if not any(c['id']==cue['id'] for c in personal_cues):
                        personal_cues.append(cue)
            if not participated and not personal_cues:continue
            own=(personally_done['action'] if personally_done else
                 ('RECEIVED_FEEDING' if aid in affected and
                  summary['action']=='FEED' else
                  'RECEIVED_CARE' if aid in affected and
                  summary['action']=='CARE' else None))
            # Only this actor's actual selection—not the pooled action
            # opportunity—may qualify an undertaken project. For a target
            # who merely suffers the act, there is no actor-authored project.
            actor_attempt=(principal if aid==actor_id else ensemble_plans.get(aid,partner))
            own_selection=(copy(actor_attempt.purpose_selection)
                 if personally_done and actor_attempt is not None
                 else {'status':'NO_ACTOR_AUTHORED_ATTEMPT','project_id':None})
            reciprocal=None
            if partner and resolved['objective_description']=='JOINT_ACTIVITY_PERFORMED' and personally_done and personal_cues:
                reciprocal=partner.actor if aid==actor_id else actor_id
            if (aid == actor_id and personally_done and human_vocal is not None
                    and (summary.get('human_vocal_event_ref') or
                         summary.get('human_food_offer_event_ref') or
                         summary.get('human_food_offer_refused_event_ref') or
                         summary.get('human_meeting_event_ref')) == human_vocal['user_event_ref']
                    and personally_done['status'] == 'PERFORMED'):
                # The human act was personally accessible immediately before
                # the actor's own settlement, not an omniscient reconstruction.
                personal_cues.append(copy(human_vocal['cue']))
                if summary.get('outcome')=='JOINT_ACTIVITY_PERFORMED':
                    reciprocal = human_vocal['visitor_ref']
            # Performed action may be proprioceptively available even where its
            # outward cue occurred at the origin of a successful MOVE and the
            # actor is now elsewhere. This is *not* objective outcome knowledge.
            felt_enactment=({'attempted_operation':personally_done['action'],
                             'body_access':'SOMATIC_ATTEMPT_ONLY',
                             'objective_result_not_inferred':True}
                            if personally_done else None)
            own_received_care=any(c.get('kind') in ('performed_care','performed_feed')
                and c.get('actor_accessible_target_ref')==aid
                and c['id'] in contribution_refs for c in personal_cues)
            felt_effect=(('SOMATIC_CARE_CANDIDATE' if summary['action'] in ('CARE','FEED')
                         else 'IMPOSED_EFFECT_UNINTERPRETED')
                         if aid in resolved['personal_effects'] and not personally_done
                         else 'SOMATIC_CARE_CANDIDATE' if own_received_care else None)
            experience={'actor':aid,'clock':world['clock'],
                        'location':access.location,
                        'reciprocated_partner':reciprocal,
                        **({'own_ensemble_occasion':True} if summary.get('ensemble_occurrence_ref')
                            and personally_done else {}),
                        'ref':stable_id('experience',{'actor':aid,'event':objective_ref,
                                         'cues':personal_cues,'participated':participated,
                                         'felt_enactment':felt_enactment}),
                        'own_action':own,'status':personally_done['status'] if personally_done else 'OBSERVED',
                        'perceived_cues':personal_cues,'participated':participated,
                        'felt_enactment':felt_enactment,'felt_effect':felt_effect,
                        # Frozen only if the actor independently selected the
                        # operation. Research-forced action is not proof that
                        # the person sought that particular object.
                        'own_practical_selection':(
                            copy(actor_attempt.practical_selection)
                            if personally_done and actor_attempt is not None
                            and (aid!=actor_id or requested_action is None)
                            else None),
                        'actor_access_grade':GRADE}
            if (personally_done and personally_done['status']=='PERFORMED'
                    and personally_done['action'] in ('SING','JOIN','MAKE_SPACE')
                    and summary.get('outcome')=='PLURAL_VOCAL_ACTIVITY_PERFORMED'):
                # Only this person's sensory receipt can warrant the
                # particular constellation. Unidentified sounds, unheard
                # performers and mere presence cannot authorize a group.
                members=sorted(x['actor'] for x in summary['ensemble_contributions']
                    if x['status']=='PERFORMED' and x['action']!='REFUSE')
                heard={c.get('source_actor') for c in personal_cues
                    if c.get('ensemble_occurrence_ref')==summary['ensemble_occurrence_ref']
                    and c.get('kind') in ('performed_sing','performed_ensemble_sing',
                                         'performed_ensemble_join','performed_ensemble_make_space')}
                if set(members)-{aid}<=heard and aid in members:
                    experience['own_ensemble_group_basis']={'members':members,
                        'ensemble_occurrence_ref':summary['ensemble_occurrence_ref'],
                        'no_shared_motive_or_future_participation':True}
            # A proposed utterance aim is not an experienced or spoken word.
            # Actual lexical content arrives only through the settled cue.
            speech_product_receipt=None
            if experience['own_practical_selection'] is not None:
                experience['own_practical_selection'].pop('prospective_speech_intent',None)
                speech_source=experience['own_practical_selection'].pop('selected_speech_private_product',None)
                if speech_source is not None and aid==actor_id and own=='SPEAK' and lexical_expression is not None:
                    actual_words=[q for q in personal_cues if q.get('source_actor')==aid
                                  and q.get('spoken_text')==lexical_expression.get('speech')
                                  and q.get('utterance_grade')=='SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE']
                    if len(actual_words)==1:
                        speech_product_receipt={'source':copy(speech_source),'actual_utterance_ref':actual_words[0]['id'],
                            'actual_words_digest':digest(actual_words[0]['spoken_text']),
                            'not_verified_motive_or_identity_of_meanings':True}
                        experience['own_private_language_speech_analytic_only']=copy(speech_product_receipt)
            # Read the actual material owner receipt, not the model's account
            # of its own expertise. The actor need not know this causal source.
            if own=='REPAIR' and experience['own_practical_selection'] is not None:
                obj=summary.get('worked_material_object_ref')
                history=world.get('material_objects',{}).get(obj,{}).get('objective_labor_history',[])
                if history:
                    labor=history[-1]
                    if (labor.get('actor')==aid and labor.get('operation')=='REPAIR'
                            and labor.get('clock')==world['clock']
                            and labor.get('acquired_component_technique_ref')):
                        experience['performed_repair_technique_ref_analytic_only']=labor['acquired_component_technique_ref']
            attention_receipt=received_undertaking_attention(
                actors[aid],experience.get('own_practical_selection'),experience)
            if attention_receipt:
                experience['undertaking_attention_receipt']=attention_receipt
            correspondence_receipt=received_correspondence_attention(
                actors[aid],experience.get('own_practical_selection'),experience)
            if correspondence_receipt:
                experience['correspondence_attention_receipt']=correspondence_receipt
            focal_receipt=received_focal_encounter(
                actors[aid],experience.get('own_practical_selection'),experience)
            if focal_receipt:
                experience['focal_encounter_receipt']=focal_receipt
            directed_receipt=personally_received_directed_act(experience)
            subjective[aid]=copy(experience)
            from .particular_expectation import selected_context,received_signs,retained_indirect_signs
            particular_address_context=selected_context(actors[aid],
                experience.get('own_practical_selection'),experience,objective_ref)
            particular_address_signs=received_signs(experience)
            particular_indirect_signs=retained_indirect_signs(actors[aid],experience)
            if personally_done and actor_attempt is not None:
                # Anticipation is formed at the time of this actor's attempt,
                # distinct from how the world actually settled it. It can
                # remain pending after the objective event has committed.
                start_selected_expectations(actors[aid],actor_attempt.practical_selection,
                                            experience,objective_ref)
            # An action changes the opportunities and signals subsequently
            # accessible to its author. We retain the actually received path,
            # without inventing the counterfactual evidence they did not meet.
            collective_opening=received_collective_opening(actors[aid],experience,world,summary,objective_ref)
            autonomy=received_witnessed_autonomy(actors[aid],experience,objective_ref,summary)
            formed_refs=own_selection.get('project_ids',[own_selection.get('project_id')])
            formed_purpose=own_selection['status']
            formed_selection=actor_attempt.practical_selection if personally_done and actor_attempt is not None else {}
            plural_formed=(own=='WORK' and formed_purpose=='ACTOR_POLICY_SELECTED_MULTIPLE_PROJECT_COURSES'
                and 2<=len(formed_refs)<=8 and len(set(formed_refs))==len(formed_refs)
                and formed_selection.get('selected_project_refs')==formed_refs
                and formed_selection.get('world_request')=={'operation':'WORK','addressed_party_ref':None,'material_object_ref':None}
                and formed_selection.get('option_id')==stable_id('joint_practical_option',{'actor':aid,
                    'clock':formed_selection.get('as_of_clock'),'action':'WORK','projects':sorted(formed_refs)}))
            formed_courses=[({**q,'selected_project_refs':copy(formed_refs),'joint_option_ref':formed_selection['option_id']}
                if plural_formed else q) for q in pre_event_formed_courses.get(aid,[])
                if personally_done and personally_done.get('status')=='PERFORMED'
                and (formed_purpose=='ACTOR_POLICY_SELECTED_PROJECT_COURSE' or plural_formed)
                and q['operation']==own and q['project_ref'] in formed_refs]
            affect_sources=freeze_exercised_affect_candidates(experience.get('own_practical_selection') or {}) if personally_done and personally_done.get('status')=='PERFORMED' else []
            cultural_use=freeze_exercised_cultural_inquiry(actors[aid],experience)
            from .reflective_regulation import received_event_source
            reception=received_event_source(experience,objective_ref)
            from .relational_metabolism import freeze_situated_coactivation
            coactivation=freeze_situated_coactivation(actors[aid],pre_event_psychodynamics[aid],experience,objective_ref)
            from .expectation_afterlife import received_singing_context
            historical_pressure_context=freeze_historical_pressure_context(actors[aid],pre_event_psychodynamics[aid],experience,objective_ref)
            from .historical_private_self import freeze_self_affect_exercise,possible_self_affect_mediations
            self_affect_exercises=freeze_self_affect_exercise(actors[aid],pre_event_psychodynamics[aid],experience,objective_ref)
            from .historical_private_self import freeze_addressed_self_expression
            addressed_self_expression=freeze_addressed_self_expression(actors[aid],experience,objective_ref,speech_product_receipt)
            # The world deliberately hides an explicitly chosen food pool from
            # public history. Retain only the actor's own exact settled source,
            # not pool balances or another person's access.
            selected_meal=summary.get('selected_self_meal_receipt')
            own_meal=None
            if (aid==actor_id and personally_done and personally_done.get('status')=='PERFORMED'
                    and own=='EAT' and selected_meal and selected_meal.get('actor')==aid
                    and actor_attempt is not None
                    and actor_attempt.practical_selection.get('selected_self_meal_source')==selected_meal.get('food_source')
                    and actor_attempt.practical_selection.get('selected_self_meal_source_option_ref')==actor_attempt.practical_selection.get('option_id')
                    and primary_cue_ref in [c['id'] for c in personal_cues]):
                own_meal={'actor':aid,'clock':selected_meal['clock'],'location':selected_meal['location'],
                    'food_source':selected_meal['food_source'],'receipt_ref':selected_meal['id'],
                    'option_ref':actor_attempt.practical_selection['option_id']}
            actors[aid].setdefault('evidence_paths',[]).append({
                **({'selected_self_meal_analytic_only':own_meal} if own_meal else {}),
                **({'historical_pressure_context_analytic_only':historical_pressure_context} if historical_pressure_context else {}),
                **({'self_affect_exercises_analytic_only':self_affect_exercises} if self_affect_exercises else {}),
                **({'addressed_self_expression_analytic_only':addressed_self_expression} if addressed_self_expression else {}),
                **({'received_event_source_analytic_only':reception} if reception else {}),
                **({'situated_coactivation_analytic_only':coactivation} if coactivation else {}),
                **({'symbolic_course_edges_analytic_only':pre_event_symbolic_edges[aid]}
                   if coactivation and pre_event_symbolic_edges.get(aid) else {}),
                **({'nondeclarative_representation_analytic_only':[q['rehearsal_id'] for q in actor_attempt.practical_selection['private_rehearsal']['nondeclarative_options']]}
                   if personally_done and actor_attempt is not None and actor_attempt.practical_selection.get('private_rehearsal',{}).get('nondeclarative_options') else {}),
                **({'concurrent_nondeclarative_carrier_analytic_only':{
                    'operation':'REST','option_ref':actor_attempt.practical_selection['option_id'],
                    'world_request':copy(actor_attempt.practical_selection['world_request'])}}
                   if personally_done and actor_attempt is not None and own=='REST' and actor_attempt.practical_selection.get('private_rehearsal',{}).get('nondeclarative_options') else {}),
                **({'mature_nondeclarative_companion_analytic_only':actor_attempt.practical_selection['private_rehearsal']['mature_memory_companion']['companion_id']}
                   if personally_done and actor_attempt is not None and actor_attempt.practical_selection.get('private_rehearsal',{}).get('mature_memory_companion') else {}),
                **({'private_comparison_analytic_only':[q['rehearsal_id'] for q in
                        (actor_attempt.practical_selection['private_rehearsal']['option'],actor_attempt.practical_selection['private_rehearsal']['companion'])]}
                   if personally_done and actor_attempt is not None and actor_attempt.practical_selection.get('private_rehearsal',{}).get('companion') else {}),
                **({'private_comparison_realization_analytic_only':'ACTOR_LIMITED_SELF_LANGUAGE'}
                   if personally_done and actor_attempt is not None and actor_attempt.practical_selection.get('private_rehearsal',{}).get('realization')=='ACTOR_LIMITED_SELF_LANGUAGE' else {}),
                **({'own_private_language_speech_analytic_only':copy(speech_product_receipt)} if speech_product_receipt else {}),
                **({'selected_cultural_inquiry_analytic_only':cultural_use} if cultural_use else {}),
                **({'selected_open_material_exercise_analytic_only':copy(experience['own_practical_selection']['selected_open_material_exercise_analytic_only'])}
                   if (experience.get('own_practical_selection') or {}).get('selected_open_material_exercise_analytic_only') else {}),
                **({'selected_historical_object_invitation_analytic_only':copy(
                    experience['own_practical_selection']['selected_historical_object_invitation'])}
                   if (experience.get('own_practical_selection') or {}).get('selected_historical_object_invitation') else {}),
                **({'selected_exercised_affect_candidates_analytic_only':affect_sources} if affect_sources else {}),
                **({'pre_event_formed_course_sources_analytic_only':formed_courses} if formed_courses else {}),
                **({'received_collective_opening_analytic_only':collective_opening} if collective_opening else {}),
                **({'witnessed_autonomy_basis_analytic_only':autonomy} if autonomy else {}),
                **({'singing_course_context':copy(singing_context)}
                   if (singing_context:=received_singing_context(actors[aid],experience,own_selection.get('project_id'))) else {}),
                **({'selected_received_course_analytic_only':copy(experience['own_practical_selection']['selected_received_course_analytic_only'])}
                   if (experience.get('own_practical_selection') or {}).get('selected_received_course_analytic_only') else {}),
                **({'selected_own_cargo_course_analytic_only':copy(
                    experience['own_practical_selection']['selected_own_cargo_course_analytic_only'])}
                   if (experience.get('own_practical_selection') or {}).get('selected_own_cargo_course_analytic_only') else {}),
                **({'selected_material_play_exercise_analytic_only':copy(experience['own_practical_selection']['selected_material_play_exercise_analytic_only'])}
                   if (experience.get('own_practical_selection') or {}).get('selected_material_play_exercise_analytic_only') else {}),
                **({'selected_received_singing_course_analytic_only':copy(experience['own_practical_selection']['selected_ordinary_occasion_course'])}
                   if (experience.get('own_practical_selection') or {}).get('selected_ordinary_occasion_course',{}).get('personally_received_singing_contexts')
                   and own=='SING' and experience.get('status')=='PERFORMED' else {}),
                **({'selected_material_play_course_analytic_only':{
                    'option_id':experience['own_practical_selection']['option_id'],
                    'selection_status':experience['own_practical_selection']['status'],
                    'occasion_terms':copy(experience['own_practical_selection']['selected_ordinary_occasion_course']['occasion_terms']),
                    'world_request':copy(experience['own_practical_selection']['world_request'])}}
                   if (experience.get('own_practical_selection') or {}).get('selected_ordinary_occasion_course',{}).get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION'
                   and own in ('TURN_OBJECT','MARK_OBJECT','ERASE_OBJECT_MARK') else {}),
                **({'selected_own_purchase_recurrence_analytic_only':copy(
                    experience['own_practical_selection']['selected_own_purchase_recurrence_analytic_only'])}
                   if (experience.get('own_practical_selection') or {}).get('selected_own_purchase_recurrence_analytic_only') else {}),
                **({'selected_own_market_notice_course_analytic_only':copy(
                    experience['own_practical_selection']['selected_own_market_notice_course_analytic_only'])}
                   if (experience.get('own_practical_selection') or {}).get('selected_own_market_notice_course_analytic_only') else {}),
                **({'selected_procurement_formed_inquiry_analytic_only':copy(
                    experience['own_practical_selection']['selected_procurement_formed_inquiry_analytic_only'])}
                   if (experience.get('own_practical_selection') or {}).get('selected_procurement_formed_inquiry_analytic_only') else {}),
                **({'selected_public_destination_analytic_only':copy(
                    experience['own_practical_selection']['selected_public_destination_analytic_only'])}
                   if (experience.get('own_practical_selection') or {}).get('selected_public_destination_analytic_only') else {}),
                **({'particular_address_selection_analytic_only':particular_address_context}
                   if particular_address_context is not None else {}),
                **({'particular_address_receipts_analytic_only':particular_address_signs}
                   if particular_address_signs else {}),
                **({'particular_indirect_receipts_analytic_only':particular_indirect_signs}
                   if particular_indirect_signs else {}),
                **({'particular_address_receipt_location_analytic_only':experience['location']}
                   if particular_address_signs or particular_indirect_signs else {}),
                'event':objective_ref,'experience_ref':experience['ref'],
                **({'selected_shortfall_response_analytic_only':copy(experience['own_practical_selection']['selected_shortfall_response_analytic_only'])}
                    if (experience.get('own_practical_selection') or {}).get('selected_shortfall_response_analytic_only') else {}),
                'own_action':own,'purpose_status':own_selection['status'],
                'selected_project_ref':own_selection.get('project_id'),
                'practical_option_ref':(
                    actor_attempt.practical_selection.get('option_id')
                    if personally_done and actor_attempt is not None else None),
                'pre_world_operative_policy_witness_analytic_only':(
                    copy(actor_attempt.practical_selection.get('operative_selection_witness'))
                    if personally_done and actor_attempt is not None else None),
                'provisional_end_trial_ref_analytic_only':(
                    actor_attempt.practical_selection.get('possible_end_trial',{}).get('trial_id')
                    if personally_done and actor_attempt is not None else None),
                'anticipated_difference_analytic_only':(
                    copy(actor_attempt.practical_selection.get('anticipated_difference'))
                    if personally_done and actor_attempt is not None else None),
                **({'selected_particular_address_appraisals_analytic_only':copy(
                    experience['own_practical_selection']['selected_particular_address_appraisals_analytic_only'])}
                   if (experience.get('own_practical_selection') or {}).get('selected_particular_address_appraisals_analytic_only') else {}),
                **({'selected_particular_address_affects_analytic_only':copy(
                    experience['own_practical_selection']['selected_particular_address_affects_analytic_only'])}
                   if (experience.get('own_practical_selection') or {}).get('selected_particular_address_affects_analytic_only') else {}),
                'selected_project_refs':copy(own_selection.get(
                    'project_ids',([own_selection['project_id']]
                        if own_selection.get('project_id') else []))),
                **({'pre_event_adult_historical_recruitment_analytic_only': [
                    fid for fid in pre_event_psychodynamics[aid]['recruited_form_refs']
                    if actors[aid]['forms'].get(fid,{}).get('adult_historical_basis')]}
                   if personally_done and own_selection['status']=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
                   and any(f.get('adult_historical_basis') for f in actors[aid]['forms'].values()) else {}),
                **({'particular_interactivity_exercise_analytic_only':copy(experience['own_practical_selection']['interactivity_relation_analytic_only'])}
                   if ((experience.get('own_practical_selection') or {}).get('interactivity_relation_analytic_only') or {}).get('course_relation_kind')=='PARTICULAR_PERSON_USE_TIME' else {}),
                **({'material_cultural_relation_exercise':copy(experience['own_practical_selection']['interactivity_relation_analytic_only'])}
                   if ((experience.get('own_practical_selection') or {}).get('interactivity_relation_analytic_only') or {}).get('course_relation_kind')=='MATERIAL_CULTURAL_USE_TIME' else {}),
                **({'interactivity_deferral':copy(experience['own_practical_selection']['interactivity_deferral'])}
                   if (experience.get('own_practical_selection') or {}).get('interactivity_deferral') else {}),
                **({'undertaking_attention':copy(attention_receipt)} if attention_receipt else {}),
                **({'correspondence_attention':copy(correspondence_receipt)} if correspondence_receipt else {}),
                **({'selected_cross_object_attention_analytic_only':copy(
                        experience['own_practical_selection']['cross_object_attention_analytic_only'])}
                   if (experience.get('own_practical_selection') or {}).get(
                       'cross_object_attention_analytic_only') else {}),
                **({'focal_encounter':copy(focal_receipt)} if focal_receipt else {}),
                **({'directed_encounter':copy(directed_receipt)} if directed_receipt else {}),
                **({'received_enacted_food_power':power_receipt}
                   if (power_receipt:=received_enacted_food_power(
                       actors[aid],experience,world,summary,objective_ref)) else {}),
                **({'witnessed_directed_power':{'source_actor_ref':witness['source_actor_ref'],
                       'clock':experience['clock'],'location':experience['location'],
                       'cue_ref':witness['witnessed_cue_ref']}}
                   if (witness:=next((v for v in possible_witnessed_third_party_relation(
                       actors[aid],experience) if v['witnessed_act']=='IMPOSE'),None)) else {}),
                **({'selected_particular_care_affective_currents_analytic_only':copy(
                       experience['own_practical_selection']['particular_care_affective_currents_analytic_only'])}
                   if (experience.get('own_practical_selection') or {}).get('particular_care_affective_currents_analytic_only') else {}),
                **({'selected_particular_care_response_currents_analytic_only':copy(
                       experience['own_practical_selection']['particular_care_response_currents_analytic_only'])}
                   if (experience.get('own_practical_selection') or {}).get('particular_care_response_currents_analytic_only') else {}),
                **({'selected_care_contradictions_analytic_only':copy(
                       experience['own_practical_selection']['care_contradictions_analytic_only'])}
                   if (experience.get('own_practical_selection') or {}).get(
                       'care_contradictions_analytic_only') else {}),
                **({'notice_expectation':copy(experience['own_practical_selection']['notice_expectation'])}
                   if (experience.get('own_practical_selection') or {}).get('notice_expectation') else {}),
                **({'own_vocal_reception':own_vocal_reception(actors[aid],experience)}
                   if own_vocal_reception(actors[aid],experience) is not None else {}),
                **({'own_commons_receipt_analytic_only':commons_receipt}
                   if (commons_receipt:=own_commons_receipt(
                       actors[aid],experience,world,objective_ref)) else {}),
                **({'own_provisioning_receipt_analytic_only':receipt}
                   if (receipt:=own_provisioning_receipt(actors[aid],experience,world)) else {}),
                **({'performed_repair_technique_ref_analytic_only':
                    experience['performed_repair_technique_ref_analytic_only']}
                   if experience.get('performed_repair_technique_ref_analytic_only') else {}),
                **({'received_local_vocal_context':local_vocal}
                   if (local_vocal:=received_local_vocal_context(actors[aid],experience)) else {}),
                **({'witnessed_third_party_receipts':witnessed_receipts(actors[aid],experience)}
                   if witnessed_receipts(actors[aid],experience) else {}),
                'pre_event_affective_recruitment_analytic_only':copy(pre_event_psychodynamics[aid]['recruited_form_refs']),
                'lived_affect_signs_analytic_only':[{'ref':c['id'],'kind':c.get('kind'),'tags':copy(c.get('tags',[])),'source_actor':c.get('source_actor')} for c in personal_cues],
                'received_cue_refs':[c['id'] for c in personal_cues],
                'received_cue_tags':sorted({str(tag).lower()
                    for cue in personal_cues for tag in cue.get('tags',[])}),
                'not_a_counterfactual_comparison':True,
                'unencountered_alternatives':'UNKNOWN_NOT_OBSERVED',
                'grade':GRADE})
            from .modality_history import conserve_received_modalities, conserve_oriented_material_sound, conserve_oriented_material_surface
            conserve_received_modalities(actors[aid],experience,objective_ref,actors[aid]['evidence_paths'][-1])
            from .modality_history import conserve_received_lexical_articulations
            conserve_received_lexical_articulations(actors[aid],experience,objective_ref,actors[aid]['evidence_paths'][-1],world)
            conserve_oriented_material_sound(actors[aid],experience,objective_ref,actors[aid]['evidence_paths'][-1],world)
            conserve_oriented_material_surface(actors[aid],experience,objective_ref,actors[aid]['evidence_paths'][-1],world)
            # Actor-owned practical afterlife is separate from world objective
            # outcome. It can later be recruited, but is not motive fulfillment.
            register_lived_activity_attempt(actors[aid],experience,activity_effects.get(aid,[]))
            conserve_lived_episode(
                actors[aid],experience,objective_ref,
                bodily_before[aid],actors[aid]['body'],
                source_selection=(
                    actor_attempt.intention if personally_done and
                    actor_attempt is not None else None))
            possible_genetic_end=possible_contrast_end(
                actors[aid],experience,objective_ref,world=world)
            retain_performed_material_feeding(
                actors[aid],experience,objective_ref,world)
            routine_exercise=routine_exercise_receipt(actors[aid],experience,objective_ref)
            if routine_exercise:
                actors[aid]['evidence_paths'][-1]['routine_exercise_analytic_only']=routine_exercise
            conserve_sensed_material_nonperformance(
                actors[aid],experience,objective_ref)
            conserve_incomplete_work(actors[aid],experience,objective_ref)
            # A failed, actually attempted addressed call may revise the
            # historically learned expectation of this particular source.
            # It never proves why that Other did not respond, or retroactively
            # changes the care the child previously underwent.
            if personally_done and actor_attempt is not None:
                record_lived_co_regulation_response(
                    actors[aid],experience,
                    actor_attempt.practical_selection,objective_ref,
                    bodily_before=bodily_before[aid],
                    bodily_after=actors[aid]['body'])
            # A materially real CARE occurrence can enter the recipient's
            # own high-resolution history, but only when personally received
            # and accompanied by a real bodily difference. A normal day or
            # externally explained world archive cannot invent that history.
            actual_lived_care=conserve_lived_high_resolution_care(
                actors[aid],experience,objective_ref,
                bodily_before[aid],actors[aid]['body'])
            # Objective coactor contribution remains with the world, while
            # each person's actually accessible experience can establish a
            # contingent later *possibility of seeking assistance*.
            record_actor_participation(
                actors[aid],experience,resolved,objective_ref,
                body_before=bodily_before[aid],body_after=actors[aid]['body'])
            from .collective_interruption import conserve_interruption_sources
            conserve_interruption_sources(world,actors[aid],experience,objective_ref)
            from .prospective_course_statement import conserve_material_course_sources
            conserve_material_course_sources(world,actors[aid],experience,objective_ref)
            possible_joint_practice_genesis=possible_joint_practice(
                actors[aid],experience,objective_ref)
            if personally_done and actor_attempt is not None:
                conserve_costly_offered_care(
                    actors[aid],experience,objective_ref,actor_attempt,
                    summary,bodily_before[aid],actors[aid]['body'])
            resumed=received_resumed_care(actors[aid],experience,objective_ref,world,summary,bodily_before[aid])
            if resumed:
                actors[aid]['evidence_paths'][-1]['resumed_care_basis_analytic_only']=resumed
            possible_care_practice=candidate_care_commitment(
                actors[aid],experience,objective_ref)
            # A person can later seek to repeat an actually exercised
            # operation or attempt to practice a formerly joint activity.
            # The source-free rule does NOT confer independent technical
            # mastery or external access rights.
            retain_exercised_power(
                actors[aid],experience,objective_ref,
                world['positions'].get(aid,actors[aid]['location']))
            retain_personal_notice_exposure(actors[aid],experience,objective_ref)
            retain_personal_object_encounter(actors[aid],experience,objective_ref)
            # A public real speaker's demonstration can enter the listener's
            # own history even when the listener did not perform the SPEAK.
            # The sign and actual object must both be personally accessible;
            # no word, education, agreement or teaching intention is inferred.
            conserve_personally_heard_reference(
                actors[aid],experience,objective_ref,world)
            cultural_reference_candidates=possible_cultural_object_inquiry(
                actors[aid],experience,objective_ref)
            cultural_revision_candidates=possible_reference_revision(
                actors[aid],experience,objective_ref)
            conserve_reciprocated_vocal_turn(
                actors[aid],experience,objective_ref,world=world)
            vocal_development_candidates=possible_vocal_coordination(
                actors[aid],experience,objective_ref,world=world)
            # A model must not invent the child's remembered language or a
            # bodily benefit. Use actual material before/after body plus a
            # sign personally received to propose—not yet admit—one modest
            # nondeclarative orientation. This is not proof of why relief arose.
            history_genesis=proposals_from_bodily_history(
                actors[aid],experience,bodily_before[aid],actors[aid]['body'])
            functional_genesis=propose_actor_lived_correspondences(
                actors[aid],experience,objective_ref)
            material_meaning_proposals=possible_object_investments(
                actors[aid],experience)
            from .material_investments import possible_material_play_end_bases, material_affect_play_bases
            affect_play=[b for q in material_meaning_proposals for b in material_affect_play_bases(
                actors[aid],q['material_object_ref'],objective_ref,experience.get('ref'))]
            material_play_end_bases=possible_material_play_end_bases(actors[aid],experience,objective_ref)
            possible_incidental_goods=possible_unintended_goods(
                actors[aid],experience,
                (actor_attempt.practical_selection
                 if personally_done and actor_attempt is not None
                 else None),objective_ref)
            delayed_expectation_appraisals=source_qualified_appraisal_candidates(
                actors[aid],experience,objective_ref)
            care_genesis=possible_acquired_regulation(
                actors[aid],experience,objective_ref)
            plural_care_genesis=plural_acquisition_candidate(
                actors[aid],experience,objective_ref)
            from .ordinary_life import (qualify_regulation_genesis_sources,
                require_regulation_admission_sources,projected_regulation_orientations)
            care_genesis,plural_care_genesis=qualify_regulation_genesis_sources(
                world,actors[aid],care_genesis,plural_care_genesis)
            care_view={**actors[aid],
                "co_regulation_orientations":projected_regulation_orientations(world,actors[aid])}
            renewed_relational_possibility=sourcequalified_reopening(
                care_view,experience,objective_ref)
            care_revision=possible_revision_after_nonresponse(
                care_view,experience,objective_ref)
            institutional_learning=possible_institutional_learning(
                actors[aid],experience,objective_ref)
            # Two *distinct* actor-lived material-public practices may give
            # a model a possible contrast, never a mandatory lesson about
            # the legitimacy of an institution, worker or authority figure.
            institutional_differences=possible_lived_institutional_differences(
                actors[aid],experience,objective_ref)
            # A later personally attempted WORK event can now give a model
            # access to a qualified recurring history of this actor's own
            # material activity. The model may propose no organization at all.
            # Future pre-cue recruitment belongs to the existing R19 owner.
            recurrent_work=possible_recurrent_work_orientation(
                actors[aid],experience,objective_ref)
            # R28 MULCH: the actor's OWN repeated bodily courses can now
            # qualify a directional historical orientation before a model
            # proposes its meaning. Neither a felt cost nor relief proves
            # action causation; a single episode or mixed history gives NONE.
            # This proposal feeds EXISTING R19 acquisition and pre-cue routing.
            lived_directional_orientation=possible_lived_directional_orientation(
                actors[aid],experience,objective_ref)
            # Disabled LLM proposals may truthfully produce no change.
            selected=asdict(compose(materialize(actors[aid],world),access))
            post_event_psychodynamics[aid]={
                'readset':copy(selected['readset']),
                'currents':copy(selected['currents']),
                'inhibited_refs':copy(selected['inhibited']),
                'antagonisms':copy(selected['antagonisms']),
                'grade':GRADE,'not_a_public_tip':True,
            }
            # The optional selected private-language operation reuses the one
            # existing expression dispatch. It runs only after the actual
            # interval, body/experience and native composition are established,
            # and before the developmental owner receives its possible product.
            def realize_private_language(memories):
                nonlocal private_expression_consumed
                if aid!=actor_id or private_expression_consumed or lexical_expression is not None:
                    raise ValueError('PRIVATE_SELF_LANGUAGE_EXPRESSION_CONFLICT')
                packet=retrospective_expression_packet(aid,experience)
                packet['expression_phase']='PRIVATE_SELF_LANGUAGE_AFTER_SETTLEMENT'
                packet['actor_accessible']['selected_remembered_contents']=copy(memories)
                packet['restriction']='PRIVATE_FALLIBLE_SELF_LANGUAGE_ONLY_NO_WORLD_ACT_OR_ANALYST_KNOWLEDGE'
                private_expression_consumed=True
                reply=self.semantic.proposal('expression',packet)
                if (reply.get('task')!='expression' or 'private_self_language' not in reply
                        or set(reply)-{'task','private_self_language','semantic_grade'}):
                    raise ValueError('PRIVATE_SELF_LANGUAGE_INVALID_RESPONSE')
                return reply['private_self_language']
            private_rehearsal=(perform_private_rehearsal(actors[aid],experience,objective_ref,
                actor_attempt.practical_selection,bodily_before[aid],
                realize=realize_private_language)
                if personally_done and actor_attempt is not None else None)
            from .historical_formation import possible_reconstitutive_relation_revisions
            relation_revisions=possible_reconstitutive_relation_revisions(actors[aid],experience,objective_ref,selected,private_rehearsal)
            from .historical_vocal_livelihood import world_material_cultural_revision_standing
            from .historical_work_care import issue_world_work_care_reopening_offer
            world_revisions=[]
            for offer in relation_revisions:
                links=[link for link in actors[aid].get('links',[]) if link.get('id')==offer['basis']['relation_ref']]
                if len(links)!=1 or not world_material_cultural_revision_standing(world,actors[aid],links[0],offer['basis']):continue
                qualified=issue_world_work_care_reopening_offer(world,actors[aid],links[0],offer)
                if qualified:world_revisions.append(qualified)
            relation_revisions=world_revisions
            from .expectation_afterlife import possible_lived_affects
            # Preserve the actual pre-action solicitation even when the selected focal sign
            # expires during the objective turn; the experience still needs its own receipt.
            affective_selection={'recruited':[actors[aid]['forms'][fid] for fid in sorted(set(pre_event_psychodynamics[aid]['recruited_form_refs'])) if fid in actors[aid]['forms']]}
            from .household_reproduction import current_selected_cargo_affect_sources,qualified_household_cargo_course_refs
            cargo_affect_sources=current_selected_cargo_affect_sources(world,actors[aid],experience,objective_ref)
            from .collective_interruption import qualified_interruption_refs
            from .prospective_course_statement import qualified_material_course_refs
            from .historical_received_care_affect import qualified_own_care_response_refs,world_own_care_response_standing
            affect_view={**care_view,'qualified_own_care_response_refs':qualified_own_care_response_refs(world,actors[aid]),
                         'qualified_collective_interruption_refs':qualified_interruption_refs(world,actors[aid]),
                         'qualified_material_course_refs':qualified_material_course_refs(world,actors[aid]),
                         'qualified_household_cargo_course_refs':qualified_household_cargo_course_refs(world,actors[aid])}
            lived_affects=possible_lived_affects(affect_view,experience,objective_ref,affective_selection,private_rehearsal,
                                                household_courses=cargo_affect_sources)
            lived_affects=[b for b in lived_affects if b.get('source_kind')!='OWN_PARTICULAR_CARE_RESPONSE' or world_own_care_response_standing(world,actors[aid],b)]
            from .reflective_regulation import possible_received_event_memories
            from .relational_metabolism import possible_affective_motifs, possible_coactivation_motifs, possible_coactivation_revisions, possible_coenactment_associations
            coactivation_motifs=possible_coactivation_motifs(actors[aid],experience,objective_ref)
            affective_motifs=possible_affective_motifs(actors[aid],experience,objective_ref,affective_selection,private_rehearsal)
            from .ordinary_course_formation import possible_ordinary_course_end_bases,possible_ordinary_course_takeups
            course_end_bases=possible_ordinary_course_end_bases(world,actors[aid],experience,objective_ref)
            course_takeups=possible_ordinary_course_takeups(world,actors[aid],experience,objective_ref)
            from .historical_vocal_livelihood import possible_vocal_livelihood_sources,world_vocal_livelihood_standing,require_vocal_livelihood_ancestry,possible_vocal_reproduction_sources,world_vocal_reproduction_standing,MATERIAL_CULTURAL_INTERACTIVITY,world_material_cultural_interactivity_standing,possible_material_cultural_reconstitutions,world_material_cultural_reconstitution_standing
            vocal_livelihood=[b for b in possible_vocal_livelihood_sources(actors[aid],experience,objective_ref)
                              if world_vocal_livelihood_standing(world,actors[aid],b)]
            vocal_reproduction=[b for b in possible_vocal_reproduction_sources(actors[aid],experience,objective_ref)
                                if world_vocal_reproduction_standing(world,actors[aid],b)]
            interactivity_relations=[b for b in possible_interactivity_relations(actors[aid],experience,objective_ref)
                                    if b.get('course_relation_kind')!=MATERIAL_CULTURAL_INTERACTIVITY or world_material_cultural_interactivity_standing(world,actors[aid],b)]
            material_cultural_interactivity=[b for b in interactivity_relations if b.get('course_relation_kind')==MATERIAL_CULTURAL_INTERACTIVITY]
            material_reconstitutions=[b for b in possible_material_cultural_reconstitutions(actors[aid],experience,objective_ref)
                                     if world_material_cultural_reconstitution_standing(world,actors[aid],b)]
            method_view=statement_method_world_view(world,actors[aid])
            from .household_reproduction import possible_household_purchase_reorganization_formations
            household_reorganizations=possible_household_purchase_reorganization_formations(world,actors[aid],experience,objective_ref)
            from .household_reproduction import possible_procurement_formed_inquiry_formations
            procurement_inquiries=possible_procurement_formed_inquiry_formations(world,actors[aid],experience,objective_ref)
            from .practical_inquiry import possible_public_destination_arrival_formations
            arrival_formations=possible_public_destination_arrival_formations(world,actors[aid],experience,objective_ref)
            from .material_provisioning import possible_stock_input_change_formations
            stock_input_changes=possible_stock_input_change_formations(world,actors[aid],experience,objective_ref)
            from .practical_inquiry import possible_stock_result_contextual_formations
            stock_result_formations=possible_stock_result_contextual_formations(world,actors[aid],experience,objective_ref)
            from .standing_earned import possible_shortfall_meanings
            shortfall_meanings=possible_shortfall_meanings(world,actors[aid],experience,objective_ref)
            from .historical_formation import contextual_meaning_issuers
            contextual_meanings=contextual_meaning_issuers({
                'historically_possible_exercised_shortfall_meanings':shortfall_meanings,
                'historically_possible_household_purchase_reorganizations':household_reorganizations,
                'historically_possible_procurement_formed_inquiries':procurement_inquiries,
                'historically_possible_public_destination_arrivals':arrival_formations,
                'historically_possible_stock_input_changes':stock_input_changes,
                'historically_possible_stock_circulation_results':stock_result_formations})
            from .slow_recurrence import situated_recurrence_context,recurrent_formation_sources
            recurrence_context=situated_recurrence_context(actors[aid],experience,objective_ref)
            recurrent_formations=recurrent_formation_sources(actors[aid],objective_ref,experience['ref'],
                                                               hypotheses=recurrence_context) if recurrence_context else []
            from .historical_formation import possible_compared_formed_exercises,world_qualified_formation_view
            compared_exercises=[]
            if private_rehearsal and private_rehearsal.get('comparison_sources'):
                from .historical_formation import enrich_compared_formed_exercises
                comparison_view=world_qualified_formation_view(world,actors[aid])
                compared_exercises=enrich_compared_formed_exercises(comparison_view,
                    possible_compared_formed_exercises(comparison_view,experience,objective_ref,private_rehearsal))
            development_packet={'actor':{'id':aid,'role':actors[aid]['role'],
                'body':copy(actors[aid]['body']),'location':actors[aid]['location']},
                'clock':world['clock'],'experience':experience,
                'selected_constitution':selected,
                **({'historically_possible_reconstitutive_relation_revisions':copy(relation_revisions)} if relation_revisions else {}),
                'actor_forms':copy(actors[aid]['forms']),
                'historically_possible_lived_affects':copy(lived_affects),
                **({'historically_possible_exercised_shortfall_meanings':shortfall_meanings} if shortfall_meanings else {}),
                **({'historically_possible_procurement_formed_inquiries':procurement_inquiries} if procurement_inquiries else {}),
                **({'historically_possible_public_destination_arrivals':arrival_formations} if arrival_formations else {}),
                **({'historically_possible_stock_input_changes':stock_input_changes} if stock_input_changes else {}),
                **({'historically_possible_stock_circulation_results':stock_result_formations} if stock_result_formations else {}),
                **({'historically_possible_household_purchase_reorganizations':household_reorganizations}
                   if household_reorganizations else {}),
                **({'historically_possible_material_cultural_reconstitutions':copy(material_reconstitutions)} if material_reconstitutions else {}),
                **({'historically_possible_vocal_livelihood_sources':copy(vocal_livelihood)} if vocal_livelihood else {}),
                **({'historically_possible_vocal_reproduction_sources':copy(vocal_reproduction)} if vocal_reproduction else {}),
                **({'historically_possible_ordinary_course_ends':copy(course_end_bases)} if course_end_bases else {}),
                **({'historically_possible_ordinary_course_takeups':copy(course_takeups)} if course_takeups else {}),
                'historically_possible_affective_motifs':copy(affective_motifs),
                **({'historically_possible_coactivation_motifs':coactivation_motifs} if coactivation_motifs else {}),
                **({'historically_possible_coenactment_associations':associations}
                   if (associations:=possible_coenactment_associations(actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_coactivation_revisions':revisions} if (revisions:=possible_coactivation_revisions(actors[aid],experience,objective_ref)) else {}),
                'actual_private_rehearsal_analyst_only':copy(private_rehearsal),
                **({'historically_possible_received_event_memories':received_memories}
                   if (received_memories:=possible_received_event_memories(actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_private_product_memory':{'kind':'MEMORY','private_product_ref':private_rehearsal['id'],'content':private_rehearsal['imagined_content']}}
                   if private_rehearsal and private_rehearsal.get('comparison_sources') else {}),
                **({'historically_possible_retrospective_orientation_revisions':copy(retrospective)}
                   if (retrospective:=possible_retrospective_orientation_revisions(
                       actors[aid],experience,objective_ref)) else {}),
                'actual_undertaking_attention_analyst_only':copy(attention_receipt),
                **({'historically_possible_focal_encounter_memory': {
                        'kind':'MEMORY','focal_encounter_ref':focal_receipt['attention_id'],
                        'content_requires_actor_local_semantic_proposal':True}}
                   if focal_receipt else {}),
                **({'actual_correspondence_attention_analyst_only':copy(correspondence_receipt)} if correspondence_receipt else {}),
                **({'historically_possible_memory_access_decreases':memory_access_candidates}
                   if (memory_access_candidates:=possible_practice_memory_access_decrease(
                       actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_memory_reaccess': memory_reaccess}
                   if (memory_reaccess:=possible_memory_reaccess(actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_changed_formed_encounters':changed_encounters}
                    if (changed_encounters:=possible_changed_formed_encounters(actors[aid],experience,objective_ref)) else {}),
                **({'historically_exercised_cultural_inquiry_sources':cultural_sources}
                    if (cultural_sources:=possible_exercised_cultural_inquiry_sources(actors[aid],experience,objective_ref)) else {}),
                **({'historically_exercised_coregulation_sources':coregulation_sources}
                    if (coregulation_sources:=possible_exercised_coregulation_sources(care_view,experience,objective_ref)) else {}),
                **({'historically_exercised_affect_sources':affect_sources}
                    if (affect_sources:=possible_exercised_affect_sources(actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_coenactment_formations':joint_sources}
                    if (joint_sources:=possible_coenactment_formations(actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_aggregate_practice_formations':aggregate_sources}
                    if (aggregate_sources:=issue_world_backed_aggregate_practice_formations(world,actors[aid],experience,objective_ref)) else {}),
                **({'historically_exercised_material_concern_sources':material_concern_sources}
                    if (material_concern_sources:=possible_exercised_material_concern_sources(actors[aid],experience,objective_ref)) else {}),
                **({'historically_exercised_formation_sources':formation_sources}
                    if (formation_sources:=world_qualified_exercised_formation_sources(world,actors[aid],experience,objective_ref)) else {}),
                **({'historically_exercised_regulatory_method_sources':method_sources}
                    if (method_sources:=possible_exercised_method_sources(method_view,experience,objective_ref)) else {}),
                **({'historically_qualified_symbolic_means_sources':symbolic_sources}
                    if (symbolic_sources:=symbolic_formation_sources(actors[aid],experience,objective_ref)) else {}),
                'historically_possible_repair_techniques':copy(
                    possible_repair_technique(actors[aid],experience,objective_ref)),
                'actor_historical_orientations_analyst_only':copy(
                    actors[aid].get('historical_orientations',[])),
                'actor_self_model_analyst_only':copy(
                    actors[aid].get('self_model',{})),
                **({'historically_possible_self_affect_mediations':copy(self_affect_mediations)}
                   if (self_affect_mediations:=possible_self_affect_mediations(actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_cross_context_self_organizations':copy(cross_context_self)}
                   if (cross_context_self:=possible_cross_context_self_organizations(actors[aid],experience,objective_ref)) else {}),
                # Untried possible ends are actor-history hypotheses, not
                # automatically functioning motives or public self-knowledge.
                'actor_possible_ends':copy(actors[aid].get('possible_ends',[])),
                'historically_possible_genetic_ends':copy(possible_genetic_end),
                'historically_possible_productive_vocal_takeups':copy(
                    possible_productive_vocal_takeups(actors[aid],experience,objective_ref,world=world)),
                'historically_possible_dependency_takeups':copy(
                    possible_dependency_project_takeups(actors[aid],experience,objective_ref)),
                **({'historically_possible_lexical_project_revaluations':copy(lexical_revaluations)}
                   if (lexical_revaluations:=possible_lexical_project_revaluations(
                       actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_commons_provisioning_reorganizations':copy(commons_provisioning)}
                   if (commons_provisioning:=possible_commons_provisioning_reorganizations(
                       actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_provisioning_reorganizations':copy(provisioning)}
                   if (provisioning:=possible_provisioning_reorganizations(
                       actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_recurrent_routines':routine_candidates}
                   if (routine_candidates:=possible_recurrent_routines(
                       actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_regulatory_methods':regulatory_methods}
                   if (regulatory_methods:=possible_regulatory_methods(method_view,experience,objective_ref)) else {}),
                **({'historically_possible_routine_revisions':routine_revisions}
                   if (routine_revisions:=possible_routine_revisions(
                       method_view,experience,objective_ref,world=world)) else {}),
                **({'historically_possible_work_care_concerns':work_care_concerns}
                   if (work_care_concerns:=possible_work_care_concerns(actors[aid],experience,objective_ref,world=world)) else {}),
                **({'historically_possible_recurrent_work_care_concerns':recurrent_work_care}
                   if (recurrent_work_care:=possible_recurrent_work_care_concerns(actors[aid],experience,objective_ref,world=world)) else {}),
                **({'historically_possible_cross_setting_concerns':cross_setting_concerns}
                   if (cross_setting_concerns:=possible_cross_setting_concerns(actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_ordinary_context_transfers':copy(transfers)}
                   if (transfers:=possible_ordinary_context_transfers(
                       actors[aid],experience,objective_ref,world=world)) else {}),
                'historically_possible_productive_witness_reorganizations':copy(
                    possible_productive_witness_reorganizations(actors[aid],experience,objective_ref)),
                'historically_possible_dependency_project_reorganizations':copy(
                    possible_dependency_project_reorganizations(actors[aid],experience,objective_ref)),
                'historically_possible_dependency_means_revisions':copy(
                    possible_dependency_means_revisions(actors[aid],experience,objective_ref)),
                'historically_possible_dependency_ambivalence':copy(
                    possible_dependency_ambivalence(actors[aid],experience,objective_ref)),
                'historically_possible_joint_practices':copy(
                    possible_joint_practice_genesis),
                'historically_possible_care_practices':copy(
                    possible_care_practice),
                **({'historically_possible_care_practice_revisions':copy(care_revisions)}
                   if (care_revisions:=possible_all_care_practice_revisions(
                       actors[aid],experience,objective_ref)) else {}),
                'historically_possible_cultural_references':copy(
                    cultural_reference_candidates),
                'historically_possible_cultural_revisions':copy(
                    cultural_revision_candidates),
                'historically_possible_social_vocal_development':copy(
                    vocal_development_candidates),
                'actor_personally_practiced_vocal_turns_analyst_only':copy(
                    actors[aid].get('vocal_turn_experiences',[])[-12:]),
                'actor_personally_heard_cultural_demonstrations_analyst_only':copy(
                    actors[aid].get('cultural_demonstrations',[])[-16:]),
                'actor_acquired_cultural_references_analyst_only':copy(
                    actors[aid].get('cultural_reference_practices',[])[-16:]),
                'recent_personally_lived_genesis_witnesses_analyst_only':copy(
                    actors[aid].get('lived_genesis_episodes',[])[-8:]),
                'actor_expectations_analyst_only':copy(actors[aid].get('expectations',[])),
                'historically_proposed_preproject':copy(history_genesis),
                'historically_proposed_functional':copy(functional_genesis),
                'historically_possible_functional_revisions':copy(
                    possible_functional_revisions(actors[aid],experience,objective_ref)),
                **({'historically_possible_open_material_revisions':material_revisions}
                   if (material_revisions:=possible_open_material_revisions(actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_open_material_meanings':open_material_meanings}
                   if (open_material_meanings:=possible_open_material_meanings(actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_reciprocal_material_meanings':reciprocal_meanings}
                   if (reciprocal_meanings:=possible_reciprocal_material_meanings(actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_own_product_reencounters':product_reencounters}
                   if (product_reencounters:=possible_own_product_reencounters(actors[aid],experience,objective_ref)) else {}),
                'historically_possible_material_meanings':copy(
                    material_meaning_proposals),
                **({'historically_possible_affect_play_meanings':copy(affect_play)} if affect_play else {}),
                **({'historically_possible_material_play_ends':copy(material_play_end_bases)}
                   if material_play_end_bases else {}),
                'historically_possible_incidental_goods':copy(
                    possible_incidental_goods),
                **({'historically_possible_cross_object_significance':copy(cross_object)}
                   if (cross_object:=possible_cross_object_significance(
                       actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_independent_directions':directions}
                   if (directions:=world_qualified_independent_directions(world,actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_source_product_takeups':product_takeups}
                   if (product_takeups:=possible_product_takeups(actors[aid],experience,objective_ref)) else {}),
                'historically_possible_incidental_takeup':[
                    q for end in actors[aid].get('possible_ends',[])
                    if end.get('status')=='POSSIBLE_NOT_ACQUIRED_MOTIVE'
                    and ((end.get('incidental_object_end_basis') or {}).get('relation_kind')!=RELIEF_KIND
                         or world_relief_direction_standing(world,actors[aid],end['incidental_object_end_basis']))
                    for q in [qualify_incidental_object_takeup(
                        actors[aid],experience,objective_ref,end)] if q is not None],
                'historically_possible_delayed_appraisals':copy(
                    delayed_expectation_appraisals),
                'historically_possible_expressive_practices':copy(
                    possible_expressive_practices(actors[aid],experience,objective_ref)),
                'historically_possible_interactivity_relations':copy(interactivity_relations),
                'historically_possible_activity_affects':copy(
                    possible_activity_affects(actors[aid],experience,objective_ref)),
                **({'historically_possible_course_affect_revisions':copy(course_affect_revisions)}
                   if (course_affect_revisions:=possible_course_affect_revisions(actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_self_expression_affects':copy(self_affects)}
                   if (self_affects:=possible_self_expression_affects(
                       actors[aid],experience,objective_ref)) else {}),
                'historically_possible_co_regulation':copy(care_genesis),
                'historically_possible_plural_care':copy(plural_care_genesis),
                'historically_possible_reopened_care':copy(
                    renewed_relational_possibility),
                'actual_lived_high_resolution_care_ref':(
                    actual_lived_care['id'] if actual_lived_care else None),
                'historically_possible_co_regulation_revision':copy(
                    care_revision),
                'historically_possible_notice_expectations':copy(
                    possible_notice_expectations(actors[aid],experience,objective_ref)),
                'historically_possible_notice_revisions':copy(
                    possible_notice_revisions(actors[aid],experience,objective_ref)),
                **({'historically_possible_collective_formations':collective_formations}
                   if (collective_formations:=possible_collective_formation(actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_autonomy_formations':autonomy_formations}
                   if (autonomy_formations:=possible_autonomy_formation(actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_recovery_formations':recovery_formations}
                   if (recovery_formations:=possible_recovery_formation(actors[aid],experience,objective_ref)) else {}),
                'historically_possible_public_procedure_learning':copy(
                    institutional_learning),
                'historically_possible_institutional_relational_differences':copy(
                    institutional_differences),
                # A third person's actually witnessed treatment of another
                # may challenge this actor's inherited loyalty/identification.
                # This is an actor-local, optional semantic occasion, never
                # direct access to anyone else's private psyche.
                'historically_possible_witnessed_third_party_relations':copy(
                    possible_witnessed_third_party_relation(
                        actors[aid],experience)),
                'historically_possible_recurrent_livelihood_orientation':copy(
                    recurrent_work),
                **({'historically_possible_relief_reconstitution':copy(relief_changes)}
                   if (relief_changes:=possible_relief_reconstitution(
                       actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_received_course_anticipations':copy(received_courses)}
                   if (received_courses:=possible_received_course_anticipations(world,actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_related_self_reconstitutions':copy(related_self)}
                   if (related_self:=possible_related_self_reconstitutions(actors[aid],experience,objective_ref,relief_changes)) else {}),
                'historically_possible_lived_directional_orientation':copy(
                    lived_directional_orientation),
                'historically_possible_counterhistory_release':copy(
                    possible_counterhistory_release(actors[aid],experience,objective_ref)),
                'historically_possible_monitoring_changes':copy(
                    possible_monitoring_changes(actors[aid],experience,objective_ref)),
                **({'historically_possible_care_authority_revaluations':care_relation_revisions}
                   if (care_relation_revisions:=possible_care_authority_revaluations(
                       actors[aid],experience,objective_ref)) else {}),
                **({'historically_possible_care_authority_lifecycle_reorganizations':care_lifecycle}
                   if (care_lifecycle:=possible_care_authority_lifecycle_reorganizations(
                       actors[aid],experience,objective_ref)) else {}),
                'historically_possible_lived_cross_context_revaluations':copy(
                    possible_lived_cross_context_revaluations(
                        actors[aid],experience,objective_ref)),
                'bodily_before_actor_analyst_only':copy(bodily_before[aid]),
                'selected_purpose_analytic_only':copy(own_selection),
                'evidence_path':copy(actors[aid].get('evidence_paths',[])[-1]),
                # The analytic model may reason from the actual *computed*
                # preceding psychic organization. The simulated actor neither
                # observes this full packet nor has to possess its vocabulary.
                # A candidate remains fictional until actor-owned typed admit.
                'historical_psychodynamic_context':{
                    'before_objective_transition':copy(pre_event_psychodynamics.get(aid,{})),
                    'after_world_before_formation':copy(post_event_psychodynamics.get(aid,{})),
                    'analyst_only_not_actor_self_knowledge':True,
                    'reconstruct_from_admitted_current_not_a_recovered_memory':True,
                    'objective_event_ref':objective_ref},
                'grade':'SOURCEFREE_DEVELOPMENTAL_HYPOTHESIS'}
            from .recurrence_context import attach_recurrence_context
            from .historical_formation import (without_apprehension_projections,attach_apprehension_projections,
                attach_comparison_formation_offers,require_issued_compared_formed_exercises)
            if formation_sources:
                development_packet['historically_exercised_formation_sources']=without_apprehension_projections(formation_sources)
            development_packet=attach_recurrence_context(development_packet,recurrence_context)
            # An offer must travel with its actual analytic recurrence
            # source, not a digest divorced from the semantic constructor.
            if recurrent_formations and development_packet.get('historical_psychodynamic_context',{}).get('qualified_local_recurrence_hypotheses')==recurrence_context:
                from .types import canonical
                enriched={**development_packet,'historically_possible_recurrent_formations':recurrent_formations}
                if len(canonical(enriched).encode('utf-8'))<=128000:development_packet=enriched
            issued_recurrent_formations=development_packet.get('historically_possible_recurrent_formations',[])
            from .slow_recurrence import possible_symbolic_recognitions,attach_exact_symbolic_offers
            recognition=possible_symbolic_recognitions(actors[aid],experience,objective_ref)
            development_packet=attach_exact_symbolic_offers(development_packet,'historically_possible_symbolic_recognitions',recognition)
            issued_symbolic_recognitions=development_packet.get('historically_possible_symbolic_recognitions',[])
            from .slow_recurrence import possible_symbolic_participations
            symbolic_participations=possible_symbolic_participations(actors[aid],experience,objective_ref)
            development_packet=attach_exact_symbolic_offers(development_packet,'historically_possible_symbolic_participations',symbolic_participations)
            issued_symbolic_participations=development_packet.get('historically_possible_symbolic_participations',[])
            issued_work_care_obstructions=issue_world_work_care_obstructions(world,actors[aid],experience,objective_ref)
            if issued_work_care_obstructions:
                from .types import canonical
                enriched={**development_packet,'historically_possible_work_care_obstructions':work_care_obstruction_offers(issued_work_care_obstructions)}
                if len(canonical(enriched).encode('utf-8'))<=128000:development_packet=enriched
                else:issued_work_care_obstructions=[]
            from .historical_received_care_affect import issue_world_care_explorations,care_exploration_offers
            issued_care_explorations=issue_world_care_explorations(world,actors[aid],experience,objective_ref)
            if issued_care_explorations:
                from .types import canonical
                enriched={**development_packet,'historically_possible_care_explorations':care_exploration_offers(issued_care_explorations)}
                if len(canonical(enriched).encode('utf-8'))<=128000:development_packet=enriched
                else:issued_care_explorations=[]
            from .historical_received_care_affect import issue_world_plural_care_configurations,plural_care_configuration_offers
            issued_plural_care_configurations=issue_world_plural_care_configurations(world,actors[aid],experience,objective_ref)
            if issued_plural_care_configurations:
                from .types import canonical
                enriched={**development_packet,'historically_possible_plural_care_configurations':plural_care_configuration_offers(issued_plural_care_configurations)}
                if len(canonical(enriched).encode('utf-8'))<=128000:
                    development_packet=enriched
                    issued_care_explorations+=issued_plural_care_configurations
            from .historical_formation import (exercised_private_integration_sources,require_issued_private_integration,
                enrich_private_integration_comparison_sources)
            private_integration=exercised_private_integration_sources(actors[aid],objective_ref,experience['ref'])
            if private_integration:
                private_integration=enrich_private_integration_comparison_sources(
                    world_qualified_formation_view(world,actors[aid]),private_integration)
            development_packet=attach_comparison_formation_offers(
                development_packet,compared_exercises,private_integration)
            if formation_sources:
                development_packet=attach_apprehension_projections(development_packet,formation_sources)
            recurrent_ids={q['id'] for q in development_packet.get('historically_possible_recurrent_work_care_concerns',[])}
            issued_recurrent_work_care=[b for b in issue_world_recurrent_work_care(world,actors[aid],experience,objective_ref)
                                       if b['id'] in recurrent_ids] if recurrent_ids else []
            work_care_ids={q['id'] for q in development_packet.get('historically_possible_work_care_concerns',[])}
            issued_remunerated_work_care=[b for b in issue_world_remunerated_work_care(world,actors[aid],experience,objective_ref)
                                         if b['id'] in work_care_ids] if work_care_ids else []
            proposal=self.semantic.proposal('development',development_packet)
            developmental_candidates=copy(proposal['candidates'])
            require_issued_compared_formed_exercises(developmental_candidates,development_packet)
            require_issued_private_integration(developmental_candidates,development_packet.get('historically_exercised_private_integration_sources',[]))
            require_regulation_admission_sources(world,actors[aid],developmental_candidates)
            require_vocal_livelihood_ancestry(world,actors[aid],developmental_candidates)
            require_world_qualified_formation_ancestry(world,actors[aid],developmental_candidates)
            issued_trial=None
            if personally_done and actor_attempt is not None:
                issued_trial=actor_attempt.practical_selection.get('possible_end_trial')
                if issued_trial:
                    # A trial's historical fact is not optional model narration.
                    # The same existing developmental owner records the actual
                    # attempt without claiming motive satisfaction or knowledge.
                    developmental_candidates.insert(0,{
                        'kind':'RECORD_POSSIBLE_END_TRIAL',
                        'trial':copy(issued_trial),
                    })
            require_world_direction_candidates(world,actors[aid],developmental_candidates,
                development_packet.get('historically_possible_independent_directions',[]),issued_trial)
            developmental[aid]=admit(actors[aid],experience,objective_ref,
                                    developmental_candidates,
                                    vocal_world=world,issued_remunerated_work_care=issued_remunerated_work_care,issued_trial=issued_trial,issued_relation_revisions=relation_revisions,issued_lived_affects=lived_affects,issued_course_affect_revisions=course_affect_revisions,issued_related_self=related_self,issued_received_courses=received_courses,issued_affective_motifs=affective_motifs,issued_aggregate_practice_sources=aggregate_sources,issued_ordinary_course_end_bases=course_end_bases,issued_ordinary_course_takeups=course_takeups,issued_co_regulation=care_genesis,issued_plural_care=plural_care_genesis,issued_reopened_care=renewed_relational_possibility,issued_co_regulation_revision=care_revision,issued_exercised_coregulation_sources=coregulation_sources,issued_vocal_livelihood_sources=vocal_livelihood,issued_vocal_reproduction_sources=vocal_reproduction,issued_material_cultural_interactivity=material_cultural_interactivity,issued_material_cultural_reconstitutions=material_reconstitutions,issued_contextual_meanings=contextual_meanings,**({'issued_recurrent_formations':issued_recurrent_formations} if issued_recurrent_formations else {}),**({'issued_symbolic_recognitions':issued_symbolic_recognitions} if issued_symbolic_recognitions else {}),**({'issued_symbolic_participations':issued_symbolic_participations} if issued_symbolic_participations else {}),**({'issued_recurrent_work_care':issued_recurrent_work_care} if issued_recurrent_work_care else {}),**({'issued_work_care_obstructions':issued_work_care_obstructions} if issued_work_care_obstructions else {}),**({'issued_care_explorations':issued_care_explorations} if issued_care_explorations else {}),**statement_method_issuers(regulatory_methods,routine_revisions,method_sources))
            for report in developmental[aid]:
                if report.get('kind')=='ACQUIRE_RECURRENT_ROUTINE':
                    report['source_ref']=register_admitted_routine(world,actors[aid],report,objective_ref)
                elif report.get('kind')=='REVISE_RECURRENT_ROUTINE':
                    report['source_ref']=register_routine_revision(world,actors[aid],report,objective_ref)
        observed=subjective.get(actor_id,{})
        # Analyst-only causal witnesses must remain in the audit ledger, not
        # become the person's explanation of their own action. Only the
        # access-qualified receipt supplies the retrospective tip surface.
        expression=({'surface':None} if private_expression_consumed else
            lexical_expression if lexical_expression is not None else
            self.semantic.proposal('expression',retrospective_expression_packet(
                actor_id,observed)))
        payload={'attempt':principal.document(),'actor_selection_grade':principal.intention,
                 'external_research_plan_context':copy(research_plan_context),
                 'external_plan_is_not_actor_chosen_undertaking':True,
                 'coactor_attempt':partner.document() if partner else None,
                 'coactor_selection_grade':partner.intention if partner else None,
                 'coactor_policy_receipt':coactor_policy_receipt,
                 'objective_ref':objective_ref,'actual':summary,
                 'developmental_effects':developmental,'activity_effects':activity_effects,
                 'subjective_experience_refs':{aid:e['ref'] for aid,e in subjective.items()},
                 # Canonical research ledger retains each *separately keyed*
                 # access-qualified lived receipt. Do not send this audit-only
                 # material to the public expression service or other actor.
                 # Objective occurrence, actor experience, acquired afterlife
                 # are distinct and can now be independently reconstructed.
                 'private_actor_experience_receipts':copy(subjective),
                 'private_pre_event_psychodynamics':copy(pre_event_psychodynamics),
                 'private_post_event_psychodynamics':copy(post_event_psychodynamics),
                 'relational_dynamics_are_admitted_read_projections_not_actor_claims':True,
                 'model_service_grade':getattr(
                     getattr(self.semantic,'provider',self.semantic),
                     'grade','UNSPECIFIED_SEMANTIC_ADAPTER_NO_PROVEN_GRADE'),
                 'sourcefree':True}
        committed=self.ledger.commit(self.world_id,wv,world,actors,actor_versions,
                                     'ACTOR_LIFE_TRANSITION',actor_id,payload)
        # Expression is not granted the private formation records.
        return {'receipt':committed['id'],'clock':world['clock'],'actor':actor_id,
            'attempt':principal.action,'selection_grade':principal.intention,
            'coactor':partner.action if partner else None,'status':resolved['status'],
            **({'ensemble_occurrence_ref':summary['ensemble_occurrence_ref'],
                'ensemble_contributions':copy(summary['ensemble_contributions'])}
               if summary.get('ensemble_occurrence_ref') else {}),
            'objective_outcome':resolved['objective_description'],
            # An opted-in utterance (even if blocked) is never an untyped
            # visual tip; only the actual finite acoustic projection applies.
            'public_tip':None if speech_intent is not None else expression.get('surface'),
            'developmental_effect_count':{aid:len(e) for aid,e in developmental.items()},
            'grade':GRADE}

    def continue_without_user(self,beats=1,*,interval_origin=None):
        """Commit bounded real actor-selected, world-resolved life while absent.

        Unlike compressed background passage, each beat is a real transaction.
        The scheduler chooses who gets the occasion, not what they intend;
        it passes no external action, target, consent or forced developmental
        proposition into the continuing organism.
        """
        counts=None
        if interval_origin is not None:
            clock=self.ledger.world(self.world_id)[1]['clock']
            if type(interval_origin) is not int or not 0<=interval_origin<=clock:
                raise ValueError('INITIATIVE_INVALID_CONTINUING_ORIGIN')
            counts=self.ledger.actor_life_counts_after(self.world_id,interval_origin,clock)
        return continue_life(
            lambda: self.ledger.world(self.world_id)[1],
            self.ledger.actors,
            lambda actor_id: self.step(actor_id), beats,initial_counts=counts)

    def advance_to_discontinuity(self,horizon=30,processes=None):
        """Cover ordinary time only to the next real material interruption.

        A due commitment lets its owner initiate an independently selected
        response; no caller script forces fulfillment or another's consent.
        """
        return continue_to_discontinuity(self,horizon,processes=processes)

    def continue_mixed_history(self,target_clock,*,cadence_origin=0,
                               ordinary_span=30,detail_beats=3,max_segments=240,
                               period_processes=None,electing_actor_ids=None):
        """Owner-native life continuation across both historical entrances.

        Optional explicit roster elects ordinary courses at aggregate cuts,
        rather than automatically repeating its elective acquired routines.
        """
        return continue_mixed_history(self,target_clock,cadence_origin=cadence_origin,
            ordinary_span=ordinary_span,detail_beats=detail_beats,max_segments=max_segments,
            period_processes=period_processes,electing_actor_ids=electing_actor_ids)

    def construct_pre_encounter_history(self,subject_id, target_age_days, *,
                                        horizon_days=365, autonomous_beats=2,
                                        max_segments=240, period_processes=None):
        """Run sourcefree historical becoming before any user-person meeting.

        Reuse background(), advance_to_discontinuity(), autonomous actor
        planning and the same persistent world. This is not a user-facing
        scene, parent-child gameplay, or a matured-adult-person generator.
        """
        return continue_pre_encounter(
            self, subject_id, target_age_days,
            horizon_days=horizon_days,
            autonomous_beats=autonomous_beats, max_segments=max_segments,
            period_processes=period_processes)

    def register_sourcefree_recursive_encounter_paths(self,spec):
        """Explicit finite material conditions, not actor perception or consent.

        Use the existing ledger and world owner. No NEIGHBOR visitor is
        created, and no developmental record is manufactured by registration.
        """
        version,world=self.ledger.world(self.world_id)
        source=register_recursive_encounter_paths(
            world,self.ledger.actors(),spec)
        receipt=self.ledger.commit(
            self.world_id,version,world,{}, {},
            'SOURCEFREE_RECURSIVE_ENCOUNTER_PATHS',None,{
                'source':source,'world_only_not_actor_experience':True,
                'no_automatic_perception_or_psychic_change':True,'grade':GRADE})
        return {'receipt':receipt['id'],**source}

    def register_sourcefree_food_control(self,spec):
        """Configure a fictional material institution in WORLD, not in psyche.

        The caller declares the initial sourcefree power relation.
        Subsequent changes require distinct actor-selected signatures.
        No adult or child is automatically said to comprehend this rule.
        """
        v,world=self.ledger.world(self.world_id)
        actors=self.ledger.actors()
        source=configure_food_power(world,actors,spec)
        committed=self.ledger.commit(
            self.world_id,v,world,{}, {},
            'SOURCEFREE_FOOD_ACCESS_AUTHORITY_FIXTURE',None,{
                'source':source,'world_only_not_actor_political_action':True,
                'not_native_science_or_protected_receiving':True,
                'grade':GRADE})
        return {'receipt':committed['id'],**source}

    def register_sourcefree_pantry_concession(self,spec):
        """Fixture makes a concession available, not enacted or believed."""
        version,world=self.ledger.world(self.world_id)
        actors=self.ledger.actors()
        source=register_concession(world,actors,spec)
        receipt=self.ledger.commit(
            self.world_id,version,world,{}, {},
            'SOURCEFREE_PANTRY_CONCESSION_PRECONDITION',None,{
                'source':source,'not_actor_chosen_enclosure':True,
                'no_unearned_material_rights':True,'grade':GRADE})
        return {'receipt':receipt['id'],**source}

    def register_sourcefree_work_regime(self,spec):
        """World-only wage institutional fixture, not worker consent."""
        version,world=self.ledger.world(self.world_id)
        actors=self.ledger.actors()
        registered=register_work_regime(world,actors,spec)
        receipt=self.ledger.commit(
            self.world_id,version,world,{}, {},
            'SOURCEFREE_EXISTING_WAGE_RELATION_FIXTURE',None,{
                'source':registered,
                'contract_not_automatically_accepted':True,'grade':GRADE})
        return {'receipt':receipt['id'],**registered}

    def register_historical_routine_source(self,spec):
        """Declare a bounded *research fictional* routine source before use.

        This does not certify that an actor did something, was willing,
        learned an operation, or possessed a survey respondent's history.
        Only a later source-checked compressed passage can use this envelope.
        """
        v,world=self.ledger.world(self.world_id)
        actors=self.ledger.actors()
        source=register_sourcefree_period_envelope(world,actors,spec)
        receipt=self.ledger.commit(
            self.world_id,v,world,{}, {},
            'SOURCEFREE_HISTORICAL_ROUTINE_ENVELOPE',None,{
                'source_ref':source['id'],
                'world_only_not_actor_experience':True,
                'no_automatic_effect_or_native_science':True,
                'grade':GRADE})
        return {'receipt':receipt['id'],'source_ref':source['id'],
                'grade':'EXPLICIT_SOURCEFREE_HISTORICAL_FIXTURE'}

    def background(self,days,processes=None,*,electing_actor_ids=None):
        v,w=self.ledger.world(self.world_id)
        actor_versions,actors=self.ledger.actors_with_versions()
        elections=None
        if electing_actor_ids is not None:
            from .prospective_course_selection import elect_period_courses
            processes,elections=elect_period_courses(w,actors,days,processes,electing_actor_ids,self.semantic)
        period=passage(w,actors,days,processes)
        settlements=None
        if elections is not None:
            from .prospective_course_selection import settle_policy_elections
            settlements=settle_policy_elections(w,period,elections)
            from .prospective_course_statement import retain_settled_courses
            retain_settled_courses(w,period,elections,settlements)
        deltas={aid:recurring_provisional_growth(a,period['id'],period['processes']) for aid,a in actors.items()}
        commit=self.ledger.commit(self.world_id,v,w,actors,actor_versions,'COMPRESSED_ORDINARY_LIFE',None,
                                  {'period':period,'changes':deltas,'no_unwritten_microevents':True,
                                   **({'prospective_course_policy_elections':elections,'prospective_course_material_settlements':settlements} if elections is not None else {})})
        return {'receipt':commit['id'],'period':period,'effects':deltas,'grade':GRADE,
                **({'prospective_course_policy_elections':elections,'prospective_course_material_settlements':settlements} if elections is not None else {})}

    def possible_composed_activities(self,actor_id):
        from .plans import propose_compositions
        from .types import Situated
        packet=self.situated(actor_id)
        # Composition is a derived view, not a psychical state update.
        return [asdict(x) for x in propose_compositions(Situated(**packet))]

    def perform_composed_activity(self,actor_id,plan_id):
        current=next((p for p in self.possible_composed_activities(actor_id)
                      if p['id']==plan_id),None)
        if current is None:raise ValueError('PLAN_NOT_CURRENTLY_COMPOSABLE')
        # Every step is independently resolved; prior success never guarantees
        # later feasibility, consent or material outcome.
        transitions=[]
        context={'plan_id':current['id'],
                 'hypothesized_object':current['object'],
                 'hypothetical_project_ref':current.get('project_ref'),
                 'authority':'EXTERNAL_RESEARCH_PLAN',
                 'not_actor_attested_purpose':True,
                 'not_guaranteed_success_or_future_participation':True}
        for action in current['steps']:
            response=self.step(actor_id,requested_action=action,
                               research_plan_context=context)
            transitions.append(response)
            if response['status'] not in ('PERFORMED','PARTIAL'):break
        return {'plan_id':plan_id,'attempts':transitions,
           'external_plan_hypothesized_object':current['object'],
           'external_plan_not_actor_attributed_purpose':True,
           'observed_actual_attempts':len(transitions),
           'grade':GRADE, 'selection_grade':'EXTERNAL_RESEARCH_PLAN_INVOCATION',
           'no_guaranteed_outcome':True}

    def interview(self,actor_id,instrument):
        _,a=self.ledger.actor(actor_id)
        return interview_readout(a,instrument)

    def blind_interview(self,actor_id,instrument):
        """Target-free post-constitution respondent probe (not a fidelity claim).

        Unlike the legacy direct-keyed interview, this probe supplies neither
        sampled answers nor questionnaire-mediators to the semantic call.
        """
        _,world=self.ledger.world(self.world_id)
        _,actor=self.ledger.actor(actor_id)
        return render_blind_interview(actor,instrument,self.semantic,world)

    def blind_interview_evidenced(self,actor_id,question_contract):
        """No respondent answer keys; ungrounded model proposals are refused.

        The qualified PYAT instrument and blind success court are still
        separate source/owner obligations, not inferred from this interface.
        """
        from .blind_parent_probes import blind_operational_interview
        _,world=self.ledger.world(self.world_id)
        _,actor=self.ledger.actor(actor_id)
        return blind_operational_interview(
            actor,question_contract,self.semantic,world)

    def verify(self):return self.ledger.verify_chain()
    def close(self):self.ledger.close()
