"""H01-M1: candidate-specific fictional formation in the incumbent form owner.

This is a qualification operation, not a second psyche, model or event store.
A model constructs meanings; only actual actor-local ancestry can anchor their
operative discriminants and means. A receipt does not verify the truth of a
personal interpretation or establish an empirical developmental law.
"""
from .types import copy, GRADE, stable_id, digest
from .practical_difference import validate_expected_difference
from math import isfinite
from contextvars import ContextVar
from .historical_symbolic_means import performed_episode, qualify_symbolic_means
from .relational_metabolism import RELATIONS, link_ref


# The existing composition graph actually consumes these relations. A novel
# meaning may change another form's situated efficacy without directly
# enabling a new motor/social operation. Nonoperative descriptive relation
# kinds remain available in the existing source-link grammar, not this claim.
RECONSTITUTIVE_RELATIONS=frozenset({'RECRUITS','SUPPORTS','ACTIVATES','REINFORCES',
                                  'INHIBITS','SUPPRESSES','COMPETES'})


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




def _get(owner,key,default=None):
    return owner.get(key,default) if isinstance(owner,dict) else getattr(owner,key,default)


def _unique(rows):return rows[0] if len(rows)==1 else None


def _formed_course_semantic_witness(form):
    """Small as-of semantic substance, not a hash of a mutable whole form."""
    content=form.get('content')
    if type(content) is not str or not content.strip():return None
    return {'content':content,'kind':form.get('kind'),
            'not_a_conscious_self_account':True}


def _valid_formed_course_semantic_witness(w):
    return (isinstance(w,dict) and set(w)=={'content','kind','not_a_conscious_self_account'}
            and type(w['content']) is str and bool(w['content'].strip())
            and (w['kind'] is None or type(w['kind']) is str)
            and w['not_a_conscious_self_account'] is True)


def freeze_formation_courses(actor,situated):
    """Compact pre-world handles to actual formed project courses in composition.

    An eligible source is not necessarily the reason a policy chooses it. Only
    the particular subsequently selected, performed and personally received
    course may become an enacted source. No extra model invocation or state owner.
    """
    rows=[]
    for option in situated.get('candidate_actions',[]):
        for course in option.get('project_courses',[]):
            pid=course['project_id']
            for tag in course.get('recruitment_basis',[]):
                if not tag.startswith('FORM_LINK:'):continue
                fid=tag[len('FORM_LINK:'):];f=actor['forms'].get(fid,{})
                basis=f.get('historical_formation')
                if not basis:continue
                link=_unique([l for l in actor.get('activity_links',[]) if l.get('source')==fid
                    and l.get('target')==pid and l.get('relation')=='RECRUITS_ACTIVITY'
                    and l.get('evidence')==basis])
                if link is None:continue
                row={'actor':actor['id'],'source_form_ref':fid,'project_ref':pid,
                     'operation':option['action'],'formation_digest':digest(basis),
                     'link_digest':digest(link),'at_choice_clock':situated['clock'],
                     'not_policy_reason_or_self_knowledge':True}
                meaning=_formed_course_semantic_witness(f)
                if meaning is not None:row['semantic_substance_at_choice']=meaning
                from .activity import project_refunctioning_at_choice
                project=_unique([p for p in actor.get('projects',[]) if p.get('id')==pid])
                if project is None:continue
                revision=project_refunctioning_at_choice(project,fid,option['action'],situated['clock'])
                if revision is False:continue
                if revision is not None:row['project_refunctioning_at_choice']=revision
                if row not in rows:rows.append(row)
    return rows


def exercised_formation_source_rows(owner,form,location,before_clock,episode_refs=None):
    """Read exact prior independently settled own exercise of a formed course.

    This is a different warrant from the method/period owner: a situated
    project act is not aggregate practice, and a mere invitation is not an
    independently performed course. Historical use does not grant current
    opportunity, make the source consciously accessible, or dictate a sequel.
    """
    aid=_get(owner,'id',_get(owner,'actor'));basis=form.get('historical_formation')
    if not basis or form.get('actor')!=aid or type(before_clock) is not int:return []
    fid=form['id'];projects=_get(owner,'projects',[]);links=_get(owner,'activity_links',[])
    paths=_get(owner,'evidence_paths',[]);episodes=_get(owner,'lived_genesis_episodes',[])
    view={'id':aid,'evidence_paths':paths,'participation_history':_get(owner,'participation_history',[])}
    rows=[]
    for ep in episodes:
        ids=ep.get('selected_project_refs',[]);op=ep.get('actor_felt_attempt')
        if (ep.get('actor')!=aid or ep.get('location')!=location or type(ep.get('clock')) is not int
                or ep['clock']>=before_clock or ep.get('event_ref')==basis.get('event')
                or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                or ep.get('selected_possible_end_trial_ref') or not ids
                or (episode_refs is not None and ep.get('id') not in episode_refs)):continue
        ev=ep['event_ref'];ex=ep['experience_ref']
        if ep.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':ev,'experience':ex}):continue
        path=_unique([p for p in paths if p.get('event')==ev and p.get('experience_ref')==ex])
        if (not path or path.get('selected_project_refs')!=ids or not path.get('practical_option_ref')
                or path['practical_option_ref']!=ep.get('selected_practical_option_ref')):continue
        purpose=path.get('purpose_status');plural=purpose=='ACTOR_POLICY_SELECTED_MULTIPLE_PROJECT_COURSES'
        if plural:
            # A selected set, not a list of merely available purposes. Only
            # the tested unaddressed, non-object WORK scope is generalized.
            if (op!='WORK' or type(ids) is not list or not 2<=len(ids)<=8
                    or any(type(x) is not str for x in ids) or len(set(ids))!=len(ids)
                    or ep.get('selected_addressed_party_ref') is not None or ep.get('selected_material_object_ref') is not None
                    or path['practical_option_ref']!=stable_id('joint_practical_option',{'actor':aid,'clock':ep['clock']-1,
                        'action':op,'projects':sorted(ids)}) or not performed_episode(view,ep)):continue
            complete=True
            for pid in ids:
                p=_unique([p for p in projects if p.get('id')==pid])
                if not p or op not in p.get('means',[]):complete=False;break
                own=_unique([a for a in p.get('operational_history',[]) if a.get('event')==ev
                    and a.get('project')==pid and a.get('operation')==op and a.get('performed_status')=='PERFORMED'
                    and a.get('selected_at_actor_attempt') is True and a.get('intent_attribution')==purpose])
                felt=_unique([a for a in p.get('lived_attempt_history',[]) if a.get('event')==ev
                    and a.get('project')==pid and a.get('attempted_operation')==op and a.get('felt')=='SOMATIC_ATTEMPT_ONLY'])
                if not own or not felt or not set(felt.get('accessible_cue_refs',[]))&set(path.get('received_cue_refs',[]))&set(ep.get('received_sign_refs',[])):
                    complete=False;break
            if not complete:continue
        elif purpose!='ACTOR_POLICY_SELECTED_PROJECT_COURSE':continue
        for pid in ids:
            witnesses=[q for q in path.get('pre_event_formed_course_sources_analytic_only',[])
                       if q.get('actor')==aid and q.get('source_form_ref')==fid
                       and q.get('project_ref')==pid and q.get('operation')==op]
            w=_unique(witnesses)
            if (not w or w.get('formation_digest')!=digest(basis)
                    or type(w.get('at_choice_clock')) is not int or w['at_choice_clock']>=ep['clock']
                    or w.get('not_policy_reason_or_self_knowledge') is not True
                    or (plural and (w.get('selected_project_refs')!=ids or w.get('joint_option_ref')!=path['practical_option_ref']
                        or w['at_choice_clock']!=ep['clock']-1))):continue
            link=_unique([l for l in links if l.get('source')==fid and l.get('target')==pid
                and l.get('relation')=='RECRUITS_ACTIVITY' and l.get('evidence')==basis
                and digest(l)==w.get('link_digest')])
            p=_unique([p for p in projects if p.get('id')==pid])
            if not link or not p or not performed_episode(view,ep):continue
            from .activity import project_refunctioning_at_choice
            revision=project_refunctioning_at_choice(p,fid,op,w['at_choice_clock'])
            if revision is False or w.get('project_refunctioning_at_choice')!=revision:continue
            qualified=_get(owner,'qualified_project_refunctioning_refs')
            if revision is not None and qualified is not None and revision['basis_ref'] not in qualified:continue
            own=_unique([a for a in p.get('operational_history',[]) if a.get('event')==ev
                and a.get('project')==pid and a.get('operation')==op and a.get('performed_status')=='PERFORMED'
                and a.get('selected_at_actor_attempt') is True and a.get('intent_attribution')==purpose])
            felt=_unique([a for a in p.get('lived_attempt_history',[]) if a.get('event')==ev
                and a.get('project')==pid and a.get('attempted_operation')==op and a.get('felt')=='SOMATIC_ATTEMPT_ONLY'])
            if not own or not felt:continue
            if revision is not None and (own.get('practical_object')!=revision['object'] or own.get('motive_hypothesis')!=revision['motive']):continue
            received=sorted(set(felt.get('accessible_cue_refs',[])) & set(path.get('received_cue_refs',[]))
                            & set(ep.get('received_sign_refs',[])))
            if not received:continue
            b={'actor':aid,'source_form_ref':fid,'project_ref':pid,'operation':op,
               'location':location,'as_of_clock':before_clock,'episode_ref':ep['id'],
               'event_ref':ev,'experience_ref':ex,'received_sign_refs':received,
               'witness_digest':digest(w),'episode_digest':digest(ep),
               'operational_receipt_digest':digest(own),'lived_receipt_digest':digest(felt),
               'not_a_conscious_reason_or_new_means_grant':True,'grade':GRADE}
            if 'semantic_substance_at_choice' in w:
                meaning=w['semantic_substance_at_choice']
                if not _valid_formed_course_semantic_witness(meaning):continue
                b['semantic_substance_at_choice']=copy(meaning)
            if revision is not None:b['project_refunctioning_at_choice']=copy(revision)
            rows.append((ep['clock'],{'id':stable_id('exercised_formation_source',b),**b}))
    return [r for _,r in sorted(rows,key=lambda x:(x[0],x[1]['id']),reverse=True)]



# Shared visibly received material operations. Carriage preserves the
# elected departure setting separately from the lived arrival. Mark
# authorship/erasure retain their separate receipt courts.
_FORM_ORDINARY_OPERATIONS=frozenset(('TURN_OBJECT','PLACE_OBJECT','CARRY_OBJECT'))


def _ordinary_act_binding(actor,clock,obj,op,target):
    if (type(obj) is not str or not obj or type(clock) is not int
            or op not in _FORM_ORDINARY_OPERATIONS
            or (op=='TURN_OBJECT' and target is not None)
            or (op in ('PLACE_OBJECT','CARRY_OBJECT') and (type(target) is not str or not target))):return None
    cue=f'ordinary_option:material_object_visible:{obj}:{clock}:{op}:{target}'
    # Preserve C64 turn identity. Placement's selected physical destination
    # is not a person, a grant, or evidence of recognizing the arrangement.
    return {'material_object_ref':obj,'option_cue_ref':cue,
            'option_ref':stable_id('ordinary_practical_option',{'actor':actor,'cue':cue}),
            **({'selected_material_target':target} if target is not None else {})}


def _addressed_vocal_binding(actor,clock,other,source):
    if (not isinstance(other,str) or not other or other==actor or not isinstance(source,str)
            or not source or type(clock) is not int):return None
    return {'addressed_party_ref':other,'ordinary_vocal_basis_ref':source,
            'option_ref':stable_id('preproject_addressed_vocal_trial',{
                'actor':actor,'clock':clock,'other':other,'ordinary_basis':source})}


def project_free_exercise_binding(alt,actor,clock,op):
    """Bind an actual issued option, including a bounded ordinary object act.

    An empty mapping is the conserved older unaddressed route. None refuses.
    A material binding is not a new affordance or an attribution of desire.
    """
    if (not isinstance(alt,dict) or alt.get('actor')!=actor or alt.get('as_of_clock')!=clock
            or alt.get('operation')!=op or alt.get('project_id') is not None or op=='WAIT'):return None
    req=alt.get('world_request') or {}
    if (alt.get('binding_status')=='UNATTRIBUTED_OPERATION'
            and alt.get('grounds_status')=='EXPLORATORY_OR_UNRESOLVED_PROJECT_END'
            and req=={'operation':op,'addressed_party_ref':None,'material_object_ref':None}
            and alt.get('option_id')==stable_id('practical_option',{'actor':actor,'clock':clock,'action':op,'project_ref':None})):return {}
    if (op=='SIGNAL' and alt.get('grounds_status')=='PREPROJECT_ORDINARY_VOCAL_EXPLORATION'
            and alt.get('binding_status')=='QUALIFIED_AS_PRESENT'
            and alt.get('other_response_not_assumed') is True
            and req=={'operation':op,'addressed_party_ref':req.get('addressed_party_ref'),'material_object_ref':None}):
        b=_addressed_vocal_binding(actor,clock,req.get('addressed_party_ref'),alt.get('source_aggregate_ref'))
        return {'addressed_vocal_binding':b} if b and b['option_ref']==alt.get('option_id') else None
    if (op not in _FORM_ORDINARY_OPERATIONS or alt.get('binding_status')!='CURRENT_ORDINARY_OBJECT_NOT_ASSUMED_MOTIVE'
            or alt.get('grounds_status')!='ACTOR_ACCESSIBLE_ORDINARY_OBJECT_COURSE'
            or set(req)!={'operation','addressed_party_ref','material_object_ref'}
            or req.get('operation')!=op):return None
    b=_ordinary_act_binding(actor,clock,req.get('material_object_ref'),op,req.get('addressed_party_ref'))
    return {'ordinary_object_binding':b} if b and b['option_ref']==alt.get('option_id') else None


def _addressed_vocal_basis(owner,ep,binding):
    """Exact historical ordinary addressed option, apart from its settlement."""
    from .mediated_efficacy import preproject_vocal_basis
    aid=_get(owner,'id',_get(owner,'actor'));other=ep.get('selected_addressed_party_ref')
    if (not isinstance(binding,dict) or ep.get('actor_felt_attempt')!='SIGNAL' or type(ep.get('clock')) is not int
            or _get(owner,'role')!='child' or binding!=_addressed_vocal_binding(aid,ep['clock']-1,other,binding.get('ordinary_vocal_basis_ref'))
            or binding['option_ref']!=ep.get('selected_practical_option_ref')):return None
    view={'id':aid,'role':'child',**{k:_get(owner,k,[]) for k in ('power_exercises','evidence_paths','practice_exposures')}}
    view['practice_exposures']=[q for q in view['practice_exposures'] if q.get('id')==binding['ordinary_vocal_basis_ref']]
    if len(view['practice_exposures'])!=1:return None
    return preproject_vocal_basis(view,ep['location'],ep['clock']-1)


def _own_addressed_vocal_receipt(owner,ep,binding):
    """Actual received reply; no expectation of another reply or lexical knowledge."""
    from .ordinary_course_formation import _other_activity_receipt
    if not _addressed_vocal_basis(owner,ep,binding):return None
    other=ep['selected_addressed_party_ref']
    path=_unique([q for q in _get(owner,'evidence_paths',[]) if q.get('event')==ep.get('event_ref') and q.get('experience_ref')==ep.get('experience_ref')])
    if not path:return None
    sign=_unique([q for q in path.get('lived_affect_signs_analytic_only',[]) if q.get('source_actor')==other
        and q.get('kind')=='performed_speak' and 'independent_coactor_contribution' in q.get('tags',[])])
    receipt=_other_activity_receipt(owner,path,sign) if sign else None
    if not receipt or receipt['receipt'].get('participated_vocal_response',{}).get('own_episode_ref')!=ep['id']:return None
    return {'binding':copy(binding),'personal_response':receipt,'not_assured_future_response':True}


def _own_ordinary_act_receipt(owner,ep,*,binding=None):
    """Personally received successful own material variation, not present state."""
    op=ep.get('actor_felt_attempt');target=ep.get('selected_addressed_party_ref')
    if op not in _FORM_ORDINARY_OPERATIONS or type(ep.get('clock')) is not int:return None
    aid=_get(owner,'id',_get(owner,'actor'))
    from .material_investments import _material_variation_course
    signs={q.get('cue_ref') for q in ep.get('personally_perceived_sign_sources',[])
           if q.get('kind')=='performed_'+op.lower() and q.get('source_actor')==aid}
    circulation={}
    if op=='CARRY_OBJECT':
        if target!=ep.get('location'):return None
        path=_unique([q for q in _get(owner,'evidence_paths',[]) if q.get('event')==ep.get('event_ref') and q.get('experience_ref')==ep.get('experience_ref')])
        if not path:return None
        election=(path.get('pre_world_operative_policy_witness_analytic_only') or {}).get('historical_form_exercise')
        circulation={'received_arrival_location':target}
        if isinstance(election,dict) and election.get('operation')==op:
            origin=election.get('location')
            if not isinstance(origin,str) or not origin or origin==target:return None
            circulation['selected_departure_location']=origin
        elif binding is not None:return None
    rows=[]
    for obj in {q.get('material_object_ref') for q in _get(owner,'object_encounters',[])
                if q.get('event_ref')==ep.get('event_ref') and q.get('perceived_cue_ref') in signs}:
        b=_ordinary_act_binding(aid,ep['clock']-1,obj,op,target)
        if not b or b['option_ref']!=ep.get('selected_practical_option_ref') or (binding is not None and b!=binding):continue
        for q in _material_variation_course(owner,obj,limit=None):
            v=q['received_material_variation']
            if (q['event_ref']==ep['event_ref'] and q['experience_ref']==ep['experience_ref']
                    and q['own_attempt_as_felt']==op and v.get('source_actor_as_received')==aid):
                rows.append({'binding':b,'encounter_ref':q['encounter_ref'],'encounter_digest':q['encounter_digest'],
                             'received_material_variation':copy(v),**circulation})
    return _unique(rows)


def _ordinary_act_world_receipt(world,owner,ep,occurrence,local):
    if not local:return None
    b=local['binding'];v=local['received_material_variation'];obj=world.get('material_objects',{}).get(b['material_object_ref'])
    op=ep.get('actor_felt_attempt');target=b.get('selected_material_target')
    if (not obj or occurrence.get('object_ref')!=b['material_object_ref'] or occurrence.get('target')!=target
            or occurrence.get('ordinary_object_act_ref')!=v.get('act_ref')):return None
    from .material_objects import ordinary_object_state,ordinary_glance_features
    try:
        if ordinary_object_state(world,obj) is None:return None
        act=_unique([q for q in obj.get('ordinary_handling_history',[]) if q.get('id')==v['act_ref']])
        if (not act or act.get('participant')!=ep['actor'] or act.get('participant_kind')!='ACTOR'
                or act.get('operation')!=op or act.get('clock')!=ep['clock']
                or act.get('target')!=target or act['after']['location']!=ep['location']
                or (op=='PLACE_OBJECT' and (act['after']['surface']!=target or act['before']['surface']==target))
                or (op=='CARRY_OBJECT' and (act['after']['location']!=target or act['before']['location']==target
                    or local.get('received_arrival_location')!=target or ('selected_departure_location' in local
                        and act['before']['location']!=local['selected_departure_location'])))
                or ordinary_glance_features(obj['ordinary_handling']['faces'][act['after']['face']])!=v['surface']):return None
    except (ValueError,TypeError,KeyError,IndexError):return None
    return {'act_ref':act['id'],'act_digest':digest(act),'personal_receipt':copy(local),
            **({'actual_departure_location':act['before']['location'],'actual_arrival_location':act['after']['location']} if op=='CARRY_OBJECT' else {}),
            'not_current_object_access_or_title':True}


def annotate_project_free_formation_exercises(actor,situated,options,location):
    """Annotate only extant unaddressed options of actually recruited forms.

    Election is a semantic course choice, not a reason explanation. Nothing
    here admits a form, adds an operation, cancels a countercurrent, or
    confers world access. Keep project and special material/Other owners.
    """
    aid=actor['id'];clock=situated['clock'];forms=actor.get('forms',{})
    if situated.get('actor')!=aid:return
    active={q['id']:q for q in situated.get('recruited',[]) if q.get('id') in forms}
    for option in options:
        op=option['action']
        if op=='WAIT':continue
        for alt in option.get('practical_alternatives',[]):
            binding=project_free_exercise_binding(alt,aid,clock,op)
            if binding is None:continue
            rows=[]
            for fid in sorted(set(option.get('basis',[]))&active.keys()):
                form=forms[fid];basis=form.get('historical_formation') or {}
                if (not basis or form.get('actor',aid)!=aid or form.get('lifecycle','ACTIVE')!='ACTIVE'
                        or op not in form.get('enables',[]) or op not in basis.get('qualified_operations',[])
                        or active[fid].get('historical_formation')!=basis):continue
                if 'addressed_vocal_binding' in binding and form.get('scope',{}).get('counterpart') not in (None,binding['addressed_vocal_binding']['addressed_party_ref']):continue
                b={'actor':aid,'as_of_clock':clock,'location':location,'operation':op,'option_ref':alt['option_id'],
                    'source_form_ref':fid,'source_form_origin':copy(form.get('origin',[])),
                    'formation_digest':digest(basis),'not_a_causal_self_explanation':True,**binding}
                meaning=_formed_course_semantic_witness(form)
                if meaning is not None:b['semantic_substance_at_choice']=meaning
                rows.append({'id':stable_id('project_free_formation_exercise',b),**b})
            if rows:alt['historical_form_exercise_choices']=rows[:16]


def project_free_formation_source_rows(owner,form,location,before_clock,episode_refs=None):
    """Recover actual earlier elected nonproject use of a native formation.

    Omitted election, externally requested acts, blocked or partial world
    effects, mere recruitment, and actor attempts on another option are
    distinct and cannot mint this receipt. Historical use does not imply
    the source remains recruited today.
    """
    aid=_get(owner,'id',_get(owner,'actor'));formation=form.get('historical_formation')
    if not formation or form.get('actor',aid)!=aid or type(before_clock) is not int:return []
    fid=form['id'];paths=_get(owner,'evidence_paths',[]);parts=_get(owner,'participation_history',[])
    view={'id':aid,'evidence_paths':paths,'participation_history':parts}
    rows=[]
    for ep in _get(owner,'lived_genesis_episodes',[]):
        op=ep.get('actor_felt_attempt');ev=ep.get('event_ref');ex=ep.get('experience_ref');clock=ep.get('clock')
        if (ep.get('actor')!=aid or ep.get('location')!=location or type(clock) is not int
                or clock>=before_clock or ev==formation.get('event') or op not in formation.get('qualified_operations',[])
                or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                or ep.get('selected_project_refs')!=[] or ep.get('selected_possible_end_trial_ref')
                or (ep.get('selected_addressed_party_ref') is not None and op not in ('PLACE_OBJECT','CARRY_OBJECT','SIGNAL'))
                or ep.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':ev,'experience':ex})
                or (episode_refs is not None and ep.get('id') not in episode_refs)):continue
        path=_unique([q for q in paths if q.get('event')==ev and q.get('experience_ref')==ex])
        if not path or path.get('selected_project_refs')!=[] or path.get('own_action')!=op:continue
        w=path.get('pre_world_operative_policy_witness_analytic_only') or {}
        use=w.get('historical_form_exercise')
        opt=stable_id('practical_option',{'actor':aid,'clock':clock-1,'action':op,'project_ref':None})
        object_receipt=None;vocal_receipt=None;binding={}
        if isinstance(use,dict) and 'ordinary_object_binding' in use:
            if op not in _FORM_ORDINARY_OPERATIONS or not isinstance(use['ordinary_object_binding'],dict):continue
            object_receipt=_own_ordinary_act_receipt(owner,ep,binding=use['ordinary_object_binding'])
            if not object_receipt:continue
            binding={'ordinary_object_binding':object_receipt['binding']};opt=object_receipt['binding']['option_ref']
        elif isinstance(use,dict) and 'addressed_vocal_binding' in use:
            vocal_receipt=_own_addressed_vocal_receipt(owner,ep,use['addressed_vocal_binding'])
            if not vocal_receipt:continue
            binding={'addressed_vocal_binding':vocal_receipt['binding']};opt=vocal_receipt['binding']['option_ref']
            if form.get('scope',{}).get('counterpart') not in (None,ep.get('selected_addressed_party_ref')):continue
        elif ep.get('selected_addressed_party_ref') is not None:continue
        if (not isinstance(use,dict) or w.get('policy_path')!='SEMANTIC_EXPLICIT_PROJECT_FREE_FORM_EXERCISE_NOT_CAUSAL_PROOF'
                or w.get('actor')!=aid or w.get('as_of_clock')!=clock-1 or w.get('chosen_operation')!=op
                or w.get('selected_project_refs')!=[] or w.get('recruited_ground_refs_at_choice')!=[fid]
                or w.get('affected_option_refs')!=[opt]
                or any(w.get(k) is not True for k in ('other_coexisting_currents_not_overwritten',
                    'not_actor_self_knowledge','not_objective_world_cause'))
                or ep.get('selected_practical_option_ref')!=opt or path.get('practical_option_ref')!=opt
                or path.get('provisional_end_trial_ref_analytic_only') is not None):continue
        choice_location=object_receipt.get('selected_departure_location') if op=='CARRY_OBJECT' and object_receipt else location
        if op=='CARRY_OBJECT' and (not choice_location or choice_location==location):continue
        expected={'actor':aid,'as_of_clock':clock-1,'location':choice_location,'operation':op,'option_ref':opt,
            'source_form_ref':fid,'source_form_origin':copy(form.get('origin',[])),
            'formation_digest':digest(formation),'not_a_causal_self_explanation':True,**binding}
        # Historical meaning belongs to the issued/elected use, not to a
        # reconstruction from the form's present, possibly revised content.
        # The legacy shape remains readable without inventing missing meaning.
        if 'semantic_substance_at_choice' in use:
            meaning=use['semantic_substance_at_choice']
            if not _valid_formed_course_semantic_witness(meaning):continue
            expected['semantic_substance_at_choice']=copy(meaning)
        if use!={'id':stable_id('project_free_formation_exercise',expected),**expected}:continue
        part=_unique([q for q in parts if q.get('actor')==aid and q.get('event_ref')==ev
            and q.get('experience_ref')==ex and q.get('own_attempted_operation')==op and q.get('own_status')=='PERFORMED'])
        if not part or not performed_episode(view,ep):continue
        signs=sorted({s['cue_ref'] for s in ep.get('personally_perceived_sign_sources',[])
            if s.get('kind')=='performed_'+op.lower() and s.get('source_actor')==aid
            and isinstance(s.get('cue_ref'),str) and s['cue_ref'] in part.get('received_cue_refs',[])
            and s['cue_ref'] in path.get('received_cue_refs',[]) and s['cue_ref'] in ep.get('received_sign_refs',[])})
        if not signs:continue
        b={'actor':aid,'source_form_ref':fid,'project_ref':None,'operation':op,'location':location,
            'as_of_clock':before_clock,'episode_ref':ep['id'],'event_ref':ev,'experience_ref':ex,
            'received_sign_refs':signs,'witness_digest':digest(use),'episode_digest':digest(ep),
            'operational_receipt_digest':digest(part),'lived_receipt_digest':digest(path),
            'use_kind':'EXPLICIT_PROJECT_FREE_FORM_EXERCISE','not_a_conscious_reason_or_new_means_grant':True,'grade':GRADE}
        if 'semantic_substance_at_choice' in expected:
            b['semantic_substance_at_choice']=copy(expected['semantic_substance_at_choice'])
        if object_receipt:b['ordinary_object_receipt']=object_receipt
        if vocal_receipt:b['addressed_vocal_receipt']=vocal_receipt
        rows.append((clock,{'id':stable_id('exercised_formation_source',b),**b}))
    return [q for _,q in sorted(rows,key=lambda x:(x[0],x[1]['id']),reverse=True)]


def _same_operation_receiving_use(owner,form,location,clock,event,operation):
    """An actual present election of the same acquired power, not mere repetition."""
    if not isinstance(event,str) or type(clock) is not int or not isinstance(operation,str):return None
    return _unique([u for u in project_free_formation_source_rows(owner,form,location,clock+1)
        if u['event_ref']==event and u['operation']==operation])


def _formation_use_rows(owner,form,location,clock,episode_refs=None,*,receiving_operation=None,receiving_event=None):
    project=exercised_formation_source_rows(owner,form,location,clock,episode_refs)
    if receiving_operation is None:return project
    repeat=_same_operation_receiving_use(owner,form,location,clock,receiving_event,receiving_operation)
    return project+[q for q in project_free_formation_source_rows(owner,form,location,clock,episode_refs)
                    if q['operation']!=receiving_operation or repeat is not None]


def qualified_exercised_occurrence(world,owner,use):
    """Optional common objective-occurrence witness for an existing own use.

    This does not establish pay, amount of care, skill, independent target
    assent, authority, realized dose, location transfer, or a method use.
    The existing operation-specific owners retain those responsibilities.
    No world row is an actor's experience; caller keeps this analytic only.
    """
    if not isinstance(use,dict):return None
    form=_get(owner,'forms',{}).get(use.get('source_form_ref'))
    if not form or not historical_form_standing(owner,form):return None
    reader=project_free_formation_source_rows if use.get('use_kind')=='EXPLICIT_PROJECT_FREE_FORM_EXERCISE' else exercised_formation_source_rows
    if use not in reader(owner,form,use.get('location'),use.get('as_of_clock'),[use.get('episode_ref')]):return None
    aid=_get(owner,'id',_get(owner,'actor'));op=use['operation']
    ep=_unique([e for e in _get(owner,'lived_genesis_episodes',[]) if e.get('id')==use['episode_ref']])
    if not ep or not isinstance(op,str):return None
    sign=_unique([q for q in ep.get('personally_perceived_sign_sources',[])
                  if q.get('kind')=='performed_'+op.lower() and q.get('source_actor')==aid
                  and q.get('cue_ref') in use['received_sign_refs']])
    if not sign:return None
    occurrence=_unique([q for q in world.get('public_history',[]) if q.get('primary_occurrence_cue_ref')==sign['cue_ref']])
    if not occurrence or any(occurrence.get(k)!=v for k,v in {'actor':aid,'action':op,
                    'status':'PERFORMED','clock':ep['clock']}.items()):return None
    b={'actor':aid,'use_ref':use['id'],'operation':op,'own_sign_ref':sign['cue_ref'],
       'occurrence_clock':ep['clock'],'occurrence_digest':digest(occurrence),
       'not_settled_domain_effect_or_permission':True,'grade':GRADE}
    if 'ordinary_object_receipt' in use:
        material=_ordinary_act_world_receipt(world,owner,ep,occurrence,use['ordinary_object_receipt'])
        if not material:return None
        b['ordinary_object_occurrence']=material
    if 'addressed_vocal_receipt' in use:
        from .ordinary_course_formation import _other_activity_world_witness
        from .mediated_efficacy import settled_aggregate_practice_witness
        local=use['addressed_vocal_receipt'];binding=local['binding'];other=binding['addressed_party_ref']
        if occurrence.get('target')!=other or occurrence.get('coactor')!=other or occurrence.get('coactor_action')!='SPEAK':return None
        reply=_other_activity_world_witness(world,local['personal_response'])
        if not reply or reply.get('occurrence_digest')!=digest(occurrence):return None
        # The elected ordinary option must have been grounded in actual practice,
        # not an actor-local dose row unbacked by the material historical period.
        view=owner if isinstance(owner,dict) else {'id':aid,'role':_get(owner,'role'),**{k:_get(owner,k,[]) for k in ('power_exercises','practice_exposures','evidence_paths','participation_history','lived_genesis_episodes','projects','forms','activity_links','possible_ends')}}
        dose=settled_aggregate_practice_witness(world,view,binding['ordinary_vocal_basis_ref'])
        if not dose:return None
        b['addressed_vocal_occurrence']={'response_world_witness':reply,'ordinary_vocal_basis_ref':binding['ordinary_vocal_basis_ref'],'settled_practice_witness_digest':digest(dose),'not_future_response':True}
    return {'id':stable_id('exercised_formation_occurrence',b),**b}

def _receiving_exercise(owner,event_ref,experience_ref):
    # Same personally received, independently selected, non-trial exercise
    # court already used by the differentiated affect owner. No world rights.
    from .expectation_afterlife import _affect_receiving_episode
    return _affect_receiving_episode(owner,event_ref,experience_ref)


def _exact_receiving_world_occurrence(world,owner,event,experience_ref,*,qualify_ordinary_object=True):
    ep=_receiving_exercise(owner,event,experience_ref)
    if not ep:return None
    aid=_get(owner,'id',_get(owner,'actor'));op=ep.get('actor_felt_attempt')
    if not isinstance(op,str):return None
    sign=_unique([q for q in ep.get('personally_perceived_sign_sources',[])
        if q.get('kind')=='performed_'+op.lower() and q.get('source_actor')==aid
        and q.get('cue_ref') in ep.get('received_sign_refs',[])])
    if not sign:return None
    occurrence=_unique([q for q in world.get('public_history',[]) if q.get('primary_occurrence_cue_ref')==sign['cue_ref']])
    if not occurrence or any(occurrence.get(k)!=v for k,v in {'actor':aid,'action':op,
            'status':'PERFORMED','clock':ep['clock']}.items()):return None
    b={'actor':aid,'episode_ref':ep['id'],'episode_digest':digest(ep),'operation':op,
       'own_sign_ref':sign['cue_ref'],'occurrence_digest':digest(occurrence),
       'selected_project_refs':copy(ep.get('selected_project_refs',[])),
       'not_settled_domain_effect_or_permission':True}
    if op in _FORM_ORDINARY_OPERATIONS and qualify_ordinary_object:
        material=_ordinary_act_world_receipt(world,owner,ep,occurrence,_own_ordinary_act_receipt(owner,ep))
        if not material:return None
        b['ordinary_object_occurrence']=material
    return {'id':stable_id('exact_formation_receiving_occurrence',b),**b}


def _exact_intervening_other_context(owner,occurrences,receiving):
    ep=_unique([q for q in _get(owner,'lived_genesis_episodes',[]) if q.get('id')==receiving['episode_ref']])
    if not ep or not occurrences:return None
    return {'source':{'end_clock':max(q['occurrence_clock'] for q in occurrences.values())},
            'origin_clock':ep['clock'],'location':ep['location']}


def _exact_intervening_other_rows(world,owner,occurrences,receiving):
    from .ordinary_course_formation import _intervening_other_rows
    context=_exact_intervening_other_context(owner,occurrences,receiving)
    if not context:return []
    return _intervening_other_rows(world,owner,context['source'],context['location'],context['origin_clock'])


def _exact_intervening_other_ref(row):
    return stable_id('intervening_formation_other_activity',row)


def _intervening_blocked_attempt(owner,ep):
    """Qualify the actor's actual unfinished elected activity, not a success.

    Use the existing retained episode/path/participation witness. Do not
    expose the analytic cause of the block or invent an experienced motive.
    """
    aid=_get(owner,'id',_get(owner,'actor'));op=ep.get('actor_felt_attempt')
    if (ep.get('actor')!=aid or not isinstance(op,str) or not op
            or ep.get('unfinished_own_activity') is not True
            or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or ep.get('selected_possible_end_trial_ref') is not None):return None
    projects=ep.get('selected_project_refs',[])
    if not isinstance(projects,list) or not projects:return None
    prior={'ref':ep['id'],'event':ep['event_ref'],'experience_ref':ep['experience_ref']}
    witness=_explicit_prior_witnesses(owner,[prior],retain_participation=True)
    if not witness or witness[0].get('own_status')!='BLOCKED':return None
    path=_unique([p for p in _get(owner,'evidence_paths',[]) if p.get('event')==prior['event'] and p.get('experience_ref')==prior['experience_ref']])
    part=_unique([p for p in _get(owner,'participation_history',[]) if p.get('event_ref')==prior['event'] and p.get('experience_ref')==prior['experience_ref'] and p.get('actor')==aid and p.get('own_attempted_operation')==op])
    if (not path or not part or path.get('selected_project_refs')!=projects
            or path.get('purpose_status') not in ('ACTOR_POLICY_SELECTED_PROJECT_COURSE','ACTOR_POLICY_SELECTED_MULTIPLE_PROJECT_COURSES')
            or not isinstance(ep.get('selected_practical_option_ref'),str)
            or path.get('practical_option_ref')!=ep['selected_practical_option_ref']):return None
    sign=_unique([q for q in ep.get('personally_perceived_sign_sources',[]) if q.get('kind')=='performed_'+op.lower()
        and q.get('source_actor')==aid and q.get('cue_ref') in ep.get('received_sign_refs',[])
        and q.get('cue_ref') in part.get('received_cue_refs',[]) and q.get('cue_ref') in path.get('received_cue_refs',[])])
    if not sign:return None
    return {'actor':aid,'episode_ref':ep['id'],'event_ref':prior['event'],'experience_ref':prior['experience_ref'],
            'clock':ep['clock'],'location':ep['location'],'operation':op,'selected_project_refs':copy(projects),
            'own_status':'BLOCKED','own_sign_ref':sign['cue_ref'],'retained_witness':witness[0],
            'not_success_or_knowledge_of_hidden_cause':True}


def _intervening_partial_vocal_attempt(owner,ep,source_form_refs):
    """Actual unfinished addressed election, not successful joint exercise.

    Only a further attempted exercise of a selected, already qualified source
    form is in scope. Retain the actor's received sign and partial settlement;
    the inaccessible reason for the Other's nonparticipation is not projected.
    """
    aid=_get(owner,'id',_get(owner,'actor'));op=ep.get('actor_felt_attempt');other=ep.get('selected_addressed_party_ref')
    if (ep.get('actor')!=aid or op!='SIGNAL' or ep.get('unfinished_own_activity') is not True
            or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or ep.get('selected_project_refs')!=[] or ep.get('selected_possible_end_trial_ref') is not None
            or not isinstance(other,str) or type(ep.get('clock')) is not int):return None
    prior={'ref':ep['id'],'event':ep['event_ref'],'experience_ref':ep['experience_ref']}
    witness=_explicit_prior_witnesses(owner,[prior],retain_participation=True)
    if not witness or witness[0].get('own_status')!='PARTIAL':return None
    path=_unique([p for p in _get(owner,'evidence_paths',[]) if p.get('event')==prior['event'] and p.get('experience_ref')==prior['experience_ref']])
    part=_unique([p for p in _get(owner,'participation_history',[]) if p.get('event_ref')==prior['event'] and p.get('experience_ref')==prior['experience_ref'] and p.get('actor')==aid and p.get('own_attempted_operation')==op])
    if (not path or not part or path.get('selected_project_refs')!=[] or path.get('purpose_status')!='ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE'
            or part.get('own_selected_addressed_party_ref')!=other or part.get('joint_participation_perceived') is not False
            or path.get('practical_option_ref')!=ep.get('selected_practical_option_ref')):return None
    w=path.get('pre_world_operative_policy_witness_analytic_only') or {};use=w.get('historical_form_exercise')
    if not isinstance(use,dict):return None
    fid=use.get('source_form_ref');form=_get(owner,'forms',{}).get(fid)
    if not form or fid not in source_form_refs or form.get('scope',{}).get('counterpart') not in (None,other):return None
    basis=form.get('historical_formation') or {};binding=use.get('addressed_vocal_binding');opt=ep['selected_practical_option_ref']
    if (not _addressed_vocal_basis(owner,ep,binding) or 'SIGNAL' not in basis.get('qualified_operations',[])
            or w.get('policy_path')!='SEMANTIC_EXPLICIT_PROJECT_FREE_FORM_EXERCISE_NOT_CAUSAL_PROOF'
            or w.get('actor')!=aid or w.get('as_of_clock')!=ep['clock']-1 or w.get('chosen_operation')!=op
            or w.get('selected_project_refs')!=[] or w.get('recruited_ground_refs_at_choice')!=[fid]
            or w.get('affected_option_refs')!=[opt] or path.get('provisional_end_trial_ref_analytic_only') is not None
            or any(w.get(k) is not True for k in ('other_coexisting_currents_not_overwritten','not_actor_self_knowledge','not_objective_world_cause'))):return None
    expected={'actor':aid,'as_of_clock':ep['clock']-1,'location':ep['location'],'operation':op,'option_ref':opt,
        'source_form_ref':fid,'source_form_origin':copy(form.get('origin',[])),'formation_digest':digest(basis),
        'not_a_causal_self_explanation':True,'addressed_vocal_binding':binding}
    if 'semantic_substance_at_choice' in use:
        if not _valid_formed_course_semantic_witness(use['semantic_substance_at_choice']):return None
        expected['semantic_substance_at_choice']=copy(use['semantic_substance_at_choice'])
    if use!={'id':stable_id('project_free_formation_exercise',expected),**expected}:return None
    sign=_unique([q for q in ep.get('personally_perceived_sign_sources',[]) if q.get('kind')=='performed_signal'
        and q.get('source_actor')==aid and q.get('cue_ref') in ep.get('received_sign_refs',[])
        and q.get('cue_ref') in part.get('received_cue_refs',[]) and q.get('cue_ref') in path.get('received_cue_refs',[])])
    if not sign:return None
    return {'actor':aid,'episode_ref':ep['id'],'event_ref':prior['event'],'experience_ref':prior['experience_ref'],
        'clock':ep['clock'],'location':ep['location'],'operation':op,'own_status':'PARTIAL','own_sign_ref':sign['cue_ref'],
        'addressed_party_ref':other,'source_form_ref':fid,'addressed_vocal_binding':copy(binding),
        'election_digest':digest(use),'retained_witness':witness[0],'not_success_or_knowledge_of_hidden_cause':True}


def _exact_intervening_partial_rows(world,owner,occurrences,receiving):
    from .mediated_efficacy import settled_aggregate_practice_witness
    ctx=_exact_intervening_other_context(owner,occurrences,receiving)
    if not ctx:return []
    rows=[]
    for ep in _get(owner,'lived_genesis_episodes',[]):
        if (type(ep.get('clock')) is not int or not ctx['source']['end_clock']<ep['clock']<ctx['origin_clock']
                or ep.get('location')!=ctx['location']):continue
        local=_intervening_partial_vocal_attempt(owner,ep,occurrences.keys())
        if not local:continue
        e=_unique([q for q in world.get('public_history',[]) if q.get('primary_occurrence_cue_ref')==local['own_sign_ref']])
        cue=_unique([q for q in world.get('cues',[]) if q.get('id')==local['own_sign_ref']])
        if (not e or any(e.get(k)!=v for k,v in {'actor':local['actor'],'action':'SIGNAL','clock':local['clock'],
                'target':local['addressed_party_ref'],'status':'PARTIAL','outcome':'ATTEMPT_NOT_COMPLETED','coactor':None,'coactor_action':None}.items())
                or e.get('coactor_contribution_cue_refs') or not cue or 'attempt_not_completed' not in cue.get('tags',[]) or any(cue.get(k)!=v for k,v in {'source_actor':local['actor'],
                'kind':'performed_signal','location':local['location'],'clock':local['clock']}.items())):continue
        dose=settled_aggregate_practice_witness(world,owner,local['addressed_vocal_binding']['ordinary_vocal_basis_ref'])
        if not dose:continue
        row={'personal_receipt':local,'world_occurrence_digest':digest(e),'settled_practice_witness_digest':digest(dose)}
        rows.append({'id':stable_id('intervening_formation_partial',row),**row})
    return rows


def _exact_intervening_block_rows(world,owner,occurrences,receiving):
    context=_exact_intervening_other_context(owner,occurrences,receiving)
    if not context:return []
    rows=[]
    for ep in _get(owner,'lived_genesis_episodes',[]):
        if (type(ep.get('clock')) is not int or not context['source']['end_clock']<ep['clock']<context['origin_clock']
                or ep.get('location')!=context['location']):continue
        local=_intervening_blocked_attempt(owner,ep)
        if not local:continue
        actual=_unique([q for q in world.get('public_history',[]) if q.get('primary_occurrence_cue_ref')==local['own_sign_ref']])
        if not actual or any(actual.get(k)!=v for k,v in {'actor':local['actor'],'action':local['operation'],
                'clock':local['clock'],'status':'BLOCKED'}.items()):continue
        row={'personal_receipt':local,'world_occurrence_digest':digest(actual)}
        rows.append({'id':stable_id('intervening_formation_block',row),**row})
    return rows


def _exact_material_concern_world_occurrence(world,owner,use):
    """Qualify the selected material act without assigning motive or title.

    A selected ordinary occasion has its own option identity; do not
    substitute the generic TURN_OBJECT option or today's object appearance.
    """
    if not isinstance(use,dict):return None
    source=use.get('source_exercise') or {};variation=(source.get('encounter') or {}).get('received_material_variation') or {}
    aid=_get(owner,'id',_get(owner,'actor'));objref=use.get('source_material_object_ref');op=use.get('source_operation')
    if use.get('actor')!=aid or not isinstance(objref,str) or not isinstance(op,str):return None
    ep=_unique([q for q in _get(owner,'lived_genesis_episodes',[]) if q.get('id')==use.get('prior_episode_ref')])
    row=_unique([q for q in world.get('public_history',[]) if q.get('primary_occurrence_cue_ref')==source.get('cue_ref')])
    obj=world.get('material_objects',{}).get(objref)
    if (not ep or not row or not obj or source.get('clock')!=ep.get('clock') or source.get('cue_ref') not in ep.get('received_sign_refs',[])
            or row.get('actor')!=aid or row.get('action')!=op or row.get('status')!='PERFORMED'
            or row.get('clock')!=source.get('clock') or row.get('object_ref')!=objref
            or row.get('ordinary_object_act_ref')!=variation.get('act_ref')):return None
    from .material_objects import ordinary_object_state,ordinary_glance_features
    try:
        if ordinary_object_state(world,obj) is None:return None
        act=_unique([q for q in obj.get('ordinary_handling_history',[]) if q.get('id')==variation.get('act_ref')])
        if (not act or act.get('participant')!=aid or act.get('participant_kind')!='ACTOR' or act.get('operation')!=op
                or act.get('clock')!=source.get('clock') or act['after']['location']!=use.get('source_location')
                or ordinary_glance_features(obj['ordinary_handling']['faces'][act['after']['face']])!=variation.get('surface')):return None
    except (ValueError,TypeError,KeyError,IndexError):return None
    b={'actor':aid,'use_ref':use['id'],'episode_ref':ep['id'],'own_sign_ref':source['cue_ref'],'operation':op,
       'object_ref':objref,'act_ref':act['id'],'act_digest':digest(act),'occurrence_digest':digest(row),
       'not_current_access_or_motive':True}
    return {'id':stable_id('exact_material_concern_occurrence',b),**b}


def _exact_world_composition(world,owner,formation):
    if world is None:return None
    uses=formation.get('exercised_formation_uses',[])
    if not isinstance(uses,list) or not uses or not all(isinstance(u,dict) for u in uses) or len({u['episode_ref'] for u in uses})!=len(uses):return None
    retained=formation.get('exact_composition_world_receipts')
    legacy= isinstance(retained,dict) and not formation.get('ordinary_receiving_occurrence_required') and 'ordinary_object_occurrence' not in (retained.get('receiving') or {})
    receiving=_exact_receiving_world_occurrence(world,owner,formation['event'],formation['experience_ref'],qualify_ordinary_object=not legacy)
    if not receiving:return None
    occurrences={}
    for u in uses:
        q=qualified_exercised_occurrence(world,owner,u)
        if not q:return None
        occurrences[u['source_form_ref']]=q
    if len({q['own_sign_ref'] for q in occurrences.values()}|{receiving['own_sign_ref']})!=len(uses)+1:return None
    result={'sources':occurrences,'receiving':receiving}
    cultural=formation.get('exercised_cultural_inquiry_use')
    if cultural is not None:
        from .cultural_mediation import qualified_cultural_inquiry_occurrences
        receipt=qualified_cultural_inquiry_occurrences(world,owner,cultural)
        if not receipt:return None
        result['cultural_inquiry_occurrences']=receipt
    material=formation.get('exercised_material_concern_use')
    if material is not None:
        receipt=_exact_material_concern_world_occurrence(world,owner,material)
        if not receipt:return None
        result['material_concern_occurrence']=receipt
    claim=formation.get('exact_intervening_other_activity_ref')
    if claim is not None:
        retained=(formation.get('exact_composition_world_receipts') or {}).get('intervening_other_activity')
        if retained is not None:
            # Standing requalifies the actual retained basis, not today's offer
            # budget or new receipt grammar. Legacy generic receipts retain
            # their old IDs; newer exact material acts cannot fall back to them.
            from .ordinary_course_formation import _intervening_other_standing,intervening_other_world_standing
            context=_exact_intervening_other_context(owner,occurrences,receiving)
            if (not isinstance(retained,dict) or claim!=_exact_intervening_other_ref(retained) or not context
                    or not _intervening_other_standing(owner,{**context,'intervening_other_activity':retained})
                    or not intervening_other_world_standing(world,{'intervening_other_activity':retained})):return None
            other=retained
        else:
            other=_unique([q for q in _exact_intervening_other_rows(world,owner,occurrences,receiving)
                           if _exact_intervening_other_ref(q)==claim])
        if not other:return None
        result['intervening_other_activity']=other
    claim=formation.get('exact_intervening_block_ref')
    if claim is not None:
        block=_unique([q for q in _exact_intervening_block_rows(world,owner,occurrences,receiving) if q['id']==claim])
        if not block or block['personal_receipt']['episode_ref'] not in {q['ref'] for q in formation.get('prior_episodes',[])}:return None
        result['intervening_block']=block
    claim=formation.get('exact_intervening_partial_ref')
    if claim is not None:
        partial=_unique([q for q in _exact_intervening_partial_rows(world,owner,occurrences,receiving) if q['id']==claim])
        if not partial or partial['personal_receipt']['episode_ref'] not in {q['ref'] for q in formation.get('prior_episodes',[])}:return None
        result['intervening_partial']=partial
    return result


def qualified_exact_composition_refs(world,actor):
    """Transient world qualification; the historical form remains the owner."""
    out=[]
    for f in actor.get('forms',{}).values():
        b=f.get('historical_formation') or {}
        if 'exact_composition_world_receipts' in b and _exact_world_composition(world,actor,b)==b['exact_composition_world_receipts']:
            out.append(f['id'])
    return sorted(out)


_EXACT_OWNER_POWER_FIELDS=(('exercised_affect_source_ref','exercised_affect_use'),
    ('exercised_coregulation_source_ref','exercised_coregulation_use'),
    ('exercised_cultural_inquiry_source_ref','exercised_cultural_inquiry_use'))


def _exact_composition_prior_accounted(formation, receipts):
    """Each separately exercised ingredient occupies one distinct prior episode.

    Admission rederives owner receipts; standing rechecks those owners below.
    The shared world receipt never silently substitutes for an owner receipt.
    """
    episodes=[u.get('episode_ref') for u in formation.get('exercised_formation_uses',[])]
    forms=[u.get('source_form_ref') for u in formation.get('exercised_formation_uses',[])]
    for ref_key,use_key in _EXACT_OWNER_POWER_FIELDS:
        if ref_key not in formation and use_key not in formation:continue
        claim=formation.get(ref_key);use=formation.get(use_key)
        if (not isinstance(claim,str) or not claim or not isinstance(use,dict) or use.get('id')!=claim
                or 'cross_setting_exercised_symbolic_affect' in use):return False
        if ref_key=='exercised_coregulation_source_ref':
            from .co_regulation_history import compound_coregulation_dependencies
            deps=compound_coregulation_dependencies(use)
            if deps is None:return False
            eps,fs=deps;episodes.extend(eps);forms.extend(fs)
        else:
            if any(k in use for k in ('joined_particular_affect','contrasted_particular_call_sources','particular_unfinished_call')):return False
            episodes.append(use.get('episode_ref'))
    declared=formation.get('source_form_refs',[])
    if (any(not isinstance(f,str) or not f for f in forms) or len(set(forms))!=len(forms)
            or len(declared)!=len(forms) or set(declared)!=set(forms)):return False
    material=formation.get('exercised_material_concern_use');claim=formation.get('exercised_material_concern_ref')
    if material is not None or claim is not None:
        if (not isinstance(claim,str) or not claim or not isinstance(material,dict)
                or material.get('id')!=claim):return False
        episodes.append(material.get('prior_episode_ref'))
    for k in ('intervening_block','intervening_partial'):
        if k in receipts:episodes.append(receipts[k].get('personal_receipt',{}).get('episode_ref'))
    prior=[q.get('ref') for q in formation.get('prior_episodes',[])]
    return (bool(episodes) and all(isinstance(e,str) and e for e in episodes)
            and len(set(episodes))==len(episodes) and len(prior)==len(episodes) and set(prior)==set(episodes))


def exact_world_composition_standing(owner,form,formation):
    b=formation.get('exact_composition_world_receipts')
    if b is None:return not any(k in formation for k in ('exact_intervening_other_activity_ref','exact_intervening_block_ref','exact_intervening_partial_ref')) and not formation.get('exact_composition_world_receipts_required')
    if not isinstance(b,dict) or set(b)-{'intervening_other_activity','intervening_block','intervening_partial','cultural_inquiry_occurrences','material_concern_occurrence'}!={'sources','receiving'}:return False
    uses=formation.get('exercised_formation_uses',[]);sources=b['sources'];r=b['receiving']
    if (not isinstance(sources,dict) or not isinstance(r,dict) or not uses
            or set(sources)!={u.get('source_form_ref') for u in uses}
            or formation.get('selected_exercised_formation_use_refs')!={u['source_form_ref']:u['id'] for u in uses}
            or formation.get('retained_prior_episode_dependency') is not True
            or formation.get('retained_current_receipt_dependency') is not True
            or len({u['episode_ref'] for u in uses})!=len(uses)):return False
    ep=_receiving_exercise(owner,formation.get('event'),formation.get('experience_ref'))
    if (not ep or r.get('id')!=stable_id('exact_formation_receiving_occurrence',{k:v for k,v in r.items() if k!='id'})
            or r.get('episode_ref')!=ep['id'] or r.get('episode_digest')!=digest(ep)
            or r.get('operation')!=ep.get('actor_felt_attempt') or r.get('selected_project_refs')!=ep.get('selected_project_refs')
            or r.get('own_sign_ref') not in ep.get('received_sign_refs',[])
            or (formation.get('new_undertaking_ref') and not r.get('selected_project_refs'))):return False
    if formation.get('ordinary_receiving_occurrence_required') and 'ordinary_object_occurrence' not in r:return False
    if 'ordinary_object_occurrence' in r:
        local=_own_ordinary_act_receipt(owner,ep)
        if not local or not isinstance(r['ordinary_object_occurrence'],dict) or r['ordinary_object_occurrence'].get('personal_receipt')!=local:return False
    for u in uses:
        q=sources[u['source_form_ref']]
        if (not isinstance(q,dict) or q.get('id')!=stable_id('exercised_formation_occurrence',{k:v for k,v in q.items() if k!='id'})
                or q.get('use_ref')!=u['id'] or q.get('actor')!=u['actor'] or q.get('operation')!=u['operation']
                or q.get('own_sign_ref') not in u['received_sign_refs']):return False
    if len({q['own_sign_ref'] for q in sources.values()}|{r['own_sign_ref']})!=len(uses)+1:return False
    other=b.get('intervening_other_activity');claim=formation.get('exact_intervening_other_activity_ref')
    if other is not None or claim is not None:
        from .ordinary_course_formation import _intervening_other_standing
        context=_exact_intervening_other_context(owner,sources,r)
        if (not isinstance(other,dict) or not context or claim!=_exact_intervening_other_ref(other)
                or not _intervening_other_standing(owner,{**context,'intervening_other_activity':other})):return False
    block=b.get('intervening_block');claim=formation.get('exact_intervening_block_ref')
    if block is not None or claim is not None:
        if (not isinstance(block,dict) or claim!=block.get('id')
                or claim!=stable_id('intervening_formation_block',{k:v for k,v in block.items() if k!='id'})):return False
        local=block.get('personal_receipt') or {};ctx=_exact_intervening_other_context(owner,sources,r)
        past=_unique([e for e in _get(owner,'lived_genesis_episodes',[]) if e.get('id')==local.get('episode_ref')])
        if (not ctx or not past or _intervening_blocked_attempt(owner,past)!=local
                or not ctx['source']['end_clock']<local['clock']<ctx['origin_clock'] or local['location']!=ctx['location']
                or local['episode_ref'] not in {q['ref'] for q in formation.get('prior_episodes',[])}):return False
    partial=b.get('intervening_partial');claim=formation.get('exact_intervening_partial_ref')
    if partial is not None or claim is not None:
        if (not isinstance(partial,dict) or claim!=partial.get('id')
                or claim!=stable_id('intervening_formation_partial',{k:v for k,v in partial.items() if k!='id'})):return False
        local=partial.get('personal_receipt') or {};ctx=_exact_intervening_other_context(owner,sources,r)
        past=_unique([e for e in _get(owner,'lived_genesis_episodes',[]) if e.get('id')==local.get('episode_ref')])
        if (not ctx or not past or _intervening_partial_vocal_attempt(owner,past,sources.keys())!=local
                or not ctx['source']['end_clock']<local['clock']<ctx['origin_clock'] or local['location']!=ctx['location']
                or local['episode_ref'] not in {q['ref'] for q in formation.get('prior_episodes',[])}):return False
    cultural=formation.get('exercised_cultural_inquiry_use');world_cultural=b.get('cultural_inquiry_occurrences')
    if cultural is not None or world_cultural is not None:
        if (not isinstance(cultural,dict) or not isinstance(world_cultural,dict)
                or world_cultural.get('use_ref')!=cultural.get('id')
                or world_cultural.get('actor')!=cultural.get('actor')
                or world_cultural.get('id')!=stable_id('exercised_cultural_inquiry_occurrences',{k:v for k,v in world_cultural.items() if k!='id'})):
            return False
    material=formation.get('exercised_material_concern_use');world_material=b.get('material_concern_occurrence')
    if material is not None or world_material is not None:
        if (not isinstance(material,dict) or not isinstance(world_material,dict)
                or world_material.get('use_ref')!=material.get('id') or world_material.get('actor')!=material.get('actor')
                or world_material.get('episode_ref')!=material.get('prior_episode_ref')
                or world_material.get('id')!=stable_id('exact_material_concern_occurrence',{k:v for k,v in world_material.items() if k!='id'})):return False
    if not _exact_composition_prior_accounted(formation,b):return False
    world_refs=_get(owner,'qualified_exact_composition_world_refs')
    return world_refs is None or form['id'] in world_refs


def _formation_ingredients(owner,form,location,clock,episode_refs=None,*,cross=False,receiving_operation=None,receiving_event=None):
    local=_formation_use_rows(owner,form,location,clock,episode_refs,receiving_operation=receiving_operation,receiving_event=receiving_event)
    if not cross:return local
    # Discover other actual settings from this actor's own history, not a
    # world map, other actor's history, or the candidate's proposed scope.
    locations=sorted({e['location'] for e in _get(owner,'lived_genesis_episodes',[])
        if isinstance(e.get('location'),str) and e['location']!=location
        and (episode_refs is None or e.get('id') in episode_refs)})
    return local+[r for loc in locations for r in
        _formation_use_rows(owner,form,loc,clock,episode_refs,receiving_operation=receiving_operation)]


def _receiving_basis(owner,formation):
    ep=_receiving_exercise(owner,formation.get('event'),formation.get('experience_ref'))
    if not ep or not formation.get('received_signs'):return None
    if not {s['ref'] for s in formation['received_signs']}<=set(ep.get('received_sign_refs',[])):return None
    result={'episode_ref':ep['id'],'episode_digest':digest(ep),'location':ep['location'],
            'clock':ep['clock'],'operation':ep['actor_felt_attempt'],
            'selected_project_refs':copy(ep.get('selected_project_refs',[])),
            'not_imported_means_or_permission':True}
    # A particular selected, received independent opening can qualify a new
    # practical formation. This is not an objective entitlement or causal
    # explanation of the choice. Preserve the original episode and the
    # subsequent own performed activity as distinct historical constituents.
    paths=_get(owner,'evidence_paths',[]);aid=_get(owner,'id',_get(owner,'actor'))
    path=_unique([p for p in paths if p.get('event')==ep['event_ref'] and p.get('experience_ref')==ep['experience_ref']])
    witness=(path or {}).get('pre_world_operative_policy_witness_analytic_only') or {}
    choice=witness.get('situated_practice_opening_choice')
    if choice is not None:
        if not isinstance(choice,dict) or choice.get('not_current_permission_or_conscious_reason') is not True:return None
        b=choice.get('source');clock=witness.get('as_of_clock')
        if not isinstance(b,dict) or not all(isinstance(b.get(k),str) and b[k] for k in ('cue_ref','support_actor','receiving_actor','location')):return None
        if (ep['actor_felt_attempt']!='PRACTICE' or witness.get('actor')!=aid or
                witness.get('chosen_operation')!='PRACTICE' or type(clock) is not int or clock>=ep['clock'] or
                b.get('receiving_actor')!=aid or b.get('location')!=ep['location'] or
                b.get('support_actor') in (None,aid) or type(b.get('sign_clock')) is not int or b['sign_clock']>clock or
                choice.get('option_ref')!=ep.get('selected_practical_option_ref') or
                choice.get('option_ref')!=stable_id('situated_practice_opening',{'actor':aid,'clock':clock,'source':b})):
            return None
        prior=_unique([e for e in _get(owner,'lived_genesis_episodes',[])
            if e.get('actor')==aid and e.get('location')==ep['location'] and
                b['sign_clock']<=e.get('clock',-1)<=clock and e.get('actor_felt_attempt')=='SING'
                and not e.get('unfinished_own_activity') and b.get('cue_ref') in e.get('received_sign_refs',[])
                and 'institutional_practice_opening' in e.get('received_sign_tags',[])
                and any(q.get('cue_ref')==b.get('cue_ref') and q.get('kind')=='performed_make_space'
                        and q.get('source_actor')==b.get('support_actor') for q in e.get('personally_perceived_sign_sources',[]))])
        if prior is None:return None
        view={'id':aid,'evidence_paths':paths,'participation_history':_get(owner,'participation_history',[])}
        earlier=_unique([p for p in paths if p.get('event')==prior['event_ref'] and p.get('experience_ref')==prior['experience_ref']])
        if (not earlier or b['cue_ref'] not in earlier.get('received_cue_refs',[]) or
                not performed_episode(view,prior)):return None
        result['particular_opening_choice']={'choice':copy(choice),'prior_episode_ref':prior['id'],
            'prior_episode_digest':digest(prior),'not_current_permission_or_conscious_reason':True}
    return result


def _project_free_receiving_basis(owner,formation,free):
    """Conserve the earlier use and current use separately when they repeat.

    The incumbent distinct-operation route is unchanged. Repeated exercise
    supplies optional historical material, not automatic strengthening, a
    psychological cause, or a new operation. Equal meanings remain possible.
    """
    fresh=_receiving_basis(owner,formation)
    if not fresh or not free:return None
    repeated={}
    for u in free:
        if u.get('operation')!=fresh['operation']:continue
        f=_get(owner,'forms',{}).get(u.get('source_form_ref'))
        if (not f or u.get('location')!=fresh['location']
                or u.get('event_ref')==formation.get('event')
                or u.get('as_of_clock')!=fresh['clock']):return None
        current=_same_operation_receiving_use(owner,f,fresh['location'],fresh['clock'],
            formation.get('event'),fresh['operation'])
        if (not current or current['experience_ref']!=formation.get('experience_ref')
                or current['episode_ref']!=fresh['episode_ref']):return None
        repeated[u['id']]=current
    if repeated:fresh={**fresh,'repeated_operation_receipts':repeated}
    return fresh


def _material_concern_uses(owner,event_ref,experience_ref,*,expected=None):
    """Prior elected project-free concern -> distinct later own activity.

    Reuse the actual material-investment owner and its performed receipt.
    The earlier particular can inform new meanings without present access,
    object equivalence, prior skill transfer, or a project. Current own
    performance is necessary; the semantic interpretation remains optional.
    This is a read, not a new psychological store or a causal self-report.
    """
    from .material_investments import (_material_variation_course,_performed_material_course,
        material_investment_standing,_is_material_play_source,_affect_play_source_meaning)
    from .ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
    aid=_get(owner,'id',_get(owner,'actor'))
    receiving=_receiving_exercise(owner,event_ref,experience_ref)
    if (not receiving or receiving.get('selected_project_refs')!=[]
            or type(receiving.get('clock')) is not int
            or type(receiving.get('location')) is not str
            or receiving.get('selected_addressed_party_ref') is not None):return []
    op=receiving.get('actor_felt_attempt')
    path=_unique([q for q in _get(owner,'evidence_paths',[]) if q.get('event')==event_ref and q.get('experience_ref')==experience_ref])
    part=_unique([q for q in _get(owner,'participation_history',[]) if q.get('actor')==aid
        and q.get('event_ref')==event_ref and q.get('experience_ref')==experience_ref
        and q.get('own_attempted_operation')==op and q.get('own_status')=='PERFORMED'])
    if not path or not part or path.get('selected_project_refs')!=[]:return []
    signs=sorted({q['cue_ref'] for q in receiving.get('personally_perceived_sign_sources',[])
        if q.get('kind')=='performed_'+str(op).lower() and q.get('source_actor')==aid
        and isinstance(q.get('cue_ref'),str) and q['cue_ref'] in path.get('received_cue_refs',[])
        and q['cue_ref'] in part.get('received_cue_refs',[]) and q['cue_ref'] in receiving.get('received_sign_refs',[])})
    if not signs:return []
    records=_get(owner,'material_investments',[]);episodes=_get(owner,'lived_genesis_episodes',[])
    out=[]
    for earlier_path in _get(owner,'evidence_paths',[]):
        sel=earlier_path.get('selected_material_play_exercise_analytic_only')
        if not isinstance(sel,dict) or (expected is not None and sel!=expected.get('selected_exercise')):continue
        source=sel.get('material_object_ref');earlier_op=sel.get('operation')
        if (sel.get('actor')!=aid or type(source) is not str or type(earlier_op) is not str
                or earlier_op not in MATERIAL_PLAY_ACTIVITIES or earlier_op==op
                or type(sel.get('as_of_clock')) is not int or sel['as_of_clock']>=receiving['clock']-1
                or sel.get('not_a_causal_self_explanation') is not True
                or sel.get('id')!=stable_id('selected_material_play_exercise',{k:v for k,v in sel.items() if k!='id'})):continue
        parent=_unique([q for q in records if q.get('id')==sel.get('investment_ref')])
        if (not parent or parent.get('actor')!=aid or parent.get('material_object_ref')!=source
                or parent.get('orientation')!=sel.get('orientation') or digest(parent)!=sel.get('investment_digest')
                or not _is_material_play_source(parent)
                or not material_investment_standing(owner,parent)):continue
        for q in _material_variation_course(owner,source,limit=None):
            if (q['event_ref']!=earlier_path.get('event') or q['experience_ref']!=earlier_path.get('experience_ref')
                    or q['event_ref'] in (parent.get('origin_event'),event_ref)):continue
            prior=_performed_material_course(owner,q,earlier_op)
            if (not prior or prior['option_ref']!=sel.get('option_ref')
                    or prior['clock']!=sel['as_of_clock']+1 or prior['clock']>=receiving['clock']
                    or prior['world_request']!=sel.get('world_request') or prior['occasion_terms']!=sel.get('occasion_terms')):continue
            ep=_unique([x for x in episodes if x.get('id')==prior['episode_ref']])
            if not ep or ep.get('location')!=sel.get('location'):continue
            origin=_unique([x for x in _get(owner,'object_encounters',[]) if x.get('id')==parent.get('source_personal_encounter_refs',[None])[-1]])
            encounters=[x.get('id') for x in _get(owner,'object_encounters',[])]
            if (not origin or len(encounters)!=len(set(encounters))
                    or encounters.index(origin['id'])>=encounters.index(q['encounter_ref'])):continue
            b={'actor':aid,'source_investment_ref':parent['id'],'source_investment_digest':digest(parent),
                'source_material_object_ref':source,'orientation':parent['orientation'],
                **_affect_play_source_meaning(parent),
                'selected_exercise':copy(sel),'source_exercise':prior,
                'prior_episode_ref':prior['episode_ref'],'source_operation':earlier_op,
                'source_location':sel['location'],'receiving_operation':op,'receiving_location':receiving['location'],
                'receiving_event':event_ref,'receiving_experience_ref':experience_ref,
                'receiving_episode_ref':receiving['id'],'receiving_episode_digest':digest(receiving),
                'receiving_path_digest':digest(path),'receiving_participation_digest':digest(part),
                'current_sign_refs':signs,'as_of_clock':receiving['clock'],
                'not_transferred_skill_or_inferred_motive':True,'grade':GRADE}
            row={'id':stable_id('exercised_material_concern',b),**b}
            if expected is None or row==expected:out.append(row)
    return sorted(out,key=lambda q:(q['source_exercise']['clock'],q['id']),reverse=True)


def possible_exercised_material_concern_sources(actor,experience,event_ref):
    sel=experience.get('own_practical_selection') or {}
    if (experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or sel.get('selected_project_refs')!=[] or sel.get('possible_end_trial')):return []
    rows=_material_concern_uses(actor,event_ref,experience['ref']);out=[];seen=set()
    for q in rows:
        if q['source_investment_ref'] in seen:continue
        seen.add(q['source_investment_ref'])
        out.append({k:copy(q[k]) for k in ('id','source_investment_ref','source_material_object_ref','orientation',
            'prior_episode_ref','source_operation','source_location','receiving_operation','receiving_location',
            'current_sign_refs','not_transferred_skill_or_inferred_motive','grade',
            'prior_affect_play_meaning') if k in q})
        if len(out)==8:break
    return out


def exercised_material_concern_standing(owner,formation):
    claim=formation.get('exercised_material_concern_ref');use=formation.get('exercised_material_concern_use')
    if claim is None and use is None:return True
    if (type(claim) is not str or type(use) is not dict or claim!=use.get('id')
            or use.get('prior_episode_ref') not in {q.get('ref') for q in formation.get('prior_episodes',[])}
            or formation.get('qualified_operations')!=[use.get('receiving_operation')]
            or not {q.get('ref') for q in formation.get('received_signs',[])}&set(use.get('current_sign_refs',[]))):return False
    if formation.get('source_form_refs'):
        uses=formation.get('exercised_formation_uses',[])
        if (not isinstance(uses,list) or not all(isinstance(u,dict) for u in uses)
                or (set(formation['source_form_refs'])!=set(formation.get('exercised_form_source_refs',[]))
                    and not (formation.get('exact_composition_world_receipts_required') and 'exercised_coregulation_source_ref' in formation))
                or len(uses)!=len(formation.get('exercised_form_source_refs',[]))
                or formation.get('selected_exercised_formation_use_refs')!={u.get('source_form_ref'):u.get('id') for u in uses}
                or formation.get('retained_prior_episode_dependency') is not True
                or formation.get('retained_current_receipt_dependency') is not True):return False
        episodes=[use.get('prior_episode_ref'),*[u.get('episode_ref') for u in uses]]
        if any(not isinstance(e,str) for e in episodes) or len(set(episodes))!=len(episodes):return False
    return len(_material_concern_uses(owner,formation.get('event'),formation.get('experience_ref'),expected=use))==1


def _exercise_received_features(owner,use):
    """Actor's actual retained exercise receipts, not objective context or prose.

    Keep exact sign identities in the offer. Only personally received signs
    of this exercise are read, never another actor's private circumstances.
    """
    path=_unique([p for p in _get(owner,'evidence_paths',[])
                  if p.get('event')==use['event_ref'] and p.get('experience_ref')==use['experience_ref']])
    ep=_unique([e for e in _get(owner,'lived_genesis_episodes',[])
                if e.get('id')==use['episode_ref'] and e.get('event_ref')==use['event_ref']
                and e.get('experience_ref')==use['experience_ref']
                and e.get('actor')==use['actor'] and digest(e)==use['episode_digest']])
    if not path or not ep:return []
    # The own-course receipt proves an exercise. Its co-received material
    # and interpersonal circumstances need not themselves be own acts.
    # Never expand to signs outside this personally received episode.
    refs=set(path.get('received_cue_refs',[])) & set(ep.get('received_sign_refs',[]))
    anchors=set(use['received_sign_refs'])
    if not anchors or not anchors<=refs:return []
    native=ep.get('personally_perceived_sign_sources',[])
    rows=path.get('lived_affect_signs_analytic_only',[])
    out=[]
    for ref in sorted(refs):
        s=_unique([q for q in rows if q.get('ref')==ref])
        n=_unique([q for q in native if q.get('cue_ref')==ref])
        if (not s or not n or n.get('source_actor')!=s.get('source_actor')
                or n.get('kind')!=s.get('kind')):continue
        out.append({'ref':ref,'kind':s.get('kind'),'source_actor':s.get('source_actor'),
                    'tags':copy(s.get('tags',[]))})
    return out


def _addressed_vocal_apprehension(use):
    local=use.get('addressed_vocal_receipt')
    if not isinstance(local,dict):return None
    response=local['personal_response']
    return {'addressed_party_ref':local['binding']['addressed_party_ref'],
            'own_operation':'SIGNAL','received_response_kind':response['receipt']['sign_kind'],
            'modality':response['modality'],'not_assured_future_response':True}


def _project_acquisition_mediation(row,via):
    if via is not None:
        row['mediating_exercise_ref']=via.get('id')
        if isinstance(via.get('project_refunctioning_at_choice'),dict):
            row['refunctioned_undertaking_at_mediation']=copy(via['project_refunctioning_at_choice'])
        meaning=via.get('semantic_substance_at_choice')
        if _valid_formed_course_semantic_witness(meaning):
            row['semantic_substance_at_mediation']={'content':meaning['content'][:512],
                'kind':meaning['kind'],'not_a_conscious_self_account':True}
            if len(meaning['content'])>512:row['mediation_content_excerpt']=True
        else:row['semantic_substance_at_mediation_status']='UNRECORDED_LEGACY_USE'
    return row


def _exercised_apprehension_ancestry_offer(owner,form):
    """Bounded semantic projection of the already-standing acquisition graph.

    Follow actual exercised-form dependencies, not all associative links.
    The caller has qualified the complete historical ancestry; this packet
    neither replaces that standing nor makes its contents actor-accessible.
    """
    forms=_get(owner,'forms',{})
    queue=[(form,None,0)];seen=set();out=[];cursor=0
    scheduled={form['id']} if isinstance(form.get('id'),str) else set()
    truncated=False;alternate_routes=False
    while cursor<len(queue) and len(out)<4:
        node,via,depth=queue[cursor];cursor+=1
        fid=node.get('id')
        if not isinstance(fid,str) or fid in seen:continue
        seen.add(fid)
        b=node.get('historical_formation') or {}
        for use in b.get('exercised_formation_uses',[]):
            if not isinstance(use.get('project_refunctioning_at_choice'),dict):continue
            if len(out)>=4:truncated=True;break
            out.append(_project_acquisition_mediation({'acquired_form_ref':fid,
                'source_kind':'ACTUALLY_EXERCISED_REFUNCTIONED_UNDERTAKING',
                'source_episode_ref':use['episode_ref'],'exercise_use_ref':use['id'],
                'location':use['location'],'refunctioned_undertaking_at_exercise':copy(use['project_refunctioning_at_choice']),
                'exercised_ancestry_depth':depth},via))
        for use in b.get('exercised_formation_uses',[]):
            projection=_addressed_vocal_apprehension(use)
            if not projection:continue
            if len(out)>=4:truncated=True;break
            out.append(_project_acquisition_mediation({'acquired_form_ref':fid,
                'source_kind':'ACTUALLY_EXERCISED_ADDRESSED_VOCAL_ACTIVITY',
                'source_episode_ref':use['episode_ref'],'exercise_use_ref':use['id'],
                'location':use['location'],'addressed_vocal_exercise_as_received':projection,
                'exercised_ancestry_depth':depth},via))
        source=b.get('exercised_cultural_inquiry_use')
        if (isinstance(source,dict)
                and b.get('exercised_cultural_inquiry_source_ref')==source.get('id')
                and isinstance(source.get('id'),str)):
            row={'acquired_form_ref':fid,'cultural_exercise_ref':source['id'],
                 'source_kind':source.get('source_kind','DIRECT_ACQUIRED_REFERENCE_INQUIRY'),
                 'source_episode_ref':source.get('episode_ref'),
                 'reference_ref':source.get('reference_ref'),'speaker_ref':source.get('speaker_ref'),
                 'object_ref':source.get('object_ref'),'location':source.get('location'),
                 'exercised_ancestry_depth':depth}
            if source.get('source_kind')=='ACTUALLY_EXERCISED_CROSS_OBJECT_ATTENTION':
                row['earlier_object_ref']=source.get('earlier_object_ref')
                for key in ('earlier_received_description','exercised_received_description'):
                    value=source.get(key)
                    if isinstance(value,str):
                        row[key]=value[:512]
                        if len(value)>512:row[key+'_excerpt']=True
            if len(out)>=4:truncated=True
            else:out.append(_project_acquisition_mediation(row,via))
        coreg=b.get('exercised_coregulation_use')
        if isinstance(coreg,dict) and b.get('exercised_coregulation_source_ref')==coreg.get('id'):
            from .co_regulation_history import exercised_coregulation_apprehension
            projection=exercised_coregulation_apprehension(owner,coreg)
            if projection:
                if len(out)>=4:truncated=True
                else:out.append(_project_acquisition_mediation({'acquired_form_ref':fid,
                    'source_episode_ref':coreg.get('episode_ref'),'location':coreg.get('location'),
                    'exercised_ancestry_depth':depth,**projection},via))
        affect=b.get('exercised_affect_use')
        if (isinstance(affect,dict) and b.get('exercised_affect_source_ref')==affect.get('id')):
            # Project only the actual selected affect identity/operation and
            # as-exercised semantic record when its exact digest still exists.
            es=_get(owner,'expectations',[])
            rec=_unique([a for e in es for a in e.get('affective_organizations',[])
                if a.get('id')==affect.get('affect_ref') and digest(a)==affect.get('affect_digest')])
            row={'acquired_form_ref':fid,'source_kind':'EXERCISED_ACTIVITY_AFFECT',
                'affect_exercise_ref':affect.get('id'),'affect_ref':affect.get('affect_ref'),
                'source_episode_ref':affect.get('episode_ref'),'location':affect.get('location'),
                'operation':affect.get('operation'),'project_ref':affect.get('project_ref'),
                'exercised_ancestry_depth':depth,'not_actor_self_account_or_other_motive':True}
            if rec:
                row['constituted_affect']={k:rec[k] for k in ('affect_name','personal_sense','course_orientation') if k in rec}
            else:row['constituted_affect_status']='EXACT_HISTORICAL_MEANING_NOT_PROJECTED'
            if len(out)>=4:truncated=True
            else:out.append(_project_acquisition_mediation(row,via))
        integration=b.get('exercised_private_integration_use')
        if (isinstance(integration,dict)
                and b.get('exercised_private_integration_source_ref')==integration.get('id')
                and isinstance(integration.get('id'),str)):
            if len(out)>=4:truncated=True
            else:
                receiving=integration.get('receiving') or {}
                row={'acquired_form_ref':fid,
                     'private_integration_ref':integration['id'],
                     'source_kind':'ACTUALLY_EXERCISED_PRIVATE_INTEGRATION',
                     'source_episode_ref':integration.get('comparison_episode_ref'),
                     'comparison_ref':integration.get('comparison_ref'),
                     'compared_source_events':copy((integration.get('comparison_witness') or {}).get('source_events',[])),
                     'receiving_operation':receiving.get('operation'),'receiving_episode_ref':receiving.get('episode_ref'),
                     **({'receiving_project_ref':receiving['project_receipt']['project_ref']} if receiving.get('project_receipt') else {}),
                     'location':receiving.get('location'),'exercised_ancestry_depth':depth}
                content=integration.get('actual_private_articulation')
                if isinstance(content,str):
                    row['actual_private_articulation']=content[:512]
                    if len(content)>512:row['articulation_excerpt']=True
                paired=_prior_comparison_pair_ancestry(owner,integration,b.get('source_form_refs',[]))
                if paired:row['selected_compared_exercise_ancestry']=paired
                out.append(_project_acquisition_mediation(row,via))
        concern=b.get('exercised_material_concern_use')
        if (isinstance(concern,dict) and isinstance(concern.get('id'),str)
                and b.get('exercised_material_concern_ref')==concern['id']):
            if len(out)>=4:truncated=True
            else:
                course=concern.get('source_exercise') or {}
                encounter=course.get('encounter') or {}
                variation=encounter.get('received_material_variation') or {}
                row={'acquired_form_ref':fid,'material_concern_exercise_ref':concern['id'],
                     'source_kind':'ACTUALLY_EXERCISED_MATERIAL_CONCERN',
                     'source_investment_ref':concern.get('source_investment_ref'),
                     'source_material_object_ref':concern.get('source_material_object_ref'),
                     'orientation_at_exercise':concern.get('orientation'),
                     'source_episode_ref':concern.get('prior_episode_ref'),
                     'source_operation':concern.get('source_operation'),
                     'source_location':concern.get('source_location'),
                     'receiving_operation':concern.get('receiving_operation'),
                     'receiving_episode_ref':concern.get('receiving_episode_ref'),
                     'location':concern.get('receiving_location'),'exercised_ancestry_depth':depth}
                # These are historical personal receipts, not today's object
                # state, objective title, or an inferred Other's experience.
                surface=variation.get('surface')
                if isinstance(surface,dict):
                    row['material_surface_as_received']={k:v[:128] for k,v in surface.items()
                        if k in ('hue','contour','pattern') and isinstance(v,str)}
                    if row['material_surface_as_received']!=surface:row['surface_excerpt']=True
                meaning=concern.get('prior_affect_play_meaning')
                if isinstance(meaning,str):
                    row['prior_affect_play_meaning']=meaning[:512]
                    if len(meaning)>512:row['prior_affect_play_meaning_excerpt']=True
                out.append(_project_acquisition_mediation(row,via))
        aggregate=b.get('aggregate_practice_basis') or {}
        origin=aggregate.get('joint_ordinary_course_origin')
        if isinstance(origin,dict):
            if len(out)>=4:truncated=True
            else:
                row={'acquired_form_ref':fid,'source_kind':'JOINTLY_CONSTITUTED_ORDINARY_COURSE',
                     'practice_ref':aggregate['practice_ref'],'source_episode_ref':aggregate['prior_episode_ref'],
                     'receiving_episode_ref':aggregate['receiving_episode_ref'],'location':aggregate['location'],
                     'joint_ordinary_course_origin':copy(origin),'exercised_ancestry_depth':depth}
                out.append(_project_acquisition_mediation(row,via))
        exact=b.get('exact_composition_world_receipts') or {}
        other=exact.get('intervening_other_activity');block=exact.get('intervening_block');partial=exact.get('intervening_partial')
        if isinstance(other,dict) or isinstance(block,dict) or isinstance(partial,dict):
            if len(out)>=4:truncated=True
            else:
                row={'acquired_form_ref':fid,'source_kind':'EXERCISED_COMPOSITION_WITH_INTERVENING_HISTORY',
                     'receiving_episode_ref':exact['receiving']['episode_ref'],
                     'receiving_operation':exact['receiving']['operation'],
                     'exercised_ancestry_depth':depth,
                     'not_actor_self_account_or_objective_cause':True}
                if isinstance(other,dict):
                    receipt=other['personal_receipt'];r=receipt['receipt']
                    row['other_activity_as_received']={k:copy(r[k]) for k in ('event_ref','experience_ref','sign_ref','source_actor','sign_kind','clock','location')}
                    row['other_activity_as_received']['modality']=receipt['modality']
                    if 'participated_vocal_response' in r:
                        own=r['participated_vocal_response']
                        row['other_activity_as_received']['own_addressed_activity']={k:copy(own[k]) for k in ('own_operation','own_episode_ref','selected_addressed_party_ref')}
                    if 'participated_vocal_initiation' in r:
                        own=r['participated_vocal_initiation']
                        row['other_activity_as_received']['own_responsive_activity']={k:copy(own[k]) for k in ('own_operation','own_episode_ref','own_response_sign_ref','selected_addressed_party_ref')}
                    if 'received_object_ref' in receipt:row['other_activity_as_received']['received_object_ref']=receipt['received_object_ref']
                    if 'received_ordinary_act' in receipt:row['other_activity_as_received']['received_ordinary_act']=copy(receipt['received_ordinary_act'])
                if isinstance(block,dict):
                    r=block['personal_receipt']
                    row['own_unfinished_activity']={k:copy(r[k]) for k in ('episode_ref','event_ref','experience_ref','clock','location','operation','selected_project_refs','own_status','own_sign_ref')}
                if isinstance(partial,dict):
                    r=partial['personal_receipt'];row['own_unfinished_addressed_activity']={k:copy(r[k]) for k in ('episode_ref','event_ref','experience_ref','clock','location','operation','own_status','addressed_party_ref','own_sign_ref')}
                out.append(_project_acquisition_mediation(row,via))
        for use in b.get('exercised_formation_uses',[]):
            if not isinstance(use,dict) or not isinstance(use.get('id'),str):continue
            parent=use.get('source_form_ref')
            if (not isinstance(parent,str)
                    or parent not in b.get('source_form_refs',[])
                    or parent not in b.get('exercised_form_source_refs',[])):continue
            ancestor=forms.get(parent)
            if not isinstance(ancestor,dict) or ancestor.get('id')!=parent:continue
            if parent in scheduled:
                alternate_routes=True
                continue
            if len(queue)>=64:
                truncated=True
                continue
            scheduled.add(parent)
            queue.append((ancestor,use,depth+1))
    truncated=truncated or cursor<len(queue)
    if not out and not truncated:return None
    return {'sources':out,'additional_ancestry_not_projected':truncated,
            'alternate_exercised_routes_not_projected':alternate_routes,
            'not_actor_memory_or_complete_ancestry':True}


def _exercise_ingredient_offer(owner,form,use):
    """Project existing acquisition and exercise; do not invent a new store.

    A semantic constructor can distinguish histories without attributing
    explicit awareness of the whole history to the actor.
    """
    b=form['historical_formation']
    received=_exercise_received_features(owner,use)
    apprehension=_exercised_apprehension_ancestry_offer(owner,form)
    return {'exercise_use_ref':use['id'],'acquisition_event_ref':b.get('event'),
            'acquisition_received_signs':copy(b.get('received_signs',[])),
            'acquisition_source_form_refs':copy(b.get('source_form_refs',[])),
            'acquisition_exercised_use_refs':[q['id'] for q in b.get('exercised_formation_uses',[])],
            'exercised_project_ref':use.get('project_ref'),
            **({'refunctioned_undertaking_at_exercise':copy(use['project_refunctioning_at_choice'])} if 'project_refunctioning_at_choice' in use else {}),
            'exercise_received_signs':received,
            **({'ordinary_object_exercise_as_received':{'material_object_ref':use['ordinary_object_receipt']['binding']['material_object_ref'],
                'variation':copy(use['ordinary_object_receipt']['received_material_variation']),
                **({'selected_material_target':use['ordinary_object_receipt']['binding']['selected_material_target']}
                   if 'selected_material_target' in use['ordinary_object_receipt']['binding'] else {}),
                **({k:use['ordinary_object_receipt'][k] for k in ('selected_departure_location','received_arrival_location') if k in use['ordinary_object_receipt']})}} if 'ordinary_object_receipt' in use else {}),
            **({'addressed_vocal_exercise_as_received':_addressed_vocal_apprehension(use)} if 'addressed_vocal_receipt' in use else {}),
            'exercise_anchor_sign_refs':copy(use['received_sign_refs']),
            **({'acquisition_apprehension_ancestry':apprehension} if apprehension is not None else {}),
            **({'semantic_substance_at_exercise':copy(use['semantic_substance_at_choice'])}
               if _valid_formed_course_semantic_witness(use.get('semantic_substance_at_choice')) else
               {'semantic_substance_at_exercise_status':'UNRECORDED_LEGACY_USE'}),
            'historical_ingredients_not_actor_self_knowledge':True}


def without_apprehension_projections(offers):
    """Preserve all incumbent offer identities and substance."""
    return [{**q,'historical_ingredient':{
        k:v for k,v in q['historical_ingredient'].items() if k!='acquisition_apprehension_ancestry'}}
        if 'acquisition_apprehension_ancestry' in q.get('historical_ingredient',{}) else q for q in offers]


def attach_apprehension_projections(packet,offers):
    """Enrich only spare packet capacity after incumbent routes are allocated."""
    from .types import canonical
    key='historically_exercised_formation_sources'
    base=packet.get(key)
    if not base or base!=without_apprehension_projections(offers):return packet
    rows=list(base);out=packet
    for i,q in enumerate(offers):
        if 'acquisition_apprehension_ancestry' not in q.get('historical_ingredient',{}):continue
        trial=list(rows);trial[i]=q
        candidate={**packet,key:trial}
        if len(canonical(candidate).encode('utf-8'))<=128000:
            rows=trial;out=candidate
    return out


def _exercise_ingredient_signature(use,ingredient):
    # Do not create diversity merely from event/sign IDs, order or clock.
    # Different actual course or received source/feature may matter; the
    # semantic constructor can still produce equal meanings or nonformation.
    signs=sorted({digest({'kind':s.get('kind'),'source_actor':s.get('source_actor'),
                          'tags':sorted({t.casefold() for t in s.get('tags',[]) if isinstance(t,str)})})
                  for s in ingredient['exercise_received_signs']})
    material=ingredient.get('ordinary_object_exercise_as_received',{})
    if 'selected_material_target' in material:
        signs.append(digest({'selected_material_target':material['selected_material_target']}))
    if 'selected_departure_location' in material:
        signs.append(digest({'departure':material['selected_departure_location'],'arrival':material['received_arrival_location']}))
    meaning=ingredient.get('semantic_substance_at_exercise')
    revision=ingredient.get('refunctioned_undertaking_at_exercise')
    if revision is not None:meaning={'form_meaning':meaning,'refunctioned_undertaking':revision}
    return (use.get('project_ref'),use.get('operation'),tuple(signs),
            digest(meaning) if meaning is not None else None)


def _select_formation_use(uses,requested=None):
    if requested is None:return uses[0] if uses else None
    return _unique([q for q in uses if q.get('id')==requested])


def _bounded_formation_ingredient_offers(local,cross,variants):
    """Keep legacy prefix and cross-site opportunity, then a bounded contrast.

    This is an offer budget, not a claim of psychological priority.
    """
    primary=(local[:6]+cross[:max(2,8-min(6,len(local)))])[:8] if cross else local[:8]
    if not variants:return primary
    reserve=min(2,len(variants))
    keep=primary[:8-reserve]
    if cross and not any('source_location' in q for q in keep):
        keep=keep[:-1]+[cross[0]] if keep else [cross[0]]
    out=keep+variants[:reserve]
    for q in primary:
        if len(out)>=8:break
        if q not in out:out.append(q)
    return out


def _formation_ingredient_group_offers(group):
    """Reserve known contrasts, not differences in recording coverage.

    The first eligible use remains primary unless it lacks recorded meaning
    and a use of the same received configuration has recorded meaning.
    That is a projection preference, not equivalence of the histories.
    """
    first=next(iter(group))
    primary=first
    if first[3] is None:
        primary=next((s for s in group if s[:3]==first[:3] and s[3] is not None),first)
    distinct=[];uncertain=[]
    recorded_configurations={sig[:3] for sig in group if sig[3] is not None}
    for sig,offer in group.items():
        if sig==primary:continue
        # Unknown meaning is a coverage distinction whenever the same
        # actual configuration has recorded substance, not just when it
        # matches the primary offer. It remains an eligible fallback.
        # A configuration with only unknown meanings is still distinct.
        coverage_only=(sig[3] is None and sig[:3] in recorded_configurations)
        target=distinct if not coverage_only and (sig[:3]!=primary[:3] or
            (sig[3] is not None and primary[3] is not None)) else uncertain
        if len(target)<2:target.append(offer)
    return group[primary],distinct,uncertain


def possible_exercised_formation_sources(actor,experience,event_ref):
    if (experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED'
            or not experience.get('participated') or not experience.get('own_practical_selection')):return []
    result=[];cross_result=[];variants=[];uncertain=[]
    receiving=_receiving_exercise(actor,event_ref,experience['ref'])
    source_stands=historical_form_standing_reader(actor)
    for f in actor.get('forms',{}).values():
        if not f.get('historical_formation') or not source_stands(f):continue
        rows=_formation_ingredients(actor,f,experience['location'],experience['clock'],cross=receiving is not None,
            receiving_operation=receiving.get('actor_felt_attempt') if receiving else None,
            receiving_event=event_ref if receiving else None)
        # Preserve the previous project offer eligibility. The new route
        # does not expose previously unoffered legacy project ancestry.
        legacy_project=bool(f['historical_formation'].get('new_undertaking_ref') or
                            f['historical_formation'].get('activity_refs'))
        seen={}
        for q in rows:
            if not legacy_project and q.get('use_kind')!='EXPLICIT_PROJECT_FREE_FORM_EXERCISE' and not q.get('project_refunctioning_at_choice'):continue
            loc=q['location'];key=(loc,q.get('use_kind'))
            ingredient=_exercise_ingredient_offer(actor,f,q)
            sig=_exercise_ingredient_signature(q,ingredient)
            group=seen.setdefault(key,{})
            if sig in group:continue
            offer={**({'actual_use_kind':q['use_kind']} if 'use_kind' in q else {}),'source_form_ref':f['id'],'prior_episode_ref':q['episode_ref'],
                'exercised_operation':q['operation'],
                'meaning_hypothesis':(ingredient.get('semantic_substance_at_exercise') or {}).get('content',f['content']),
                'historical_ingredient':ingredient,
                'optional_historical_ingredient_not_current_permission_or_self_account':True,
                **({'requires_exact_circulation_binding':True} if q['operation']=='CARRY_OBJECT' and q.get('use_kind')=='EXPLICIT_PROJECT_FREE_FORM_EXERCISE' else {})}
            if receiving and q.get('use_kind')=='EXPLICIT_PROJECT_FREE_FORM_EXERCISE' and q['operation']==receiving['actor_felt_attempt']:
                repeated=_same_operation_receiving_use(actor,f,loc,experience['clock'],event_ref,q['operation'])
                if not repeated or loc!=experience['location']:continue
                offer['repeated_operation_current_use_ref']=repeated['id']
            if loc!=experience['location']:
                offer.update(source_location=loc,receiving_location=experience['location'],
                             requires_independently_exercised_receiving_means=True)
            group[sig]=offer
        for (loc,_),group in seen.items():
            primary,distinct,coverage=_formation_ingredient_group_offers(group)
            (result if loc==experience['location'] else cross_result).append(primary)
            variants.extend(distinct[:max(0,2-len(variants))])
            uncertain.extend(coverage[:max(0,2-len(uncertain))])
    return _bounded_formation_ingredient_offers(result,cross_result,(variants+uncertain)[:2])


def world_qualified_formation_view(world,actor):
    """Analyst-side qualification only; never replace native actor history."""
    from .historical_vocal_livelihood import qualified_vocal_livelihood_source_refs
    from .historical_work_care import qualified_recurrent_work_care_refs
    from .historical_received_care_affect import qualified_care_exploration_refs,qualified_own_care_response_refs
    from .household_reproduction import qualified_household_cargo_course_refs
    from .ordinary_life import projected_regulation_orientations
    from .historical_routine_reorganization import statement_method_world_view
    from .collective_interruption import qualified_interruption_refs
    from .mediated_efficacy import projected_preproject_practice
    practice_view=projected_preproject_practice(world,actor)
    view={**statement_method_world_view(world,actor),
          'practice_exposures':practice_view['rows'],
          'qualified_collective_interruption_refs':qualified_interruption_refs(world,actor),
          'qualified_aggregate_practice_world_refs':sorted(set(aggregate_practice_world_refs(world,actor))|set(practice_view['qualified_refs'])),
          'qualified_exact_composition_world_refs':qualified_exact_composition_refs(world,actor),
          'qualified_vocal_livelihood_source_refs':qualified_vocal_livelihood_source_refs(world,actor),
          'qualified_recurrent_work_care_refs':qualified_recurrent_work_care_refs(world,actor),
          'qualified_care_exploration_refs':qualified_care_exploration_refs(world,actor),
          'qualified_own_care_response_refs':qualified_own_care_response_refs(world,actor),
          'qualified_household_cargo_course_refs':qualified_household_cargo_course_refs(world,actor),
          'co_regulation_orientations':projected_regulation_orientations(world,actor)}
    from .slow_recurrence import qualified_symbolic_participation_world_refs
    view['qualified_symbolic_participation_world_refs']=qualified_symbolic_participation_world_refs(world,view)
    from .activity import qualified_project_refunctioning_refs
    view['qualified_project_refunctioning_refs']=qualified_project_refunctioning_refs(world,actor,view=view)
    return view


def world_qualified_exercised_formation_sources(world,actor,experience,event_ref):
    """Same historical world qualification at offer and admission."""
    view=world_qualified_formation_view(world,actor)
    rows=possible_exercised_formation_sources(view,experience,event_ref)
    receiving=_exact_receiving_world_occurrence(world,actor,event_ref,experience['ref'])
    if not receiving:return rows
    for row in rows:
        f=actor['forms'][row['source_form_ref']]
        use_ref=row['historical_ingredient']['exercise_use_ref']
        uses=_formation_ingredients(actor,f,experience['location'],experience['clock'],[row['prior_episode_ref']],
            cross=True,receiving_operation=receiving['operation'],receiving_event=event_ref)
        use=_unique([u for u in uses if u['id']==use_ref])
        occurrence=qualified_exercised_occurrence(world,actor,use) if use else None
        if occurrence:
            row.update(actual_use_ref=use_ref,actual_use_occurrence_ref=occurrence['id'],
                       actual_receiving_occurrence_ref=receiving['id'])
            others=_exact_intervening_other_rows(world,actor,{f['id']:occurrence},receiving)
            if others:row['available_intervening_other_activities']=[{'id':_exact_intervening_other_ref(q),
                'personal_receipt':copy(q['personal_receipt'])} for q in others]
            blocks=_exact_intervening_block_rows(world,actor,{f['id']:occurrence},receiving)
            if blocks:row['available_intervening_blocks']=[{'id':q['id'],'personal_receipt':{k:copy(v) for k,v in q['personal_receipt'].items() if k!='retained_witness'}} for q in blocks[-16:]]
            partials=_exact_intervening_partial_rows(world,actor,{f['id']:occurrence},receiving)
            if partials:row['available_intervening_partials']=[{'id':q['id'],'personal_receipt':{k:copy(v) for k,v in q['personal_receipt'].items() if k not in ('retained_witness','election_digest','addressed_vocal_binding')}} for q in partials[-16:]]
    return rows


def require_world_qualified_formation_ancestry(world,actor,candidates):
    """Refuse world-severed ancestry even if a raw actor-local source stands.

    Keep specialized issuer guards and ordinary native candidate validation.
    This checks historical standing, not present feasibility or recruitment.
    """
    refs=set()
    for q in candidates:
        if q.get('kind') not in ('ADD_FORM','DIFFERENTIATE'):continue
        b=q.get('formation_basis')
        if not isinstance(b,dict) or not isinstance(b.get('source_form_refs'),list):continue
        refs.update(r for r in b['source_form_refs'] if isinstance(r,str))
    if not refs:return
    view=world_qualified_formation_view(world,actor)
    for ref in sorted(refs):
        form=actor.get('forms',{}).get(ref)
        if form and historical_form_standing(actor,form) and not historical_form_standing(view,form):
            raise ValueError('GENERAL_DESCENDANT_UNQUALIFIED_WORLD_SOURCE')

def _explicit_prior_witnesses(owner, prior, *, retain_participation=False):
    """Retain the actual named earlier episodes, including unfulfilled activity.

    The exercised-source reader only requalifies the selected performed
    ingredient. A second explicitly cited, possibly blocked experience must
    not become decorative once the form is admitted. This bounded receipt
    uses retained native history, not an assertion of compacted-source proof.
    """
    aid=_get(owner,'id',_get(owner,'actor'))
    if not isinstance(prior,list) or any(not isinstance(q,dict) for q in prior):return None
    rows=[];seen=set()
    for q in prior:
        ref=q.get('ref');event=q.get('event');ex=q.get('experience_ref')
        if not all(isinstance(k,str) and k for k in (ref,event,ex)) or ref in seen:return None
        seen.add(ref)
        ep=_unique([e for e in _get(owner,'lived_genesis_episodes',[]) if e.get('actor')==aid
                    and e.get('id')==ref and e.get('event_ref')==event and e.get('experience_ref')==ex])
        path=_unique([p for p in _get(owner,'evidence_paths',[]) if p.get('event')==event and p.get('experience_ref')==ex])
        if (not ep or not path or ref!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':event,'experience':ex})
                or not set(ep.get('received_sign_refs',[]))<=set(path.get('received_cue_refs',[]))
                or (ep.get('actor_felt_attempt') and ep['actor_felt_attempt']!=path.get('own_action'))):return None
        row={'episode_ref':ref,'episode_digest':digest(ep),'path_digest':digest(path)}
        if retain_participation and ep.get('actor_felt_attempt'):
            # A named own attempt is not its objective performance. Bind the
            # independently retained settlement too, including actual blocks.
            participation=_unique([p for p in _get(owner,'participation_history',[])
                if p.get('actor')==aid and p.get('event_ref')==event and p.get('experience_ref')==ex
                and p.get('own_attempted_operation')==ep['actor_felt_attempt']])
            if (not participation or participation.get('own_status') not in ('PERFORMED','PARTIAL','BLOCKED')):return None
            view={'id':aid,'evidence_paths':_get(owner,'evidence_paths',[]),
                  'participation_history':_get(owner,'participation_history',[])}
            if participation['own_status']=='PERFORMED' and not performed_episode(view,ep):return None
            row.update(participation_digest=digest(participation),own_status=participation['own_status'])
        rows.append(row)
    return rows


def _explicit_current_witness(owner, formation):
    """Retain the witness's own experience, never the Other's private state."""
    witness=_reconstitutive_current_witness(owner,formation)
    if not witness or witness['kind'] not in ('LIVED_EPISODE','RECEIVED_OTHER_SIGN'):return None
    if witness['kind']=='RECEIVED_OTHER_SIGN':
        # Same actor-local outward-sign qualification as received memory.
        from .reflective_regulation import _received_event_memory_witness
        aid=_get(owner,'id',_get(owner,'actor'))
        source={'origin':[formation['event']],'experience':formation['experience_ref']}
        rows=[_received_event_memory_witness(owner,aid,source,q['ref']) for q in formation['received_signs']]
        if not all(rows):return None
        witness={**witness,'received_sign_witnesses':rows}
    return witness


def explicit_current_formation_standing(owner,formation):
    if 'retained_current_receipt_dependency' not in formation and 'explicit_current_receipt_witness' not in formation:return True
    if formation.get('retained_current_receipt_dependency') is not True:return False
    fresh=_explicit_current_witness(owner,formation)
    return fresh is not None and fresh==formation.get('explicit_current_receipt_witness')


def exercised_formation_uses_standing(owner,formation):
    claims=formation.get('exercised_form_source_refs',[]);uses=formation.get('exercised_formation_uses',[])
    if (not isinstance(claims,list) or not isinstance(uses,list) or any(not isinstance(r,str) for r in claims)
            or any(not isinstance(u,dict) for u in uses) or len(claims)!=len(set(claims))
            or len(claims)!=len(uses) or {u.get('source_form_ref') for u in uses}!=set(claims)
            or not set(claims)<=set(formation.get('source_form_refs',[]))):return False
    selected=formation.get('selected_exercised_formation_use_refs')
    if 'selected_exercised_formation_use_refs' in formation:
        if (not isinstance(selected,dict) or not claims or selected!={u['source_form_ref']:u.get('id') for u in uses}
                or formation.get('retained_prior_episode_dependency') is not True
                or not all(isinstance(x,str) and x for x in selected.values())):return False
    if any(u.get('operation')=='CARRY_OBJECT' and u.get('use_kind')=='EXPLICIT_PROJECT_FREE_FORM_EXERCISE' for u in uses) and formation.get('exact_composition_world_receipts_required') is not True:return False
    forms=_get(owner,'forms',{});prior={e['ref'] for e in formation.get('prior_episodes',[])}
    cross=formation.get('cross_setting_exercised_formation_receipt')
    # New explicitly indispensable retained-history dependency is opt-in;
    # legacy named episodes may have been integrated into other forms of
    # durable historical organization. Do not impose a global raw-history gate.
    required=formation.get('retained_prior_episode_dependency')
    if 'retained_prior_episode_dependency' in formation and required is not True:return False
    if required is True or 'explicit_prior_episode_witnesses' in formation:
        retained=formation.get('explicit_prior_episode_witnesses')
        fresh=_explicit_prior_witnesses(owner,formation.get('prior_episodes'),retain_participation=required is True)
        if (cross is None and required is not True) or not fresh or fresh!=retained:return False
    if uses or cross is not None:
        ep=_unique([e for e in _get(owner,'lived_genesis_episodes',[]) if e.get('event_ref')==formation.get('event')
                    and e.get('experience_ref')==formation.get('experience_ref') and e.get('actor')==_get(owner,'id',_get(owner,'actor'))])
        if cross is not None or (ep and any(u.get('location')!=ep.get('location') for u in uses)):
            fresh=_receiving_basis(owner,formation)
            if (not fresh or fresh!=cross or not uses or not any(u.get('location')!=fresh['location'] for u in uses)
                    or any(u.get('as_of_clock')!=fresh['clock'] for u in uses)
                    or not set(formation.get('activity_refs',[]))<=set(fresh['selected_project_refs'])):return False
            local={fresh['operation']}
            if formation.get('symbolic_means_basis'):local.add('SPEAK')
            if not set(formation.get('qualified_operations',[]))<=local:return False
        elif ep is None:
            # An exercised source must not survive loss of its receiving
            # episode, including removal of the optional cross-setting tag.
            return False
    free=[u for u in uses if u.get('use_kind')=='EXPLICIT_PROJECT_FREE_FORM_EXERCISE']
    if free or 'project_free_formation_receiving_receipt' in formation:
        fresh=_project_free_receiving_basis(owner,formation,free)
        if (not free or not fresh or fresh!=formation.get('project_free_formation_receiving_receipt')
                or any(u['as_of_clock']!=fresh['clock'] for u in free)
                or not set(formation.get('qualified_operations',[]))<={fresh['operation']}
                or not set(formation.get('activity_refs',[]))<=set(fresh['selected_project_refs'])):return False
        if fresh.get('repeated_operation_receipts') and (
                formation.get('selected_exercised_formation_use_refs')!={u['source_form_ref']:u['id'] for u in uses}
                or formation.get('retained_prior_episode_dependency') is not True
                or formation.get('retained_current_receipt_dependency') is not True
                or not explicit_current_formation_standing(owner,formation)):return False
    for u in uses:
        f=forms.get(u['source_form_ref'])
        reader=project_free_formation_source_rows if u.get('use_kind')=='EXPLICIT_PROJECT_FREE_FORM_EXERCISE' else exercised_formation_source_rows
        if (not f or u.get('episode_ref') not in prior or u not in reader(
                owner,f,u.get('location'),u.get('as_of_clock'),[u.get('episode_ref')])):return False
    return True



def _inspected_appearance(owner, use):
    """The personally received description, not objective condition or cause."""
    aid=_get(owner,'id',_get(owner,'actor'))
    rows=[]
    from .historical_productive_reciprocity import APPEARANCES
    for q in _get(owner,'object_encounters',[]):
        obj=q.get('material_object_ref');sign=q.get('perceived_cue_ref')
        if (q.get('actor')==aid and isinstance(obj,str) and q.get('event_ref')==use['event_ref']
                and q.get('experience_ref')==use['experience_ref'] and sign in use['received_sign_refs']
                and q.get('source_kind')=='performed_inspect' and q.get('personally_attempted_operation')=='INSPECT'
                and q.get('received_public_description') in APPEARANCES
                and q.get('id')==stable_id('object_experience',{'actor':aid,'event':use['event_ref'],'cue':sign,'object':obj})):
            rows.append({'object_ref':obj,'sign_ref':sign,'appearance':q['received_public_description'],
                         'encounter_ref':q['id'],'encounter_digest':digest(q)})
    return _unique(rows)


def _changed_encounter_rows(owner, source, location, clock, event):
    """Earlier and later actual exercises of a single historically formed course.

    A changed received distinction is not itself proof of a false prior belief.
    The model may construct a revised, opposed, or unresolved personal meaning.
    Bind the latest comparable prior exercise: no cherry-picking a stale contrast.
    """
    if type(clock) is not int:return []
    uses=exercised_formation_source_rows(owner,source,location,clock+1)
    current=[u for u in uses if u['event_ref']==event and u['operation']=='INSPECT']
    result=[]
    for later in current:
        seen=_inspected_appearance(owner,later)
        if not seen:continue
        prior=[]
        for u in uses:
            if (u['event_ref']==event or u['operation']!='INSPECT' or u['project_ref']!=later['project_ref']):continue
            q=_inspected_appearance(owner,u)
            if q and q['object_ref']==seen['object_ref']:
                prior.append((u,q))
        if not prior:continue
        earlier,old=prior[0]
        if old['appearance']==seen['appearance']:continue
        b={'actor':_get(owner,'id',_get(owner,'actor')),'source_form_ref':source['id'],
           'location':location,'clock':clock,'object_ref':seen['object_ref'],
           'prior_use':earlier,'later_use':later,'earlier_receipt':old,'later_receipt':seen,
           'not_a_causal_explanation_or_proof_of_false_belief':True,'grade':GRADE}
        result.append({'id':stable_id('changed_formed_encounter',b),**b})
    return result


def possible_changed_formed_encounters(actor,experience,event_ref):
    if (experience.get('actor')!=actor['id'] or experience.get('own_action')!='INSPECT'
            or experience.get('status')!='PERFORMED' or not experience.get('own_practical_selection')):return []
    result=[]
    for f in actor.get('forms',{}).values():
        if not f.get('historical_formation') or not historical_form_standing(actor,f):continue
        for b in _changed_encounter_rows(actor,f,experience['location'],experience['clock'],event_ref):
            if any((x.get('historical_formation') or {}).get('changed_encounter_basis',{}).get('id')==b['id'] for x in actor['forms'].values()):continue
            result.append({'basis_ref':b['id'],'source_form_ref':f['id'],'prior_episode_ref':b['prior_use']['episode_ref'],
                'earlier_appearance':b['earlier_receipt']['appearance'],'later_appearance':b['later_receipt']['appearance'],
                'current_sign_ref':b['later_receipt']['sign_ref'],'object_ref':b['object_ref'],
                'project_ref':b['later_use']['project_ref'],'optional_changed_meaning_not_forced_correction':True})
    return result[:8]


def changed_encounter_standing(owner,formation):
    b=formation.get('changed_encounter_basis')
    claim=formation.get('changed_encounter_basis_ref')
    if b is None:return claim is None
    if not isinstance(b,dict) or not isinstance(claim,str) or b.get('id')!=claim:return False
    f=_get(owner,'forms',{}).get(b.get('source_form_ref'))
    if not f or f['id'] not in formation.get('exercised_form_source_refs',[]):return False
    return b in _changed_encounter_rows(owner,f,b.get('location'),b.get('clock'),formation.get('event'))


def _particular_repair_basis(owner,event,experience_ref,obj,sign):
    """An actual selected repair of this object, not generic repair ability.

    Read existing actor-local power, encounter, episode and path receipts. A
    durable orientation can retain its object while independent access, stock
    or permission disappear. This is retained-native-history qualification.
    """
    aid=_get(owner,'id',_get(owner,'actor'))
    if not all(type(x) is str and x for x in (aid,event,experience_ref,obj,sign)):return None
    ep=_receiving_exercise(owner,event,experience_ref)
    if (not ep or ep.get('actor_felt_attempt')!='REPAIR' or
            not any(q.get('cue_ref')==sign and q.get('kind')=='performed_repair'
                    and q.get('source_actor')==aid for q in ep.get('personally_perceived_sign_sources',[]))):return None
    path=_unique([q for q in _get(owner,'evidence_paths',[]) if q.get('event')==event
                and q.get('experience_ref')==experience_ref and q.get('own_action')=='REPAIR'
                and q.get('practical_option_ref')==ep.get('selected_practical_option_ref')
                and sign in q.get('received_cue_refs',[])])
    power=_unique([q for q in _get(owner,'power_exercises',[]) if q.get('actor')==aid
                and q.get('event_ref')==event and q.get('experience_ref')==experience_ref
                and q.get('operation')=='REPAIR' and q.get('worked_object_ref')==obj
                and q.get('own_selected_repair_sign_ref')==sign
                and q.get('own_selected_option_ref')==ep.get('selected_practical_option_ref')
                and q.get('attempt_status_analyst_receipt')=='PERFORMED'
                and q.get('id')==stable_id('power_exercise',{'actor':aid,'world_event':event,'operation':'REPAIR'})
                and q.get('encounter_location')==ep.get('location') and q.get('event_clock')==ep.get('clock')])
    enc=_unique([q for q in _get(owner,'object_encounters',[]) if q.get('actor')==aid
                and q.get('event_ref')==event and q.get('experience_ref')==experience_ref
                and q.get('material_object_ref')==obj and q.get('perceived_cue_ref')==sign
                and q.get('source_kind')=='performed_repair' and q.get('personally_attempted_operation')=='REPAIR'
                and q.get('id')==stable_id('object_experience',{'actor':aid,'event':event,'cue':sign,'object':obj})])
    if not path or not power or not enc:return None
    return {'actor':aid,'event_ref':event,'experience_ref':experience_ref,'location':ep['location'],
            'object_ref':obj,'sign_ref':sign,'episode_ref':ep['id'],'option_ref':ep['selected_practical_option_ref'],
            'episode_digest':digest(ep),'path_digest':digest(path),'power_digest':digest(power),
            'encounter_digest':digest(enc),'not_current_permission_or_resource':True}


def particular_repair_standing(owner,formation):
    b=formation.get('particular_repair_basis')
    if b is None:return True
    return (isinstance(b,dict) and b.get('event_ref')==formation.get('event')
            and b.get('experience_ref')==formation.get('experience_ref')
            and b.get('sign_ref') in {q.get('ref') for q in formation.get('received_signs',[])}
            and _particular_repair_basis(owner,b.get('event_ref'),b.get('experience_ref'),
                        b.get('object_ref'),b.get('sign_ref'))==b)


def particular_repair_project_available(owner,project,access):
    b=project.get('particular_repair_basis')
    u=project.get('historical_undertaking_basis') or {}
    form=_get(owner,'forms',{}).get(u.get('form_ref'),{})
    f=form.get('historical_formation') or {}
    if b is None and f.get('particular_repair_basis') is None and u.get('particular_repair_basis') is None:return True
    return (isinstance(b,dict) and b==f.get('particular_repair_basis')==u.get('particular_repair_basis')
            and f.get('new_undertaking_ref')==project.get('id') and project.get('means')==['REPAIR']
            and project.get('material_object_ref')==b.get('object_ref')
            and project.get('addressed_party_ref') is None and b.get('location')==access.location
            and historical_form_standing(owner,form)
            and any(c.get('kind')=='material_object_present' and c.get('material_object_ref')==b['object_ref']
                    for c in access.cues))


def _private_comparison_witness(owner, aid, ref, event, experience_ref):
    """Existing actor-owned performed comparison, not WAIT or an imagined scene.

    A later private formation depends on both exact comparison sources and
    the selected, independently settled own interval. No new memory store.
    """
    from .reflective_regulation import private_comparison_standing
    rec=_unique([r for m in _get(owner,'memories',[]) for r in m.get('private_rehearsals',[])
                 if r.get('id')==ref and r.get('actor')==aid and r.get('event_ref')==event
                 and r.get('experience_ref')==experience_ref])
    if not rec or not private_comparison_standing(owner,aid,rec):return None
    options=[q['option'] for q in rec['comparison_sources']]
    if (ref!=stable_id('private_rehearsal',{'actor':aid,'event':event,'option':options[0]['rehearsal_id']})
            or rec.get('clock')!=options[0].get('as_of_clock',-2)+1
            or rec.get('clock')!=options[1].get('as_of_clock',-2)+1):return None
    ep={'ref':stable_id('personally_lived_genesis_episode',{'actor':aid,'event':event,'experience':experience_ref}),
        'event':event,'experience_ref':experience_ref}
    own=_explicit_prior_witnesses(owner,[ep],retain_participation=True)
    if not own or own[0].get('own_status')!='PERFORMED':return None
    return {'kind':'PRIVATE_COMPARISON','comparison_ref':ref,'comparison_digest':digest(rec),
            'source_events':[q['memory_event_ref'] for q in options],
            'location':rec['location'],'interval_witness':own[0]}


def _private_integration_receiving(owner,event,experience):
    """A distinct later actually selected and received local activity."""
    ep=_receiving_exercise(owner,event,experience)
    if (not ep or ep.get('actor_felt_attempt') in (None,'WAIT')
            or type(ep.get('clock')) is not int or not isinstance(ep.get('location'),str)
            or type(ep.get('selected_project_refs')) is not list or len(ep['selected_project_refs'])>1
            or ep.get('selected_addressed_party_ref') is not None
            or ep.get('selected_material_object_ref') is not None):return None
    path=_unique([p for p in _get(owner,'evidence_paths',[]) if p.get('event')==event
                 and p.get('experience_ref')==experience])
    if (not path or path.get('own_action')!=ep['actor_felt_attempt']
            or path.get('practical_option_ref')!=ep.get('selected_practical_option_ref')
            or path.get('selected_project_refs')!=ep['selected_project_refs']):return None
    signs=sorted({s['cue_ref'] for s in ep.get('personally_perceived_sign_sources',[])
        if s.get('source_actor')==_get(owner,'id',_get(owner,'actor'))
        and s.get('kind')=='performed_'+ep['actor_felt_attempt'].lower()
        and isinstance(s.get('cue_ref'),str)
        and s['cue_ref'] in path.get('received_cue_refs',[]) and s['cue_ref'] in ep.get('received_sign_refs',[])})
    if not signs:return None
    result={'event_ref':event,'experience_ref':experience,'episode_ref':ep['id'],
            'episode_digest':digest(ep),'path_digest':digest(path),'clock':ep['clock'],
            'location':ep['location'],'operation':ep['actor_felt_attempt'],'own_sign_refs':signs}
    if ep['selected_project_refs']:
        # Keep own actual activity and its independent project settlement
        # distinct. This is not a current project capability grant.
        aid=_get(owner,'id',_get(owner,'actor'));pid=ep['selected_project_refs'][0]
        op=ep['actor_felt_attempt']
        purpose='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
        if (not isinstance(pid,str) or op not in ('WORK','PRACTICE','REST','PLAY')
                or path.get('purpose_status')!=purpose or path.get('selected_project_refs')!=[pid]
                or ep['selected_practical_option_ref']!=stable_id('practical_option',
                    {'actor':aid,'clock':ep['clock']-1,'action':op,'project_ref':pid,
                     'expected_difference':path.get('anticipated_difference_analytic_only'),'addressed_party_ref':None})):return None
        project=_unique([p for p in _get(owner,'projects',[]) if p.get('id')==pid])
        if not project:return None
        own=_unique([q for q in project.get('operational_history',[]) if q.get('event')==event
             and q.get('project')==pid and q.get('operation')==op and q.get('performed_status')=='PERFORMED'
             and q.get('selected_at_actor_attempt') is True and q.get('intent_attribution')==purpose])
        lived=_unique([q for q in project.get('lived_attempt_history',[]) if q.get('event')==event
             and q.get('project')==pid and q.get('attempted_operation')==op and q.get('felt')=='SOMATIC_ATTEMPT_ONLY'])
        if not own or not lived or not set(signs)&set(lived.get('accessible_cue_refs',[])):return None
        result['project_receipt']={'project_ref':pid,'operational_receipt_digest':digest(own),
            'lived_receipt_digest':digest(lived),'not_current_permission_or_project_motive':True}
    return result


def exercised_private_integration_sources(owner,event,experience,comparison_ref=None):
    """Earlier actual actor-limited comparison as a later formation ingredient.

    No memory made accessible, no proof of introspective accuracy, no cause
    attributed to the current choice. The actual private product and both
    original selected sources stand through their incumbent owner.
    """
    receiving=_private_integration_receiving(owner,event,experience)
    if not receiving:return []
    aid=_get(owner,'id',_get(owner,'actor'));out=[]
    records=[r for m in _get(owner,'memories',[]) for r in m.get('private_rehearsals',[])
             if isinstance(r,dict) and r.get('actor')==aid
             and r.get('realization_mode')=='ACTOR_LIMITED_SELF_LANGUAGE'
             and type(r.get('clock')) is int and r['clock']<receiving['clock']
             and r.get('location')==receiving['location']
             and (comparison_ref is None or r.get('id')==comparison_ref)]
    for rec in sorted(records,key=lambda r:(r['clock'],str(r.get('id'))),reverse=True):
        if not isinstance(rec.get('id'),str) or not isinstance(rec.get('imagined_content'),str):continue
        origin=_private_comparison_witness(owner,aid,rec['id'],rec.get('event_ref'),rec.get('experience_ref'))
        if not origin:continue
        ep=_unique([e for e in _get(owner,'lived_genesis_episodes',[]) if e.get('actor')==aid
                    and e.get('event_ref')==rec['event_ref'] and e.get('experience_ref')==rec['experience_ref']])
        if (not ep or ep.get('actor_felt_attempt')!='WAIT'
                or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                or ep.get('selected_project_refs')!=[] or ep.get('selected_possible_end_trial_ref')
                or ep.get('clock')!=rec['clock'] or ep.get('location')!=rec['location']):continue
        b={'actor':aid,'comparison_ref':rec['id'],'comparison_episode_ref':ep['id'],
            'comparison_event_ref':rec['event_ref'],'comparison_experience_ref':rec['experience_ref'],
            'comparison_clock':rec['clock'],'comparison_witness':origin,
            'actual_private_articulation':rec['imagined_content'],
            'receiving':receiving,'not_current_memory_or_causal_self_explanation':True}
        out.append({'id':stable_id('exercised_private_integration_source',b),**b})
        if len(out)==4:break
    return out


def private_integration_formation_standing(owner,formation):
    claim=formation.get('exercised_private_integration_source_ref')
    use=formation.get('exercised_private_integration_use')
    if claim is None and use is None:return True
    receiving=use.get('receiving') if isinstance(use,dict) else None
    project=receiving.get('project_receipt') if isinstance(receiving,dict) else None
    if project is not None and (not isinstance(project,dict) or not isinstance(project.get('project_ref'),str)):return False
    if (not isinstance(claim,str) or not isinstance(use,dict) or claim!=use.get('id')
            or not isinstance(use.get('comparison_ref'),str)
            or not isinstance(use.get('receiving'),dict)
            or use.get('comparison_episode_ref') not in {p.get('ref') for p in formation.get('prior_episodes',[])}
            or formation.get('qualified_operations')!=[use['receiving'].get('operation')]
            or not set(formation.get('activity_refs',[]))<=({project['project_ref']} if project is not None else set())
            or not {p.get('ref') for p in formation.get('received_signs',[])}&set(use['receiving'].get('own_sign_refs',[]))
            or formation.get('retained_prior_episode_dependency') is not True):return False
    return use in exercised_private_integration_sources(owner,formation.get('event'),
        formation.get('experience_ref'),use.get('comparison_ref'))


def require_issued_private_integration(candidates,issued):
    """A new optional packet route cannot be elected when it was not offered."""
    refs={q['id'] for q in issued}
    for c in candidates:
        if c.get('kind') not in ('ADD_FORM','DIFFERENTIATE'):continue
        b=c.get('formation_basis')
        if isinstance(b,dict) and 'exercised_private_integration_source_ref' in b:
            ref=b['exercised_private_integration_source_ref']
            if not isinstance(ref,str) or ref not in refs:
                raise ValueError('UNISSUED_EXERCISED_PRIVATE_INTEGRATION')


def _prior_comparison_pair_ancestry(owner,integration,source_refs=None):
    """Actual previously constituted relation, not every comparison possibility.

    When source_refs is supplied, project only the selected historical
    sources of the receiving form. The caller has already qualified their
    standing. On the offer side, separately qualify candidate source forms.
    """
    forms=_get(owner,'forms',{})
    event=integration.get('comparison_event_ref');comparison=integration.get('comparison_ref')
    if not isinstance(event,str) or not isinstance(comparison,str):return []
    candidates=source_refs if source_refs is not None else forms.keys()
    stands=historical_form_standing_reader(owner) if source_refs is None else None
    rows=[]
    for fid in candidates:
        f=forms.get(fid,{});b=f.get('historical_formation') or {}
        if (b.get('event')!=event or b.get('private_comparison_ref')!=comparison
                or not isinstance(b.get('compared_formed_exercise_ref'),str)
                or (stands is not None and not stands(f))):continue
        pair=_unique([q for q in b.get('reconstitutive_target_witnesses',[])
                      if q.get('kind')=='COMPARED_FORM_EXERCISES'
                      and q.get('id')==b['compared_formed_exercise_ref']
                      and q.get('comparison_ref')==comparison])
        if not pair or len(pair.get('uses',[]))!=2:continue
        uses=[]
        for u in pair['uses']:
            row={k:u.get(k) for k in ('id','event_ref','episode_ref','location','operation','as_of_clock')}
            meaning=u.get('semantic_substance_at_choice')
            if _valid_formed_course_semantic_witness(meaning):
                row['semantic_substance_at_exercise']={'content':meaning['content'][:512],
                    'kind':meaning['kind'],'not_a_conscious_self_account':True}
                if len(meaning['content'])>512:row['meaning_excerpt']=True
            else:row['semantic_substance_at_exercise_status']='UNRECORDED_LEGACY_USE'
            uses.append(row)
        rows.append({'source_form_ref':fid,'compared_form_ref':pair['form_ref'],
                     'comparison_pair_ref':pair['id'],'actual_exercises':uses,
                     'historically_formed_not_current_recruitment_or_recollection':True})
        if len(rows)>=2:break
    return rows


def enrich_private_integration_comparison_sources(owner,offers):
    """Retain exact HA source identity; offer optional actual HB ancestry."""
    out=[]
    for q in offers:
        forms=_prior_comparison_pair_ancestry(owner,q)
        out.append({**q,**({'prior_comparison_reconstitution_forms':forms} if forms else {})})
    return out


def _nondeclarative_reconstitution_witness(owner, aid, ref, event, experience_ref):
    """Existing selected private representation, not invented infant recall.

    Both early trace and optional mature companion already have independent
    actor-local source qualification. Preserve their identities, the actual
    interval and represented forms; do not turn tags into the child's words.
    """
    from .expectation_afterlife import _nondeclarative_record
    r=_nondeclarative_record(owner,ref)
    if (not r or r.get('actor')!=aid or r.get('event_ref')!=event
            or r.get('experience_ref')!=experience_ref):return None
    source_forms=[];terms=set();events=[]
    for q in r['representation_sources']:
        src=q['source'];source_forms.append(src['form_ref']);events.append(src['event_ref'])
        terms.update(src['analyst_source_terms_not_actor_words'])
    companion=r.get('mature_memory_companion')
    if companion:
        source_forms.append(companion['form_ref']);events.append(companion['memory_option']['memory_event_ref'])
        terms.update(_get(owner,'forms',{}).get(companion['form_ref'],{}).get('cues',[]))
    if len(set(source_forms))!=len(source_forms) or not terms:return None
    return {'kind':'NONDECLARATIVE_REPRESENTATION','representation_ref':ref,
            'representation_digest':digest(r),'source_forms':source_forms,'source_events':events,
            'source_terms':sorted({t.casefold() for t in terms if isinstance(t,str)}),
            'location':r['location'],'not_declarative_memory_or_new_world_sign':True}


def _reconstitutive_current_witness(owner, formation):
    """An actual personal encounter, not an analyst's imagined episode."""
    aid=_get(owner,'id',_get(owner,'actor'))
    event=formation.get('event'); ex=formation.get('experience_ref')
    if not isinstance(event,str) or not isinstance(ex,str):return None
    if 'nondeclarative_representation_ref' in formation:
        if 'private_comparison_ref' in formation:return None
        return _nondeclarative_reconstitution_witness(owner,aid,formation['nondeclarative_representation_ref'],event,ex)
    if 'private_comparison_ref' in formation:
        return _private_comparison_witness(owner,aid,formation['private_comparison_ref'],event,ex)
    row={'ref':stable_id('personally_lived_genesis_episode',{'actor':aid,'event':event,'experience':ex}),
         'event':event,'experience_ref':ex}
    path=_unique([p for p in _get(owner,'evidence_paths',[]) if p.get('event')==event and p.get('experience_ref')==ex])
    signs=formation.get('received_signs',[])
    if (not path or not isinstance(signs,list) or not signs or any(not isinstance(q,dict) or not isinstance(q.get('ref'),str) for q in signs)
            or not {q['ref'] for q in signs}<=set(path.get('received_cue_refs',[]))):return None
    witness=_explicit_prior_witnesses(owner,[row],retain_participation=True)
    if witness:return {'kind':'LIVED_EPISODE','witness':witness[0]}
    # A personally received sign from an independently settled occurrence
    # need not be an own attempt or a bodily-relief episode. Retain the
    # actual receipt without manufacturing either. Do not fall back when
    # an own-attempt episode has been severed.
    if (path.get('own_action') is None and path.get('purpose_status')=='NO_ACTOR_AUTHORED_ATTEMPT'
            and any(q.get('source_actor') not in (None,aid) and q.get('kind') not in
                    ('coactor_present','material_object_present','public_notice_visible','visitor_vocal_partner')
                    for q in signs)):
        return {'kind':'RECEIVED_OTHER_SIGN','path_digest':digest(path),'received_sign_refs':sorted(q['ref'] for q in signs)}
    return None


def _adult_reconstitution_target_witness(owner, target, formation, *, compared_events=None):
    """Distinct bounded adult origin, plus an actual selected exercise.

    Neither fictional_init nor modeled historical practice is a remembered
    individual event. This narrow candidate admits only a genuinely used
    original adult form, with the same pre-event recruited actor-local
    historical form and selected linked course that ordinary formation uses.
    Retain the actual witness, not current project status or a world right.
    """
    from .bounded_adult_history import adult_basis_available
    aid=_get(owner,'id',_get(owner,'actor'))
    basis=target.get('adult_historical_basis');fid=target.get('id')
    if (not isinstance(basis,dict) or target.get('actor')!=aid
            or target.get('origin')!=['fictional_init:'+aid]
            or basis.get('hypothetical_not_lived_event') is not True
            or basis.get('not_respondent_psyche') is not True
            or not adult_basis_available(owner,basis)):
        return None
    ev=formation.get('event');ex=formation.get('experience_ref')
    if not isinstance(ev,str) or not isinstance(ex,str):return None
    sources=[{'ref':stable_id('personally_lived_genesis_episode',{'actor':aid,'event':ev,'experience':ex}),
              'event':ev,'experience_ref':ex}]+formation.get('prior_episodes',[])
    for source in sources:
        if compared_events is not None and source.get('event') not in compared_events:continue
        ep=_unique([e for e in _get(owner,'lived_genesis_episodes',[])
                    if e.get('id')==source.get('ref') and e.get('actor')==aid
                    and e.get('event_ref')==source.get('event') and e.get('experience_ref')==source.get('experience_ref')])
        path=_unique([p for p in _get(owner,'evidence_paths',[])
                    if p.get('event')==source.get('event') and p.get('experience_ref')==source.get('experience_ref')])
        if (not ep or not path or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                or ep.get('selected_possible_end_trial_ref')
                or path.get('purpose_status')!='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
                or fid not in path.get('pre_event_adult_historical_recruitment_analytic_only',[])
                or not ep.get('selected_practical_option_ref')
                or ep['selected_practical_option_ref']!=path.get('practical_option_ref')
                or ep.get('selected_project_refs')!=path.get('selected_project_refs')
                or ep.get('location') not in target.get('scope',{}).get('locations',[])
                or not ep.get('selected_project_refs')):continue
        w=_explicit_prior_witnesses(owner,[source],retain_participation=True)
        if not w or w[0].get('own_status')!='PERFORMED':continue
        # Prior actual exercise of this target's original bounded course,
        # not mere later use of an unrelated project sharing an operation.
        matches=[]
        for pid in ep['selected_project_refs']:
            project=_unique([p for p in _get(owner,'projects',[]) if p.get('id')==pid])
            if not project or project.get('adult_historical_basis')!=basis:continue
            if ep.get('actor_felt_attempt') not in project.get('means',[]):continue
            link=_unique([l for l in _get(owner,'activity_links',[]) if l.get('source')==fid
                         and l.get('target')==pid and l.get('relation')=='RECRUITS_ACTIVITY'
                         and l.get('origin')==target['origin'] and ep.get('location') in l.get('contexts',[])])
            if not link:continue
            matches.append((pid,link))
        if len(matches)!=1:continue
        pid,link=matches[0]
        return {'form_ref':fid,'origins':copy(target['origin']),
                'kind':'BOUNDED_ADULT_EXERCISED_ORIGIN','adult_basis_digest':digest(basis),
                'actual_use':w[0],'used_project_ref':pid,'original_activity_link_digest':digest(link),
                'not_lived_backfill_or_current_world_permission':True}
    return None


def _compared_affect_reconstitution_sources(owner,private):
    """Exact selected affect objects, not every form sharing their origins.

    Existing private-comparison standing checks both retained memory sources.
    This bounded entrance accepts independently constituted received-sign
    valuations. It does not transfer their persons or grant their means.
    """
    from .expectation_afterlife import _comparison_record,_lived_affect_object,particular_received_scope
    if not isinstance(private,dict) or private.get('kind')!='PRIVATE_COMPARISON':return None
    rec=_comparison_record(owner,private.get('comparison_ref'))
    if (not rec or rec.get('realization_mode')!='ACTOR_LIMITED_SELF_LANGUAGE'
            or digest(rec)!=private.get('comparison_digest')):return None
    forms=_get(owner,'forms',{});aid=_get(owner,'id',_get(owner,'actor'))
    sources=rec.get('comparison_sources',[])
    if len(sources)!=2:return None
    out=[]
    for row in sources:
        opt=row.get('option',{});obj=opt.get('lived_affect_object')
        if not isinstance(obj,dict) or any(k in opt for k in
                ('relation_object','affective_motif_object','material_investment_object','operative_self_object')):return None
        f=forms.get(obj.get('form_ref'),{});aff=f.get('lived_affect') or {}
        b=aff.get('basis',{});scope=particular_received_scope(b)
        if (not isinstance(scope,dict) or not scope.get('contexts') or f.get('actor')!=aid
                or f.get('origin')!=[opt.get('memory_event_ref')]
                or type(b.get('clock')) is not int or b['clock']>=rec['clock']
                or _lived_affect_object(owner,f)!=obj):return None
        out.append({'form_ref':f['id'],'origins':copy(f['origin']),
                    'kind':'EXACT_COMPARED_LIVED_AFFECT_OBJECT','affect_object':copy(obj),
                    'received_scope':copy(scope)})
    if len({q['form_ref'] for q in out})!=2 or len({q['origins'][0] for q in out})!=2:return None
    return out


def compared_affect_reconstitution_available(formation,location,cues):
    """One actual receiving field can solicit a newly constituted relation.

    The other source need not be present; it remains historical ancestry,
    not a currently accessible person. Existing target gates still apply.
    """
    if 'compared_affect_object_refs' not in formation:return True
    from .expectation_afterlife import particular_received_affect_solicited
    witnesses=formation.get('compared_affect_source_witnesses')
    if (not isinstance(witnesses,list) or len(witnesses)!=2
            or [q.get('form_ref') for q in witnesses]!=formation['compared_affect_object_refs']):return False
    return any(particular_received_affect_solicited(q['received_scope'],location,cues)
               for q in witnesses)


def _compared_formed_exercise_pair(owner,target,private,formation):
    """Exact two selected lived origins of one previously acquired power.

    Reuse actual selected private WAIT and the common exercise readers at
    that cut. Analytic ancestry does not become accessible memory.
    """
    aid=_get(owner,'id',_get(owner,'actor'))
    events=private.get('source_events',[]) if isinstance(private,dict) else []
    prior=formation.get('prior_episodes',[])
    if (not isinstance(private,dict) or private.get('kind')!='PRIVATE_COMPARISON'
            or len(events)!=2 or len(set(events))!=2 or len(prior)!=2
            or {q.get('event') for q in prior}!=set(events)
            or target.get('actor')!=aid or not target.get('historical_formation')
            or not target.get('origin') or formation.get('event') in target['origin']):return None
    rec=_unique([r for m in _get(owner,'memories',[]) for r in m.get('private_rehearsals',[])
        if r.get('id')==private.get('comparison_ref') and r.get('actor')==aid
        and r.get('event_ref')==formation.get('event') and r.get('experience_ref')==formation.get('experience_ref')
        and r.get('realization_mode')=='ACTOR_LIMITED_SELF_LANGUAGE' and digest(r)==private.get('comparison_digest')])
    if not rec or type(rec.get('clock')) is not int:return None
    now=_receiving_exercise(owner,rec['event_ref'],rec['experience_ref'])
    if (not now or now.get('actor_felt_attempt')!='WAIT' or now.get('selected_project_refs')!=[]
            or now.get('clock')!=rec['clock'] or now.get('location')!=private.get('location')):return None
    episodes=_get(owner,'lived_genesis_episodes',[])
    uses=[]
    for event in events:
        named=_unique([q for q in prior if q.get('event')==event])
        ep=_unique([e for e in episodes if e.get('actor')==aid and e.get('event_ref')==event
                    and e.get('id')==named.get('ref') and e.get('experience_ref')==named.get('experience_ref')])
        if (not ep or type(ep.get('clock')) is not int or ep['clock']>=now['clock']
                or not isinstance(ep.get('location'),str)):return None
        rows=_formation_use_rows(owner,target,ep['location'],now['clock'],[ep['id']],receiving_operation='WAIT')
        use=_unique([u for u in rows if u.get('actor')==aid and u.get('source_form_ref')==target['id']
                     and u.get('event_ref')==event and u.get('operation')!='WAIT'
                     and u.get('episode_ref')==ep['id'] and u.get('experience_ref')==ep['experience_ref']])
        if not use:return None
        uses.append(use)
    if uses[0]['id']==uses[1]['id']:return None
    b={'form_ref':target['id'],'origins':copy(target['origin']),'kind':'COMPARED_FORM_EXERCISES',
       'comparison_ref':private['comparison_ref'],'comparison_digest':private['comparison_digest'],
       'uses':copy(uses),'not_actor_self_knowledge_or_new_means':True}
    return {'id':stable_id('compared_formed_exercises',b),**b}


def possible_compared_formed_exercises(owner,experience,event_ref,record):
    """Optional developmental ingredients, never a new private memory offer."""
    if not record or not record.get('comparison_sources'):return []
    aid=_get(owner,'id',_get(owner,'actor'))
    if experience.get('actor')!=aid or experience.get('status')!='PERFORMED':return []
    private=_private_comparison_witness(owner,aid,record['id'],event_ref,experience['ref'])
    if not private or private['location']!=experience['location']:return []
    prior=[]
    for event in private['source_events']:
        ep=_unique([e for e in _get(owner,'lived_genesis_episodes',[]) if e.get('actor')==aid and e.get('event_ref')==event])
        if not ep:return []
        prior.append({'ref':ep['id'],'event':event,'experience_ref':ep['experience_ref']})
    formation={'event':event_ref,'experience_ref':experience['ref'],'prior_episodes':prior}
    stands=historical_form_standing_reader(owner)
    out=[]
    for f in _get(owner,'forms',{}).values():
        if not f.get('historical_formation') or not stands(f):continue
        pair=_compared_formed_exercise_pair(owner,f,private,formation)
        if pair:
            out.append({'basis_ref':pair['id'],'source_form_ref':f['id'],'prior_episode_refs':[q['ref'] for q in prior],
                        'comparison_ref':private['comparison_ref'],'actual_exercises':copy(pair['uses']),
                        'optional_local_reconstitution_not_recollection':True})
        if len(out)>=4:break
    return out


def _compared_exercise_ingredients(owner,form,pair):
    """Reuse the historical-use semantic reader for both actual exercises.

    This is developmental material after an actual private comparison, not
    an enlargement of the earlier actor-accessible comparison packet.
    """
    ingredients=[_exercise_ingredient_offer(owner,form,u) for u in pair['uses']]
    # Acquisition ancestry is common to both uses, while their as-of
    # substance and personally received exercise circumstances are distinct.
    ancestry=ingredients[0].get('acquisition_apprehension_ancestry')
    for q in ingredients:q.pop('acquisition_apprehension_ancestry',None)
    result={'historical_ingredients':ingredients}
    if ancestry is not None:result['acquisition_apprehension_ancestry']=ancestry
    return result


def _attach_complete_formation_offers(packet,groups,*,raw_cap):
    """Admit complete source rows before spending space on optional ancestry.

    Group order and source order remain the incumbent priority, not a
    psychological ranking. An omitted row conveys no negative judgment.
    """
    from .types import canonical
    out=packet;accepted=[]
    for key,offers,optional in groups:
        if not offers or key in out:continue
        rows=[];originals=[]
        for offer in offers:
            base={k:v for k,v in offer.items() if k!=optional}
            candidate={**out,key:rows+[base]}
            if len(canonical(candidate).encode('utf-8'))>raw_cap:continue
            rows=rows+[base];originals.append(offer);out=candidate
        if rows:accepted.append((key,originals,optional))
    for key,originals,optional in accepted:
        for i,original in enumerate(originals):
            if optional not in original:continue
            trial=list(out[key]);trial[i]=original;candidate={**out,key:trial}
            if len(canonical(candidate).encode('utf-8'))<=raw_cap:out=candidate
    return out


def attach_compared_formed_exercises(packet,offers,*,raw_cap=128000):
    """One complete pair or none, within existing optional packet capacity."""
    return _attach_complete_formation_offers(packet,[
        ('historically_possible_compared_formed_exercises',offers,'acquisition_apprehension_ancestry')
    ],raw_cap=raw_cap)


def attach_comparison_formation_offers(packet,compared,private,*,raw_cap=128000):
    """Both actual comparison routes share one receipt-first packet budget."""
    return _attach_complete_formation_offers(packet,[
        ('historically_possible_compared_formed_exercises',compared,'acquisition_apprehension_ancestry'),
        ('historically_exercised_private_integration_sources',private,'prior_comparison_reconstitution_forms')
    ],raw_cap=raw_cap)


def require_issued_compared_formed_exercises(candidates,packet):
    """An omitted analytic offer does not become an admitted source."""
    offers=packet.get('historically_possible_compared_formed_exercises',[])
    for q in candidates:
        if q.get('kind') not in ('ADD_FORM','DIFFERENTIATE'):continue
        b=q.get('formation_basis')
        if not isinstance(b,dict) or 'compared_formed_exercise_ref' not in b:continue
        row=_unique([r for r in offers if r.get('basis_ref')==b['compared_formed_exercise_ref']])
        if (not row or b.get('private_comparison_ref')!=row.get('comparison_ref')
                or b.get('source_form_refs')!=[row.get('source_form_ref')]
                or b.get('prior_episode_refs')!=row.get('prior_episode_refs')):
            raise ValueError('UNISSUED_COMPARED_FORM_EXERCISES')


def enrich_compared_formed_exercises(owner,offers):
    return [{**q,**_compared_exercise_ingredients(owner,_get(owner,'forms',{})[q['source_form_ref']],
                    {'uses':q['actual_exercises']})} for q in offers]


def _compared_formed_exercise_target(owner,formation,private,directions):
    """Requalify the optional pair inside incumbent directed-link standing."""
    if (not private or len(directions)!=1 or len(formation.get('source_form_refs',[]))!=1
            or directions[0].get('contexts')!=[private.get('location')]
            or directions[0].get('source_form_ref')!=formation['source_form_refs'][0]):return None
    target=_get(owner,'forms',{}).get(formation['source_form_refs'][0],{})
    pair=_compared_formed_exercise_pair(owner,target,private,formation)
    if not pair or pair['id']!=formation.get('compared_formed_exercise_ref'):return None
    return [pair]


def _reconstitutive_target_witnesses(owner, formation):
    """A prior formation can be a new historical power in its own right."""
    forms=_get(owner,'forms',{}); prior=formation.get('prior_episodes',[])
    events={q['event'] for q in prior}; result=[]
    compared=None; represented=None
    if 'nondeclarative_representation_ref' in formation:
        represented=_reconstitutive_current_witness(owner,formation)
        if represented is None:return None
    if 'private_comparison_ref' in formation:
        private=_reconstitutive_current_witness(owner,formation)
        if private is None:return None
        compared=set(private['source_events'])
    directions=formation.get('reconstitutive_source_links',[])
    if 'compared_formed_exercise_ref' in formation:
        if represented is not None or 'compared_affect_object_refs' in formation or compared is None:return None
        return _compared_formed_exercise_target(owner,formation,private,directions)
    if 'compared_affect_object_refs' in formation:
        if compared is None or represented is not None:return None
        pair=_compared_affect_reconstitution_sources(owner,private)
        if (pair is None or formation['compared_affect_object_refs']!=[q['form_ref'] for q in pair]
                or formation.get('compared_affect_source_witnesses')!=pair
                or set(formation.get('source_form_refs',[]))!={q['form_ref'] for q in pair}):return None
        byref={q['form_ref']:q for q in pair}
        if (not directions or len({q['source_form_ref'] for q in directions})!=len(directions)
                or any(q['source_form_ref'] not in byref or q['contexts']!=[private['location']] for q in directions)):return None
        return [copy(byref[q['source_form_ref']]) for q in directions]
    # Historical legacy genesis used one identical context list for every
    # outgoing edge. A genuinely distributed local genesis names distinct
    # single-site edges, each anchored in its own actual target origin.
    local_targets=len({tuple(q['contexts']) for q in directions})>1
    if local_targets and (any(len(q['contexts'])!=1 for q in directions) or compared is not None or represented is not None):return None
    for q in directions:
        fid=q['source_form_ref'];target=forms.get(fid,{})
        origins=target.get('origin',[]); old=target.get('historical_formation') or {}
        if not origins or formation.get('event') in origins:return None
        if represented is not None:
            if fid not in represented['source_forms']:return None
            ev=represented['source_events'][represented['source_forms'].index(fid)]
            if origins!=[ev]:return None
            result.append({'form_ref':fid,'origins':copy(origins),'kind':'REPRESENTED_FORM_ORIGIN',
                           'representation_ref':represented['representation_ref']})
        elif events & set(origins):
            row={'form_ref':fid,'origins':copy(origins),'kind':'NAMED_LIVED_ORIGIN'}
            if local_targets:
                site=q['contexts'][0]
                choices=[]
                for named in prior:
                    if named['event'] not in origins:continue
                    ep=_unique([e for e in _get(owner,'lived_genesis_episodes',[])
                                if e.get('id')==named['ref'] and e.get('location')==site])
                    if ep is None:continue
                    witness=_explicit_prior_witnesses(owner,[named],retain_participation=True)
                    if witness and witness[0].get('own_status')=='PERFORMED':
                        choices.append({'location':site,**witness[0]})
                actual=_unique(choices)
                if actual is None:return None
                row['local_target_origin']=actual
            result.append(row)
        elif not local_targets and (old.get('reconstitutive_current_witness',{}).get('kind') in ('RECEIVED_OTHER_SIGN','LIVED_EPISODE','PRIVATE_COMPARISON','NONDECLARATIVE_REPRESENTATION')
                and old.get('event') in origins and _reconstitutive_current_witness(owner,old)==old['reconstitutive_current_witness']):
            # The source is a prior actor-owned formation, not a fictitious
            # prior attempted act. Its own source chain is checked by the
            # existing recursive historical_form_standing reader.
            result.append({'form_ref':fid,'origins':copy(origins),'kind':'RETAINED_FORMATION_ORIGIN',
                           'receipt_digest':digest(old)})
        else:
            if local_targets:return None
            adult_witness=_adult_reconstitution_target_witness(owner,target,formation,compared_events=compared)
            if adult_witness is None:return None
            result.append(adult_witness)
    return result


def _comparison_targets_stand(formation, targets, witness):
    """A compared bounded adult exercise is a lived ingredient, not an
    invented individual episode of the compressed historical origin."""
    if not targets:return False
    if witness['kind']=='NONDECLARATIVE_REPRESENTATION':
        return (set(formation.get('source_form_refs',[]))<=set(witness['source_forms'])
                and all(q['kind']=='REPRESENTED_FORM_ORIGIN' and q['form_ref'] in witness['source_forms'] for q in targets))
    prior={q['ref']:q['event'] for q in formation.get('prior_episodes',[])}
    events=set(witness['source_events'])
    return bool(targets) and all(
        ({u.get('event_ref') for u in q.get('uses',[])}==events
         if q.get('kind')=='COMPARED_FORM_EXERCISES' else
         prior.get(q.get('actual_use',{}).get('episode_ref')) in events
         if q.get('kind')=='BOUNDED_ADULT_EXERCISED_ORIGIN' else bool(set(q['origins'])&events))
        for q in targets)


def reconstitutive_formation_standing(owner, form):
    formation=form.get('historical_formation') or {}
    directions=formation.get('reconstitutive_source_links')
    if directions is None:return not ({'reconstitutive_current_witness','reconstitutive_target_witnesses','private_comparison_ref','nondeclarative_representation_ref','compared_affect_object_refs','compared_affect_source_witnesses','compared_formed_exercise_ref'} & formation.keys())
    if ('compared_affect_object_refs' in formation)!=('compared_affect_source_witnesses' in formation):return False
    if (not isinstance(directions,list) or not directions or not all(
            type(q) is dict and set(q)=={'source_form_ref','relation','direction','contexts'}
            and q['direction']=='FROM_NEW_FORM' and type(q['relation']) is str and q['relation'] in RECONSTITUTIVE_RELATIONS
            and q['source_form_ref'] in formation.get('source_form_refs',[])
            and type(q['contexts']) is list and bool(q['contexts'])
            and all(type(c) is str and c for c in q['contexts']) for q in directions)):
        return False
    if ({'compared_affect_object_refs','compared_formed_exercise_ref'} & formation.keys()) and (form.get('enables') or form.get('tendencies')
            or formation.get('qualified_operations') or formation.get('activity_refs')
            or formation.get('new_undertaking_ref') or form.get('scope')!={'locations':directions[0]['contexts']}):return False
    if ((formation.get('prior_episodes') and formation.get('retained_prior_episode_dependency') is not True)
            or formation.get('actor')!=_get(owner,'id',_get(owner,'actor'))
            or formation.get('event') not in form.get('origin',[])):return False
    fresh=_reconstitutive_current_witness(owner,formation)
    targets=_reconstitutive_target_witnesses(owner,formation)
    if fresh and fresh['kind'] in ('PRIVATE_COMPARISON','NONDECLARATIVE_REPRESENTATION'):
        if not _comparison_targets_stand(formation,targets,fresh):return False
        if any(q['contexts']!=[fresh['location']] for q in directions):return False
    return (fresh is not None and fresh==formation.get('reconstitutive_current_witness')
            and targets is not None and targets==formation.get('reconstitutive_target_witnesses'))


def reconstitutive_link_standing(actor, link, *, source_stands=None):
    """Read a formed graph edge from its original admitted direction.

    A later genuine REVALUE_RELATION keeps the original identity and old
    relation in history. Do not freeze a psychic relation at its genesis.
    Ordinary inherited links are not subject to this new retained-history
    requirement. This checks owner records, not a cryptographic ledger audit.
    """
    evidence=link.get('evidence') or {}
    source=actor.get('forms',{}).get(link.get('source'),{})
    source_receipt=source.get('historical_formation') or {}
    declared=any(isinstance(q,dict) and q.get('source_form_ref')==link.get('target')
                 for q in source_receipt.get('reconstitutive_source_links',[]))
    if 'reconstitutive_source_links' not in evidence and not link.get('historically_reconstitutive_edge'):
        # Removing edge-local metadata cannot turn the original declared
        # outward relation into an unqualified legacy edge.
        return not (declared and link.get('origin')==[source_receipt.get('event')])
    # Incoming source links share the same formation receipt, but do not
    # assert the new outward constitutive direction.
    if not link.get('historically_reconstitutive_edge'):
        # Only the actual original incoming direction is valid here. A
        # dropped marker on an outward edge must not bypass qualification.
        form=actor.get('forms',{}).get(link.get('target'),{})
        return form.get('historical_formation')==evidence and link.get('source') in evidence.get('source_form_refs',[])
    form=actor.get('forms',{}).get(link.get('source'))
    if (not form or form.get('historical_formation')!=evidence
            or not (historical_form_standing(actor,form) if source_stands is None else source_stands(form))
            or link.get('origin')!=[evidence.get('event')]):return False
    history=link.get('relational_history',[])
    original_relation=history[0].get('relation') if history else link.get('relation')
    original_contexts=history[0].get('contexts',[]) if history else link.get('contexts',[])
    expected={'source_form_ref':link.get('target'),'relation':original_relation,
              'direction':'FROM_NEW_FORM','contexts':original_contexts}
    if expected not in evidence.get('reconstitutive_source_links',[]):return False
    identity={'source':link['source'],'target':link['target'],'relation':original_relation,
              'origin':link['origin']}
    return link.get('id')==link_ref(identity)


def _relation_revision_witness(actor, receipt):
    ref=receipt.get('private_comparison_ref')
    if ref is None:return _reconstitutive_current_witness(actor,receipt)
    from .reflective_regulation import private_comparison_standing
    rows=[r for m in actor.get('memories',[]) for r in m.get('private_rehearsals',[])
          if r.get('id')==ref]
    if len(rows)!=1:return None
    rec=rows[0]
    if (rec.get('event_ref')!=receipt.get('event') or rec.get('experience_ref')!=receipt.get('experience_ref')
            or not private_comparison_standing(actor,actor['id'],rec)):return None
    objects=[x['option']['relation_object'] for x in rec.get('comparison_sources',[]) if 'relation_object' in x.get('option',{})]
    if len(objects)!=1 or objects[0].get('relation_ref')!=receipt.get('relation_ref'):return None
    return {'kind':'ACTUAL_PRIVATE_RELATION_COMPARISON','comparison_digest':digest(rec),'relation_object':copy(objects[0])}


def _nondeclarative_relation_revision_current(actor, link, receipt, relation):
    """A renewed actual representation of both formative sources may revalue
    their acquired effect. It is not conscious comparison of an edge object.
    Reconstruct from the original formation, never from mere shared tags.
    """
    origin=link.get('evidence',{})
    if not origin.get('nondeclarative_representation_ref'):return None
    old=_reconstitutive_current_witness(actor,origin)
    fresh=_reconstitutive_current_witness(actor,receipt)
    if (not old or not fresh or old.get('kind')!='NONDECLARATIVE_REPRESENTATION'
            or fresh.get('kind')!='NONDECLARATIVE_REPRESENTATION'
            or old['representation_ref']==fresh['representation_ref']
            or link.get('contexts')!=[old['location']] or fresh['location']!=old['location']
            or len(old['source_forms'])!=2 or len(fresh['source_forms'])!=2
            or dict(zip(old['source_forms'],old['source_events']))!=dict(zip(fresh['source_forms'],fresh['source_events']))
            or link.get('target') not in fresh['source_forms']):return None
    return {'kind':'RENEWED_NONDECLARATIVE_FORMATIVE_SOURCES',
            'relation_ref':link_ref(link),'relation':relation,
            'source_form_ref':link['source'],'target_form_ref':link['target'],
            'origin_representation_ref':old['representation_ref'],
            'representation_ref':fresh['representation_ref'],
            'source_forms':copy(fresh['source_forms']),
            'source_events':copy(fresh['source_events']),
            'not_conscious_relation_object':True}


def _relation_revision_basis(actor, link, experience, event_ref, current, prior_ref):
    aid=actor['id'];site=experience.get('location')
    if (experience.get('actor')!=aid or type(site) is not str or link.get('contexts')!=[site]
            or event_ref in link.get('origin',[]) or not link.get('historically_reconstitutive_edge')
            or link.get('relation') not in RECONSTITUTIVE_RELATIONS):return None
    signs=[{'ref':q['id'],'kind':q.get('kind'),'tags':copy(q.get('tags',[])),
            'source_actor':q.get('source_actor')} for q in experience.get('perceived_cues',[])
            if q.get('kind') not in ('coactor_present','material_object_present','public_notice_visible','visitor_vocal_partner')
            and type(q.get('id')) is str]
    receipt={'event':event_ref,'experience_ref':experience.get('ref'),'received_signs':signs}
    if current.get('kind')=='PRIVATE_RELATION_OBJECT':
        receipt.update(private_comparison_ref=current.get('comparison_ref'),relation_ref=link_ref(link),received_signs=[])
    elif current.get('kind')=='RENEWED_NONDECLARATIVE_FORMATIVE_SOURCES':
        receipt.update(nondeclarative_representation_ref=current.get('representation_ref'),received_signs=[])
        if _nondeclarative_relation_revision_current(actor,link,receipt,link['relation'])!=current:return None
    elif not signs:return None
    witness=_relation_revision_witness(actor,receipt)
    if witness is None:return None
    work_care_revision=None
    if link.get('evidence',{}).get('work_care_obstruction_basis'):
        from .historical_work_care import reopened_work_care_course
        work_care_revision=reopened_work_care_course(actor,link,event_ref,experience['ref'])
        if not work_care_revision or current!=work_care_revision:return None
    material_revision=None
    if link.get('evidence',{}).get('material_cultural_reconstitution_basis'):
        from .historical_vocal_livelihood import material_cultural_revision_receipt
        material_revision=material_cultural_revision_receipt(actor,link,receipt)
        if not material_revision:return None
    return {'actor':aid,'relation_ref':link_ref(link),'source_form_ref':link['source'],
            'target_form_ref':link['target'],'previous_relation':link['relation'],
            'contexts':copy(link['contexts']),'prior_revision_ref':prior_ref,
            'origin_receipt_digest':digest(link['evidence']),'current_receipt':receipt,
            'current_witness':witness,'situated_relation_witness':copy(current),
            **({'material_cultural_revision_receipt':material_revision} if material_revision else {}),
            **({'work_care_reopening_receipt':work_care_revision} if work_care_revision else {}),
            'not_conscious_reason_or_objective_world_fact':True}


def _valid_relation_revision_current(current, basis):
    if isinstance(current,dict) and current.get('kind')=='REOPENED_WORK_CARE_COURSE':
        return (current==basis.get('work_care_reopening_receipt')
                and current.get('relation_ref')==basis.get('relation_ref')
                and current.get('source_form_ref')==basis.get('source_form_ref')
                and current.get('target_form_ref')==basis.get('target_form_ref')
                and current.get('relation')==basis.get('previous_relation')
                and current.get('current_event_ref')==basis.get('current_receipt',{}).get('event')
                and current.get('current_experience_ref')==basis.get('current_receipt',{}).get('experience_ref')
                and current.get('current_sign_ref') in {q.get('ref') for q in basis.get('current_receipt',{}).get('received_signs',[])})
    if isinstance(current,dict) and current.get('kind')=='PRIVATE_RELATION_OBJECT':
        w=basis.get('current_witness',{});o=w.get('relation_object',{})
        return (w.get('kind')=='ACTUAL_PRIVATE_RELATION_COMPARISON' and current.get('comparison_ref')==basis.get('current_receipt',{}).get('private_comparison_ref')
                and o.get('relation_ref')==current.get('relation_ref')==basis.get('relation_ref')
                and o.get('source_form_ref')==basis.get('source_form_ref') and o.get('target_form_ref')==basis.get('target_form_ref')
                and o.get('original_receipt_digest')==basis.get('origin_receipt_digest')
                and o.get('original_contexts')==basis.get('shared_origin_contexts',basis.get('contexts')) and current.get('relation')==basis.get('previous_relation'))
    if isinstance(current,dict) and current.get('kind')=='RENEWED_NONDECLARATIVE_FORMATIVE_SOURCES':
        w=basis.get('current_witness',{})
        return (w.get('kind')=='NONDECLARATIVE_REPRESENTATION'
                and current.get('representation_ref')==w.get('representation_ref')==basis.get('current_receipt',{}).get('nondeclarative_representation_ref')
                and current.get('relation_ref')==basis.get('relation_ref')
                and current.get('relation')==basis.get('previous_relation')
                and current.get('source_form_ref')==basis.get('source_form_ref')
                and current.get('target_form_ref')==basis.get('target_form_ref')
                and current.get('source_forms')==w.get('source_forms')
                and current.get('source_events')==w.get('source_events'))
    return (isinstance(current,dict) and current.get('kind') in ('OPERATIVE_RELATION','INDIRECT_INHIBITED_RELATION')
        and current.get('relation_ref')==basis.get('relation_ref')
        and current.get('source_form_ref')==basis.get('source_form_ref')
        and current.get('target_form_ref')==basis.get('target_form_ref')
        and current.get('relation')==basis.get('previous_relation')
        and current.get('source_directly_recruited') is True)


def project_reconstitutive_relation_revisions(actor, link):
    """Read the valid prefix of an acquired relation's own further history.

    A missing later receipt is not deletion of the earlier relation. The raw
    actor ledger, older meanings and contextual care histories stay intact.
    This is a bounded reader of H33 newly formed, single-setting edges, not
    migration or a claim of cryptographic validation of arbitrary ledger edits.
    """
    if not link.get('historically_reconstitutive_edge'):return copy(link)
    history=link.get('relational_history',[])
    if not history:return copy(link)
    row=copy(link);first=history[0];relation=first.get('relation');contexts=first.get('contexts',[])
    prior=None;accepted=[];path_order={p.get('event'):i for i,p in enumerate(actor.get('evidence_paths',[]))}
    rank=path_order.get((link.get('origin') or [None])[0],-1)
    for old in history:
        rev=old.get('reconstitutive_revision');b=rev.get('basis',{}) if isinstance(rev,dict) else {}
        if not isinstance(rev,dict) or not isinstance(b,dict):break
        ev=old.get('event');new=rev.get('new_relation');current=b.get('current_receipt',{})
        new_rank=path_order.get(ev,-1)
        if (new_rank<=rank or not isinstance(current,dict) or current.get('event')!=ev
                or b.get('actor')!=actor.get('id') or b.get('relation_ref')!=link_ref(link)
                or b.get('source_form_ref')!=link.get('source') or b.get('target_form_ref')!=link.get('target')
                or b.get('previous_relation')!=relation or old.get('relation')!=relation
                or b.get('contexts')!=contexts or old.get('contexts')!=contexts or len(contexts)!=1
                or old.get('prior_origin')!=link.get('origin') or b.get('prior_revision_ref')!=prior
                or b.get('origin_receipt_digest')!=digest(link['evidence'])
                or not _valid_relation_revision_current(b.get('situated_relation_witness'),b)
                or rev.get('basis_ref')!=stable_id('reconstitutive_relation_revision_basis',b)
                or new not in RECONSTITUTIVE_RELATIONS or new==relation
                or rev.get('id')!=stable_id('reconstitutive_relation_revision',{'basis_ref':rev.get('basis_ref'),'new_relation':new})
                or _relation_revision_witness(actor,current)!=b.get('current_witness')
                or b.get('current_witness') is None):break
        if link.get('evidence',{}).get('material_cultural_reconstitution_basis'):
            from .historical_vocal_livelihood import material_cultural_revision_receipt
            fresh=material_cultural_revision_receipt(actor,link,current)
            refs=actor.get('qualified_vocal_livelihood_source_refs')
            if not fresh or fresh!=b.get('material_cultural_revision_receipt') or (refs is not None and rev['basis_ref'] not in refs):break
        if link.get('evidence',{}).get('work_care_obstruction_basis'):
            from .historical_work_care import reopened_work_care_course,reopening_receipt_shape
            fresh=reopened_work_care_course(actor,{**link,'relation':relation},current['event'],current['experience_ref'])
            refs=actor.get('qualified_recurrent_work_care_refs')
            if (not fresh or fresh!=b.get('work_care_reopening_receipt') or not reopening_receipt_shape(b)
                    or (refs is not None and rev['basis_ref'] not in refs)):break
        cw=b.get('situated_relation_witness',{})
        if cw.get('kind')=='RENEWED_NONDECLARATIVE_FORMATIVE_SOURCES' and _nondeclarative_relation_revision_current(actor,link,current,relation)!=cw:break
        accepted.append(copy(old));relation=new;prior=rev['id'];rank=new_rank
    row['relation']=relation;row['contexts']=copy(contexts);row['relational_history']=accepted
    return row


def _shared_revision_site_witness(actor,receipt,site):
    """Bind the actual local episode or personally received independent sign.

    The enclosing relation may span places; the present revision cannot borrow
    a receipt from a different place. This is actor-local standing, not a new
    proof of the objective occurrence or access to the Other's mind.
    """
    ev=receipt.get('event');ex=receipt.get('experience_ref');aid=actor['id']
    path=_unique([p for p in actor.get('evidence_paths',[]) if p.get('event')==ev and p.get('experience_ref')==ex])
    if not path:return None
    ep=_unique([e for e in actor.get('lived_genesis_episodes',[]) if e.get('actor')==aid and e.get('event_ref')==ev and e.get('experience_ref')==ex])
    if ep is not None and ep.get('location')==site and _reconstitutive_current_witness(actor,receipt):
        return {'kind':'ACTUAL_LOCAL_EPISODE','episode_ref':ep['id'],'episode_digest':digest(ep),'location':site}
    rec=path.get('received_event_source_analytic_only')
    if (isinstance(rec,dict) and rec.get('actor')==aid and rec.get('event_ref')==ev and rec.get('experience_ref')==ex
            and rec.get('location')==site and path.get('own_action') is None and rec.get('no_own_attempt_or_other_mind_inferred') is True
            and all(x in rec.get('signs',[]) for x in receipt.get('received_signs',[]))):
        return {'kind':'ACTUAL_LOCAL_OTHER_RECEIPT','location':site,'receipt_digest':digest(rec),'path_digest':digest(path)}
    return None


def _shared_local_basis(actor,link,experience,event_ref,current,previous,predecessor):
    site=experience.get('location');scope=link.get('contexts',[])
    if (len(scope)<2 or len(set(scope))!=len(scope) or site not in scope
            or current.get('kind') not in ('OPERATIVE_RELATION','INDIRECT_INHIBITED_RELATION')
            or not link.get('id') or link.get('relational_history')):return None
    local={**link,'relation':previous,'contexts':[site]}
    b=_relation_revision_basis(actor,local,experience,event_ref,current,predecessor.get('id') if predecessor else None)
    if b is None or not _valid_relation_revision_current(current,b):return None
    w=_shared_revision_site_witness(actor,b['current_receipt'],site)
    if w is None:return None
    b.update(shared_origin_contexts=copy(scope),shared_site_witness=w)
    if predecessor is not None:b['previous_contextual_revaluation_event_ref']=predecessor['event_ref']
    return b


def _shared_private_revision_site_witness(actor, receipt, site, scope):
    """Actual private activity at its own location, directed toward one old site.

    This is not a receipt at the target site or evidence of present access there.
    The original multi-setting relation remains the object of the comparison.
    """
    if site not in scope or len(scope)<2 or receipt.get('received_signs')!=[]:
        return None
    ref=receipt.get('private_comparison_ref')
    if not isinstance(ref,str) or not ref:return None
    own=_private_comparison_witness(actor,actor['id'],ref,receipt.get('event'),receipt.get('experience_ref'))
    witness=_relation_revision_witness(actor,receipt)
    if (not own or not witness or witness.get('kind')!='ACTUAL_PRIVATE_RELATION_COMPARISON'
            or own.get('comparison_digest')!=witness.get('comparison_digest')
            or witness.get('relation_object',{}).get('original_contexts')!=scope
            or not isinstance(own.get('location'),str) or not own['location']):return None
    return {'kind':'ACTUAL_PRIVATE_COMPARISON_ABOUT_EXISTING_SITE',
            'comparison_location':own['location'],'target_location':site,
            'performed_comparison':own}


def _shared_private_revision_basis(actor,link,experience,event_ref,current,site,previous,predecessor):
    scope=link.get('contexts',[])
    if (experience.get('actor')!=actor['id'] or len(scope)<2 or len(set(scope))!=len(scope)
            or site not in scope or current.get('kind')!='PRIVATE_RELATION_OBJECT'
            or not link.get('id') or not link.get('historically_reconstitutive_edge')
            or link.get('relational_history') or event_ref in link.get('origin',[])
            or previous not in RECONSTITUTIVE_RELATIONS
            or any(q.get('event_ref')==event_ref for q in link.get('contextual_revaluations',[]))):
        return None
    receipt={'event':event_ref,'experience_ref':experience.get('ref'),'received_signs':[],
             'private_comparison_ref':current.get('comparison_ref'),'relation_ref':link_ref(link)}
    w=_shared_private_revision_site_witness(actor,receipt,site,scope)
    if w is None or w['comparison_location']!=experience.get('location'):return None
    witness=_relation_revision_witness(actor,receipt)
    b={'actor':actor['id'],'relation_ref':link_ref(link),'source_form_ref':link['source'],
       'target_form_ref':link['target'],'previous_relation':previous,'contexts':[site],
       'prior_revision_ref':predecessor['id'] if predecessor else None,
       'origin_receipt_digest':digest(link['evidence']),'current_receipt':receipt,
       'current_witness':witness,'situated_relation_witness':copy(current),
       'not_conscious_reason_or_objective_world_fact':True,
       'shared_origin_contexts':copy(scope),'shared_site_witness':w}
    if predecessor is not None:b['previous_contextual_revaluation_event_ref']=predecessor['event_ref']
    # The existing material-cultural route has additional source-specific
    # admission obligations. Do not bypass them via this private entrance.
    if link.get('evidence',{}).get('material_cultural_reconstitution_basis'):return None
    return b if _valid_relation_revision_current(current,b) else None


def shared_reconstitutive_revision_standing(actor,link,rev,previous,predecessor,event_order):
    """Reconstruct a local valid prefix while conserving the shared genesis.

    Only the actual named site history is an antecedent in this bounded slice.
    A later revision at another site is neither automatically required nor
    silently credited. Private multi-site and mixed care/ordinary histories
    are not generalized by this proof.
    """
    b=rev.get('basis',{});site=rev.get('location');scope=link.get('contexts',[])
    if not isinstance(b,dict) or len(scope)<2 or len(set(scope))!=len(scope) or site not in scope:return False
    current=b.get('current_receipt',{});ev=rev.get('event_ref');rank=event_order.get(ev,-1)
    origin=(link.get('origin') or [None])[0]
    if (not isinstance(current,dict) or rank<=event_order.get(origin,-1) or origin not in event_order
            or b.get('shared_origin_contexts')!=scope or b.get('contexts')!=[site]
            or b.get('actor')!=actor.get('id') or b.get('relation_ref')!=link_ref(link)
            or b.get('source_form_ref')!=link.get('source') or b.get('target_form_ref')!=link.get('target')
            or b.get('origin_receipt_digest')!=digest(link['evidence'])
            or b.get('previous_relation')!=previous or rev.get('previous_relation')!=previous
            or b.get('prior_revision_ref')!=(predecessor.get('id') if predecessor else None)
            or b.get('previous_contextual_revaluation_event_ref')!=(predecessor.get('event_ref') if predecessor else None)
            or (predecessor is not None and rank<=event_order.get(predecessor['event_ref'],-1))
            or current.get('event')!=ev or current.get('experience_ref')!=rev.get('experience_ref')
            or b.get('situated_relation_witness',{}).get('kind') not in ('OPERATIVE_RELATION','INDIRECT_INHIBITED_RELATION','PRIVATE_RELATION_OBJECT')
            or not _valid_relation_revision_current(b.get('situated_relation_witness'),b)
            or rev.get('new_relation') not in RECONSTITUTIVE_RELATIONS or rev['new_relation']==previous
            or rev.get('basis_ref')!=stable_id('reconstitutive_relation_revision_basis',b)
            or rev.get('id')!=stable_id('reconstitutive_relation_revision',{'basis_ref':rev.get('basis_ref'),'new_relation':rev['new_relation']})):
        return False
    fresh=_relation_revision_witness(actor,current)
    private=b['situated_relation_witness']['kind']=='PRIVATE_RELATION_OBJECT'
    if private and link.get('evidence',{}).get('material_cultural_reconstitution_basis'):return False
    w=(_shared_private_revision_site_witness(actor,current,site,scope) if private
       else _shared_revision_site_witness(actor,current,site))
    return (fresh is not None and fresh==b.get('current_witness') and w is not None and w==b.get('shared_site_witness'))


def _shared_revision_context(actor,link,site):
    from .relational_metabolism import qualified_relation_links
    # Do not pretend legacy mixed care histories have been migrated.
    if any('shared_origin_contexts' not in row.get('basis',{}) for row in link.get('contextual_revaluations',[])):return None
    views=[l for l in qualified_relation_links(actor) if link_ref(l)==link_ref(link)]
    if len(views)!=1:return None
    raw=[q for q in link.get('contextual_revaluations',[]) if q.get('location')==site]
    local=[q for q in views[0].get('contextual_revaluations',[]) if q.get('location')==site]
    if raw!=local:return None
    predecessor=local[-1] if local else None
    return (predecessor['new_relation'] if predecessor else link['relation'],predecessor)


def possible_reconstitutive_relation_revisions(actor,experience,event_ref,selected,private_comparison=None):
    """Offer exact already situated relation, not all iceberg edges or motives.

    The semantic proposal may change this operation of the person's existing
    psychic organization or decline. Current receipt and old relation must be
    independent facts. A single local context is the first bounded consumer.
    """
    byref={}
    for c in selected.get('currents',[]):
        if c.get('kind') in ('OPERATIVE_RELATION','INDIRECT_INHIBITED_RELATION') and c.get('source_directly_recruited') is True:
            byref.setdefault(c.get('relation_ref'),[]).append(c)
    out=[]
    for link in actor.get('links',[]):
        if not link.get('historically_reconstitutive_edge'):continue
        if not reconstitutive_link_standing(actor,link):continue
        if len(link.get('contexts',[]))>1:
            if private_comparison is not None:
                objs=[x['option']['relation_object'] for x in private_comparison.get('comparison_sources',[])
                      if 'relation_object' in x.get('option',{})]
                if len(objs)!=1 or objs[0].get('relation_ref')!=link_ref(link):continue
                for site in link['contexts']:
                    state=_shared_revision_context(actor,link,site)
                    if state is None:continue
                    current={'kind':'PRIVATE_RELATION_OBJECT','relation_ref':link_ref(link),
                             'relation':state[0],'comparison_ref':private_comparison.get('id')}
                    b=_shared_private_revision_basis(actor,link,experience,event_ref,current,site,*state)
                    if b is None:continue
                    out.append({'basis_ref':stable_id('reconstitutive_relation_revision_basis',b),'basis':b,
                                'allowed_relations':sorted(RECONSTITUTIVE_RELATIONS-{b['previous_relation']})})
                    if len(out)>=8:return out
                continue
            site=experience.get('location');currents=byref.get(link_ref(link),[])
            state=_shared_revision_context(actor,link,site) if site in link['contexts'] and len(currents)==1 else None
            if state is None:continue
            b=_shared_local_basis(actor,link,experience,event_ref,currents[0],*state)
            if b is None:continue
            out.append({'basis_ref':stable_id('reconstitutive_relation_revision_basis',b),'basis':b,
                        'allowed_relations':sorted(RECONSTITUTIVE_RELATIONS-{b['previous_relation']})})
            if len(out)>=8:break
            continue
        if link.get('contextual_revaluations'):continue
        projected=project_reconstitutive_relation_revisions(actor,link)
        if projected.get('relational_history',[])!=link.get('relational_history',[]) or projected['relation']!=link['relation']:continue
        currents=byref.get(link_ref(link),[])
        if private_comparison is not None:
            # The relation itself was selected as an object of actual private
            # comparison. It need not be externally reactivated at this moment.
            rec=private_comparison
            objs=[x['option']['relation_object'] for x in rec.get('comparison_sources',[]) if 'relation_object' in x.get('option',{})]
            if len(objs)==1 and objs[0].get('relation_ref')==link_ref(link):
                currents=[{'kind':'PRIVATE_RELATION_OBJECT','relation_ref':link_ref(link),'relation':link['relation'],'comparison_ref':rec['id']}]
            if rec.get('representation_sources'):
                receipt={'event':event_ref,'experience_ref':experience['ref'],'nondeclarative_representation_ref':rec['id']}
                renewed=_nondeclarative_relation_revision_current(actor,link,receipt,link['relation'])
                if renewed is not None:currents=[renewed]
        if link.get('evidence',{}).get('work_care_obstruction_basis'):
            from .historical_work_care import reopened_work_care_course
            renewed=reopened_work_care_course(actor,link,event_ref,experience['ref'])
            currents=[renewed] if renewed else []
        if len(currents)!=1:continue
        prior=(link.get('relational_history') or [{}])[-1].get('reconstitutive_revision',{}).get('id')
        b=_relation_revision_basis(actor,link,experience,event_ref,currents[0],prior)
        if b is None or not _valid_relation_revision_current(currents[0],b):continue
        out.append({'basis_ref':stable_id('reconstitutive_relation_revision_basis',b),'basis':b,
                    'allowed_relations':sorted(RECONSTITUTIVE_RELATIONS-{link['relation']})})
        if len(out)>=8:break
    return out


def qualify_reconstitutive_relation_revision(actor,link,experience,event_ref,candidate,issued):
    matches=[q for q in issued if q.get('basis_ref')==candidate.get('reconstitution_basis_ref')]
    require(len(matches)==1,'RECONSTITUTIVE_RELATION_REVISION_UNISSUED')
    offer=matches[0];b=offer['basis'];new=candidate.get('new_relation')
    if 'shared_origin_contexts' in b:
        private=b.get('situated_relation_witness',{}).get('kind')=='PRIVATE_RELATION_OBJECT'
        site=(b['contexts'][0] if private and len(b.get('contexts',[]))==1 else experience.get('location'))
        state=_shared_revision_context(actor,link,site)
        require(set(candidate)<= {'kind','relation_id','reconstitution_basis_ref','new_relation','contexts'}
                and new in offer['allowed_relations'] and new in RECONSTITUTIVE_RELATIONS and new!=b.get('previous_relation')
                and candidate.get('relation_id')==link_ref(link)
                and (candidate.get('contexts') if private else candidate.get('contexts',[site]))==[site]
                and reconstitutive_link_standing(actor,link) and state is not None
                and not any(q.get('event_ref')==event_ref for q in link.get('contextual_revaluations',[])),
                'SHARED_RECONSTITUTIVE_REVISION_SCOPE')
        fresh=(_shared_private_revision_basis(actor,link,experience,event_ref,b['situated_relation_witness'],site,*state)
               if private else _shared_local_basis(actor,link,experience,event_ref,b['situated_relation_witness'],*state))
        require(fresh==b and offer['basis_ref']==stable_id('reconstitutive_relation_revision_basis',b),
                'SHARED_RECONSTITUTIVE_REVISION_STALE')
        return {'id':stable_id('reconstitutive_relation_revision',{'basis_ref':offer['basis_ref'],'new_relation':new}),
                'basis_ref':offer['basis_ref'],'basis':copy(b),'new_relation':new}
    require(new in offer['allowed_relations'] and candidate.get('relation_id')==link_ref(link)
            and candidate.get('contexts',link['contexts'])==link['contexts']
            and not link.get('contextual_revaluations') and reconstitutive_link_standing(actor,link),
            'RECONSTITUTIVE_RELATION_REVISION_SCOPE')
    projected=project_reconstitutive_relation_revisions(actor,link)
    require(projected.get('relational_history',[])==link.get('relational_history',[])
            and projected['relation']==link['relation'],'RECONSTITUTIVE_RELATION_REVISION_SEVERED_PREFIX')
    prior=(link.get('relational_history') or [{}])[-1].get('reconstitutive_revision',{}).get('id')
    local=b
    if link.get('evidence',{}).get('work_care_obstruction_basis'):
        from .historical_work_care import reopening_receipt_shape
        require(reopening_receipt_shape(b),'WORK_CARE_REOPENING_WORLD_RECEIPT_REQUIRED')
        local={k:v for k,v in b.items() if k!='objective_work_reopening'}
    require(_relation_revision_basis(actor,link,experience,event_ref,b['situated_relation_witness'],prior)==local
            and _valid_relation_revision_current(b['situated_relation_witness'],b)
            and offer['basis_ref']==stable_id('reconstitutive_relation_revision_basis',b),
            'RECONSTITUTIVE_RELATION_REVISION_STALE')
    return {'id':stable_id('reconstitutive_relation_revision',{'basis_ref':offer['basis_ref'],'new_relation':new}),
            'basis_ref':offer['basis_ref'],'basis':copy(b),'new_relation':new}


def _joint_ordinary_course_origin(owner,project):
    """Bounded personally received constitution of a socially formed course.

    Existing project and end remain authoritative; this is neither a new
    memory nor an exhaustive genealogy. None means no joint typed origin.
    """
    from .ordinary_course_formation import ordinary_course_end_matches
    ends=[e for e in _get(owner,'possible_ends',[]) if e.get('id')==project.get('possible_end_ref')]
    if len(ends)!=1:return None
    end=ends[0];basis=end.get('ordinary_course_end_basis') or {};other=basis.get('intervening_other_activity')
    if other is None:return None
    if not ordinary_course_end_matches(owner,end) or project.get('object')!=end.get('possible_object'):return False
    receipt=other['personal_receipt'];r=receipt['receipt'];src=basis['source']
    return {'end_ref':end['id'],'end_basis_ref':basis['id'],'end_basis_digest':digest(basis),
            'project_ref':project['id'],'possible_object_at_takeup':project['object'][:512],
            'own_prior_operation':src['operation'],'own_prior_end_clock':src['end_clock'],
            'other_as_received':r['source_actor'],'other_received_sign_ref':r['sign_ref'],
            'other_received_operation':r['sign_kind'],'other_received_clock':r['clock'],
            'other_received_modality':receipt['modality'],
            **({'other_received_object_ref':receipt['received_object_ref']} if 'received_object_ref' in receipt else {}),
            'focal_episode_ref':basis['focal_episode_ref'],'not_other_motive_or_actor_memory':True}


def aggregate_practice_sources(owner,event_ref,experience_ref,*,practice_ref=None):
    """Actor-owned supported modeled practice + actual new receiving exercise.

    A period is not an episode. Reuse the settled dose, its particular own
    selected anchor and the actual later personal receipt; no inferred daily
    experience, adult endpoint, social cause or automatic positive valence.
    """
    aid=_get(owner,'id',_get(owner,'actor'))
    now=_receiving_exercise(owner,event_ref,experience_ref)
    if not now:return []
    site=now['location'];operation=now['actor_felt_attempt'];clock=now['clock']
    signs=[s['cue_ref'] for s in now.get('personally_perceived_sign_sources',[])
           if s.get('source_actor')==aid and s.get('kind')=='performed_'+operation.lower()]
    if len(signs)!=1:return []
    current_path=_unique([p for p in _get(owner,'evidence_paths',[]) if p.get('event')==event_ref and p.get('experience_ref')==experience_ref])
    if not current_path or signs[0] not in current_path.get('received_cue_refs',[]):return []
    view={'id':aid,'role':_get(owner,'role'),'power_exercises':_get(owner,'power_exercises',[]),
          'evidence_paths':_get(owner,'evidence_paths',[]),
          'participation_history':_get(owner,'participation_history',[])}
    from .mediated_efficacy import preproject_exercise_basis
    out=[]
    for period in _get(owner,'practice_exposures',[]):
        if practice_ref is not None and period.get('id')!=practice_ref:continue
        start,end=period.get('start_clock'),period.get('end_clock')
        hours=period.get('modeled_practice_hours');fraction=period.get('supported_exposure_fraction')
        source_operation=period.get('operation')
        if (period.get('actor')!=aid or period.get('location')!=site
                or period.get('grade')!='SOURCEFREE_CONDITIONED_AGGREGATE_PRACTICE'
                or period.get('support_configuration')!='SOLO_COMPONENT_PRACTICE'
                or not all(type(period.get(k)) is str and period[k] for k in ('id','source_ref','supported_period_practice_ref'))
                or type(start) is not int or type(end) is not int or not start<end<clock
                or type(hours) not in (int,float) or not 0<hours<=16*(end-start)
                or type(fraction) not in (int,float) or not 0<fraction<=1
                or (source_operation!=operation and not (source_operation in ('SIGNAL','PRACTICE') and operation=='SING'))):continue
        joint_origin=None
        if period.get('preproject_exercise_ref'):
            anchor=preproject_exercise_basis(view,source_operation,site,period['preproject_exercise_ref'],start)
        else:
            # Project status today is not the standing of its earlier actual course.
            project=_unique([p for p in _get(owner,'projects',[]) if p.get('id')==period.get('practice_project_ref')])
            anchor=_unique([e for e in view['power_exercises'] if e.get('id')==period.get('project_exercise_ref')
                and e.get('actor')==aid and e.get('operation')==source_operation
                and e.get('encounter_location')==site and e.get('attempt_status_analyst_receipt')=='PERFORMED'
                and e.get('felt_attempt') is True and type(e.get('event_clock')) is int and e['event_clock']<=start])
            if not project or not anchor:continue
            joint_origin=_joint_ordinary_course_origin(owner,project)
            if joint_origin is False:continue
            paths=[p for p in view['evidence_paths'] if p.get('event')==anchor['event_ref']
                   and p.get('experience_ref')==anchor['experience_ref'] and p.get('own_action')==source_operation
                   and p.get('selected_project_refs')==[project['id']] and type(p.get('practical_option_ref')) is str
                   and not p.get('provisional_end_trial_ref_analytic_only')]
            courses=[c for c in project.get('operational_history',[]) if c.get('event')==anchor['event_ref']
                     and c.get('project')==project['id'] and c.get('operation')==source_operation
                     and c.get('performed_status')=='PERFORMED' and c.get('selected_at_actor_attempt') is True]
            if len(paths)!=1 or len(courses)!=1:continue
        if (not anchor or anchor['event_ref']!=period.get('anchor_actual_event_ref')
                or anchor['experience_ref']!=period.get('anchor_actual_experience_ref')):continue
        prior=_unique([e for e in _get(owner,'lived_genesis_episodes',[]) if e.get('actor')==aid
                      and e.get('event_ref')==anchor['event_ref'] and e.get('experience_ref')==anchor['experience_ref']
                      and e.get('location')==site and e.get('actor_felt_attempt')==source_operation
                      and e.get('clock')==anchor['event_clock']])
        if not prior or not performed_episode(view,prior):continue
        anchor_path=_unique([p for p in view['evidence_paths'] if p.get('event')==anchor['event_ref'] and p.get('experience_ref')==anchor['experience_ref']])
        if (not anchor_path or not set(anchor.get('personally_received_sign_refs',[]))<=set(anchor_path.get('received_cue_refs',[]))
                or not set(anchor.get('personally_received_sign_refs',[]))<=set(prior.get('received_sign_refs',[]))):continue
        basis={'actor':aid,'location':site,'practice_ref':period['id'],'practice_digest':digest(period),
               'supported_period_practice_ref':period['supported_period_practice_ref'],
               'source_ref':period['source_ref'],'source_operation':source_operation,'supported_hours':hours,
               'anchor_ref':anchor['id'],'anchor_digest':digest(anchor),'prior_episode_ref':prior['id'],
               'prior_episode_digest':digest(prior),'receiving_episode_ref':now['id'],
               'receiving_episode_digest':digest(now),'receiving_operation':operation,'current_sign_ref':signs[0],
               'aggregate_not_microepisode_or_conscious_recollection':True,
               **({'joint_ordinary_course_origin':joint_origin} if joint_origin is not None else {})}
        out.append({'id':stable_id('aggregate_formation_source',basis),**basis})
    # Distinct plural sources use the actual group genesis and receiving
    # company rather than reclassifying a joint dose as solo practice.
    from .collective_interval import plural_interval_formation_sources
    view={k:_get(owner,k,[]) for k in ('projects','practice_exposures','evidence_paths',
                                     'lived_genesis_episodes','participation_history')}
    view['id']=aid
    out.extend(plural_interval_formation_sources(view,event_ref,experience_ref,practice_ref=practice_ref))
    # This is an offer of source alternatives, not a vote count.
    return out


def possible_aggregate_practice_formations(actor,experience,event_ref):
    if experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED':return []
    rows=aggregate_practice_sources(actor,event_ref,experience['ref'])
    used={(f.get('historical_formation') or {}).get('aggregate_practice_basis',{}).get('id')
          for f in actor['forms'].values()}
    return [r for r in rows if r['id'] not in used][-8:]


def issue_world_backed_aggregate_practice_formations(world,actor,experience,event_ref):
    """Existing optional developmental sources, now checked against actual settlement.

    No world rows, caregiver identity or withheld reasons are sent to the
    semantic provider. Issue the existing actor-local offer unchanged.
    """
    from .ordinary_life import qualified_actor_period_practice_refs,actor_local_period_basis
    from .mediated_efficacy import settled_aggregate_practice_witness
    rows=possible_aggregate_practice_formations(actor,experience,event_ref)
    result=[]
    for r in rows:
        from .collective_interval import settled_plural_interval
        witness=(settled_plural_interval(world,actor,r['practice_ref']) if r.get('plural_interval_scope')
                 else settled_aggregate_practice_witness(world,actor,r['practice_ref']))
        if witness is None:continue
        periods=[p for p in world.get('historical_periods',[]) if any(
            d.get('id')==r['supported_period_practice_ref'] and d.get('actual_practice_exposure_ref')==r['practice_ref']
            and d.get('actor')==actor['id'] for d in p.get('supported_practice_doses',[]))]
        if len(periods)!=1:continue
        p=periods[0];pid=p['id']
        if r['practice_ref'] not in qualified_actor_period_practice_refs(world,actor,pid,location=r['location']):continue
        if any(q.get('actor')==actor['id'] for q in p.get('actor_lived_courses',[])):
            try:local=actor_local_period_basis(world,actor,pid)
            except ValueError:continue
            if local is None or r['practice_ref'] not in local['qualified_personal_aggregate_receipt_refs']:continue
        result.append(r)
    return result


def aggregate_practice_world_refs(world,actor):
    """Owner-side read of actual settled sources, not a new actor memory."""
    from .mediated_efficacy import settled_aggregate_practice_witness
    refs={b['practice_ref'] for f in actor.get('forms',{}).values()
          if (b:=(f.get('historical_formation') or {}).get('aggregate_practice_basis'))
          and type(b.get('practice_ref')) is str}
    from .collective_interval import settled_plural_interval
    return sorted(ref for ref in refs if (settled_aggregate_practice_witness(world,actor,ref) is not None
                                         or settled_plural_interval(world,actor,ref) is not None))


def aggregate_practice_formation_standing(owner,formation):
    basis=formation.get('aggregate_practice_basis')
    if basis is None:return True
    world_refs=_get(owner,'qualified_aggregate_practice_world_refs')
    if world_refs is not None and basis.get('practice_ref') not in world_refs:return False
    return any(row==basis for row in aggregate_practice_sources(owner,formation.get('event'),formation.get('experience_ref'),practice_ref=basis.get('practice_ref')))


def inhabited_aggregate_context(form,access):
    """A newly acquired local normality is not repeated overt sign matching.

    Compose has already checked source standing and ordinary form scope.
    This only supplies a historically acquired initial recruitment path;
    simultaneous rival forms, bodily eligibility and independent settlement
    continue to belong to their incumbent owners.
    """
    formation=form.get('historical_formation') or {}
    basis=formation.get('aggregate_practice_basis')
    if not (basis and formation.get('aggregate_recruitment_mode')=='INHABITED_LOCAL_CONTEXT'
                and basis['location']==access.location):return False
    plural=basis.get('plural_interval_scope')
    if plural is None:return True
    from .expectation_afterlife import ensemble_affect_solicited
    return ensemble_affect_solicited(plural,access.location,access.cues)


def _coenactment_material_receipt(owner,episode,row,sign):
    """An actual particular object received in a selected performed course.

    Mere presence, an attempted repair, or another object is insufficient.
    Independent performed participation is qualified by _receiving_exercise.
    """
    aid=_get(owner,'id',_get(owner,'actor'))
    binding=row.get('practical_binding')
    if not isinstance(binding,dict) or binding.get('kind')!='CURRENT_MATERIAL_OBJECT':return None
    obj=binding.get('material_object_ref');op=row.get('operation')
    if (type(obj) is not str or not obj or op not in ('INSPECT','REPAIR')
            or binding!={'kind':'CURRENT_MATERIAL_OBJECT','material_object_ref':obj,
                        'not_object_specific_motive_or_rights':True}
            or row.get('option_ref')!=stable_id('object_practical_option',{
                'actor':aid,'clock':row.get('as_of_clock'),'operation':op,'object':obj})):return None
    ref=stable_id('object_experience',{'actor':aid,'event':episode['event_ref'],'cue':sign,'object':obj})
    rows=[q for q in _get(owner,'object_encounters',[]) if q.get('id')==ref]
    if len(rows)!=1:return None
    enc=rows[0]
    if (enc.get('actor')!=aid or enc.get('event_ref')!=episode['event_ref']
            or enc.get('experience_ref')!=episode['experience_ref'] or enc.get('material_object_ref')!=obj
            or enc.get('perceived_cue_ref')!=sign or enc.get('source_kind')!='performed_'+op.lower()
            or enc.get('personally_attempted_operation')!=op):return None
    return {'material_object_ref':obj,'encounter_ref':ref,'encounter_digest':digest(enc),
            'own_received_sign_ref':sign,'not_inferred_property_right_or_object_specific_motive':True}


def _coenactment_mediated_ground_at_receipt(view,ground,receipt,operation,clock,polarity):
    """Requalify the exact effect at exercise, including its actual receipt.

    Later revisions are not retroactive. Shared source forms are not
    counted as separate causes; every claimed mediation must have stood.
    """
    from .relational_metabolism import coactivation_mediation_at_receipt
    from .psychodynamics import coenactment_mediated_ground
    if receipt.get('pre_clock')!=clock:return False
    actual=coactivation_mediation_at_receipt(view,receipt,ground.get('motif_ref'))
    if not actual:return False
    expected=coenactment_mediated_ground(actual['motif'],ground.get('mediated_current') or {},operation,polarity)
    return (expected==ground and actual['effect'].get('mediated_action')==operation
            and actual['effect'].get('polarity')==polarity
            and ground['mediated_current'].get('has_inhibited_source') is bool(actual['inhibited_source_refs']))


def coenactment_formation_sources(owner,event_ref,experience_ref,*,prior_ref=None):
    """An actual earlier jointly selected course may inform a new activity.

    Requalify the exact historical effect version, not today's polarity. A
    later change of meaning is not erasure of the earlier exercise. The new
    receiving act supplies its own means and receipt, not an imported skill.
    """
    from .relational_metabolism import project_coactivation_motif,_coactivation_receipt
    aid=_get(owner,'id',_get(owner,'actor'))
    now=_receiving_exercise(owner,event_ref,experience_ref)
    if not now:return []
    op=now['actor_felt_attempt'];site=now['location'];clock=now['clock']
    if op=='WAIT':return []
    signs=[s['cue_ref'] for s in now.get('personally_perceived_sign_sources',[])
           if s.get('source_actor')==aid and s.get('kind')=='performed_'+op.lower()]
    if len(signs)!=1:return []
    paths=_get(owner,'evidence_paths',[]);forms=_get(owner,'forms',{})
    view=owner if isinstance(owner,dict) else {**vars(owner),'id':aid}
    current=_unique([p for p in paths if p.get('event')==event_ref and p.get('experience_ref')==experience_ref])
    if not current or signs[0] not in current.get('received_cue_refs',[]):return []
    out=[]
    episodes=_get(owner,'lived_genesis_episodes',[])
    # A retained historical selection does not cease to exist at an
    # arbitrary recency horizon. Use the existing evidence-path witness as
    # a sparse locator, retaining newest-first order and the eight-offer cap.
    elected_events={p.get('event') for p in paths
                    if isinstance((p.get('pre_world_operative_policy_witness_analytic_only') or {}).get('relational_coenactment'),dict)}
    for ep in reversed(episodes):
        if ep.get('event_ref') not in elected_events:continue
        if (prior_ref is not None and ep.get('id')!=prior_ref):continue
        if (ep.get('actor')!=aid or ep.get('location')!=site or type(ep.get('clock')) is not int
                or ep['clock']>=clock or ep.get('actor_felt_attempt') in (None,'WAIT',op)
                or ep.get('selected_project_refs') or ep.get('selected_addressed_party_ref')):continue
        if _receiving_exercise(owner,ep['event_ref'],ep['experience_ref'])!=ep:continue
        path=_unique([p for p in paths if p.get('event')==ep['event_ref'] and p.get('experience_ref')==ep['experience_ref']])
        witness=(path or {}).get('pre_world_operative_policy_witness_analytic_only') or {}
        r=witness.get('relational_coenactment')
        if not isinstance(r,dict):continue
        if (r.get('id')!=stable_id('relational_coenactment',{k:v for k,v in r.items() if k!='id'})
                or r.get('actor')!=aid or r.get('location')!=site or r.get('operation')!=ep['actor_felt_attempt']
                or r.get('as_of_clock')!=ep['clock']-1 or witness.get('actor')!=aid
                or witness.get('as_of_clock')!=r['as_of_clock'] or witness.get('chosen_operation')!=r['operation']
                or witness.get('policy_path') not in ('OFFLINE_RELATIONAL_COENACTMENT','SEMANTIC_EXPLICIT_RELATIONAL_COENACTMENT_NOT_CAUSAL_PROOF')
                or witness.get('recruited_ground_refs_at_choice')!=r.get('support_refs')
                or witness.get('affected_option_refs')!=[r.get('option_ref')]
                or r.get('option_ref')!=ep.get('selected_practical_option_ref')
                or path.get('practical_option_ref')!=r.get('option_ref')):continue
        receipt=_coactivation_receipt(view,path)
        f=forms.get(r.get('direct_form_ref'));m=_unique([m for m in _get(owner,'relational_motifs',[]) if m.get('id')==r.get('motif_ref')])
        if (not receipt or not m or digest(m.get('coactivation_origin'))!=r.get('motif_origin_digest')):continue
        from .psychodynamics import coenactment_current_partition
        from .relational_metabolism import coactivation_form_matches_receipt
        partition=coenactment_current_partition(r)
        if not partition:continue
        support,opposed=partition
        mediated_only=r.get('determination_mode')=='MEDIATED_WITHOUT_DIRECT_APPROACH'
        if mediated_only:
            if witness.get('policy_path')!='SEMANTIC_EXPLICIT_RELATIONAL_COENACTMENT_NOT_CAUSAL_PROOF':continue
        elif (not f or not historical_form_standing(owner,f)
                or not f.get('historical_formation') or digest(f['historical_formation'])!=r.get('direct_formation_digest')
                or f.get('origin')!=r.get('direct_form_origin') or f['id'] not in receipt['direct_form_refs']
                or not coactivation_form_matches_receipt(f,f['id'],receipt)
                or not _unique([p for p in paths if p.get('event')==f['origin'][0]
                    and p.get('experience_ref')==r.get('direct_origin_experience_ref')
                    and p.get('received_cue_refs')])):continue
        revision=r.get('motif_effect_revision_ref')
        primary={k:r.get(k) for k in ('motif_ref','motif_origin_digest','motif_effect_digest',
                                     'motif_effect_revision_ref','motif_origin_receipt_refs','mediated_current')}
        if not _coenactment_mediated_ground_at_receipt(view,primary,receipt,r['operation'],r['as_of_clock'],'APPROACH'):continue
        extra=r.get('additional_direct_grounds',[]);counter=r.get('retained_opposition',[])
        more=r.get('additional_mediated_grounds',[]);contrary=r.get('retained_mediated_opposition',[])
        if mediated_only or extra or counter or more or contrary:
            if (r.get('semantic_selection_only') is not True
                    or witness.get('policy_path')!='SEMANTIC_EXPLICIT_RELATIONAL_COENACTMENT_NOT_CAUSAL_PROOF'):continue
            if opposed and (r.get('contradiction_not_resolved_by_positive_joint_course') is not True
                    or witness.get('retained_countercurrent_refs')!=opposed):continue
            if not opposed and witness.get('retained_countercurrent_refs'):continue
            if any(not _coenactment_mediated_ground_at_receipt(view,g,receipt,r['operation'],r['as_of_clock'],polarity)
                   for group,polarity in ((more,'APPROACH'),(contrary,'WITHHOLD')) for g in group):continue
            valid=True
            for group,polarity in ((extra,'APPROACH'),(counter,'WITHHOLD')):
                for g in group:
                    df=forms.get(g.get('form_ref'));origin=g.get('form_origin') or []
                    if (g.get('polarity')!=polarity or not df or not origin
                            or df.get('origin')!=origin or not df.get('historical_formation')
                            or digest(df['historical_formation'])!=g.get('formation_digest')
                            or not historical_form_standing(owner,df)
                            or df['id'] not in receipt['direct_form_refs']
                            or not coactivation_form_matches_receipt(df,df['id'],receipt)
                            or not _unique([p for p in paths if p.get('event')==origin[0]
                                and p.get('experience_ref')==g.get('origin_experience_ref')
                                and p.get('received_cue_refs')])):
                        valid=False;break
                if not valid:break
            if not valid:continue
        prior_signs=[s['cue_ref'] for s in ep.get('personally_perceived_sign_sources',[])
                     if s.get('source_actor')==aid and s.get('kind')=='performed_'+r['operation'].lower()]
        if len(prior_signs)!=1 or prior_signs[0] not in path.get('received_cue_refs',[]):continue
        from .psychodynamics import (LEGACY_RELATIONAL_COENACTMENT_OPERATIONS,
            EXPLICIT_TARGETLESS_COENACTMENT_OPERATIONS,PARTICULAR_MATERIAL_COENACTMENT_OPERATIONS)
        operation=r['operation'];material_receipt=None
        if operation in PARTICULAR_MATERIAL_COENACTMENT_OPERATIONS:
            material_receipt=_coenactment_material_receipt(owner,ep,r,prior_signs[0])
            if not material_receipt or r.get('semantic_selection_only') is not True:continue
        elif operation in EXPLICIT_TARGETLESS_COENACTMENT_OPERATIONS:
            if (r.get('practical_binding')!={'kind':'UNATTRIBUTED_OPERATION'}
                    or r.get('semantic_selection_only') is not True
                    or r.get('option_ref')!=stable_id('practical_option',{
                        'actor':aid,'clock':r['as_of_clock'],'action':operation,'project_ref':None})):continue
        elif operation not in LEGACY_RELATIONAL_COENACTMENT_OPERATIONS or 'practical_binding' in r:continue
        b={'actor':aid,'location':site,'prior_episode_ref':ep['id'],'prior_episode_digest':digest(ep),
           'receiving_episode_ref':now['id'],'receiving_episode_digest':digest(now),'current_sign_ref':signs[0],
           'prior_sign_ref':prior_signs[0],'receiving_operation':op,'joint_operation':r['operation'],
           'coenactment_ref':r['id'],'coenactment_digest':digest(r),'coactivation_receipt_digest':digest(receipt),
           **({'determination_mode':'MEDIATED_WITHOUT_DIRECT_APPROACH'} if mediated_only else {'direct_form_ref':f['id']}),
           'motif_ref':m['id'],'motif_effect_revision_ref':revision,
           'not_fused_motive_or_imported_means':True}
        if extra:b['additional_direct_grounds']=copy(extra)
        if counter:b['retained_opposition']=copy(counter)
        if more:b['additional_mediated_grounds']=copy(more)
        if contrary:b['retained_mediated_opposition']=copy(contrary)
        if material_receipt:b['particular_material_receipt']=material_receipt
        out.append({'id':stable_id('coenactment_formation_source',b),**b})
        if len(out)>=8:break
    return out


def possible_coenactment_formations(actor,experience,event_ref):
    if experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED':return []
    return coenactment_formation_sources(actor,event_ref,experience['ref'])


def coenactment_formation_standing(owner,formation):
    basis=formation.get('coenactment_formation_basis')
    if basis is None:return True
    return basis in coenactment_formation_sources(owner,formation.get('event'),formation.get('experience_ref'),prior_ref=basis.get('prior_episode_ref'))


def _explicit_form_ancestry_standing(owner, form, local, verified, excluded=frozenset(), *, local_with_parents=None):
    """Postorder exact explicit ancestry; memo only completed canonical nodes.

    A specialist may use only its own declared and completed direct parents.
    Other specialist receipts retain their independent checks. No persistent cache.
    """
    forms=_get(owner,'forms',{})
    active=set(excluded)
    stack=[(form,None)]
    while stack:
        node,refs=stack.pop()
        if not isinstance(node,dict):return False
        fid=node.get('id')
        if fid is not None and not isinstance(fid,str):return False
        if refs is not None:
            def completed(source):
                sid=source.get('id') if isinstance(source,dict) else None
                return (isinstance(sid,str) and sid in refs and sid in verified
                        and sid not in active and forms.get(sid) is source)
            if local_with_parents is None:
                valid=local(owner,node)
            else:
                valid=local_with_parents(owner,node,completed)
            if not valid:return False
            if fid is not None:
                active.remove(fid)
                if forms.get(fid) is node:verified.add(fid)
            continue
        if fid is not None and fid in active:return False
        if fid is not None and fid in verified and forms.get(fid) is node:continue
        formation=node.get('historical_formation') or {}
        refs=formation.get('source_form_refs',[])
        if (not isinstance(refs,list) or any(not isinstance(r,str) or r not in forms for r in refs)
                or len(refs)!=len(set(refs))
                or any(not isinstance(forms[r],dict) or forms[r].get('id')!=r for r in refs)):return False
        if fid is not None:active.add(fid)
        stack.append((node,tuple(refs)))
        stack.extend((forms[r],None) for r in reversed(refs))
    return True


# Synchronous, immutable historical read only. A specialized owner may ask
# the same historical question through another route. Reuse its completed
# exact ancestor instead of recursively proving the whole iceberg again.
_standing_read_scope=ContextVar('_standing_read_scope',default=None)


def _standing_read(owner,form,verified,excluded=frozenset()):
    scope=_standing_read_scope.get();token=None
    if scope is None:
        scope={};token=_standing_read_scope.set(scope)
    try:
        # Object identity, not actor identity or digest, is the boundary:
        # independent counterfactual views must qualify independently.
        state=scope.setdefault(id(owner),(owner,verified,set()))
        if state[0] is not owner:raise RuntimeError('STANDING_READ_OWNER_IDENTITY')
        forms=_get(owner,'forms',{})
        fid=form.get('id') if isinstance(form,dict) else None
        canonical=isinstance(fid,str) and forms.get(fid) is form
        # Excluded ancestor checks and copied roots must never borrow the
        # canonical completed set merely because they have the same id.
        cache=state[1] if canonical and not excluded else set()
        active=state[2]
        def local(current,node,completed=None):
            key=id(node)
            if key in active:return False
            active.add(key)
            try:
                formation=node.get('historical_formation') or {}
                if completed is not None and ('symbolic_recognition_basis' in formation or 'symbolic_participation_basis' in formation):
                    return _local_historical_form_standing(current,node,source_stands=completed)
                return _local_historical_form_standing(current,node)
            finally:active.remove(key)
        result=_explicit_form_ancestry_standing(owner,form,local,cache,excluded,local_with_parents=local)
        return result
    finally:
        if token is not None:_standing_read_scope.reset(token)


def historical_form_standing_reader(owner):
    """One immutable composition/offer read; do not retain across mutations."""
    verified=set()
    def read(form):
        return _standing_read(owner,form,verified)
    return read


def historical_form_standing(owner, form, seen=frozenset()):
    """Exact historical source standing, not present recruitment.

    Explicit ancestry remains iterative; nested owner reads share only
    completed proofs in a single immutable read. No persisted verdicts.
    """
    return _standing_read(owner,form,set(),seen)


def _local_historical_form_standing(owner, form, *, source_stands=None):
    """Common reader of existing historical owners, not a recruitment test.

    A form's source can stand when it is not currently recruited or its
    original opportunity has disappeared. Conversely, an ACTIVE label is
    not a warrant to lend its means or familiarity to another operation.
    Explicit ancestral claims are requalified, not silently reanchored;
    independently constituted forms without such claims remain independent.
    """
    from .bounded_adult_history import adult_basis_available
    from .historical_routine_reorganization import method_standing, method_formation_sources_standing
    aid=owner.get('id') if isinstance(owner,dict) else owner.actor
    if form.get('actor',aid)!=aid:return False
    from .expectation_afterlife import lived_affect_standing
    if not lived_affect_standing(owner,form):return False
    if not adult_basis_available(owner,form.get('adult_historical_basis')):return False
    if form.get('routine_reorganization_basis') and not method_standing(owner,form):return False
    formation=form.get('historical_formation') or {}
    if not reconstitutive_formation_standing(owner,form):return False
    if not explicit_current_formation_standing(owner,formation):return False
    if not exact_world_composition_standing(owner,form,formation):return False
    if not contextual_meaning_standing(owner,form,formation):return False
    if 'symbolic_recognition_basis' in formation:
        from .slow_recurrence import symbolic_recognition_standing
        if not symbolic_recognition_standing(owner,form,formation,**({'source_stands':source_stands} if source_stands is not None else {})):return False
    if 'symbolic_participation_basis' in formation:
        from .slow_recurrence import symbolic_participation_standing
        if not symbolic_participation_standing(owner,form,formation,**({'source_stands':source_stands} if source_stands is not None else {})):return False
    if not exercised_material_concern_standing(owner,formation):return False
    if not particular_repair_standing(owner,formation):return False
    if not aggregate_practice_formation_standing(owner,formation):return False
    if not coenactment_formation_standing(owner,formation):return False
    if 'recurrent_configuration_basis' in formation or 'recurrent_recruitment_context' in formation:
        from .slow_recurrence import recurrent_formation_standing
        if not recurrent_formation_standing(owner,formation,form):return False
    from .expectation_afterlife import exercised_affect_uses_standing
    if not exercised_affect_uses_standing(owner,formation):return False
    port=(formation.get('exercised_affect_use') or {}).get('cross_setting_exercised_symbolic_affect')
    if port:
        scope={'locations':[port['receiving_location']]}
        if port.get('receiving_counterpart') is not None:scope['counterpart']=port['receiving_counterpart']
        if form.get('scope')!=scope or set(form.get('enables',[]))|{q['action'] for q in form.get('tendencies',[])}!={port['receiving_operation']}:return False
    from .co_regulation_history import exercised_coregulation_uses_standing
    if not exercised_coregulation_uses_standing(owner,formation):return False
    from .cultural_mediation import exercised_cultural_inquiry_uses_standing
    if not exercised_cultural_inquiry_uses_standing(owner,formation):return False
    from .historical_vocal_livelihood import vocal_livelihood_standing,vocal_reproduction_standing,material_cultural_reconstitution_standing
    if not material_cultural_reconstitution_standing(owner,formation):return False
    if not vocal_livelihood_standing(owner,formation) or not vocal_reproduction_standing(owner,formation):return False
    if not method_formation_sources_standing(owner,formation) or not exercised_formation_uses_standing(owner,formation) or not changed_encounter_standing(owner,formation):return False
    if not private_integration_formation_standing(owner,formation):return False
    # Retain differentiated owners: no current access or activity status is
    # manufactured from a standing result. Only consult owners with a basis.
    if (b:=formation.get('cross_setting_concern_basis')) is not None:
        from .historical_cross_setting import cross_setting_basis_standing
        if not cross_setting_basis_standing(owner,b):return False
    if (b:=formation.get('collective_opening_basis')) is not None:
        from .historical_collective_formation import historical_basis_available
        if not historical_basis_available(owner,b):return False
    if (b:=formation.get('resumed_care_basis')) is not None:
        from .historical_recovery_formation import historical_recovery_basis_available
        if not historical_recovery_basis_available(owner,b):return False
    if (b:=formation.get('witnessed_autonomy_basis')) is not None:
        from .historical_witnessed_autonomy import historical_autonomy_basis_available
        if (not isinstance(b,dict) or set(b)!={'offer','selected_operations'}
                or not historical_autonomy_basis_available(owner,b['offer'],b['selected_operations'])):return False
    if (b:=formation.get('witnessed_relational_basis')) is not None:
        from .historical_relational_formation import _basis_intact
        if not _basis_intact(owner,b):return False
    if (b:=formation.get('work_care_basis')) is not None:
        from .historical_work_care import work_care_formation_standing
        if not work_care_formation_standing(owner,form,formation):return False
    if 'work_care_obstruction_basis' in formation:
        from .historical_work_care import work_care_obstruction_standing
        if not work_care_obstruction_standing(owner,form,formation):return False
    if 'care_exploration_basis' in formation:
        from .historical_received_care_affect import care_exploration_standing
        if not care_exploration_standing(owner,form,formation):return False
    if 'plural_care_configuration_basis' in formation:
        from .historical_received_care_affect import plural_care_configuration_standing
        if not plural_care_configuration_standing(owner,form,formation):return False
    if (b:=formation.get('symbolic_means_basis')) is not None:
        from .historical_symbolic_means import symbolic_basis_standing
        view=owner
        if not isinstance(owner,dict):
            view={'id':aid,'role':owner.role}
            for name in ('evidence_paths','lived_genesis_episodes','participation_history','power_exercises',
                         'practice_exposures','vocal_turn_experiences','vocal_coordination_practices',
                         'cultural_reference_practices','cultural_demonstrations','object_encounters',
                         'projects','forms','activity_links','possible_ends'):
                view[name]=getattr(owner,name,[])
        if not symbolic_basis_standing(view,b):return False
    # Explicit ancestry is separately traversed by the common graph reader.
    # Contrary associative edges and dormant life remain lawful.
    return True


CONTEXTUAL_MEANING_OPERATIONS={
    'HOUSEHOLD_PURCHASE_REORGANIZATION':'BUY_HOUSEHOLD_FOOD',
    'PROCUREMENT_FORMED_INQUIRY':'INSPECT',
    'PUBLIC_DESTINATION_ARRIVAL':'MOVE',
    'STOCK_INPUT_CHANGE':'INSPECT',
    'STOCK_CIRCULATION_RESULT':'INSPECT',
    'EXERCISED_SHORTFALL_REVIEW':'REVIEW_OWN_EARNED_HOUSEHOLD_SETTLEMENTS',
}

CONTEXTUAL_MEANING_PACKET_FIELDS=(
    ('HOUSEHOLD_PURCHASE_REORGANIZATION','historically_possible_household_purchase_reorganizations'),
    ('PROCUREMENT_FORMED_INQUIRY','historically_possible_procurement_formed_inquiries'),
    ('PUBLIC_DESTINATION_ARRIVAL','historically_possible_public_destination_arrivals'),
    ('STOCK_INPUT_CHANGE','historically_possible_stock_input_changes'),
    ('STOCK_CIRCULATION_RESULT','historically_possible_stock_circulation_results'),
    ('EXERCISED_SHORTFALL_REVIEW','historically_possible_exercised_shortfall_meanings'),
)


def contextual_meaning_issuers(packet):
    """The actual ordered offer families, shared by runtime and local capture.
    Merely reconstruct the issued interface; native admission remains final.
    """
    rows=[]
    for family,key in CONTEXTUAL_MEANING_PACKET_FIELDS:
        offers=packet.get(key,[])
        if type(offers) is not list or any(type(q) is not dict or type(q.get('formation_basis')) is not dict for q in offers):
            raise ValueError('CONTEXTUAL_MEANING_ISSUER_SHAPE')
        rows.extend({'source_family':family,'formation_basis':copy(q['formation_basis']),
            **({'particular_settlement_ref':q['particular_settlement_ref']} if family=='EXERCISED_SHORTFALL_REVIEW' and 'particular_settlement_ref' in q else {})} for q in offers)
    return rows


def issued_contextual_meaning(actor,experience,event_ref,candidate,form,issued):
    """Bounded exact no-means form: native source offers, not a general bypass.

    The world-backed issuers have already qualified their historical sources.
    The common formation owner still checks current and prior receipts,
    actual terms, local scope and source-form ancestry. No new authority.
    """
    from .standing_earned import SHORTFALL_FAMILY,qualified_shortfall_form
    shortfall=any(isinstance(row,dict) and row.get('source_family')==SHORTFALL_FAMILY
                  and row.get('formation_basis')==candidate.get('formation_basis') for row in issued)
    if (candidate.get('kind')!='ADD_FORM' or set(candidate)!={'kind','form','formation_basis'}
            or (not qualified_shortfall_form(form,candidate.get('formation_basis',{}),experience.get('location')) if shortfall
                else (form.get('kind')!='MEDIATOR' or form.get('enables')!=[] or form.get('tendencies')))
            or not form.get('scope',{}).get('locations') or experience.get('location') not in form['scope']['locations']
            or experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True
            or (experience.get('felt_enactment') or {}).get('attempted_operation')!=experience.get('own_action')):return None
    b=candidate.get('formation_basis')
    if (not isinstance(b,dict) or set(b)!={'experience_ref','cue_refs','prior_episode_refs','source_form_refs',
            'retain_named_prior_episode_witnesses','retain_current_receipt_witness'}
            or b.get('experience_ref')!=experience.get('ref') or not b.get('prior_episode_refs')
            or not b.get('cue_refs') or b.get('retain_named_prior_episode_witnesses') is not True
            or b.get('retain_current_receipt_witness') is not True):return None
    hits=[row for row in issued if isinstance(row,dict)
          and CONTEXTUAL_MEANING_OPERATIONS.get(row.get('source_family'))==experience.get('own_action')
          and row.get('formation_basis')==b]
    if len(hits)!=1:return None
    particular={}
    if shortfall and form.get('object') is not None:
        ref=hits[0].get('particular_settlement_ref')
        if type(ref) is not str or not ref or form['object']!=ref:return None
        particular={'particular_settlement_ref':ref}
    return {'source_family':hits[0]['source_family'],'actor':actor['id'],'event':event_ref,
            'operation':experience['own_action'],'formation_basis':copy(b),**particular,
            'no_new_means_or_motive':True}


def contextual_meaning_standing(owner,form,formation):
    """Local meaning is recruited as a form, not a grant of means."""
    row=formation.get('contextual_meaning_source')
    if row is None:return True
    if not isinstance(row,dict) or not isinstance(row.get('formation_basis'),dict):return False
    b=row['formation_basis'];aid=_get(owner,'id',_get(owner,'actor'))
    from .standing_earned import SHORTFALL_FAMILY,SUPPLEMENT,REVIEW,qualified_shortfall_form
    shortfall=row.get('source_family')==SHORTFALL_FAMILY
    scope=form.get('scope',{});locations=scope.get('locations',[]) if type(scope) is dict else []
    local=locations[0] if type(locations) is list and len(locations)==1 else None
    if (row.get('actor')!=aid or row.get('event')!=formation.get('event')
            or CONTEXTUAL_MEANING_OPERATIONS.get(row.get('source_family'))!=row.get('operation')
            or row.get('no_new_means_or_motive') is not True
            or (not qualified_shortfall_form(form,b,local)
                or formation.get('qualified_operations')!=[SUPPLEMENT] if shortfall
                else form.get('kind')!='MEDIATOR' or form.get('enables')!=[] or form.get('tendencies') or formation.get('qualified_operations')!=[])
            or formation.get('activity_refs') or formation.get('new_undertaking_ref')
            or formation.get('retained_prior_episode_dependency') is not True
            or formation.get('retained_current_receipt_dependency') is not True
            or b.get('retain_named_prior_episode_witnesses') is not True or b.get('retain_current_receipt_witness') is not True
            or b.get('experience_ref')!=formation.get('experience_ref')
            or b.get('cue_refs')!=[q['ref'] for q in formation.get('received_signs',[])]
            or b.get('prior_episode_refs')!=[q['ref'] for q in formation.get('prior_episodes',[])]
            or b.get('source_form_refs')!=formation.get('source_form_refs')):return False
    eps=[e for e in _get(owner,'lived_genesis_episodes',[]) if e.get('event_ref')==row['event']
         and e.get('experience_ref')==formation['experience_ref'] and e.get('actor')==aid]
    if len(eps)!=1:return False
    e=eps[0]
    if shortfall:
        prior=[next((ep for ep in _get(owner,'lived_genesis_episodes',[]) if ep.get('id')==ref),{}) for ref in b['prior_episode_refs']]
        if ([ep.get('actor_felt_attempt') for ep in prior]!=[REVIEW,SUPPLEMENT]
                or any(ep.get('location')!=e.get('location') for ep in prior)
                or form.get('scope')!={'locations':[e.get('location')]}):return False
        ref=row.get('particular_settlement_ref')
        if ref is not None:
            paths=[p for p in _get(owner,'evidence_paths',[]) if p.get('event')==prior[1].get('event_ref')
                and p.get('experience_ref')==prior[1].get('experience_ref')]
            if (type(ref) is not str or not ref or form.get('object')!=ref or len(paths)!=1
                    or paths[0].get('selected_shortfall_response_analytic_only',{}).get('earned_cash_basis',{}).get('settlement_ref')!=ref):return False
    return (e.get('actor_felt_attempt')==row['operation'] and e.get('unfinished_own_activity') is False
        and performed_episode({'id':aid,'evidence_paths':_get(owner,'evidence_paths',[]),
                              'participation_history':_get(owner,'participation_history',[])},e))


def qualify_formation(actor, experience, event_ref, candidate, form,*,issued_aggregate_practice_sources=(),issued_exercised_coregulation_sources=(),issued_vocal_livelihood_sources=(),issued_vocal_reproduction_sources=(),issued_material_cultural_reconstitutions=(),issued_statement_method_uses=(),issued_contextual_meanings=(),issued_recurrent_formations=(),issued_symbolic_recognitions=(),issued_symbolic_participations=(),world=None):
    """Return exact derived basis and explicitly proposed native source links."""
    basis = candidate.get('formation_basis')
    required={'experience_ref','cue_refs','prior_episode_refs','source_form_refs'}
    require(type(basis) is dict and required<=set(basis)<=required|{'exercised_form_source_refs','changed_encounter_basis_ref','exercised_affect_source_ref','exercised_coregulation_source_ref','exercised_cultural_inquiry_source_ref','exercised_private_integration_source_ref','vocal_livelihood_source_ref','vocal_livelihood_recruitment_mode','vocal_reproduction_source_ref','material_cultural_reconstitution_ref','retain_named_prior_episode_witnesses','retain_current_receipt_witness','private_comparison_ref','nondeclarative_representation_ref','aggregate_practice_basis_ref','aggregate_recruitment_mode','coenactment_formation_basis_ref','exercised_material_concern_ref','compared_affect_object_refs','compared_formed_exercise_ref','exercised_formation_use_refs','recurrent_configuration_basis_ref','recurrent_recruitment_mode','symbolic_recognition_basis_ref','symbolic_participation_basis_ref','exact_exercised_world_occurrence_refs','exact_receiving_world_occurrence_ref','exact_intervening_other_activity_ref','exact_intervening_block_ref','exact_intervening_partial_ref'},
            'BASIS_REQUIRED')
    require(basis['experience_ref'] == experience.get('ref') and
            experience.get('actor') == actor['id'], 'FOREIGN_EXPERIENCE')
    cue_refs = refs(basis['cue_refs'])
    prior_refs = refs(basis['prior_episode_refs'])
    retain_prior='retain_named_prior_episode_witnesses' in basis
    require(not retain_prior or (basis['retain_named_prior_episode_witnesses'] is True and bool(prior_refs)),
            'EXPLICIT_PRIOR_DEPENDENCY_REQUIRES_NAMED_EPISODES')
    retain_current='retain_current_receipt_witness' in basis
    require(not retain_current or (basis['retain_current_receipt_witness'] is True and bool(cue_refs)),
            'EXPLICIT_CURRENT_DEPENDENCY_REQUIRES_RECEIVED_SIGNS')
    source_refs = refs(basis['source_form_refs'])
    exercised_refs=refs(basis.get('exercised_form_source_refs',[]))
    require(set(exercised_refs)<=set(source_refs),'UNNAMED_EXERCISED_FORM_SOURCE')
    exact_uses=None
    if 'exercised_formation_use_refs' in basis:
        selected_uses=refs(basis['exercised_formation_use_refs'])
        require(bool(exercised_refs) and len(selected_uses)==len(exercised_refs) and bool(prior_refs),
                'EXACT_EXERCISED_FORMATION_USE_REFS')
        exact_uses=dict(zip(exercised_refs,selected_uses))
        # The selected actual circumstances, including the personally
        # received path and independent settlement, remain constitutive.
        retain_prior=True
    exact_world=any(k in basis for k in ('exact_exercised_world_occurrence_refs','exact_receiving_world_occurrence_ref','exact_intervening_other_activity_ref','exact_intervening_block_ref','exact_intervening_partial_ref'))
    if exact_world:
        require(set(basis)-{'exact_intervening_other_activity_ref','exact_intervening_block_ref','exact_intervening_partial_ref','exercised_material_concern_ref', *[k for k,_ in _EXACT_OWNER_POWER_FIELDS]}==required|{'exercised_form_source_refs','exercised_formation_use_refs',
                'exact_exercised_world_occurrence_refs','exact_receiving_world_occurrence_ref',
                'retain_named_prior_episode_witnesses','retain_current_receipt_witness'}
                and exact_uses is not None and bool(exact_uses)
                and (set(source_refs)==set(exercised_refs) or 'exercised_coregulation_source_ref' in basis)
                and retain_prior and retain_current,'EXACT_COMPOSITION_BASIS')
    cues = {c['id']: c for c in experience.get('perceived_cues', [])
            if type(c) is dict and type(c.get('id')) is str}
    private=None
    if 'nondeclarative_representation_ref' in basis:
        require('private_comparison_ref' not in basis and type(basis['nondeclarative_representation_ref']) is str, 'NONDECLARATIVE_RECONSTITUTION_REF_TYPE')
        private=_nondeclarative_reconstitution_witness(actor,actor['id'],basis['nondeclarative_representation_ref'],event_ref,experience['ref'])
        require(private is not None and private['location']==experience['location'],'NONDECLARATIVE_RECONSTITUTION_SOURCE')
        require(not cue_refs and not prior_refs and set(source_refs)<=set(private['source_forms']), 'NONDECLARATIVE_RECONSTITUTION_UNREPRESENTED_SOURCE')
    if 'private_comparison_ref' in basis:
        require(type(basis['private_comparison_ref']) is str,'PRIVATE_COMPARISON_REF_TYPE')
        private=_private_comparison_witness(actor,actor['id'],basis['private_comparison_ref'],event_ref,experience['ref'])
        require(private is not None and private['location']==experience['location'],'PRIVATE_COMPARISON_FORMATION_SOURCE')
    compared_affects=None
    if 'compared_affect_object_refs' in basis:
        compared_affects=_compared_affect_reconstitution_sources(actor,private)
        require(compared_affects is not None and basis['compared_affect_object_refs']==[q['form_ref'] for q in compared_affects]
                and set(source_refs)==set(basis['compared_affect_object_refs']) and not cue_refs and not prior_refs
                and not exercised_refs
                and any(q['location']==experience['location'] for row in compared_affects for q in row['received_scope']['contexts']),
                'COMPARED_AFFECT_OBJECT_SOURCE')
    require((bool(cue_refs) or private is not None) and set(cue_refs) <= cues.keys(), 'UNRECEIVED_SIGN')
    selected = [cues[k] for k in cue_refs]
    require(private is not None or any(c.get('kind') not in ('coactor_present', 'material_object_present',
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
    if private and private['kind']=='NONDECLARATIVE_REPRESENTATION':available_terms.update(private['source_terms'])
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
    raw_links=candidate.get('source_links',[])
    directed_targets={l.get('source_form_ref') for l in raw_links if type(l) is dict and l.get('direction')=='FROM_NEW_FORM' and type(l.get('source_form_ref')) is str} if isinstance(raw_links,list) else set()
    require(set(source_refs) <= source_forms.keys(), 'UNKNOWN_SOURCE_FORM')
    symbolic_participation=None
    if 'symbolic_participation_basis_ref' in basis:
        from .slow_recurrence import requalify_issued_symbolic_participation
        symbolic_participation=requalify_issued_symbolic_participation(actor,experience,event_ref,
                            issued_symbolic_participations,basis['symbolic_participation_basis_ref'])
        require(symbolic_participation is not None,
                'UNISSUED_SYMBOLIC_PARTICIPATION')
        require(set(basis)==required|{'symbolic_participation_basis_ref','retain_named_prior_episode_witnesses','retain_current_receipt_witness'}
                and retain_prior and retain_current and set(candidate)=={'kind','form','formation_basis'}
                and candidate['kind']=='ADD_FORM'
                and source_refs==[symbolic_participation['mediator_ref'],symbolic_participation['target_ref']]
                and prior_refs==[symbolic_participation['source_episode_ref']]
                and cue_refs==symbolic_participation['current_sign_refs'],
                'SYMBOLIC_PARTICIPATION_EXACT_SOURCE_BASIS')
    compared_pair=None
    if 'compared_formed_exercise_ref' in basis:
        require(set(basis)<=required|{'private_comparison_ref','compared_formed_exercise_ref','retain_named_prior_episode_witnesses'}
                and private is not None and len(source_refs)==1 and len(prior_refs)==2 and not cue_refs,
                'COMPARED_FORM_EXERCISE_SOURCE_SHAPE')
        compared_pair=_compared_formed_exercise_pair(actor,source_forms[source_refs[0]],private,
            {'event':event_ref,'experience_ref':experience['ref'],
             'prior_episodes':[{'ref':e['id'],'event':e['event_ref'],'experience_ref':e['experience_ref']} for e in prior]})
        require(compared_pair is not None and compared_pair['id']==basis['compared_formed_exercise_ref'],
                'UNQUALIFIED_COMPARED_FORM_EXERCISES')
    method_uses=[];formation_uses=[]
    for fid in source_refs:
        f = source_forms[fid]
        from .bounded_adult_history import adult_basis_available
        require(adult_basis_available(actor,f.get('adult_historical_basis')),
                'SEVERED_ADULT_HISTORICAL_FORM')
        require(historical_form_standing(actor,f),'SEVERED_HISTORICAL_FORM_SOURCE')
        form_use=None
        if fid in exercised_refs:
            receiving_episode=_receiving_exercise(actor,event_ref,experience['ref'])
            uses=_formation_ingredients(actor,f,experience['location'],experience['clock'],prior_refs,
                cross=receiving_episode is not None,
                receiving_operation=receiving_episode.get('actor_felt_attempt') if receiving_episode else None,
                receiving_event=event_ref if receiving_episode else None)
            form_use=_select_formation_use(uses,exact_uses[fid] if exact_uses is not None else None)
            require(form_use is not None,'UNEXERCISED_FORMATION_SOURCE')
            formation_uses.append(form_use)
        method_use=None
        if f.get('routine_reorganization_basis'):
            # Explicitly recruiting a historically learned method as a source
            # for another organization needs its *actual* earlier exercise,
            # not just the method's words or a matching sign.
            from .historical_routine_reorganization import exercised_method_source_rows
            uses=exercised_method_source_rows(actor,f,experience['location'],experience['clock'],prior_refs)
            require(bool(uses),'UNEXERCISED_REGULATORY_METHOD_SOURCE')
            method_use=uses[0]
            from .historical_routine_reorganization import _statement_dependencies
            if _statement_dependencies(actor,f['routine_reorganization_basis']):
                require(any(q.get('method_ref')==fid and q.get('prior_episode_ref')==method_use['episode_ref'] and q.get('world_backed_statement_origin') is True for q in issued_statement_method_uses),'UNISSUED_STATEMENT_METHOD_EXERCISE')
            method_uses.append(method_use)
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
        reconstitutive_source=(fid in directed_targets and (f.get('historical_formation') or {}).get('reconstitutive_current_witness',{}).get('kind') in ('RECEIVED_OTHER_SIGN','LIVED_EPISODE','PRIVATE_COMPARISON','NONDECLARATIVE_REPRESENTATION'))
        adult_reconstitutive_source=(fid in directed_targets and _adult_reconstitution_target_witness(actor,f,
            {'event':event_ref,'experience_ref':experience['ref'],'prior_episodes':[{'ref':e['id'],'event':e['event_ref'],'experience_ref':e['experience_ref']} for e in prior]}) is not None)
        require(f.get('actor', actor['id']) == actor['id'] and origins and
                event_ref not in origins and
                (origins & previous_events or (private and private['kind']=='NONDECLARATIVE_REPRESENTATION' and fid in private['source_forms']) or (compared_affects is not None and fid in basis['compared_affect_object_refs']) or compared_pair is not None or reconstitutive_source or adult_reconstitutive_source or pre_event_adult_link or method_use is not None or form_use is not None or symbolic_participation is not None or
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
    links = candidate.get('source_links', [])
    require(type(links) is list and len(links) <= 8 and all(type(l) is dict and
            (set(l) == {'source_form_ref','relation'} or
             (set(l) in ({'source_form_ref','relation','direction'},{'source_form_ref','relation','direction','contexts'}) and
              l['direction']=='FROM_NEW_FORM' and type(l.get('relation')) is str and l.get('relation') in RECONSTITUTIVE_RELATIONS))
            and type(l['source_form_ref']) is str and type(l['relation']) is str
            and l['source_form_ref'] in source_refs and l['relation'] in RELATIONS for l in links),
            'UNQUALIFIED_SOURCE_LINK')
    directed=[l for l in links if l.get('direction')=='FROM_NEW_FORM']
    if compared_affects is not None:
        require(bool(directed) and len(directed)==len(links)
                and len({l['source_form_ref'] for l in directed})==len(directed)
                and not effects and not candidate.get('new_undertaking') and not candidate.get('activity_refs')
                and scope=={'locations':[experience['location']]},
                'COMPARED_AFFECT_OBJECT_LOCAL_RECONSTITUTION_ONLY')
    if compared_pair is not None:
        require(len(directed)==len(links)==1 and directed[0]['source_form_ref']==source_refs[0]
                and not effects and not form.get('tendencies') and not candidate.get('new_undertaking')
                and not candidate.get('activity_refs') and scope=={'locations':[experience['location']]},
                'COMPARED_FORM_EXERCISE_LOCAL_RECONSTITUTION_ONLY')
    local_targets=any('contexts' in l for l in directed)
    if local_targets:
        require(private is None and len(directed)>=2 and all(
            type(l.get('contexts')) is list and len(l['contexts'])==1
            and type(l['contexts'][0]) is str and l['contexts'][0] in scope.get('locations',[])
            for l in directed) and len({l['contexts'][0] for l in directed})>=2
            and {l['contexts'][0] for l in directed}==set(scope.get('locations',[])),
            'RECONSTITUTION_TARGET_LOCAL_SCOPE')
    # A new form can act on earlier organization rather than provide a new
    # means. Anchor each target to an actual cited originating episode. Do
    # not grant current access to its content, transfer a skill or certify
    # the constructed interpretation as a worldly fact.
    if private is not None:
        # A comparison changes psychological relations, not operational or
        # institutional authority. Its targets must actually participate
        # in at least one of the two personally compared historical origins.
        require(bool(directed) and not effects and not candidate.get('new_undertaking')
                and not candidate.get('activity_refs') and scope.get('locations')==[experience['location']],
                'PRIVATE_COMPARISON_RECONSTITUTION_ONLY')
        # Exact target membership is checked against the derived target
        # witnesses below, including distinct bounded-adult actual use.
    if directed:
        require(len({(l['source_form_ref'],l['relation']) for l in directed})==len(directed),
                'DUPLICATE_RECONSTITUTIVE_RELATION')
        require(scope.get('locations') and experience['location'] in scope['locations'],
                'RECONSTITUTION_REQUIRES_LIVED_LOCAL_SCOPE')
        require(form.get('access','tacit') in ('tacit','articulated','controlled'),
                'RECONSTITUTION_ACCESS')
        require(form.get('lifecycle','ACTIVE')=='ACTIVE','RECONSTITUTION_INACTIVE_GENESIS')
        retain_prior=bool(prior)
    contextual_meaning=None
    from .standing_earned import SUPPLEMENT,SHORTFALL_FAMILY
    if SUPPLEMENT in effects:
        contextual_meaning=issued_contextual_meaning(actor,experience,event_ref,candidate,form,issued_contextual_meanings)
        require(contextual_meaning is not None and contextual_meaning['source_family']==SHORTFALL_FAMILY,
                'UNISSUED_EXERCISED_SHORTFALL_MEANING')
    elif not effects and not directed:
        contextual_meaning=issued_contextual_meaning(actor,experience,event_ref,candidate,form,issued_contextual_meanings)
    require((effects or directed or contextual_meaning) and effects <= operations, 'UNQUALIFIED_OPERATIVE_MEANS')
    if exact_world:
        ep=_receiving_exercise(actor,event_ref,experience['ref'])
        require(ep is not None and effects=={experience['own_action']} and scope=={'locations':[experience['location']]}
                and triggers<=set().union(*(terms(c) for c in selected)) and symbolic is None
                and all({t.casefold() for t in tnd.get('cue_terms',[])}<=set().union(*(terms(c) for c in selected)) for tnd in form.get('tendencies',[]))
                and (not (candidate.get('new_undertaking') or candidate.get('activity_refs')) or bool(ep.get('selected_project_refs')))
                and set(candidate.get('activity_refs',[]))<=set(ep.get('selected_project_refs',[])), 'EXACT_COMPOSITION_LOCAL_MEANS')
    cross_setting=any(u['location']!=experience['location'] for u in formation_uses)
    free_uses=[u for u in formation_uses if u.get('use_kind')=='EXPLICIT_PROJECT_FREE_FORM_EXERCISE']
    project_free_use=bool(free_uses)
    if any(u['operation']=='CARRY_OBJECT' for u in free_uses):
        require(exact_world,'CIRCULATION_REQUIRES_EXACT_WORLD_COMPOSITION')
    if any('addressed_vocal_receipt' in u for u in free_uses):
        require(exact_world,'ADDRESSED_VOCAL_REQUIRES_EXACT_WORLD_COMPOSITION')
    if any(u['operation']==experience.get('own_action') for u in free_uses):
        require(exact_uses is not None,'REPEATED_FORMATION_REQUIRES_EXACT_PRIOR_USE')
        retain_prior=True
        retain_current=True
    if project_free_use:
        require(symbolic is None and 'new_undertaking' not in candidate
                and effects<={experience.get('own_action')}
                and scope.get('locations')==[experience['location']]
                and (scope.get('counterpart') is None or scope['counterpart'] in {c.get('source_actor') for c in selected})
                and triggers<=set().union(*(terms(c) for c in selected))
                and all({t.casefold() for t in tnd.get('cue_terms',[])}<=set().union(*(terms(c) for c in selected)) for tnd in form.get('tendencies',[])),
                'PROJECT_FREE_FORMATION_RECEIVING_MEANS')
    if cross_setting:
        # The earlier exercise supplies significance, not the local means,
        # target, cues, access or activity. A distinct local exercise may
        # constitute a new purpose even when the old operation is unavailable.
        local_ops={experience['own_action']}
        if symbolic is not None:local_ops.add(symbolic['operation'])
        require(effects<=local_ops,'CROSS_SETTING_UNEXERCISED_RECEIVING_MEANS')
        require(scope.get('locations')==[experience['location']] and
                (scope.get('counterpart') is None or scope['counterpart'] in {c.get('source_actor') for c in selected}),
                'CROSS_SETTING_RECEIVING_SCOPE')
        require(triggers<=set().union(*(terms(c) for c in selected)), 'CROSS_SETTING_UNRECEIVED_RECRUITMENT_TERMS')
        require(all({t.casefold() for t in tnd.get('cue_terms',[])}<=set().union(*(terms(c) for c in selected))
                    for tnd in form.get('tendencies',[])), 'CROSS_SETTING_UNRECEIVED_TENDENCY_TERMS')
    activity_refs = refs(candidate.get('activity_refs', []), 8)
    # Reconstitute recruitment of an existing undertaken activity, not a new
    # object of duty attributed by the analyst. Reuse native FORM->ACTIVITY.
    selected_projects = set(current[0].get('selected_project_refs', [])) if experience.get('own_practical_selection') else set()
    for e in prior:
        selected_projects.update(e.get('selected_project_refs') or [])
    projects = {p['id']:p for p in actor.get('projects', [])}
    if cross_setting:
        require(set(activity_refs)<=set(current[0].get('selected_project_refs',[])), 'CROSS_SETTING_UNEXERCISED_RECEIVING_ACTIVITY')
        operations=local_ops
    if project_free_use:
        require(set(activity_refs)<=set(current[0].get('selected_project_refs',[])),'PROJECT_FREE_FORMATION_RECEIVING_ACTIVITY')
        operations={experience['own_action']}
    require(set(activity_refs) <= selected_projects & projects.keys(), 'UNEXERCISED_ACTIVITY')
    for pid in activity_refs:
        p = projects[pid]
        require(p.get('status','active') == 'active' and set(p.get('means', [])) <= operations
                and bool(set(p.get('means', [])) & effects), 'UNQUALIFIED_ACTIVITY_MEANS')
    changed=None
    if 'changed_encounter_basis_ref' in basis:
        for fid in exercised_refs:
            for b in _changed_encounter_rows(actor,source_forms[fid],experience['location'],experience['clock'],event_ref):
                if (b['id']==basis['changed_encounter_basis_ref'] and b['prior_use']['episode_ref'] in prior_refs
                        and b['later_receipt']['sign_ref'] in cue_refs and b['later_use']['project_ref'] in activity_refs
                        and any(l['source_form_ref']==fid and l['relation'] in ('REVALUES','CONTRADICTS') for l in links)):
                    require(changed is None,'AMBIGUOUS_CHANGED_ENCOUNTER');changed=b
        require(changed is not None,'UNQUALIFIED_CHANGED_ENCOUNTER')
    material_concern=None
    if 'exercised_material_concern_ref' in basis:
        allowed=required|{'exercised_material_concern_ref','retain_named_prior_episode_witnesses','retain_current_receipt_witness','exercised_form_source_refs','exercised_formation_use_refs'}
        if exact_world:allowed|={'exact_exercised_world_occurrence_refs','exact_receiving_world_occurrence_ref','exact_intervening_other_activity_ref','exact_intervening_block_ref','exact_intervening_partial_ref', *[k for k,_ in _EXACT_OWNER_POWER_FIELDS]}
        require(set(basis)<=allowed,'MATERIAL_CONCERN_MIXED_SPECIAL_BASIS')
        # An actual material concern and independently exercised acquired
        # forms may constitute one new organization. Mere citation of a
        # prior form is insufficient: each ingredient has its exact use.
        if source_refs:
            require((set(source_refs)==set(exercised_refs) or (exact_world and 'exercised_coregulation_source_ref' in basis)) and exact_uses is not None
                    and len(formation_uses)==len(exercised_refs), 'MATERIAL_CONCERN_REQUIRES_EXACT_FORM_EXERCISES')
            retain_prior=retain_current=True
        offered=_unique([q for q in possible_exercised_material_concern_sources(actor,experience,event_ref)
            if q['id']==basis['exercised_material_concern_ref'] and q['prior_episode_ref'] in prior_refs
            and set(q['current_sign_refs'])&set(cue_refs)])
        require(offered is not None,'UNQUALIFIED_EXERCISED_MATERIAL_CONCERN')
        material_concern=_unique([q for q in _material_concern_uses(actor,event_ref,experience['ref'])
            if q['id']==offered['id']])
        require(material_concern is not None,'UNQUALIFIED_EXERCISED_MATERIAL_CONCERN')
        if source_refs:
            ingredient_episodes=[material_concern['prior_episode_ref'],*[u['episode_ref'] for u in formation_uses]]
            require(len(set(ingredient_episodes))==len(ingredient_episodes), 'MATERIAL_CONCERN_DISTINCT_INGREDIENT_EXERCISES')
        require(effects=={material_concern['receiving_operation']} and scope=={'locations':[experience['location']]}
                and triggers<=set().union(*(terms(c) for c in selected))
                and all({t.casefold() for t in tnd.get('cue_terms',[])}<=set().union(*(terms(c) for c in selected))
                        for tnd in form.get('tendencies',[]))
                and private is None and symbolic is None and not links and not activity_refs
                and not candidate.get('new_undertaking'),'MATERIAL_CONCERN_RECEIVING_MEANS')
    affect_use=None
    if 'exercised_affect_source_ref' in basis:
        from .expectation_afterlife import possible_exercised_affect_sources
        affect_use=_unique([u for u in possible_exercised_affect_sources(actor,experience,event_ref)
                             if u['id']==basis['exercised_affect_source_ref'] and u['episode_ref'] in prior_refs])
        require(affect_use is not None,'UNQUALIFIED_EXERCISED_AFFECT_SOURCE')
        if affect_use.get('cross_setting_exercised_symbolic_affect'):
            port=affect_use['cross_setting_exercised_symbolic_affect']
            expected_scope={'locations':[experience['location']]}
            if port.get('receiving_counterpart') is not None:expected_scope['counterpart']=port['receiving_counterpart']
            require(port['receiving_sign_ref'] in cue_refs and effects=={port['receiving_operation']}
                    and scope==expected_scope
                    and (not new_undertaking or new_undertaking.get('addressed_party_ref')==port.get('receiving_counterpart'))
                    and not private and not symbolic and not activity_refs and not links and not source_refs
                    and triggers<=set().union(*(terms(c) for c in selected))
                    and all({t.casefold() for t in tnd.get('cue_terms',[])}<=set().union(*(terms(c) for c in selected)) for tnd in form.get('tendencies',[])),
                    'PORTABLE_EXERCISED_AFFECT_REQUIRES_LOCAL_RECEIVING_MEANS')
            retain_prior=True;retain_current=True
    coregulation_use=None
    if 'exercised_coregulation_source_ref' in basis:
        from .co_regulation_history import possible_exercised_coregulation_sources
        coregulation_use=_unique([u for u in possible_exercised_coregulation_sources(actor,experience,event_ref)
                         if u['id']==basis['exercised_coregulation_source_ref'] and u['episode_ref'] in prior_refs])
        require(coregulation_use is not None,'UNQUALIFIED_EXERCISED_COREGULATION_SOURCE')
        if coregulation_use.get('joined_particular_affect'):
            require(coregulation_use['joined_particular_affect']['form_ref'] in source_refs,
                    'UNNAMED_PARTICULAR_CARE_AFFECT_SOURCE')
        if coregulation_use.get('contrasted_particular_call_sources'):
            components=coregulation_use['contrasted_particular_call_sources']
            require({x['episode_ref'] for x in components}<=set(prior_refs)
                    and {x['joined_particular_affect']['form_ref'] for x in components}<=set(source_refs),
                    'UNNAMED_CONTRASTED_PARTICULAR_CALL_SOURCE')
        if coregulation_use.get('aggregate_origin_care_refs'):
            require(coregulation_use in issued_exercised_coregulation_sources,'UNISSUED_WORLD_BACKED_EXERCISED_CARE_SOURCE')
    cultural_use=None
    if 'exercised_cultural_inquiry_source_ref' in basis:
        from .cultural_mediation import possible_exercised_cultural_inquiry_sources
        cultural_use=_unique([u for u in possible_exercised_cultural_inquiry_sources(actor,experience,event_ref)
                             if u['id']==basis['exercised_cultural_inquiry_source_ref'] and u['episode_ref'] in prior_refs])
        require(cultural_use is not None,'UNQUALIFIED_EXERCISED_CULTURAL_INQUIRY_SOURCE')
    private_integration=None
    if 'exercised_private_integration_source_ref' in basis:
        private_integration=_unique([u for u in exercised_private_integration_sources(actor,event_ref,experience['ref'])
            if u['id']==basis['exercised_private_integration_source_ref']])
        require(private_integration is not None,'UNQUALIFIED_EXERCISED_PRIVATE_INTEGRATION')
        require(set(basis)<=required|{'exercised_private_integration_source_ref','retain_named_prior_episode_witnesses','retain_current_receipt_witness'},
                'PRIVATE_INTEGRATION_MIXED_SPECIAL_BASIS')
        require(private_integration['comparison_episode_ref'] in prior_refs
                and bool(set(private_integration['receiving']['own_sign_refs'])&set(cue_refs))
                and effects=={private_integration['receiving']['operation']}
                and scope=={'locations':[experience['location']]}
                and triggers<=set().union(*(terms(c) for c in selected))
                and all({t.casefold() for t in q.get('cue_terms',[])}<=set().union(*(terms(c) for c in selected)) for q in form.get('tendencies',[]))
                and private is None and symbolic is None and not new_undertaking
                and set(activity_refs)<=({private_integration['receiving']['project_receipt']['project_ref']} if private_integration['receiving'].get('project_receipt') else set())
                and not directed,
                'PRIVATE_INTEGRATION_REQUIRES_DISTINCT_LOCAL_RECEIVING_MEANS')
        retain_prior=True
        retain_current=True
    vocal_livelihood=None
    livelihood_mode=basis.get('vocal_livelihood_recruitment_mode')
    require('vocal_livelihood_recruitment_mode' not in basis or ('vocal_livelihood_source_ref' in basis and livelihood_mode in ('SITUATED_SIGN','INHABITED_LOCAL_CONTEXT')), 'UNQUALIFIED_VOCAL_LIVELIHOOD_RECRUITMENT_MODE')
    if 'vocal_livelihood_source_ref' in basis:
        from .historical_vocal_livelihood import possible_vocal_livelihood_sources
        vocal_livelihood=_unique([v for v in possible_vocal_livelihood_sources(actor,experience,event_ref)
            if v['id']==basis['vocal_livelihood_source_ref'] and v['vocal']['episode_ref'] in prior_refs
            and v['work']['sign_ref'] in cue_refs])
        require(vocal_livelihood is not None,'UNQUALIFIED_VOCAL_LIVELIHOOD_SOURCE')
        require(vocal_livelihood in issued_vocal_livelihood_sources,'UNISSUED_WORLD_BACKED_VOCAL_LIVELIHOOD_SOURCE')
        require(effects=={'WORK'} and form.get('enables')==['WORK'] and not form.get('tendencies')
                and scope=={'locations':[experience['location']]} and not activity_refs and not source_refs and not links
                and not symbolic and triggers<=set().union(*(terms(c) for c in selected)), 'VOCAL_LIVELIHOOD_RECEIVING_MEANS')
    vocal_reproduction=None
    if 'vocal_reproduction_source_ref' in basis:
        from .historical_vocal_livelihood import possible_vocal_reproduction_sources
        vocal_reproduction=_unique([v for v in possible_vocal_reproduction_sources(actor,experience,event_ref)
            if v['id']==basis['vocal_reproduction_source_ref'] and v['vocal']['own_sign_ref'] in cue_refs
            and {v[k]['episode_ref'] for k in ('work','purchase','meal')}<=set(prior_refs)
            and source_refs==[v['livelihood_form_ref']]])
        require(vocal_reproduction is not None,'UNQUALIFIED_VOCAL_REPRODUCTION_SOURCE')
        require(vocal_reproduction in issued_vocal_reproduction_sources,'UNISSUED_WORLD_BACKED_VOCAL_REPRODUCTION_SOURCE')
        require(effects=={'SING'} and form.get('enables')==['SING'] and not form.get('tendencies')
                and scope=={'locations':[experience['location']]} and not activity_refs and not links
                and not symbolic and not private and not vocal_livelihood
                and triggers<=set().union(*(terms(c) for c in selected)), 'VOCAL_REPRODUCTION_RECEIVING_MEANS')
    material_reconstitution=None
    if 'material_cultural_reconstitution_ref' in basis:
        from .historical_vocal_livelihood import possible_material_cultural_reconstitutions
        material_reconstitution=_unique([v for v in possible_material_cultural_reconstitutions(actor,experience,event_ref)
            if v['id']==basis['material_cultural_reconstitution_ref'] and v['current_sign_ref'] in cue_refs
            and set(v['prior_episode_refs'])<=set(prior_refs) and source_refs==[v['livelihood_form_ref']]])
        require(material_reconstitution is not None,'UNQUALIFIED_MATERIAL_CULTURAL_RECONSTITUTION')
        require(material_reconstitution in issued_material_cultural_reconstitutions,'UNISSUED_WORLD_BACKED_MATERIAL_CULTURAL_RECONSTITUTION')
        require(form.get('kind') in ('TENSION','RELATIONAL_INVESTMENT') and not effects and not private and not symbolic
                and not vocal_livelihood and not vocal_reproduction and not activity_refs and not new_undertaking
                and len(directed)==len(links)==1 and directed[0]['source_form_ref']==material_reconstitution['livelihood_form_ref']
                and scope=={'locations':[experience['location']]} and triggers<=set().union(*(terms(c) for c in selected)),
                'MATERIAL_CULTURAL_RECONSTITUTION_REQUIRES_DIRECTED_LOCAL_VALUE_RELATION')
    aggregate=None
    recruitment_mode=basis.get('aggregate_recruitment_mode')
    require('aggregate_recruitment_mode' not in basis or (
        'aggregate_practice_basis_ref' in basis and recruitment_mode in ('SITUATED_SIGN','INHABITED_LOCAL_CONTEXT')),
        'UNQUALIFIED_AGGREGATE_RECRUITMENT_MODE')
    if 'aggregate_practice_basis_ref' in basis:
        aggregate=_unique([r for r in possible_aggregate_practice_formations(actor,experience,event_ref)
            if r['id']==basis['aggregate_practice_basis_ref']])
        require(aggregate is not None,'UNQUALIFIED_AGGREGATE_PRACTICE_SOURCE')
        require(aggregate in issued_aggregate_practice_sources,'UNISSUED_WORLD_BACKED_AGGREGATE_PRACTICE_SOURCE')
        require(aggregate['prior_episode_ref'] in prior_refs and aggregate['current_sign_ref'] in cue_refs
                and scope.get('locations')==[experience['location']]
                and triggers<=set().union(*(terms(c) for c in selected))
                and effects=={aggregate['receiving_operation']} and private is None,
                'AGGREGATE_FORMATION_REQUIRES_ACTUAL_LOCAL_RECEIVING_MEANS')
        if aggregate.get('plural_interval_scope') is not None:
            require(scope=={'locations':[experience['location']]},
                    'PLURAL_AGGREGATE_REQUIRES_PARTICULAR_COMPANY_SCOPE')
    coenactment=None
    if 'coenactment_formation_basis_ref' in basis:
        coenactment=_unique([r for r in possible_coenactment_formations(actor,experience,event_ref)
            if r['id']==basis['coenactment_formation_basis_ref']])
        require(coenactment is not None,'UNQUALIFIED_COENACTMENT_FORMATION_SOURCE')
        require(coenactment['prior_episode_ref'] in prior_refs and coenactment['current_sign_ref'] in cue_refs
                and scope.get('locations')==[experience['location']] and not scope.get('counterpart')
                and triggers<=set().union(*(terms(c) for c in selected))
                and effects=={coenactment['receiving_operation']} and private is None and aggregate is None
                and not links and not candidate.get('new_undertaking') and not candidate.get('activity_refs'),
                'COENACTMENT_FORMATION_REQUIRES_NEW_LOCAL_RECEIVING_MEANS')
    recurrence=None;recurrent_context=None
    require('recurrent_recruitment_mode' not in basis or 'recurrent_configuration_basis_ref' in basis,
            'RECURRENT_RECRUITMENT_REQUIRES_NATIVE_SOURCE')
    if 'recurrent_configuration_basis_ref' in basis:
        from .slow_recurrence import requalify_issued_recurrent_formation,recurrent_inhabited_context,RECURRENT_INHABITED_MODE
        recurrence=requalify_issued_recurrent_formation(actor,experience,event_ref,basis['recurrent_configuration_basis_ref'],issued_recurrent_formations)
        require(recurrence is not None,'UNQUALIFIED_RECURRENT_CONFIGURATION_SOURCE')
        require(set(basis)==required|{'recurrent_configuration_basis_ref'}|({'recurrent_recruitment_mode'} if 'recurrent_recruitment_mode' in basis else set())
                and set(candidate)=={'kind','form','formation_basis'} and candidate['kind']=='ADD_FORM'
                and prior_refs==recurrence['prior_episode_refs']
                and cue_refs==[recurrence['current_sign_ref']]
                and not source_refs and not links and not activity_refs and not new_undertaking
                and private is None and symbolic is None
                and form.get('kind')=='TENSION' and bool(form.get('tendencies'))
                and scope=={'locations':[recurrence['location']]}
                and effects=={recurrence['receiving_operation']}
                and triggers<=set().union(*(terms(c) for c in selected))
                and all({t.casefold() for t in tnd.get('cue_terms',[])}<=set().union(*(terms(c) for c in selected))
                        for tnd in form.get('tendencies',[])),
                'RECURRENT_CONFIGURATION_REQUIRES_LOCAL_RECEIVED_MEANING')
        if recurrence.get('configuration_kind')=='EXACT_OPERATIVE_DIRECT_CURRENT_RECURRENCE':
            require(set(form.get('enables',[]))=={recurrence['receiving_operation']},
                    'DIRECT_RECURRENT_CONFIGURATION_NO_NEW_MEANS')
            retain_prior=retain_current=True
        if 'recurrent_recruitment_mode' in basis:
            require(basis['recurrent_recruitment_mode']==RECURRENT_INHABITED_MODE,
                    'UNQUALIFIED_RECURRENT_RECRUITMENT_MODE')
            recurrent_context=recurrent_inhabited_context(actor,recurrence)
            require(recurrent_context is not None,'UNQUALIFIED_RECURRENT_COMPANY_FIELD')
            retain_prior=retain_current=True
    if symbolic_participation is not None:
        from .slow_recurrence import symbolic_participation_scope
        require(private is None and symbolic is None and not links and not activity_refs and not new_undertaking
                and form.get('kind')=='TENSION' and bool(form.get('tendencies'))
                and scope==symbolic_participation_scope(symbolic_participation)
                and (not symbolic_participation.get('receiving_care') or form.get('enables')==[])
                and effects=={symbolic_participation['receiving_operation']}
                and triggers<=set().union(*(terms(c) for c in selected))
                and all({t.casefold() for t in tnd.get('cue_terms',[])}<=set().union(*(terms(c) for c in selected))
                        for tnd in form.get('tendencies',[])),
                'SYMBOLIC_PARTICIPATION_REQUIRES_ACTUAL_RECEIVING_MEANS')
    recognition=None
    if 'symbolic_recognition_basis_ref' in basis:
        from .slow_recurrence import requalify_issued_symbolic_recognition
        recognition=requalify_issued_symbolic_recognition(actor,experience,event_ref,
                            issued_symbolic_recognitions,basis['symbolic_recognition_basis_ref'],source_refs)
        require(recognition is not None,
                'UNISSUED_SYMBOLIC_RECOGNITION')
        targets={q['form_ref']:q for q in recognition['targets']}
        require(set(basis)==required|{'symbolic_recognition_basis_ref','retain_current_receipt_witness'}
                and basis.get('retain_current_receipt_witness') is True
                and set(candidate)=={'kind','form','formation_basis','source_links'} and candidate['kind']=='ADD_FORM'
                and bool(source_refs) and set(source_refs)<=targets.keys()
                and prior_refs==list(dict.fromkeys(targets[ref]['origin_episode_ref'] for ref in source_refs))
                and cue_refs==[recognition['current_sign_ref']]
                and len(directed)==len(links)==len(source_refs)
                and {q['source_form_ref'] for q in directed}==set(source_refs)
                and not any('contexts' in q for q in directed)
                and private is None and symbolic is None and not effects and not activity_refs
                and form.get('kind')=='MEDIATOR' and form.get('enables')==[] and not form.get('tendencies')
                and scope=={'locations':[recognition['location']]} and form.get('cues')==['speech']
                and form.get('access')=='articulated',
                'SYMBOLIC_RECOGNITION_REQUIRES_PARTICULAR_HISTORICAL_RECONSTITUTION')
    receipt = {'actor':actor['id'], 'event':event_ref, 'experience_ref':experience['ref'],
        'received_signs':[{'ref':c['id'],'kind':c.get('kind'),'tags':copy(c.get('tags', [])),
                           'source_actor':c.get('source_actor')} for c in selected],
        'prior_episodes':[{'ref':e['id'],'event':e['event_ref'],'experience_ref':e['experience_ref']} for e in prior],
        'source_form_refs':copy(source_refs),'activity_refs':copy(activity_refs),
        **({'aggregate_practice_basis':copy(aggregate)} if aggregate else {}),
        **({'coenactment_formation_basis':copy(coenactment)} if coenactment else {}),
        **({'recurrent_configuration_basis':copy(recurrence)} if recurrence else {}),
        **({'recurrent_recruitment_context':copy(recurrent_context)} if recurrent_context else {}),
        **({'symbolic_recognition_basis':copy(recognition)} if recognition else {}),
        **({'symbolic_participation_basis':copy(symbolic_participation)} if symbolic_participation else {}),
        **({'aggregate_recruitment_mode':recruitment_mode} if recruitment_mode is not None else {}),
        **({'regulatory_method_uses':copy(method_uses)} if method_uses else {}),
        **({'exercised_form_source_refs':copy(exercised_refs),'exercised_formation_uses':copy(formation_uses)} if exercised_refs else {}),
        **({'selected_exercised_formation_use_refs':copy(exact_uses)} if exact_uses is not None else {}),
        **({'changed_encounter_basis_ref':changed['id'],'changed_encounter_basis':copy(changed)} if changed is not None else {}),
        **({'exercised_material_concern_ref':material_concern['id'],'exercised_material_concern_use':copy(material_concern)} if material_concern else {}),
        **({'exercised_affect_source_ref':affect_use['id'],'exercised_affect_use':copy(affect_use)} if affect_use else {}),
        **({'exercised_coregulation_source_ref':coregulation_use['id'],'exercised_coregulation_use':copy(coregulation_use)} if coregulation_use else {}),
        **({'exercised_cultural_inquiry_source_ref':cultural_use['id'],'exercised_cultural_inquiry_use':copy(cultural_use)} if cultural_use else {}),
        **({'exercised_private_integration_source_ref':private_integration['id'],'exercised_private_integration_use':copy(private_integration)} if private_integration else {}),
        **({'vocal_livelihood_source_ref':vocal_livelihood['id'],'vocal_livelihood_basis':copy(vocal_livelihood),**({'vocal_livelihood_recruitment_mode':livelihood_mode} if livelihood_mode is not None else {})} if vocal_livelihood else {}),
        **({'vocal_reproduction_source_ref':vocal_reproduction['id'],'vocal_reproduction_basis':copy(vocal_reproduction)} if vocal_reproduction else {}),
        **({'material_cultural_reconstitution_ref':material_reconstitution['id'],'material_cultural_reconstitution_basis':copy(material_reconstitution)} if material_reconstitution else {}),
        **({'contextual_meaning_source':copy(contextual_meaning)} if contextual_meaning else {}),
        'qualified_operations':sorted(effects),
        **({'symbolic_means_basis':copy(symbolic)} if symbolic is not None else {}),
        'grade':GRADE,'meaning_is_fallible_analytic_hypothesis':True}
    if exact_world:
        if 'exact_intervening_other_activity_ref' in basis:
            require(isinstance(basis['exact_intervening_other_activity_ref'],str) and basis['exact_intervening_other_activity_ref'],
                    'EXACT_INTERVENING_OTHER_REF')
            receipt['exact_intervening_other_activity_ref']=basis['exact_intervening_other_activity_ref']
        if 'exact_intervening_block_ref' in basis:
            require(isinstance(basis['exact_intervening_block_ref'],str) and basis['exact_intervening_block_ref'],'EXACT_INTERVENING_BLOCK_REF')
            receipt['exact_intervening_block_ref']=basis['exact_intervening_block_ref']
        if 'exact_intervening_partial_ref' in basis:
            require(isinstance(basis['exact_intervening_partial_ref'],str) and basis['exact_intervening_partial_ref'],'EXACT_INTERVENING_PARTIAL_REF')
            receipt['exact_intervening_partial_ref']=basis['exact_intervening_partial_ref']
        actual=_exact_world_composition(world,actor,receipt)
        issued=world_qualified_exercised_formation_sources(world,actor,experience,event_ref) if world is not None else []
        require(all(any(q.get('source_form_ref')==fid and q.get('actual_use_ref')==ref
                and q.get('actual_use_occurrence_ref')==basis['exact_exercised_world_occurrence_refs'].get(fid)
                and q.get('actual_receiving_occurrence_ref')==basis['exact_receiving_world_occurrence_ref'] for q in issued)
                for fid,ref in exact_uses.items()) if isinstance(basis['exact_exercised_world_occurrence_refs'],dict) else False,
                'EXACT_COMPOSITION_WORLD_OCCURRENCES')
        require(actual is not None and basis['exact_exercised_world_occurrence_refs']=={k:v['id'] for k,v in actual['sources'].items()}
                and basis['exact_receiving_world_occurrence_ref']==actual['receiving']['id']
                and actual['receiving']['own_sign_ref'] in cue_refs,'EXACT_COMPOSITION_WORLD_OCCURRENCES')
        if 'exact_intervening_other_activity_ref' in basis:
            require(all(any(q.get('source_form_ref')==fid and q.get('actual_use_ref')==ref and any(
                x.get('id')==basis['exact_intervening_other_activity_ref'] for x in q.get('available_intervening_other_activities',[])) for q in issued)
                for fid,ref in exact_uses.items()),'EXACT_INTERVENING_OTHER_NOT_ISSUED')
        if 'exact_intervening_block_ref' in basis:
            require(all(any(q.get('source_form_ref')==fid and q.get('actual_use_ref')==ref and any(
                x.get('id')==basis['exact_intervening_block_ref'] for x in q.get('available_intervening_blocks',[])) for q in issued)
                for fid,ref in exact_uses.items()),'EXACT_INTERVENING_BLOCK_NOT_ISSUED')
        if 'exact_intervening_partial_ref' in basis:
            require(any(any(q.get('source_form_ref')==fid and q.get('actual_use_ref')==ref and any(
                x.get('id')==basis['exact_intervening_partial_ref'] for x in q.get('available_intervening_partials',[])) for q in issued)
                for fid,ref in exact_uses.items()),'EXACT_INTERVENING_PARTIAL_NOT_ISSUED')
        require(_exact_composition_prior_accounted(receipt,actual),'EXACT_COMPOSITION_PRIOR_ACCOUNTING')
        receipt['exact_composition_world_receipts']=actual
        receipt['exact_composition_world_receipts_required']=True
        if 'ordinary_object_occurrence' in actual['receiving']:receipt['ordinary_receiving_occurrence_required']=True
    if project_free_use:
        receiving=_project_free_receiving_basis(actor,receipt,free_uses)
        require(receiving is not None,'PROJECT_FREE_FORMATION_RECEIVING_EPISODE')
        receipt['project_free_formation_receiving_receipt']=receiving
    if cross_setting:
        receiving=_receiving_basis(actor,receipt)
        require(receiving is not None,'CROSS_SETTING_RECEIVING_EPISODE')
        receipt['cross_setting_exercised_formation_receipt']=receiving
        witnesses=_explicit_prior_witnesses(actor,receipt['prior_episodes'])
        require(bool(witnesses),'CROSS_SETTING_PRIOR_EPISODE_WITNESSES')
        receipt['explicit_prior_episode_witnesses']=witnesses
    if retain_prior:
        witnesses=_explicit_prior_witnesses(actor,receipt['prior_episodes'],retain_participation=True)
        require(bool(witnesses),'EXPLICIT_PRIOR_DEPENDENCY_WITNESSES')
        receipt['retained_prior_episode_dependency']=True
        receipt['explicit_prior_episode_witnesses']=witnesses
    if retain_current:
        witness=_explicit_current_witness(actor,receipt)
        require(witness is not None,'EXPLICIT_CURRENT_DEPENDENCY_WITNESS')
        receipt['retained_current_receipt_dependency']=True
        receipt['explicit_current_receipt_witness']=witness
    if directed:
        if private is not None:
            key='nondeclarative_representation_ref' if private['kind']=='NONDECLARATIVE_REPRESENTATION' else 'private_comparison_ref'
            receipt[key]=basis[key]
        receipt['reconstitutive_source_links']=[{**copy(l),'contexts':copy(l.get('contexts',scope['locations']))} for l in directed]
        if compared_affects is not None:
            receipt['compared_affect_object_refs']=copy(basis['compared_affect_object_refs'])
            receipt['compared_affect_source_witnesses']=copy(compared_affects)
        if compared_pair is not None:receipt['compared_formed_exercise_ref']=compared_pair['id']
        targets=_reconstitutive_target_witnesses(actor,receipt)
        require(targets is not None,'RECONSTITUTION_TARGET_ORIGIN_NOT_CITED')
        if private is not None:require(_comparison_targets_stand(receipt,targets,private),'PRIVATE_COMPARISON_UNRELATED_TARGET')
        receipt['reconstitutive_target_witnesses']=targets
        current_witness=_reconstitutive_current_witness(actor,receipt)
        require(current_witness is not None,'RECONSTITUTION_CURRENT_EPISODE_WITNESS')
        receipt['reconstitutive_current_witness']=current_witness
    return receipt, links


def install_source_links(actor, form_id, links, receipt):
    for proposal in links:
        outward=proposal.get('direction')=='FROM_NEW_FORM'
        if outward:
            qualified=next(q for q in receipt['reconstitutive_source_links']
                           if q['source_form_ref']==proposal['source_form_ref'] and q['relation']==proposal['relation'])
            link={'source':form_id,'target':proposal['source_form_ref'],
                  'relation':proposal['relation'],'contexts':copy(qualified['contexts']),
                  'historically_reconstitutive_edge':True,
                  'origin':[receipt['event']],'evidence':copy(receipt),'grade':GRADE}
        else:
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
            'addressed_party_ref','priority','expected_difference','symbolic_means_basis_ref','material_object_ref'}, 'UNDERTAKING_FIELDS')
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
    if receipt.get('cross_setting_exercised_formation_receipt'):
        exercised={experience['own_action']}
    if symbolic is not None:
        require(means == ['SPEAK'] and form.get('enables') == ['SPEAK']
                and p.get('addressed_party_ref') is None, 'SYMBOLIC_MEANS_EXACT_PUBLIC_OBJECT')
        # New composition, not a falsely attributed earlier SPEAK.
        require('SPEAK' not in exercised, 'SYMBOLIC_MEANS_NOT_PRIOR_EXERCISE')
    else:
        require(set(means) <= exercised, 'UNDERTAKING_UNEXERCISED_MEANS')
    target = p.get('addressed_party_ref')
    if receipt.get('vocal_livelihood_basis'):
        require(means==['WORK'] and target is None and 'material_object_ref' not in p,'VOCAL_LIVELIHOOD_LOCAL_WORK_ONLY')
    if receipt.get('vocal_reproduction_basis'):
        require(means==['SING'] and target is None and 'material_object_ref' not in p,'VOCAL_REPRODUCTION_LOCAL_SING_ONLY')
    sources = {x['source_actor'] for x in receipt['received_signs'] if
               x['kind'] != 'coactor_present' and x['source_actor'] not in (None,actor['id'])}
    triadic = receipt.get('witnessed_relational_basis')
    portable=(receipt.get('exercised_affect_use') or {}).get('cross_setting_exercised_symbolic_affect')
    if portable and portable.get('receiving_counterpart') is not None:
        require(target==portable['receiving_counterpart'] and means==[portable['receiving_operation']], 'PORTABLE_EXERCISED_AFFECT_EXACT_RECIPIENT')
        sources.add(target) # independently selected and materially performed FEED, not mere co-presence
    if target is not None:
        require(type(target) is str and (target in sources or (triadic is not None and
                target==triadic['witness']['target_actor_ref'] and triadic.get('new_undertaking_ref')==p['id'])) and
                form.get('scope',{}).get('counterpart') == target,
                'UNDERTAKING_UNQUALIFIED_COUNTERPART')
    repair_basis=None
    if 'material_object_ref' in p:
        obj=p['material_object_ref']
        require(type(obj) is str and obj and means==['REPAIR'] and target is None and symbolic is None
                and experience.get('own_action')=='REPAIR' and experience.get('status')=='PERFORMED'
                and chosen.get('status')=='ACTOR_POLICY_PRACTICAL_ATTEMPT'
                and (chosen.get('world_request') or {}).get('material_object_ref')==obj,
                'UNDERTAKING_PARTICULAR_REPAIR_SELECTION')
        sign=_unique([c for c in experience.get('perceived_cues',[]) if c.get('kind')=='performed_repair'
                    and c.get('source_actor')==actor['id'] and c.get('material_object_ref')==obj
                    and c.get('id') in {q['ref'] for q in receipt['received_signs']}])
        require(sign is not None,'UNDERTAKING_PARTICULAR_REPAIR_SIGN')
        repair_basis=_particular_repair_basis(actor,event_ref,experience['ref'],obj,sign['id'])
        require(repair_basis is not None,'UNDERTAKING_PARTICULAR_REPAIR_HISTORY')
        receipt['particular_repair_basis']=repair_basis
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
            **({'particular_repair_basis':copy(repair_basis)} if repair_basis else {}),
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
                **({'retained_prior_episode_dependency':True,
                    'explicit_prior_episode_witnesses':copy(receipt['explicit_prior_episode_witnesses'])}
                   if receipt.get('retained_prior_episode_dependency') is True else {}),
                **({'particular_repair_basis':copy(repair_basis)} if repair_basis else {}),
                **({'newly_composed_means':copy(symbolic)} if symbolic else {}),
                'received_sign_refs':
                    [q['ref'] for q in receipt['received_signs']],
                **({'regulatory_method_uses':copy(receipt['regulatory_method_uses'])}
                   if receipt.get('regulatory_method_uses') else {}),
                **({'exercised_form_source_refs':copy(receipt['exercised_form_source_refs']),
                    'exercised_formation_uses':copy(receipt['exercised_formation_uses'])}
                    if receipt.get('exercised_form_source_refs') else {}),
                **({'exercised_affect_source_ref':receipt['exercised_affect_source_ref'],
                    'exercised_affect_use':copy(receipt['exercised_affect_use'])} if receipt.get('exercised_affect_source_ref') else {}),
                **({'exercised_coregulation_source_ref':receipt['exercised_coregulation_source_ref'],
                    'exercised_coregulation_use':copy(receipt['exercised_coregulation_use'])} if receipt.get('exercised_coregulation_source_ref') else {}),
                **({'exercised_cultural_inquiry_source_ref':receipt['exercised_cultural_inquiry_source_ref'],
                    'exercised_cultural_inquiry_use':copy(receipt['exercised_cultural_inquiry_use'])} if receipt.get('exercised_cultural_inquiry_source_ref') else {}),
                **({'vocal_livelihood_source_ref':receipt['vocal_livelihood_source_ref'],'vocal_livelihood_basis':copy(receipt['vocal_livelihood_basis']),**({'vocal_livelihood_recruitment_mode':receipt['vocal_livelihood_recruitment_mode']} if 'vocal_livelihood_recruitment_mode' in receipt else {})} if receipt.get('vocal_livelihood_basis') else {}),
                **({'vocal_reproduction_source_ref':receipt['vocal_reproduction_source_ref'],'vocal_reproduction_basis':copy(receipt['vocal_reproduction_basis'])} if receipt.get('vocal_reproduction_basis') else {}),
                'not_an_actor_self_account':True,'not_future_other_consent':True}}
