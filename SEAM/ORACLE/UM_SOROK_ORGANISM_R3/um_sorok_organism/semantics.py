"""LLM is a generative semantic component, never an owner of world/actor truth.
Dependency injection allows any externally authorized LLM. Offline fallback is
explicitly coarse heuristic fiction, not an LLM and not a human learning law.
"""
from typing import Protocol, Callable
from .types import copy, stable_id, digest, GRADE
from .preproject_agency import fallback_nonproject_orientation, fallback_nonproject_deferral
from .prospective_horizon import select_bounded_exploratory_trial
from .distributed_power import choose_uncompelled_assistance
from .practical_inquiry import choose_grounded_public_inquiry
from .material_investments import choose_qualified_material_care
from .unintended_goods import one_sourcefree_provisional_end
from .expectation_afterlife import conservative_appraisal_proposal
from .co_regulation_history import sourcefree_revision_proposal
from .plural_care_paths import (
    choose_one_grounded_plural_acquisition, propose_one_reopening,
    plural_addressed_signal_choice)
from .caregiving_practice import choose_independent_repeat_feeding
from .cultural_mediation import choose_culturally_situated_object_inquiry
from .food_access_struggle import choose_food_petition
from .institutional_procedure_learning import one_bounded_proposal
from .material_dependency_history import choose_lived_material_counterpath
from .livelihood_history import sourcefree_relief_recruitment
from .ordinary_occasions import OPERATIONS as OCCASION_OPERATIONS, ACTIVITIES as OCCASION_ACTIVITIES

class SemanticProvider(Protocol):
    def propose(self,task:str,packet:dict)->dict: ...

class CallbackLLMProvider:
    """Adapter for an external model callback with JSON-in/JSON-out.
    No API calls are assumed or secretly made. Caller supplies implementation.
    """
    def __init__(self,fn:Callable[[str,dict],dict]):self.fn=fn
    def propose(self,task,packet):
        response=self.fn(task,copy(packet))
        if not isinstance(response,dict):raise TypeError('LLM_MUST_RETURN_STRUCTURED_DICT')
        if response.get('task') not in (None,task):raise ValueError('MODEL_TASK_MISMATCH')
        return copy(response)

class HeuristicSemanticProvider:
    """Always available incomplete sourcefree substitute, kept visible in receipts."""
    grade='SOURCEFREE_RULE_BASED_PLACEHOLDER_NO_LLM'
    def propose(self,task,packet):
        if task=='actor_attempt':
            # The sourcefree fallback must not dispose of a historically
            # particular object merely because disposal is permitted.
            possibilities=[q for q in packet.get('options',[])
                if q['action'] not in ('RECYCLE_OBJECT','USE_BODILY_SUPPORT') and q['action'] not in OCCASION_OPERATIONS]
            # The generic fallback may sing or rest, but must not consent to
            # or enact a particular finite arrangement merely because it exists.
            for i,q in enumerate(possibilities):
                if q['action'] not in OCCASION_ACTIVITIES|{'INSPECT','ORIENT'}:continue
                old=q.get('practical_alternatives',[])
                exact_grounds={'ACTOR_LOCAL_ORDINARY_OCCASION_COURSE',
                    'ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION','ACTOR_ACCESSIBLE_AMBIENT_ORIENTATION'}
                if not any(v.get('grounds_status') in exact_grounds for v in old):continue
                row=copy(q)
                row['practical_alternatives']=[v for v in old if v.get('grounds_status') not in exact_grounds]
                ids={v.get('project_id') for v in row['practical_alternatives']}
                row['project_courses']=[v for v in row.get('project_courses',[])
                    if v['project_id'] in ids]
                possibilities[i]=row
            if not possibilities:return {'task':task,'action':'WAIT','basis':['NONE']}
            # The other person's independent learned practical repertoire can
            # propose FEED after a signal. This is not the signal author's
            # command, and absence of material food still blocks the world.
            repeated_feed=choose_independent_repeat_feeding(
                possibilities,packet.get('requesting_actor'),
                packet.get('requesting_action'))
            if repeated_feed:
                return {'task':task,**repeated_feed}
            # deliberately choose among actually available options; does not mint actions.
            if possibilities[0].get('psychodynamic_status')=='UNRESOLVED_CONTRADICTION':
                # This is a declared primitive *deferral* policy, not proof
                # that any human with conflict necessarily freezes or avoids.
                available={o['action'] for o in possibilities}
                if 'WAIT' in available:
                    return {'task':task,'action':'WAIT','basis':['SOURCEFREE_HEURISTIC_CONFLICT_DEFERRAL'],
                            'semantic_grade':self.grade}
            # Under immediate need, an actual differentiated relational
            # history may give a *particular* caregiver a meaningful address.
            # Let that history be considered before generic ORIENT, but never
            # over a live contrary current, competing project or unresolved
            # plural relation. The Other's willingness remains unknown.
            historical_signal=plural_addressed_signal_choice(
                possibilities,packet.get('actor',{}).get('body',{}))
            if historical_signal:
                return {'task':task,**historical_signal}
            # The embodied child's acquired, nonpropositional anticipation may
            # alter a future attempt without first inventing an adult project.
            # When rival currents coexist, this heuristic MUST NOT decide.
            orientation=fallback_nonproject_orientation(possibilities)
            if orientation:
                return {'task':task,**orientation}
            # The first R8 code review found that merely recording learned
            # negative pressure would let the older default still select it.
            # This bounded policy MAY defer if an acquired tacit WITHHOLD or
            # unresolved contradiction has no uncontested nonproject approach.
            deferral=fallback_nonproject_deferral(possibilities)
            if deferral:
                return {'task':task,**deferral}
            # Actual historical alternatives can organize provisional action
            # before a settled purpose exists. An experienced future occasion
            # might create a new motive, but this selection does not assert one.
            trial=select_bounded_exploratory_trial(possibilities)
            if trial:
                return {'task':task,**trial}
            # A previously witnessed reciprocal signal can be tried again,
            # without assigning an enduring attachment or commandeering the
            # responder. Actor's body bounds the immediate offline proposal.
            assisted=choose_uncompelled_assistance(
                possibilities,packet.get('actor',{}).get('body',{}))
            if assisted:
                return {'task':task,**assisted}
            inquiry=choose_grounded_public_inquiry(possibilities)
            if inquiry:
                return {'task':task,**inquiry}
            collective=choose_food_petition(possibilities)
            if collective:
                return {'task':task,**collective}
            materially_possible=choose_lived_material_counterpath(possibilities)
            if materially_possible:
                return {'task':task,**materially_possible}
            funded_relief=sourcefree_relief_recruitment(possibilities)
            if funded_relief:
                return {'task':task,**funded_relief}
            object_action=choose_qualified_material_care(possibilities)
            if object_action:
                return {'task':task,**object_action}
            # A publicly demonstrated actual object may become worth
            # investigating before the child has a name for the thing.
            # This heuristic cannot force other people to speak or select an
            # unseen referent; it abstains on rivals and live projects.
            cultural=choose_culturally_situated_object_inquiry(possibilities)
            if cultural:
                return {'task':task,**cultural}
            from .psychodynamics import choose_relational_coenactment
            coenactment=choose_relational_coenactment(possibilities,packet.get('actor',{}).get('body',{}))
            if coenactment and packet.get('requesting_actor') is None:
                return {'task':task,**coenactment}
            # Select at most one historically available undertaking, not the
            # pooled basis of all projects that share the chosen operation.
            # This deterministic priority/tie policy is fictional fallback,
            # NOT an empirically recovered conscious motive.
            option=possibilities[0]
            courses=option.get('project_courses',[])
            bindable={a['project_id'] for a in option.get('practical_alternatives',[])
                      if a.get('project_id') is not None
                      and a.get('binding_status')!='UNBOUND_PARTY_NOT_PRESENT'}
            available=[c for c in courses if c['project_id'] in bindable]
            if available:
                selected=sorted(available,key=lambda x:(
                    -x.get('priority',.5),str(x['project_id'])))[0]
                project_ref=selected['project_id']
            else:
                project_ref=None
            alternative=next((a for a in option.get('practical_alternatives',[])
                 if a.get('project_id')==project_ref),None)
            return {'task':task,'action':option['action'],
                    'project_id':project_ref,
                    **({'practical_option_id':alternative['option_id']}
                        if alternative else {}),
                    'purpose_selection_grade':('HEURISTIC_PROJECT_COURSE_CHOSEN'
                         if project_ref is not None else 'NO_ASSIGNED_PROJECT_END'),
                    'basis':option.get('basis',[]),'semantic_grade':self.grade}
        if task=='development':
            experience=packet.get('experience',{})
            action=experience.get('own_action')
            status=experience.get('status')
            cues=experience.get('perceived_cues',[])
            # Sourcefree fallback can now turn a real lived bodily transition
            # into a PROVISIONAL nonverbal proposal, even when the actor was
            # the recipient of care rather than a voluntary co-performer.
            # A live LLM receives the same evidence-grade candidates and may
            # instead nominate no change. No adult end/idea is inferred.
            lived=copy(packet.get('historically_proposed_preproject',[]))
            # P004/P011/P023: only a jointly source-qualified earlier
            # interruption and later received bodily benefit can propose a
            # novel possible end. This is NOT an immediate acquired motive.
            genetic=packet.get('historically_possible_genetic_ends',[])
            if (len(genetic)==1 and not genetic[0].get('dependency_loss_basis')
                    and not genetic[0].get('productive_vocal_basis')):
                lived.append(copy(genetic[0]))
            joint=packet.get('historically_possible_joint_practices',[])
            if len(joint)==1:
                lived.append(copy(joint[0]))
            care=packet.get('historically_possible_care_practices',[])
            if len(care)==1:
                lived.append(copy(care[0]))
            cultural=packet.get('historically_possible_cultural_references',[])
            if len(cultural)==1:
                lived.append(copy(cultural[0]))
            revisions=packet.get('historically_possible_cultural_revisions',[])
            if len(revisions)==1:
                lived.append(copy(revisions[0]))
            vocal=packet.get('historically_possible_social_vocal_development',[])
            if len(vocal)==1:
                lived.append(copy(vocal[0]))
            lived+=choose_one_grounded_plural_acquisition(
                packet.get('historically_possible_plural_care',[]))
            lived+=propose_one_reopening(
                packet.get('historically_possible_reopened_care',[]))
            lived+=sourcefree_revision_proposal(
                packet.get('historically_possible_co_regulation_revision',[]))
            lived+=one_bounded_proposal(
                packet.get('historically_possible_public_procedure_learning',[]))
            if status not in ('PERFORMED','PARTIAL'):
                return {'task':task,'candidates':lived,'semantic_grade':self.grade}
            relation_candidates=lived+copy(
                [p for p in packet.get('historically_proposed_functional',[])
                 if not p.get('dissimilar_means_basis')])
            relation_candidates+=one_sourcefree_provisional_end(
                packet.get('historically_possible_incidental_goods',[]),
                {'possible_ends':packet.get('actor_possible_ends',[])})
            relation_candidates+=conservative_appraisal_proposal(
                packet.get('historically_possible_delayed_appraisals',[]))
            other=experience.get('reciprocated_partner')
            if other and cues:
                # A genuinely performed joint occurrence can leave a trace and
                # a tentative expectation; it does NOT prove love, approval,
                # relational investment, or a stable shared competency.
                relation_candidates.append({'kind':'TRACE',
                    'content':'coactivity occurred; its future meaning remains undetermined',
                    'manifestation':'joint_activity_contingency_possible',
                    'cue_terms':[other,'coactivity']})
                relation_candidates.append({'kind':'CHANGE_OTHER_MODEL',
                    'other_ref':other,'hypothesis':'shared participation with '+other+
                    ' has recently occurred; future participation remains uncertain',
                    'confidence':'tentative'})
            # A prior sensed possibility can become a provisional practical
            # end only in a DIFFERENT experienced event. The first act was
            # exploratory, not retroactively undertaken for the later end.
            tags={str(tag).lower() for cue in cues
                  for tag in cue.get('tags',[])}
            # The exact actor-issued prospective trial is itself an attempt,
            # NOT a later independent uptake. This analytic-only selection
            # receipt is produced by runtime._actor_plan, not the model.
            # A custom model still meets the non-bypassable admission guard.
            current_trial=((packet.get('selected_purpose_analytic_only') or {})
                .get('status')=='ACTOR_POLICY_PROVISIONAL_END_TRIAL_NOT_DURABLE_MOTIVE')
            for candidate in ([] if current_trial else packet.get('actor_possible_ends',[])):
                if candidate.get('productive_vocal_basis') is not None:
                    # A positive historical end is not automatically taken up.
                    # Its exact later-course candidate is available to the semantic provider.
                    continue
                if candidate.get('incidental_object_end_basis') is not None:
                    qualified=[q for q in packet.get('historically_possible_incidental_takeup',[])
                               if q['possible_end_ref']==candidate['id']]
                    if len(qualified)==1:
                        q=qualified[0]
                        relation_candidates.append({
                            'kind':'TAKE_UP_POSSIBLE_END',
                            'possible_end_ref':candidate['id'],
                            'means':copy(candidate['possible_means']),
                            'priority':.32,
                            'later_perceived_cue_ref':q['later_perceived_cue_ref'],
                            'incidental_takeup_basis':copy(q)})
                        break
                    continue
                if (candidate.get('status')=='POSSIBLE_NOT_ACQUIRED_MOTIVE'
                        and candidate.get('origin_event')!=packet.get(
                             'historical_psychodynamic_context',{}).get('objective_event_ref')
                        and tags & {str(x).lower() for x in candidate.get('cue_terms',[])}):
                    # The fallback may name an actually received later sign.
                    # It may never make up an unseen cue or confer knowledge
                    # of why that sign became psychically important.
                    matching_sign=next((cue.get('id') for cue in cues
                        if type(cue.get('id')) is str and
                        {str(t).lower() for t in cue.get('tags',[])}
                        & {str(t).lower() for t in candidate.get('cue_terms',[])}),None)
                    relation_candidates.append({
                        'kind':'TAKE_UP_POSSIBLE_END',
                        'possible_end_ref':candidate['id'],
                        'means':copy(candidate['possible_means']),
                        'priority':.32,
                        **({'later_perceived_cue_ref':matching_sign}
                            if matching_sign is not None else {}),
                    })
                    break
            if action in ('PRACTICE','SING','JOIN','MAKE_SPACE') and cues:
                # Existing forms can generalize in scope rather than minting
                # endlessly duplicated skills. This is a provisional fictional
                # hypothesis and requires *actual* actor participation.
                forms=packet.get('selected_constitution',{}).get('recruited',[])
                all_forms=packet.get('actor_forms',{})
                origin=next((f for f in all_forms.values() if action in f.get('enables',[])
                       and f.get('kind')=='PRACTICE'),None)
                if origin:
                    old=origin.get('scope',{}).get('locations',[])
                    place=packet['actor']['location']
                    if old and place not in old:
                        return {'task':task,'candidates':[{'kind':'CHANGE_RECRUITMENT_SCOPE',
                            'form_id':origin['id'], 'new_scope':{'locations':sorted(set(old+[place]))}}]+relation_candidates,
                            'semantic_grade':self.grade}
                    return {'task':task,'candidates':[{'kind':'CHANGE_STRENGTH',
                          'form_id':origin['id'],'delta':.04}]+relation_candidates, 'semantic_grade':self.grade}
                fid=stable_id('form',{'actor':packet['actor']['id'],'act':action,'clock':packet['clock']})
                form={'id':fid,'kind':'PRACTICE','content':'practiced '+action.lower(),
                      'cues':sorted({tag for cue in cues for tag in cue.get('tags',[])}|{action.lower()}),
                      'enables':[action], 'scope':{'locations':[packet['actor']['location']]},
                      'strength':.45,'access':'tacit','lifecycle':'ACTIVE','body_min':.1,
                      'origin':[],'grade':GRADE}
                candidates=[{'kind':'ADD_FORM','form':form}]
                if action=='SING':
                    previous=next((f for f in all_forms.values() if 'PRACTICE' in f.get('enables',[])),None)
                    if previous:
                        candidates.append({'kind':'LINK_FORMS',
                            'source':previous['id'],'target':fid,'relation':'SUPPORTS'})
                    # A first performed song may expose an unanticipated
                    # *possible end*. It is NOT yet why the person acted.
                    # Only a later experienced episode can give it project
                    # status, and neither step asserts an empirical human law.
                    received=next((q.get('id') for q in cues
                         if type(q.get('id')) is str and q.get('id')),None)
                    if received:
                        candidates.append({'kind':'NOTICE_POSSIBLE_END',
                            'perceived_cue_ref':received,
                            'possible_object':'explore whether a rhythm can continue',
                            'possible_means':['SING','PRACTICE'],
                            'cue_terms':['sing','rhythm']})
                return {'task':task,'candidates':candidates+relation_candidates,'semantic_grade':self.grade}
            if action=='SIGNAL' and cues:
                return {'task':task,'candidates':[{'kind':'TRACE','manifestation':'contingent reply possible',
                       'cue_terms':['signal','care']}]+relation_candidates, 'semantic_grade':self.grade}
            return {'task':task,'candidates':relation_candidates,'semantic_grade':self.grade}
        if task=='blind_adult_interview':
            # A sourcefree fallback has no independently generated survey
            # response law. Silence is preferable to resurrecting the
            # questionnaire-keyed cached answer as a false blind success.
            return {'task':task,'responses':{},
                'status':'NO_INDEPENDENT_FALLBACK_INTERVIEW_EVALUATOR',
                'semantic_grade':self.grade}
        if task=='family_pathway_selection':
            # No arbitrary first-candidate selection or assumed maternal will.
            return {'task':task,'pathway_id':None,'semantic_grade':self.grade}
        if task=='adult_constructor':
            target=packet['pseudo_respondent']
            answers=target.get('answers',{})
            forms=[];projects=[]
            for question,answer in sorted(answers.items()):
                # NOT an inference of actual respondent psyche; fictional hypothesis
                # of interpretive means. The question remains part of admission lineage.
                fid=stable_id('belief',{'q':question,'a':answer,'id':packet['actor_id']})
                forms.append({'id':fid,'kind':'MEDIATOR','functional_role':'INTERPRETIVE_ORIENTING',
                    'content':f'fictional interpretive stance regarding {question}: {answer}',
                    'cues':[str(question).lower(),'survey','interview'],
                    'enables':['SPEAK'], 'scope':{},'strength':.55,'access':'articulated',
                    'lifecycle':'ACTIVE','body_min':0,'origin':[], 'object':question,
                    'asserted_answer':answer,'grade':'FICTIONAL_ABDUCTIVE_INITIALIZATION'})
            seeded=target.get('fictional_seed',{})
            # A thin explicitly fictional input has no stored answer to
            # imitate. Reuse seeded practices/projects where supplied;
            # otherwise one openly provisional ordinary-life undertaking
            # makes the offline entrance executable, not empirically true.
            if (not answers and packet.get('input_kind') in
                    ('THIN_BIOGRAPHY','AUTHORED_WORLD_HISTORY')
                    and not seeded.get('acquired_forms') and not seeded.get('projects')):
                seeded=copy(seeded)
                seeded['projects']=[{'object':'sustain ordinary embodied life',
                                     'means':['REST'],'priority':.5}]
            for i,spec in enumerate(seeded.get('acquired_forms',[])):
                fid=stable_id('seed_form',{'actor':packet['actor_id'],'i':i,'spec':spec})
                forms.append({'id':fid,'kind':spec.get('kind','PRACTICE'),
                  'functional_role':spec.get('functional_role','EMBEDDING_RELATION'),
                  'content':spec.get('content','fictionally acquired operation'),
                  'cues':spec.get('cues',[]),'enables':spec.get('enables',[]),
                  'scope':spec.get('scope',{}),'strength':spec.get('strength',.5),
                  'access':spec.get('access','tacit'),'lifecycle':'ACTIVE',
                  'body_min':spec.get('body_min',.1),'object':spec.get('object'),
                  'tendencies':spec.get('tendencies',[]),
                  'grade':'EXPLICIT_FICTIONAL_BACKFILL_NOT_SURVEY_INFERENCE'})
            for p in seeded.get('projects',[]):
                projects.append({'id':stable_id('seed_project',{'actor':packet['actor_id'],'p':p}),
                  'object':p.get('object','continued life'),
                  'means':p.get('means',[]),'priority':p.get('priority',.5),
                  'cue_terms':p.get('cue_terms',[]),'status':'active',
                  'origin':['fictional_seed:'+packet['actor_id']],
                  **{k:copy(p[k]) for k in ('expected_difference','addressed_party_ref')
                     if k in p}})
            # Explicit fictional-backfill link geometry. Indexes point only to
            # the extra seeded forms, never to empirical question-answer forms.
            seeded_forms=forms[len(answers):]
            seeded_links=[]
            for edge in seeded.get('links',[]):
                left,right=edge.get('source_index'),edge.get('target_index')
                if not isinstance(left,int) or not isinstance(right,int) or left<0 or right<0 or left>=len(seeded_forms) or right>=len(seeded_forms):
                    raise ValueError('INVALID_FICTIONAL_RELATION_SEED')
                seeded_links.append({'source':seeded_forms[left]['id'],
                    'target':seeded_forms[right]['id'],
                    'relation':edge['relation'], 'contexts':edge.get('contexts',[]),
                    'grade':'FICTIONAL_BACKFILL_HYPOTHESIS'})
            # Motif source indices identify explicit fictional seeded forms,
            # never answer-derived forms. Reject unsupported/forged indices.
            motifs=[]
            for i,m in enumerate(seeded.get('relational_motifs',[])):
                refs=m.get('source_indices')
                if (type(refs) is not list or not 2<=len(refs)<=4 or
                    any(type(k) is not int or k<0 or k>=len(seeded_forms) for k in refs) or
                    len(set(refs))!=len(refs)):
                    raise ValueError('INVALID_FICTIONAL_MOTIF_SEED')
                mx=copy(m)
                mx.pop('source_indices',None)
                mx['source_forms']=[seeded_forms[k]['id'] for k in refs]
                mx['id']=stable_id('seed_motif',{'actor':packet['actor_id'],'i':i,'motif':m})
                effects=[]
                for e in m.get('effects',[]):
                    item=copy(e)
                    for key,index in (('source','source_index'),('target','target_index'),
                                      ('target_form','target_form_index')):
                        if index in item:
                            n=item.pop(index)
                            if type(n) is not int or n<0 or n>=len(seeded_forms):
                                raise ValueError('INVALID_FICTIONAL_MOTIF_SEED')
                            item[key]=seeded_forms[n]['id']
                    effects.append(item)
                mx['effects']=effects
                mx['origin']=['fictional_seed:'+packet['actor_id']]
                motifs.append(mx)
            projects.append({'id':'project:ordinary_life','object':'maintain everyday life',
                 'means':['REST','EAT','WORK','CARE','FEED'],'priority':.42,'cue_terms':['home','work'],
                 'status':'active','origin':[]})
            return {'task':task,'forms':forms,'links':seeded_links,'relational_motifs':motifs,'projects':projects,
                    'fictional_backfill':{'summary':'Compressed possible adult life; no source respondent history identified',
                      'coverage':'HYPOTHETICAL','unknown':['specific childhood scenes']},
                    'semantic_grade':self.grade}
        if task=='expression':
            e=packet['actual']
            return {'task':task,'speech':None,'surface':f"{e['action'].lower()} — {e['outcome'].lower().replace('_',' ')}",
                    'semantic_grade':self.grade}
        raise ValueError('UNSUPPORTED_SEMANTIC_TASK:'+task)

def _semantic_private_settlement_projection(value):
    """Remove the new RŪḤ audit-only settlement detail at the model boundary.

    The actor-facing development packet intentionally carries personal
    episode handles. Full forms and graph evidence may also enter a later
    packet; redact their nested objective receipts, without mutating native
    state or changing the actor's own actually received signs. Keep the
    stable source handle only. This is not a general privacy certification.
    """
    if isinstance(value,list):
        return [_semantic_private_settlement_projection(q) for q in value]
    if isinstance(value,dict):
        out={}
        for k,v in value.items():
            if (k in ('objective_settlements','objective_work_obstruction','objective_work_reopening','objective_care_exploration','objective_plural_care_configuration')
                    and isinstance(v,dict)
                    and (v.get('not_actor_accessible_account_or_current_work_permission') is True
                         or v.get('not_actor_knowledge_of_hidden_cause') is True)):
                out[k]={'id':v.get('id'),'audit_only_details_withheld':True}
            else:out[k]=_semantic_private_settlement_projection(v)
        return out
    return value


class ValidatingSemanticService:
    def __init__(self,provider=None): self.provider=provider or HeuristicSemanticProvider()
    def proposal(self,task,packet):
        # Analytic work/care settlement receipts belong to the native
        # qualification owner, not the semantic constructor. Preserve all
        # local handles used for exact subsequent admission.
        from .historical_work_care import project_recurrent_work_care_semantic_packet
        projected=_semantic_private_settlement_projection(project_recurrent_work_care_semantic_packet(packet))
        if task=='actor_attempt':
            # An issued exercise binds the native basis, not its lossy semantic
            # projection. Retain both identities without exposing the audit data.
            original={f['id']:f for f in packet.get('situated',{}).get('recruited',[]) if isinstance(f,dict) and 'id' in f}
            for f in projected.get('situated',{}).get('recruited',[]):
                raw=original.get(f.get('id'),{}).get('historical_formation')
                visible=f.get('historical_formation')
                if isinstance(raw,dict) and isinstance(visible,dict) and raw!=visible:
                    f['historical_formation_projection_witness']={'native_digest':digest(raw),'projected_digest':digest(visible)}
        out=self.provider.propose(task,projected)
        if not isinstance(out,dict):raise ValueError('BAD_SEMANTIC_PACKET')
        if (task=='actor_attempt' and 'action' not in out
                and 'practical_option_id' not in out
                and 'possible_end_trial_id' not in out):
            raise ValueError('NO_ACTION_OR_PRACTICAL_OPTION')
        if task=='development' and not isinstance(out.get('candidates'),list):raise ValueError('BAD_DEVELOPMENT_CANDIDATES')
        return out
