"""Astra R7 sourcefree practical alternatives and actor-graded expectations.

An operation is not its purpose. A practical end is an anticipated material,
relational or experiential DIFFERENCE for someone, not an objective world fact.
Nothing here edits the independent world, grants permission, or identifies a
real person's unconscious motive. This module is an owner-adjacent read model.
"""
from .types import GRADE, copy, stable_id
from .distributed_power import accessible_human_counterparts, food_acceptance_alternative
from .historical_self_organization import project_dependency_course_currents

DIRECTIONS={'MORE','LESS','PRESERVE','CHANGE','UNKNOWN'}
APPRAISALS={'ACTOR_INTERPRETS_SUPPORTED','ACTOR_INTERPRETS_DISAPPOINTED',
            'MATERIAL_OBSTACLE_SUSPECTED','MEANING_UNRESOLVED','STILL_PENDING'}

def validate_expected_difference(value):
    if value is None:
        return None
    if type(value) is not dict:
        raise ValueError('INVALID_EXPECTED_DIFFERENCE')
    allowed={'feature','direction','affected_party_ref','beneficiary_ref',
             'sign_tags','known_costs','unresolved_costs'}
    if set(value)-allowed or len(value)>7:
        raise ValueError('INVALID_EXPECTED_DIFFERENCE')
    feature=value.get('feature')
    if type(feature) is not str or not feature.strip() or len(feature)>200:
        raise ValueError('INVALID_EXPECTED_DIFFERENCE_FEATURE')
    direction=value.get('direction','UNKNOWN')
    if direction not in DIRECTIONS:
        raise ValueError('INVALID_EXPECTED_DIFFERENCE_DIRECTION')
    for key in ('affected_party_ref','beneficiary_ref'):
        if key in value and value[key] is not None and (
                type(value[key]) is not str or not value[key] or len(value[key])>160):
            raise ValueError('INVALID_EXPECTED_DIFFERENCE_BEARER')
    for key in ('sign_tags','known_costs','unresolved_costs'):
        terms=value.get(key,[])
        if type(terms) is not list or len(terms)>16 or any(
                type(t) is not str or not t or len(t)>160 for t in terms):
            raise ValueError('INVALID_EXPECTED_DIFFERENCE_TERMS')
    return copy(value)

from .activity import productive_witness_signs, productive_witness_option


from .mediated_efficacy import preproject_vocal_basis


def familiar_destination_rows(constitution,access):
    """A personally lived earlier site can become a possible destination.

    This is an exploratory, source-qualified practical return, not a map,
    a travel motive, a claim of conscious recollection, or present permission.
    In particular, do not enumerate objective world sites or other actors'
    histories. The existing world MOVE owner settles the actual attempt.
    """
    if constitution.actor!=access.actor:return []
    paths={}
    for path in constitution.evidence_paths:
        ref=path.get('event')
        paths[ref]=None if ref in paths else path
    episode_counts={}
    for e in constitution.lived_genesis_episodes:
        ref=e.get('event_ref')
        episode_counts[ref]=episode_counts.get(ref,0)+1
    found={}
    for e in reversed(constitution.lived_genesis_episodes):
        ref=e.get('event_ref');path=paths.get(ref)
        if (type(ref) is not str or not path or episode_counts[ref]!=1
                or type(e.get('experience_ref')) is not str
                or path.get('experience_ref')!=e['experience_ref']
                or e.get('id')!=stable_id('personally_lived_genesis_episode',{
                    'actor':constitution.actor,'event':ref,'experience':e['experience_ref']})):
            continue
        felt=e.get('actor_felt_attempt')
        actual_felt=type(felt) is str and felt==path.get('own_action')
        received_relief=bool(e.get('received_relief')) and bool(
            set(e.get('received_sign_refs',[]))&set(path.get('received_cue_refs',[])))
        if not (actual_felt or received_relief):continue
        site=e.get('location')
        if (e.get('actor')!=constitution.actor or type(site) is not str or not site
                or site==access.location or site in found
                or type(e.get('clock')) is not int or e['clock']>=access.world_clock
                ):
            continue
        found[site]={'site':site,'episode_ref':e['id'],'event_ref':e['event_ref'],
                     'experience_ref':e['experience_ref'],'experienced_clock':e['clock']}
    return list(found.values())


def fictional_adult_destination_rows(constitution,access):
    """A separate fictional antecedent, never an actual lived-site receipt."""
    if constitution.actor!=access.actor:return []
    from .bounded_adult_history import fictional_adult_practice_sources
    from .types import digest
    actual={r['site'] for r in familiar_destination_rows(constitution,access)}
    groups={}
    for r in fictional_adult_practice_sources(constitution):
        site=r['location']
        if site==access.location or site in actual:continue
        groups.setdefault(site,[]).append({'practice_ref':r['id'],
            'practice_digest':digest(r),'operation':r['operation'],
            'modeled_participation_days':r['modeled_participation_days']})
    return [{'site':site,'actor':constitution.actor,'practice_sources':sorted(rows,key=lambda r:r['practice_ref']),
             'basis_grade':'FICTIONAL_ABDUCTIVE_INITIALIZATION',
             'not_observed_episode_or_conscious_recollection':True,
             'not_current_route_or_entry_permission':True}
            for site,rows in sorted(groups.items())]


def practical_alternatives(constitution,access,option):
    """A named option remains distinct beneath one executable operation.

    Do not invent a beneficiary/recipient when the actor has no reference.
    Legacy action-only dispatch remains a lawful, *unattributed* alternative.
    """
    act=option['action']
    actor=constitution.actor
    clock=constitution.clock
    present={cue.get('source_actor') for cue in access.cues
             if cue.get('kind')=='coactor_present'}
    alts=[]
    for course in option.get('project_courses',[]):
        project=next((p for p in constitution.projects
                      if p['id']==course['project_id']),None)
        if project is None:continue
        if act=='ORIENT' and project.get('productive_witness_means'):
            for cue in productive_witness_signs(project,access,constitution):
                attention=productive_witness_option(project,access,cue)
                alts.append({'option_id':attention['attention_ref'],'actor':actor,
                    'as_of_clock':clock,'operation':act,'project_id':project['id'],
                    'grounds_status':'HISTORICALLY_REFUNCTIONED_RECEPTIVE_PROJECT_COURSE',
                    'world_request':{'operation':act,'addressed_party_ref':None,'material_object_ref':None},
                    'binding_status':'PARTICULAR_CURRENT_RECEIVABLE_SIGN',
                    'anticipated_difference':None,'beneficiary_as_apprehended':None,
                    'productive_witness_attention':attention,'source_grade':GRADE,
                    'not_actor_self_account':True,'not_world_outcome':True,
                    'priority':project.get('priority',.5)})
            continue
        expected=validate_expected_difference(project.get('expected_difference'))
        object_ref=project.get('material_object_ref') if project.get('incidental_takeup_basis') is not None else None
        if project.get('incidental_takeup_basis') is not None and (
                act not in ('INSPECT','REPAIR') or type(object_ref) is not str
                or not any(c.get('kind')=='material_object_present'
                           and c.get('material_object_ref')==object_ref for c in access.cues)):
            continue
        if project.get('particular_repair_basis') is not None:
            from .historical_formation import particular_repair_project_available
            if act!='REPAIR' or not particular_repair_project_available(constitution,project,access):continue
            object_ref=project['material_object_ref']
        symbolic=project.get('symbolic_means_basis')
        if symbolic is not None:
            from .historical_symbolic_means import symbolic_basis_available
            if act!='SPEAK' or not symbolic_basis_available(constitution,access,symbolic):continue
            object_ref=symbolic['object_ref']
        target=project.get('addressed_party_ref')
        if project.get('provisioning_means_basis') and act in ('WORK','BUY_FOOD'):
            # Material acquisition serves a particular care undertaking but
            # is not an addressed act or a claim on the recipient.
            target=None
        if project.get('commons_provisioning_basis') and act=='CONTRIBUTE_FOOD_COMMONS':
            target=None
        conditional=project.get('dependency_conditional_means',{}).get(act)
        human_counterpart=False
        if conditional is not None:
            other=conditional.get('counterpart_ref')
            human_counterpart=(act=='SIGNAL' and other in accessible_human_counterparts(access)
                               and other not in present)
            # A new project course reuses a particular learned coordination,
            # without turning every operation into an addressed act.
            if (conditional.get('status','ACTIVE')!='ACTIVE'
                    or conditional.get('location')!=access.location
                    or (other not in present and not human_counterpart)
                    or not any(p.get('id')==conditional.get('practice_ref')
                        and p.get('actor')==actor
                        and p.get('operation')==act
                        and p.get('coactor_ref')==conditional.get('counterpart_ref')
                        and p.get('status')=='ACQUIRED_CONDITIONAL_COORDINATION_NOT_DYAD_MASTERY'
                        for p in getattr(constitution,'joint_practices',[]))):
                continue
            target=conditional['counterpart_ref']
        if target is not None and (type(target) is not str or not target):
            raise ValueError('INVALID_PROJECT_ADDRESSED_PARTY')
        reachable=target is None or target in present or human_counterpart
        bound_target=target if reachable else None
        identity={'actor':actor,'clock':clock,'action':act,
                  'project_ref':project['id'],'expected_difference':expected,
                  'addressed_party_ref':target}
        if object_ref is not None:identity['material_object_ref']=object_ref
        historical_currents=project_dependency_course_currents(
            constitution,access,project,act,conditional)
        polarities={c['polarity'] for c in historical_currents}
        alts.append({
            **({'course_historical_currents':historical_currents,
                'course_psychodynamic_status':(
                    'UNRESOLVED_CONTRADICTION' if polarities=={'APPROACH','WITHHOLD'}
                    else 'SITUATED_HISTORICAL_COURSE_ORIENTATION')}
               if historical_currents else {}),
            'option_id':stable_id('practical_option',identity),
            'actor':actor,'as_of_clock':clock,'operation':act,
            'project_id':project['id'],'grounds_status':'AVAILABLE_SINGLE_PROJECT_COURSE',
            'anticipated_difference':expected,
            'beneficiary_as_apprehended':(
                 expected.get('beneficiary_ref') if expected else None),
            'world_request':{'operation':act,'addressed_party_ref':bound_target,
                             'material_object_ref':object_ref},
            **({'dependency_conditional_means_ref':conditional['origin_event_ref'],
                'acquired_joint_practice_ref':conditional['practice_ref'],
                'partner_consent':'MUST_BE_INDEPENDENTLY_AUTHORED'}
               if conditional is not None else {}),
            **({'symbolic_means_basis_ref':symbolic['id']} if symbolic is not None else {}),
            'binding_status':('QUALIFIED_AS_PRESENT' if target and reachable else
                    'NO_ADDRESSED_PARTY' if target is None else 'UNBOUND_PARTY_NOT_PRESENT'),
            'recruitment_pressures':{
                'historic_form_or_project_basis':copy(option.get('basis',[])),
                'psychodynamic_status':option.get('psychodynamic_status','UNQUALIFIED'),
                'opposed_currents':copy(option.get('opposed_currents',{})),
                'support_currents':copy(option.get('support_currents',[])),
                'not_a_transparent_self_account':True},
            'source_grade':GRADE,'not_actor_self_account':True,
            **({'singing_course_context':{'kind':'UNPAID_SINGING'}}
               if act=='SING' and target is None and object_ref is None
               and (project.get('takeup_evidence') or {}).get('ordinary_course_takeup_basis') is not None else {}),
            'not_world_outcome':True,'priority':project.get('priority',.5)})
        if human_counterpart:
            alts[-1]['binding_status']='OTHER_PRESENT_BUT_INDEPENDENT_RESPONSE_REQUIRED'
            alts[-1]['counterpart_participation_kind']='HUMAN_AUTHORED_NEIGHBOR'
            accepted=food_acceptance_alternative(access,alts[-1])
            if accepted is not None:alts.append(accepted)
    if act=='SIGNAL' and constitution.role=='child':
        own={'id':actor,'role':constitution.role,
             'power_exercises':constitution.power_exercises,
             'evidence_paths':constitution.evidence_paths,
             'practice_exposures':constitution.practice_exposures}
        early=preproject_vocal_basis(own,access.location,clock)
        if early is not None:
            # An exploratory call can now be addressed without installing a
            # caregiving orientation, goal, gratitude or consent in either actor.
            for counterpart in sorted(present):
                alts.append({
                    'option_id':stable_id('preproject_addressed_vocal_trial',{
                        'actor':actor,'clock':clock,'other':counterpart,
                        'ordinary_basis':early['id']}),
                    'actor':actor,'as_of_clock':clock,'operation':act,
                    'project_id':None,'anticipated_difference':None,
                    'beneficiary_as_apprehended':None,'priority':None,
                    'grounds_status':'PREPROJECT_ORDINARY_VOCAL_EXPLORATION',
                    'world_request':{'operation':act,'addressed_party_ref':counterpart,
                                     'material_object_ref':None},
                    'binding_status':'QUALIFIED_AS_PRESENT',
                    'source_aggregate_ref':early['id'],
                    'not_actor_self_account':True,'not_world_outcome':True,
                    'other_response_not_assumed':True,'source_grade':GRADE})
    if act=='PLEDGE_CARE':
        # An actual addressee matters: a free-floating promise cannot bind
        # some convenient future person assigned by the world narration.
        for counterpart in sorted(present):
            alts.append({
                'option_id':stable_id('addressed_care_pledge',{
                    'actor':actor,'clock':clock,'target':counterpart}),
                'actor':actor,'as_of_clock':clock,
                'operation':act,'project_id':None,
                'grounds_status':'POSSIBLE_SITUATED_FUTURE_CARE_PROMISE',
                'anticipated_difference':None,
                'beneficiary_as_apprehended':counterpart,
                'world_request':{'operation':act,
                    'addressed_party_ref':counterpart,
                    'material_object_ref':None},
                'binding_status':'OTHER_PRESENT_NOT_CONSENT_TO_LATER_CARE',
                'promise_does_not_establish_future_fulfillment':True,
                'source_grade':GRADE,'not_a_conscious_motive_deduction':True})
    alts.append({'option_id':stable_id('practical_option',{'actor':actor,'clock':clock,
                  'action':act,'project_ref':None}),
        'actor':actor,'as_of_clock':clock,'operation':act,'project_id':None,
        'grounds_status':'EXPLORATORY_OR_UNRESOLVED_PROJECT_END',
        'anticipated_difference':None,'beneficiary_as_apprehended':None,
        'world_request':{'operation':act,'addressed_party_ref':None,
                         'material_object_ref':None},
        'binding_status':'UNATTRIBUTED_OPERATION',
        'not_actor_self_account':True,'not_world_outcome':True,
        'source_grade':GRADE,'priority':None})
    if act=='PRACTICE':
        # Preserve the generic alternative. A particular currently attended
        # independent contribution is a different, explicitly selectable
        # exploratory course, never an already formed purpose or a grant.
        for cue in access.cues:
            if (cue.get('id') not in option.get('practice_opening_sign_refs',[]) or
                    cue.get('kind')!='performed_make_space' or
                    cue.get('actor_accessible_target_ref')!=actor or
                    cue.get('source_actor') in (None,actor) or
                    'institutional_practice_opening' not in cue.get('tags',[])):
                continue
            basis={'cue_ref':cue['id'],'support_actor':cue['source_actor'],
                   'receiving_actor':actor,'location':access.location,
                   'sign_clock':cue['clock']}
            alts.append({'option_id':stable_id('situated_practice_opening',
                    {'actor':actor,'clock':clock,'source':basis}),
                'actor':actor,'as_of_clock':clock,'operation':act,'project_id':None,
                'grounds_status':'PERSONALLY_ACCESSIBLE_PRACTICE_OPENING',
                'binding_status':'PARTICULAR_SIGN_NOT_CURRENT_PERMISSION',
                'practice_opening_basis':basis,
                'world_request':{'operation':act,'addressed_party_ref':None,
                                 'material_object_ref':None},
                'anticipated_difference':None,'beneficiary_as_apprehended':None,
                'priority':None,'not_actor_self_account':True,'not_world_outcome':True,
                'source_grade':GRADE})
    if act=='MOVE':
        for destination in familiar_destination_rows(constitution,access):
            site=destination['site']
            alts.append({'option_id':stable_id('familiar_destination',{
                'actor':actor,'clock':clock,'source':destination,'from':access.location}),
                'actor':actor,'as_of_clock':clock,'operation':act,'project_id':None,
                'grounds_status':'HISTORICALLY_FAMILIAR_DESTINATION',
                'binding_status':'PAST_SITE_EXPERIENCED_CURRENT_ACCESS_NOT_ESTABLISHED',
                'world_request':{'operation':act,'addressed_party_ref':None,
                                 'material_object_ref':site},
                'familiar_destination_basis':copy(destination),
                'anticipated_difference':None,'beneficiary_as_apprehended':None,
                'priority':None,'not_actor_self_account':True,'not_world_outcome':True,
                'source_grade':GRADE})
        for destination in fictional_adult_destination_rows(constitution,access):
            alts.append({'option_id':stable_id('fictional_adult_destination',{
                'actor':actor,'clock':clock,'source':destination,'from':access.location}),
                'actor':actor,'as_of_clock':clock,'operation':act,'project_id':None,
                'grounds_status':'FICTIONAL_AGGREGATE_HISTORICAL_DESTINATION',
                'binding_status':'CONSTRUCTED_PLACE_HISTORY_NOT_CURRENT_ACCESS',
                'world_request':{'operation':act,'addressed_party_ref':None,
                                 'material_object_ref':destination['site']},
                'fictional_adult_destination_basis':copy(destination),
                'anticipated_difference':None,'beneficiary_as_apprehended':None,
                'priority':None,'not_actor_self_account':True,'not_world_outcome':True,
                'source_grade':GRADE})
    return alts

def offer_historically_situated_object_invitations(actor,access,option,material_options=()):
    """Prospective dyadic course, not assent, access or a motive deduction.

    Join an already recruited formed course to the actor's own actual selected
    object inquiry and a currently present Other personally received in that
    inquiry. Never enumerate the objective institution or another psyche.
    Preserve generic and solo courses. Recent distinct actual inquiry receipts
    bound the extension (two objects, four peers each, at most eight choices).
    """
    if option.get('action')!='SING' or actor['id']!=access.actor:return []
    from .historical_formation import freeze_formation_courses, historical_form_standing
    from .historical_symbolic_means import performed_episode
    from .types import digest
    aid=actor['id']; clock=access.world_clock
    witnesses=freeze_formation_courses(actor,{'candidate_actions':[option],'clock':clock})
    formed={}
    for w in witnesses:
        f=actor['forms'].get(w['source_form_ref'])
        if f and historical_form_standing(actor,f):formed.setdefault(w['project_ref'],[]).append(w)
    if not formed:return []
    visible={c['material_object_ref']:c['id'] for c in access.cues
             if c.get('kind')=='material_object_present' and type(c.get('material_object_ref')) is str}
    peers={c['source_actor']:c['id'] for c in access.cues
           if c.get('kind')=='coactor_present' and type(c.get('source_actor')) is str and c['source_actor']!=aid}
    if not visible or not peers:return []
    # Recruit the incumbent material-investment reader's exact current
    # annotations, not another appraisal of the person's private history.
    material_rows={}
    for a in material_options:
        if a.get('grounds_status')=='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE' and a.get('operation')=='INSPECT':
            ref=a.get('world_request',{}).get('material_object_ref')
            if ref in visible:material_rows.setdefault(ref,[]).append(a)
    paths={}
    for p in actor.get('evidence_paths',[]):paths.setdefault(p.get('event'),[]).append(p)
    encounters={}
    for q in actor.get('object_encounters',[]):encounters.setdefault(q.get('event_ref'),[]).append(q)
    histories=[];seen=set()
    for ep in reversed(actor.get('lived_genesis_episodes',[])):
        ev=ep.get('event_ref'); ex=ep.get('experience_ref'); at=ep.get('clock')
        if (ep.get('actor')!=aid or ep.get('location')!=access.location or type(at) is not int or at>clock
                or ep.get('actor_felt_attempt')!='INSPECT' or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                or ep.get('selected_project_refs') or ep.get('selected_possible_end_trial_ref')
                or ep.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':ev,'experience':ex})):continue
        pp=paths.get(ev,[])
        if len(pp)!=1 or pp[0].get('experience_ref')!=ex:continue
        p=pp[0];w=p.get('pre_world_operative_policy_witness_analytic_only') or {};t=w.get('as_of_clock');opt=ep.get('selected_practical_option_ref')
        if (w.get('actor')!=aid or w.get('chosen_operation')!='INSPECT' or type(t) is not int or t>=at
                or not opt or p.get('practical_option_ref')!=opt or not performed_episode(actor,ep)):continue
        received=set(p.get('received_cue_refs',[]))&set(ep.get('received_sign_refs',[]))
        signs=ep.get('personally_perceived_sign_sources',[])
        source=[]
        for q in encounters.get(ev,[]):
            obj=q.get('material_object_ref');cue=q.get('perceived_cue_ref')
            if (obj not in visible or obj in seen or q.get('actor')!=aid or q.get('experience_ref')!=ex
                    or q.get('source_kind')!='performed_inspect' or q.get('personally_attempted_operation')!='INSPECT'
                    or cue not in received or q.get('id')!=stable_id('object_experience',{'actor':aid,'event':ev,'cue':cue,'object':obj})
                    or opt!=stable_id('object_practical_option',{'actor':aid,'clock':t,'operation':'INSPECT','object':obj})
                    or not any(s.get('cue_ref')==cue and s.get('kind')=='performed_inspect' and s.get('source_actor')==aid for s in signs)):continue
            source.append(q)
        if len(source)!=1:continue
        q=source[0];obj=q['material_object_ref']
        others={s['source_actor']:s['cue_ref'] for s in signs if s.get('kind')=='coactor_present'
                and s.get('source_actor') in peers and s.get('cue_ref') in received}
        if not others:continue
        histories.append((ep,p,q,others));seen.add(obj)
        if len(histories)==2:break
    out=[]
    for base in option.get('practical_alternatives',[]):
        pid=base.get('project_id');request=base.get('world_request',{})
        if (pid not in formed or base.get('grounds_status')!='AVAILABLE_SINGLE_PROJECT_COURSE'
                or base.get('binding_status')!='NO_ADDRESSED_PARTY' or request.get('addressed_party_ref') is not None
                or request.get('material_object_ref') is not None):continue
        for ep,p,q,others in histories:
            obj=q['material_object_ref']
            for other,old_presence in sorted(others.items())[:4]:
                basis={'actor':aid,'clock':clock,'location':access.location,'project_ref':pid,
                    'formed_course_sources':copy(formed[pid]),'inspection_episode_ref':ep['id'],
                    'inspection_event_ref':ep['event_ref'],'inspection_option_ref':ep['selected_practical_option_ref'],
                    'inspection_episode_digest':digest(ep),'inspection_path_digest':digest(p),
                    'object_encounter_ref':q['id'],'object_encounter_digest':digest(q),
                    'object_ref':obj,'other_ref':other,'prior_presence_ref':old_presence,
                    'current_presence_ref':peers[other],'current_object_ref':visible[obj],
                    'not_conscious_reason_or_current_permission':True}
                annotations=material_rows.get(obj,[])
                currents={k:copy(annotations[0][k]) for k in ('acquired_object_orientations','source_investment_refs',
                    'opposed_object_orientation_unresolved','acquired_reciprocal_material_meanings')
                    if len(annotations)==1 and k in annotations[0]}
                if currents:
                    basis['current_actor_object_investment_annotations']=copy(currents)
                row=copy(base);row.update(currents)
                row.update(option_id=stable_id('historical_object_invitation',basis),
                    grounds_status='HISTORICALLY_SITUATED_OBJECT_INVITATION',
                    binding_status='EXACT_OBJECT_AND_OTHER_NOT_ASSENT_OR_RIGHTS',
                    historical_object_invitation_basis=basis,
                    partner_consent='MUST_BE_INDEPENDENTLY_AUTHORED')
                row['world_request']['addressed_party_ref']=other
                row['world_request']['material_object_ref']=obj
                out.append(row)
                if len(out)==8:return out
    return out


def offer_addressed_lexical_alternatives(access,option,focal_refs):
    """One person's voluntary speech can be addressed, without a right to reply.

    Reuse existing unaddressed project/operation choices and focal presence.
    Address is not confidentiality: others may hear the actual utterance.
    """
    if option.get('action')!='SPEAK':return []
    peers=[]
    for cue in access.cues:
        if cue.get('id') not in focal_refs:continue
        other=(cue.get('source_actor') if cue.get('kind')=='coactor_present' else
               cue.get('visitor_ref') if cue.get('kind')=='visitor_vocal_partner' else None)
        if type(other) is str and other!=access.actor and not any(x[0]==other for x in peers):
            peers.append((other,cue['id']))
    out=[]
    for base in option.get('practical_alternatives',[]):
        request=base.get('world_request',{})
        if (request.get('operation')!='SPEAK' or request.get('addressed_party_ref') is not None
                or request.get('material_object_ref') is not None
                or base.get('binding_status') not in ('NO_ADDRESSED_PARTY','UNATTRIBUTED_OPERATION')):
            continue
        for other,cue_ref in peers[:8]:
            row=copy(base)
            row.update(option_id=stable_id('addressed_lexical_choice',{
                'actor':access.actor,'clock':access.world_clock,'base':base['option_id'],
                'recipient':other,'presence_cue':cue_ref}),
                binding_status='EXACT_CURRENT_VOLUNTARY_SPEECH_ADDRESS',
                grounds_status='POSSIBLE_ADDRESSED_LEXICAL_ACT',
                speech_address_presence_ref=cue_ref,
                no_reply_consent_confidentiality_or_truth_inferred=True)
            row['world_request']['addressed_party_ref']=other
            out.append(row)
    return out


def start_expectation(actor,practical_selection,experience,event_ref):
    """Record an anticipation at its actual time, NOT its objective success."""
    if not practical_selection or practical_selection.get('project_id') is None:
        return None
    expected=practical_selection.get('anticipated_difference')
    if expected is None:return None
    expected=validate_expected_difference(expected)
    ref=stable_id('expectation',{'actor':actor['id'],'event':event_ref,
                                 'option':practical_selection.get('option_id')})
    if any(x['id']==ref for x in actor.get('expectations',[])):
        raise ValueError('DUPLICATE_ACTOR_EXPECTATION')
    rec={'id':ref,'actor':actor['id'],'origin_event':event_ref,
         'origin_experience_ref':experience['ref'],
         'practical_option_id':practical_selection.get('option_id'),
         'project_id':practical_selection['project_id'],
         'anticipated_difference':expected,
         'state':'STILL_PENDING','appraisal_history':[],
         'known_to_actor':'NOT_ESTABLISHED_BY_MODEL_ATTEMPT',
         'objective_success':'NOT_INFERRED','other_paths':'UNKNOWN_NOT_OBSERVED',
         'source_grade':GRADE}
    if practical_selection.get('singing_course_context') is not None:
        rec['singing_course_context']=copy(practical_selection['singing_course_context'])
    from .particular_expectation import KEY,selected_context
    ctx=selected_context(actor,practical_selection,experience,event_ref)
    if ctx is not None:rec[KEY]=ctx
    actor.setdefault('expectations',[]).append(rec)
    return rec

def appraise_expected_difference(actor,experience,event_ref,proposal):
    """A fictional *actor-relative* revision requires ACTUALLY RECEIVED sign.

    A pending expectation may outlive its initiating world transaction. No
    missing sign is treated as refusal or disappointment; no sign proves cause.
    """
    ident=proposal.get('expectation_ref')
    prior=next((x for x in actor.get('expectations',[]) if x['id']==ident),None)
    if prior is None:raise ValueError('UNKNOWN_ACTOR_EXPECTATION')
    appraisal=proposal.get('appraisal')
    if appraisal not in APPRAISALS:raise ValueError('INVALID_ACTOR_EXPECTATION_APPRAISAL')
    sign=proposal.get('perceived_cue_ref')
    received={c.get('id') for c in experience.get('perceived_cues',[])
              if isinstance(c,dict) and type(c.get('id')) is str}
    if sign is not None and (type(sign) is not str or sign not in received):
        raise ValueError('EXPECTATION_APPRAISAL_SIGN_NOT_ACTOR_RECEIVED')
    if prior.get('singing_course_context') is not None:
        from .expectation_afterlife import received_singing_context,_singing_path,_one
        if (received_singing_context(actor,experience,prior['project_id'])!=prior['singing_course_context']
                or not _singing_path(actor,_one([p for p in actor.get('evidence_paths',[]) if p.get('event')==prior.get('origin_event')]),prior['project_id'],prior['singing_course_context'])):
            raise ValueError('SINGING_APPRAISAL_WRONG_COURSE')
        if sign is not None and not any(c.get('id')==sign and c.get('kind')==('own_contribution_payment' if prior['singing_course_context']['kind']=='REMUNERATED_SINGING' else 'performed_sing') and c.get('source_actor')==actor['id'] for c in experience.get('perceived_cues',[])):
            raise ValueError('SINGING_APPRAISAL_WRONG_SIGN')
    if appraisal!='STILL_PENDING' and sign is None:
        raise ValueError('EXPECTATION_APPRAISAL_NEEDS_ACTUAL_SIGN')
    if appraisal=='STILL_PENDING' and sign is None and not experience.get('participated'):
        raise ValueError('EXPECTATION_PENDING_WITHOUT_EXPOSURE')
    receipt={'event':event_ref,'experience_ref':experience['ref'],
             'perceived_cue_ref':sign,'appraisal':appraisal,
             'actual_received_sign_refs':sorted(received),
             'appraised_sign_tags':sorted({str(t).casefold()
                 for c in experience.get('perceived_cues',[]) if c.get('id')==sign
                 for t in c.get('tags',[]) if type(t) is str}),
             'observer_causal_attribution':'NOT_ESTABLISHED',
             'objective_success':'NOT_INFERRED','grade':GRADE,
             'actor_interpretation_not_world_truth':True}
    from .particular_expectation import KEY,current_basis
    if KEY in prior:
        basis=current_basis(actor,prior,experience,event_ref,sign)
        if basis is None or any(a.get('perceived_cue_ref')==sign for a in prior['appraisal_history']):
            raise ValueError('PARTICULAR_ADDRESS_APPRAISAL_UNQUALIFIED_RECEIPT')
        receipt['particular_address_appraisal_basis']=basis
    prior['appraisal_history'].append(receipt)
    prior['state']=appraisal
    return {'kind':'APPRAISE_EXPECTED_DIFFERENCE','expectation':ident,
            'state':appraisal,'grade':GRADE}


def start_selected_expectations(actor, selection, experience, event_ref):
    """One performed operation may serve multiple ACTUALLY selected ends.

    Reuse the existing expectation writer. Never allocate unselected pooled
    possibilities, or synthesize project identity from array order. No claim
    of fulfillment, motive or actual conscious expectation follows.
    """
    if not selection:return []
    if selection.get('project_id') is not None:
        one=start_expectation(actor,selection,experience,event_ref)
        return [one] if one is not None else []
    selected=selection.get('selected_project_refs',[])
    courses=selection.get('selected_expectation_courses',[])
    if not courses:return []
    shared_target=selection.get('world_request',{}).get('addressed_party_ref')
    if (experience.get('own_practical_selection')!=selection
            or selection.get('actor')!=actor.get('id')
            or selection.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or selection.get('possible_end_trial') is not None
            or len(selected)<2 or len(selected)!=len(set(selected))
            or (shared_target is not None and experience.get('own_action') not in ('CARE','FEED'))
            or selection.get('world_request',{}).get('material_object_ref') is not None
            or len({c['project_id'] for c in courses})!=len(courses)):
        raise ValueError('PLURAL_EXPECTATION_SELECTION_UNQUALIFIED')
    # Validate all associations before writing any.
    for c in courses:
        p=[p for p in actor.get('projects',[]) if p.get('id')==c['project_id']]
        if (c['project_id'] not in selected or len(p)!=1
                or experience.get('own_action') not in p[0].get('means',[])
                or p[0].get('addressed_party_ref')!=shared_target
                or validate_expected_difference(p[0].get('expected_difference'))!=c['anticipated_difference']):
            raise ValueError('PLURAL_EXPECTATION_COURSE_CONTRADICTION')
        ident=stable_id('practical_option',{'actor':actor['id'],
            'clock':selection['as_of_clock'],'action':experience['own_action'],
            'project_ref':c['project_id'],'expected_difference':c['anticipated_difference'],
            'addressed_party_ref':shared_target})
        if ident!=c['option_id']:
            raise ValueError('PLURAL_EXPECTATION_OPTION_CONTRADICTION')
        if any(e.get('id')==stable_id('expectation',{'actor':actor['id'],
                  'event':event_ref,'option':ident}) for e in actor.get('expectations',[])):
            raise ValueError('DUPLICATE_ACTOR_EXPECTATION')
    out=[]
    for c in courses:
        e=start_expectation(actor,c,experience,event_ref)
        e['shared_selected_operation_ref']=selection['option_id']
        e['shared_selected_project_refs']=copy(selected)
        out.append(e)
    return out
