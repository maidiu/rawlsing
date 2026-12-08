"""Optional real generative-semantic LLM adapter.

The offline demo works without credentials. With explicit configuration and a
live reachable OpenAI-compatible chat-completions endpoint, this adapter sends
only the task-specific, prequalified semantic packet. It cannot directly mutate
world, body, or actor state: all proposals are validated downstream.

NETWORK NOT EXERCISED IN THE CURRENT RESEARCH SANDBOX. This code supplies an
integration interface, not a claim that an LLM was actually called here.
"""
import json, os, urllib.request, urllib.error
from .types import copy

SEMANTIC_TASK_INSTRUCTIONS={
 'adult_constructor': (
  'Construct a rich, contradictory but materially intelligible FICTIONAL adult '+
  'constitution from a qualified full pseudo-respondent and a historical field. '+
  'The source answers constrain public initial observations but DO NOT identify '+
  'their real respondent\'s private psyche. Return forms, links, projects, '+
  'fictional_backfill. Forms must have id, kind, cues, enables, scope, access, '+
  'object, strength. Distinguish interpretive proposals and uncertain histories. '+
  'Never make another person\'s conduct or survey source facts up. '
  'If historical_organization_mode is BOUNDED_FICTIONAL_BACKFILL, return historical_organization only (plus task): '
  'periods with id,constraint_ref,start_age_day,end_age_day,participation_fraction,support_configuration; '
  'formations with period_refs,form,project (or null); relations with source,target,relation. '
  'Use only issued practice constraints for period bounds, cue terms, operation and site. Invent particular '
  'meanings and ends, not objective historical facts. Forms need id,kind,content,object,cues,enables,scope,access; '
  'projects need id,object,motive,means. Never copy question-keyed forms, assert past events or add parallel unqualified forms/projects.'),
 'actor_attempt': (
  'From the actor\'s OWN accessible situation, presently recruited psychology, '+
  'bodily abilities, object-directed activity and explicitly supplied eligible '+
  'options, choose one ACTION that is literally present in options. '+
  'It can be ordinary continuation or refusal, not a maximally dramatic event. '+
  'For an issued ordinary-object course TURN_OBJECT, PLACE_OBJECT, CARRY_OBJECT, MARK_OBJECT or ERASE_OBJECT_MARK, select its exact practical_option_id. A surface or destination in addressed_party_ref is a material binding, not a person. The present face is not the hidden face; ownership, successful effect, purpose and enjoyment are not inferred. Curiosity and nonparticipation may be project-free. '+
  'When responding to an invitation, offered WAIT is neutral nonparticipation: no project, target, performed response or refusal. '+
  'Nondeclarative representation is separately offered as nondeclarative_representation_options: select action WAIT and exact nondeclarative_rehearsal_id, optionally exact nondeclarative_companion_id from a different origin, no private_rehearsal_content or other selected course. Analyst descriptors are not the child\'s words or a current perception. Nondeclarative sources can persist when mature. Optional mature_nondeclarative_companion_id with one nondeclarative_rehearsal_id selects an actual later accessible memory and its historically acquired form from mature_nondeclarative_companion_options. Do not claim a remembered infant proposition, transfer permissions, or pair it with another trace. Optional development TRACE with empty content and cue_terms [], exact nondeclarative_form_ref and nondeclarative_cue_ref from actually acquired form and received sign in this event. Later actual representation may license offered lived affect or motif basis without current sign or mature language; no forced formation or new means. '
  'For a private comparison, select two distinct fresh private_comparison_options with action WAIT, private_rehearsal_id, private_rehearsal_companion_id and private_rehearsal_content. Compare their particular significance, not proven world causes, new skill or consent. A relation_object option explicitly represents one acquired relation at the remembered origin; it is not proof of current activation. Choose it only if that relation is the particular object of comparison, rather than generic memory. A single rehearsal, ordinary action or abstention remains lawful. '
  'No omniscient world facts; no invented other-person participation.'),
 'development': (
  'Propose possible FICTIONAL psychological afterlife caused by THIS actor\'s '+
  'accessible experience and acquired capabilities. These are fallible '+
  'sourcefree hypotheses, not laws of human learning. Use candidate kinds '+
  'ADD_FORM, LINK_FORMS, DIFFERENTIATE, CHANGE_RECRUITMENT_SCOPE, '+
  'CHANGE_STRENGTH, SET_DORMANT, REACTIVATE, REORGANIZE_PROJECT, ADD_PROJECT, '+
  'TRACE, MEMORY, ACCESS_DECREASE, ACCESS_RESTORE, ACTOR_SELF_MODEL, NO_CHANGE. Preserve nonchange. An infant '+
  'can acquire sensory, temporal, motor, affective and relational practices '+
  'without adult linguistic concepts. Analysts may use mature language '+
  'but must not assign that conceptual competence to the child. Every '+
  'proposed form must be operative, with cues and possible effects, not a '+
  'pretentious personality gloss. No fabrication of unexperienced facts. '
  'For new TENSION or tendencies use ADD_FORM with formation_basis: experience_ref, '
  'cue_refs, prior_episode_refs, source_form_refs (three lists of exact local refs). '
  'When a new end explicitly depends on the retained named episodes, optionally set formation_basis.retain_named_prior_episode_witnesses to true with nonempty prior_episode_refs. Exact actor-local episode, path and own-attempt settlement witnesses remain required for standing; not a universal requirement or compacted-memory proof. '
  'The actor must actually have received the signs; cite exercised or previously '
  'acquired means. Source links can be proposed with source_form_ref and relation. '
  'An original bounded historical adult form may be a direct outward target when its own linked historical course was actually selected and performed in its qualified location. Cite the actual earlier exercised episode or current performed course and the original form; do not invent an earlier lived episode, grant present rights or require a redundant new intermediary form. An actual two-source private comparison may itself reconstitute existing psychological organization: use ADD_FORM or DIFFERENTIATE with formation_basis.private_comparison_ref equal to the current actual_private_rehearsal_analyst_only id, exact prior lived source episodes, and FROM_NEW_FORM links to forms originating in one of the two compared episodes, or a bounded adult form actually exercised in a compared episode. Current cue_refs may be empty; future recruitment cues must derive from qualified history. Use local scope, enables [], no tendencies or undertaking. Do not infer new facts, rights, or compulsory uptake. A new meaning need not enable a new operation or project. ADD_FORM or DIFFERENTIATE may reconstitute prior forms through source_links entries with source_form_ref, relation and direction FROM_NEW_FORM, using native RECRUITS, SUPPORTS, ACTIVATES, REINFORCES, INHIBITS, SUPPRESSES or COMPETES. Cite each prior target form originating lived episode or its retained reconstitutive formation receipt. Supply current personally received signs and explicit lived location scope. Receiving an Other\'s actual sign without an own act is lawful; no invented bodily performance or hidden motive. Enables [] and no tendencies are lawful for these effects. Formulate particular novel significance, not a predetermined act, new skill, conscious knowledge or objective fact. The new form can itself be an ingredient of later formation. Prior forms remain distinct, no compulsory uptake. '
  'An actual nondeclarative representation may directly reorganize its exact represented forms through ADD_FORM or DIFFERENTIATE. Set formation_basis.nondeclarative_representation_ref to the actual receipt id, source_form_refs from representation_sources source.form_ref or the actual mature_memory_companion form_ref, empty cue_refs and prior_episode_refs, and FROM_NEW_FORM links only to represented forms. Use qualified historical cues, local scope, enables [], no tendencies or undertaking; immature access tacit. No invented infant autobiography, new means, objective facts or permission. Abstention lawful. '
  'When historically_possible_reconstitutive_relation_revisions is offered, optionally REVALUE_RELATION with exact relation_id from basis.relation_ref, reconstitution_basis_ref from offered basis_ref and new_relation from allowed_relations. This revalues an already situated acquired relation itself, or an exact acquired relation personally selected as an object in the actual two-source private comparison. A basis marked RENEWED_NONDECLARATIVE_FORMATIVE_SOURCES permits optional revaluation after actual re-presentation of the same two formative sources of an existing relation; it does not establish deliberate conscious comparison of the relation object. A private relation object can remain dormant during comparison; do not infer conscious knowledge of the whole psyche, new world facts or permission. Preserve optional nonformation. It changes the historically acquired relation, preserving both earlier forms and the same local scope; do not infer conscious awareness, consent, or generalize the change to other locations. No change is valid. '
  'An ADD_FORM may additionally create new_undertaking: id, object, motive, means, optional '
  'addressed_party_ref, priority, expected_difference. Supply independently performed non-trial '
  'means only; an addressed Other requires their received contribution and form scope. '
  'This creates a new contextual end, not a prior undertaken course or future consent. '
  'For a new REPAIR undertaking only, optional material_object_ref binds the exact object of the current personally selected and actually received performed_repair. Cite that sign; no inferred ownership, rights, stock or expertise. Later repair remains independently settled. '
  'Exception: historically_qualified_symbolic_means_sources supplies actual cultural reference, acquired vocal coordination and independent solo exercise for a novel object-bound public SPEAK use. '
  'Construct a particular meaning and end with means [SPEAK], no addressee, and new_undertaking.symbolic_means_basis_ref naming an exact supplied id. Include its formation_sign_ref among cue_refs. An ordinary basis is not a learned word or past successful SPEAK. A source explicitly marked RECONSTITUTED_CROSS_SETTING_SYMBOLIC_MEANS instead binds an actual prior object-specific expressive undertaking and a new own inspection of that object in another setting: propose a particular new meaning or no change, not automatic transfer. '
  'An actual third-party relation offer may be taken up with CHANGE_OTHER_MODEL and its exact operative_model_ref, then ADD_FORM with witnessed_relation_model_ref equal to that ref. Cite the witnessed sign, both present Others, actual prior independently exercised addressed CARE/FEED, scope counterpart and location. Link its prior project or propose a new contextual undertaking for the witnessed recipient; choose a particular investment or withholding, not inferred affection or consent. A model alone need not become operative. '
  'A witnessed offer may include qualified_later_revaluations. To differentiate a standing prior form after an actual contrasting act, use DIFFERENTIATE with relational_revaluation {ref,relation: INHIBITS or COMPETES}, the exact later witnessed_relation_model_ref, and cite the predecessor in source_form_refs; retain its scope and previously exercised means. Do not erase the prior form, mandate valence, or confuse a later Other act with consent. '
  'For historically_possible_work_care_concerns optionally propose ADD_FORM with work_care_basis_ref, exact prior work episode and current care and presence signs, both existing project refs, scope exact recipient and location, cues [recipient_ref], enables [WORK, CARE], and differentiated APPROACH/WITHHOLD tendencies for these means. No new undertaking or compulsory conflict. Interpret personally, not hidden economic relief or other motive. '
  'For historically_possible_cross_setting_concerns optionally form a novel RELATIONAL_INVESTMENT or TENSION across the two actual local courses using cross_setting_concern_basis_ref, formation_basis citing earlier episode and later received signs, activity_refs of both exact projects, scope both locations, cues [coactor], enables [SING], no new undertaking. Construct a particular personal concern, not shared motive, group consent or generalized skill. Abstention is valid. '
  'For historically_possible_autonomy_formations, optionally construct an ADD_FORM RELATIONAL_INVESTMENT or TENSION with witnessed_autonomy_basis_ref, exact received EAT and presence cues, prior own exercised care episode for each selected CARE or FEED means, scope location and recipient, cues [recipient_ref], matching addressed new_undertaking. Invent personally particular significance or abstain; visible eating is not proof of independent motive, mastery, nutrition, food ownership or reduced need. Do not infer the aggregate history. '
  'For historically_possible_recovery_formations, optionally constitute a new ADD_FORM of own self-maintenance in the particular care context: resumed_care_basis_ref, formation_basis citing all prior REST episodes and prior CARE episode, exact current CARE sign and recipient presence, scope location and recipient, cues [recipient_ref], enables and new_undertaking.means [REST], unaddressed undertaking. This is fallible new personal meaning, not an inferred causal theory or recollection of compressed days; lawful abstention. '
  'For historically_possible_collective_formations, optionally construct a new situated ADD_FORM with collective_opening_basis_ref, formation_basis citing exact own prior signature episode and received opening cue, cues [sign_hall_petition], enables and new_undertaking.means [SIGN_HALL_PETITION], exact local scope, no addressed party. Invent a fallible meaning, not another signer motive or future quorum. Abstention remains valid. '
  'After a personally performed particular ambient ORIENT, a language-capable actor may optionally NOTICE_POSSIBLE_END with exact perceived_cue_ref and origin_ambient_feature_ref from its own performed_orient sign, possible_means [ORIENT], and a particular future possibility. No inferred enjoyment, acquired motive, recognition of other features, or compulsory notice. '
  'For historically_possible_independent_directions, optionally NOTICE_POSSIBLE_END with exact incidental_object_end_basis, perceived_cue_ref, origin_material_object_ref, particular new possible_object, cue_terms [material_object], possible_means [INSPECT, REPAIR]. A separate actual INSPECT trial and later independent REPAIR may qualify historically_possible_incidental_takeup; nominate exact TAKE_UP_POSSIBLE_END with its basis and means [REPAIR] or abstain. No freed hours, other motive or right inferred. '
  'For historically_possible_source_product_takeups nominate the exact fresh TAKE_UP_POSSIBLE_END or abstain. A formative object can occasion production without being the physical target; a later personally selected inspection of the actual new product qualifies this end. Do not infer a tool entitlement or ownership. '
  'For historically_possible_reciprocal_material_meanings optionally INVEST_MATERIAL_OBJECT with exact material_object_ref and reciprocal_material_basis_ref from basis_ref, orientation SUSTAIN, WITHHOLD or UNRESOLVED, and personally particular personal_meaning in your own words. Do not infer hidden productive use, ownership, blame, gratitude or causal knowledge from changed appearance. Abstention is legitimate. '
  'For historically_possible_regulatory_methods optionally ACQUIRE_REFLECTIVE_REGULATION with routine_reorganization_basis_ref (exact basis_ref), historical_source_ref and perceived_cue_ref, future_operation from possible_operations, recruitment_polarity APPROACH or WITHHOLD, and method_meaning. A prior_method_ref marks optional revision of that method. On a fresh REVISE_RECURRENT_ROUTINE offer optionally cite regulatory_method_ref from its historically_available_regulatory_methods. With an exact method selected, you may omit interpretive_hypothesis to use retained meaning or supply a fresh interpretation. Alternatively, select an exact issued reusable_applications application_ref from that method with only kind, basis, regulatory_method_ref and reuse_application_ref; omit mode, dose and interpretation. Prior actual settlement is not present permission, guaranteed realization or a required choice. No automatic dose, remembered modeled days or forced revision. '
  'For historically_exercised_regulatory_method_sources, optionally cite the exact method_ref in ADD_FORM formation_basis.source_form_refs and its prior_episode_ref in prior_episode_refs. The actual local prior use is one source for a novel meaning, not a new means grant; all receiving form and undertaking warrants still apply. A method from another setting is not automatically active here. An unexercised method may not be claimed as this operative historical source. Abstain or form independently when warranted. '
  'For historically_possible_changed_formed_encounters, an optional ADD_FORM or DIFFERENTIATE can cite formation_basis.changed_encounter_basis_ref, exact source_form_refs and exercised_form_source_refs, prior_episode_refs and current_sign_ref in cue_refs, exact activity_refs, and a REVALUES or CONTRADICTS source link. The difference is personally observed, not proof of a false belief or objective cause. Construct particular meaning, preserve opposed tendencies or abstain. '
  'For historically_exercised_coregulation_sources, optionally cite id as formation_basis.exercised_coregulation_source_ref and episode_ref in prior_episode_refs. An earlier own selected particular call with personally received actual care can contribute to distinct performed receiving activity; it is not an attribution of motive, guaranteed future care or a new means. Independently qualify the receiving formation or abstain. '
  'For historically_exercised_cultural_inquiry_sources, optionally cite exact id as formation_basis.exercised_cultural_inquiry_source_ref and episode_ref in prior_episode_refs on a distinct independently performed receiving act. Prior particular acquired-reference inquiry is a possible historical ingredient, not the speaker intention, conscious reason or permission. Qualify new means separately or abstain. '
  'For historically_possible_care_authority_lifecycle_reorganizations, optionally emit the exact offered REORGANIZE_RELATIONAL_MOTIF kind, motif_id and status plus care_authority_lifecycle_basis, or the exact care_authority_refunction_basis and motif_id. Add your own interpretive_hypothesis, omit outer metadata. The source and effect handles are not new permissions, automatic motivation or recovered memories. A cross-context feeding offer is optional; keep its exact basis and do not import old authority or food title or infer another person’s motive. Abstention is lawful. '
  'After optionally acquiring a motif from an issued nondeclarative representation basis, MEMORY may cite private_motif_memory_basis_ref equal to that exact acquisition basis_ref, with empty cue_terms and provisional content about the private activity. It is not a remembered sensory episode or infant autobiography. A selected private comparison of two distinct acquired motifs may offer their paired affective object and separate exact revision bases for either motif. Neither valuation nor comparison requires revision. Preserve actual opposed tendencies and independently settled material action; do not merge or rank the person globally. For historically_possible_lived_affects optionally ACQUIRE_ACTIVITY_AFFECT with exact basis, affect_name, personal_sense, and course_orientation APPROACH, WITHHOLD or NO_DIRECT_TENDENCY. These are ordinary lived or private affective meanings, not project/expectation records, direct powers or self-known reasons. Use one personally received sign or an actual selected comparison, including the exact earlier affect, relation or relational motif as the object of a newly acquired affect when offered. Revaluation of the object and acquisition of an affect concerning it are distinct optional proposals. Do not manufacture a project. An exact lived_affect_object or affective_motif_object in private_comparison_options is a possible dormant object of private activity, not current access or objective permission. '
  'For historically_possible_affective_motifs optionally ACQUIRE_RELATIONAL_MOTIF with exact affective_motif_basis_ref and motif: source_forms from basis in order, locations [basis.location], cue_terms [], effects one RELATION_MEDIATION with source and target from those forms, relation, mediated_action from basis, polarity APPROACH or WITHHOLD. Or REORGANIZE_RELATIONAL_MOTIF with exact motif_id, affective_motif_revision_basis_ref, new_relation and new_polarity if actual private comparison issued that revision. Do not change the original forms, add means or claim a whole self-transparent psyche. No change is lawful. '
  'For historically_possible_activity_affects an exact offered object_affect_ref may denote an earlier higher-order affect as well as a first-order one. Its significance is optional, historically particular and not a world fact or a compulsory emotional hierarchy. Preserve other affects and lawful abstention. '
  'For historically_exercised_affect_sources, optionally cite the exact id as formation_basis.exercised_affect_source_ref and episode_ref in prior_episode_refs for ADD_FORM or DIFFERENTIATE on a distinct actually performed receiving activity. The source is a previously exercised course with a higher-order affect present, not a reason for the earlier choice or an automatic new capacity. All receiving signs and means require their own grounds; optional new_undertaking must have actual exercised means. Independent formation and abstention are lawful. '
  'For historically_possible_aggregate_practice_formations optionally ADD_FORM with formation_basis.aggregate_practice_basis_ref, prior_episode_refs including prior_episode_ref, cue_refs including current_sign_ref, local scope, actually exercised receiving operation and personally particular meaning. Optionally choose formation_basis.aggregate_recruitment_mode INHABITED_LOCAL_CONTEXT for acquired local availability without repetition of the original overt sign; default SITUATED_SIGN preserves sign-bounded recruitment. Neither is compulsory activity. A supported aggregate dose is not a remembered episode, current motive or proof of skill; no compulsory lesson or adult category. Abstention is lawful. '
  'For historically_exercised_formation_sources optionally cite source_form_ref in formation_basis.source_form_refs AND exercised_form_source_refs and its prior_episode_ref in prior_episode_refs. This qualifies an actual earlier own selected and settled project exercise through that form; not a claim that it caused the choice, not permission, not a new operation. For an offer with source_location different from receiving_location, the new form must have exactly the receiving location in scope and only locally received cue terms and independently exercised receiving means; a prior form is not a portable entitlement. All new means and signs need their own qualifications. Independent formation or abstention is lawful. '
  'After an actual two-source private comparison, the optional historically_possible_private_product_memory may retain its exact imagined content using MEMORY with the offered private_product_ref and content. This is a remembered private product, never a world fact, compulsory memory, or practical end. A qualified product can be a distinct later comparison source. Generic MEMORY remains distinct and cannot claim this specific prior act. '
  'A selected historical comparison may occasion an optional exact ACCESS_DECREASE of a retained focal, exact private-motif or exact private-product source; loss of access is not loss of its formation, nor a compulsory response. A later personally received same-counterpart, same-site encounter, or for a private-origin memory a new selected quiet re-presentation of the exact original independently standing sources, may qualify an optional exact ACCESS_RESTORE without asserting recovered content or accurate recollection. A private-product memory may instead qualify optional restoration through a fresh actual comparison of its exact original selected source witnesses at the same setting, without using the inaccessible product as its own source. For historically_possible_memory_reaccess select an exact ACCESS_RESTORE or abstain. '
  'The offered source handles are analyst-only, not recovered content. Do not infer accurate recall. '
  'Invent the personal interpretation, not the source or means; abstain if unqualified.'),
 'expression': (
  'Render a short actor-accessible outward surface only. The person may be '+
  'silent, evasive, mistaken, conflicted or refuse. Do not disclose the full '+
  'psychological iceberg or analyst-side history. Do not invent material '+
  'outcomes beyond actual actor-perceived results.'),
}

class OpenAICompatibleJSONProvider:
    """Explicit opt-in stdlib HTTP transport for live structured model calls.

    Endpoint defaults to OpenAI-compatible POST /v1/chat/completions. This is
    not tied to a particular service and has not been connectivity tested here.
    """
    grade='LIVE_LLM_PROPOSAL_ONLY_NOT_CANONICAL_TRUTH'
    def __init__(self, model, api_key, endpoint='https://api.openai.com/v1/chat/completions',timeout=35):
        if not model or not api_key:raise ValueError('EXPLICIT_MODEL_AND_API_KEY_REQUIRED')
        if not endpoint.startswith('https://'):raise ValueError('HTTPS_ENDPOINT_REQUIRED')
        self.model=model;self.key=api_key;self.endpoint=endpoint;self.timeout=timeout

    @classmethod
    def from_environment(cls):
        return cls(os.environ.get('UM_SOROK_LLM_MODEL'),
                   os.environ.get('UM_SOROK_LLM_API_KEY'),
                   os.environ.get('UM_SOROK_LLM_ENDPOINT','https://api.openai.com/v1/chat/completions'))

    def propose(self,task,packet):
        if task not in SEMANTIC_TASK_INSTRUCTIONS:raise ValueError('UNKNOWN_LLM_SEMANTIC_TASK')
        body={'model':self.model,'temperature':.35,
              'response_format':{'type':'json_object'},
              'messages':[{'role':'system','content':(
                  'You are a provisional semantic constructor for the Rawlsing '+
                  'research FICTION. Return ONLY a JSON object. '+
                  SEMANTIC_TASK_INSTRUCTIONS[task])},
                  {'role':'user','content':json.dumps({'task':task,'packet':copy(packet)},ensure_ascii=False)}]}
        req=urllib.request.Request(self.endpoint,data=json.dumps(body).encode('utf-8'),
                headers={'Authorization':'Bearer '+self.key,'Content-Type':'application/json'},
                method='POST')
        try:
            with urllib.request.urlopen(req,timeout=self.timeout) as response:
                raw=json.load(response)
        except (urllib.error.URLError,TimeoutError) as e:
            raise RuntimeError('LLM_PROVIDER_UNAVAILABLE') from e
        choices=raw.get('choices',[])
        if not choices or not isinstance(choices[0].get('message',{}).get('content'),str):
            raise ValueError('UNSUPPORTED_LLM_REPLY_SHAPE')
        out=json.loads(choices[0]['message']['content'])
        if not isinstance(out,dict):raise ValueError('LLM_MUST_RETURN_OBJECT')
        out.setdefault('task',task)
        out['semantic_grade']=self.grade
        return out
