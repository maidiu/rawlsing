"""SORACLE R11 / Astra 1,3,4,7,16: actor-grounded functional correspondences.

A new end cannot be recognized elsewhere by an omniscient 'solidarity' label.
A sourcefree semantic proposal must cite the *actor's* earlier real trial and
a different *personally perceived* later sign. The accepted correspondence
is initially valid for at most one prospective trial, not an acquired doctrine.
It may be wrong; its use does not prove its anticipated consequence.
"""
from .types import copy, stable_id, GRADE


def signature(actor, cue):
    if type(cue) is not dict:
        return []
    body=actor.get('body',{})
    language=body.get('language',0)
    if type(language) not in (int,float):
        raise ValueError('FUNCTIONAL_INVALID_LANGUAGE')
    modality=cue.get('modality')
    if language < .25:
        return ['sensory:'+modality] if modality in (
            'auditory','visual','tactile','olfactory','present') else []
    terms=cue.get('tags',[])
    if not isinstance(terms,list):
        return []
    return sorted(set(x.casefold() for x in terms
                      if type(x) is str and x.strip()))[:16]


def _interrupted_supported_trial(actor, trial, earlier, later):
    """Same-place alternative only after actually experienced lost cooperation.

    A supported trial and a subsequent unsuccessful directed attempt must
    precede the new, separately enacted operation. A change in relation is
    a change in practical circumstances; mere proximity is not evidence.
    """
    other=trial.get('offered_by_ref')
    if (trial.get('operation')!='SIGNAL' or type(other) is not str
            or type(trial.get('selected_human_food_offer_ref')) is not str
            or trial.get('actor_experienced_status')!='PERFORMED'
            or later.get('actor_felt_attempt')!='EAT'):
        return None
    rows=actor.get('participation_history',[])
    before=[r for r in rows if r.get('actor')==actor['id']
        and r.get('event_ref')==earlier['event_ref']
        and r.get('experience_ref')==earlier['experience_ref']
        and r.get('own_status')=='PERFORMED'
        and r.get('own_attempted_operation')=='SIGNAL'
        and r.get('joint_participation_perceived') is True
        and r.get('reciprocated_partner_actor_visible')==other
        and r.get('own_selected_addressed_party_ref')==other]
    current=[r for r in rows if r.get('actor')==actor['id']
        and r.get('event_ref')==later['event_ref']
        and r.get('experience_ref')==later['experience_ref']
        and r.get('own_status')=='PERFORMED'
        and r.get('own_attempted_operation')=='EAT'
        and r.get('joint_participation_perceived') is False]
    if len(before)!=1 or len(current)!=1:return None
    episodes={e['event_ref']:e for e in actor.get('lived_genesis_episodes',[])
              if e.get('actor')==actor['id']}
    interruptions=[]
    for r in rows:
        e=episodes.get(r.get('event_ref'))
        if (r.get('actor')==actor['id'] and e
                and e.get('experience_ref')==r.get('experience_ref')
                and e.get('location')==earlier['location']
                and earlier['clock']<e['clock']<later['clock']
                and e.get('unfinished_own_activity') is True
                and r.get('own_attempted_operation')=='SIGNAL'
                and r.get('own_selected_addressed_party_ref')==other
                and r.get('own_status') in ('PARTIAL','BLOCKED')
                and r.get('joint_participation_perceived') is False):
            interruptions.append((e,r))
    if not interruptions:return None
    e,r=interruptions[-1]
    return {'supporting_trial_participation_ref':before[0]['id'],
            'interrupted_participation_ref':r['id'],
            'interrupted_episode_ref':e['id'],
            'new_solo_participation_ref':current[0]['id'],
            'previously_received_other_ref':other,
            'other_reason_or_future_willingness_not_inferred':True}


def _dissimilar_means_basis(actor, experience, event_ref, end, trial, sign):
    """Two actual lived operations and a shared bodily difference.

    This licenses a fallible new means hypothesis, not sameness of ends.
    Object-specific and Other-addressed ends retain their original boundary.
    """
    op=(experience.get('felt_enactment') or {}).get('attempted_operation')
    if (not experience.get('participated') or op==trial.get('operation')
            or op in end.get('possible_means',[])
            or end.get('origin_material_object_ref') is not None
            or end.get('addressed_party_ref') is not None
            or sign.get('source_actor')!=actor['id']
            or sign.get('kind')!='performed_'+str(op).lower()):
        return None
    rows=actor.get('lived_genesis_episodes',[])
    earlier=[x for x in rows if x.get('actor')==actor['id']
             and x.get('event_ref')==trial.get('event_ref')
             and x.get('experience_ref')==trial.get('experience_ref')
             and x.get('actor_felt_attempt')==trial.get('operation')]
    later=[x for x in rows if x.get('actor')==actor['id']
           and x.get('event_ref')==event_ref
           and x.get('experience_ref')==experience.get('ref')
           and x.get('actor_felt_attempt')==op
           and sign['id'] in x.get('received_sign_refs',[])]
    if len(earlier)!=1 or len(later)!=1:return None
    a,b=earlier[0],later[0]
    if (type(a.get('clock')) is not int or type(b.get('clock')) is not int
            or a['clock']>=b['clock'] or b['clock']!=experience.get('clock')
            or b.get('location')!=experience.get('location')
            or a.get('unfinished_own_activity') or b.get('unfinished_own_activity')):
        return None
    shared=sorted(set(a.get('received_relief',{}))&set(b.get('received_relief',{})))
    if not shared:return None
    interrupted=None
    if a.get('location')==b.get('location'):
        interrupted=_interrupted_supported_trial(actor,trial,a,b)
        if interrupted is None:return None
    result={'earlier_episode_ref':a['id'],'later_episode_ref':b['id'],
            'earlier_operation':trial['operation'],'later_operation':op,
            'earlier_location':a['location'],'later_location':b['location'],
            'shared_lived_relief_axes':shared,
            'not_proof_of_same_good_or_cause':True}
    if interrupted is not None:result['interrupted_supported_trial_basis']=interrupted
    return result


def propose_actor_lived_correspondences(actor, experience, event_ref):
    """Evidence-limited candidate for the EXISTING semantic development owner.

    Its evidence is a prior attempted end-trial and this actor's later
    independently experienced performance. Does not infer motive, beneficiary
    or sameness of goods. Produces a candidate for optional model nomination.
    """
    if actor.get('id')!=experience.get('actor'):
        raise ValueError('FUNCTIONAL_FOREIGN_EXPERIENCE')
    if not experience.get('participated') or not experience.get('felt_enactment'):
        return []
    operation=experience['felt_enactment'].get('attempted_operation')
    if type(operation) is not str:
        return []
    signs=[c for c in experience.get('perceived_cues',[])
           if type(c) is dict and type(c.get('id')) is str]
    if not signs:return []
    candidates=[]
    from .prospective_horizon import received_end_source_standing
    for end in actor.get('possible_ends',[])[-64:]:
        if end.get('status')!='POSSIBLE_NOT_ACQUIRED_MOTIVE':
            continue
        if not received_end_source_standing(actor,end):continue
        trials=[t for t in end.get('trial_history',[])
                if type(t) is dict and t.get('event_ref')!=event_ref
                and t.get('experience_ref')]
        if not trials:
            continue
        novel=operation not in end.get('possible_means',[])
        original_terms={x.casefold() for x in end.get('cue_terms',[])
                        if type(x) is str}
        for sign in signs:
            sig=signature(actor,sign)
            # Only a new personally available distinction warrants a new
            # proposed correspondence, not re-labelling the same cue.
            if not sig or (original_terms and set(sig)&original_terms):
                continue
            if any(b.get('possible_end_ref')==end['id']
                   and b.get('origin_received_cue_ref')==sign['id']
                   for b in actor.get('functional_bindings',[])):
                continue
            basis=None
            if novel:
                basis=_dissimilar_means_basis(actor,experience,event_ref,end,trials[-1],sign)
                if basis is None:continue
            candidate={
                'kind':'ACQUIRE_FUNCTIONAL_CORRESPONDENCE',
                'possible_end_ref':end['id'],
                'prior_trial_ref':trials[-1]['id'],
                'perceived_cue_ref':sign['id'],
                'different_historical_event_ref':trials[-1]['event_ref'],
                'candidate_operation':operation,
                'hypothesis':'SAME_POSSIBLE_DIFFERENCE_MIGHT_BE_RELEVANT_HERE',
                'use_scope':'ONE_QUALIFIED_PROSPECTIVE_TRIAL',
                'not_established_causal_function':True,
                'not_necessarily_conscious_analogy':True,
                'source_grade':'SOURCEFREE_CONTRAST_NOT_EMPIRICAL_ANALOGY',
            }
            if basis is not None:
                candidate['dissimilar_means_basis']=basis
                candidate['hypothesis']='DIFFERENT_OPERATION_MIGHT_MEDIATE_THIS_POSSIBLE_END'
            candidates.append(candidate)
            break
    return candidates[:3]


def admit_functional_correspondence(actor, experience, event_ref, candidate):
    if actor.get('id')!=experience.get('actor') or not event_ref:
        raise ValueError('FUNCTIONAL_ACTOR_MISMATCH')
    end_ref=candidate.get('possible_end_ref')
    ends=[x for x in actor.get('possible_ends',[])
          if x.get('id')==end_ref and x.get('status')==
             'POSSIBLE_NOT_ACQUIRED_MOTIVE']
    if len(ends)!=1:
        raise ValueError('FUNCTIONAL_UNQUALIFIED_END')
    end=ends[0]
    prior=[t for t in end.get('trial_history',[])
           if t.get('id')==candidate.get('prior_trial_ref')
           and t.get('event_ref')!=event_ref]
    if len(prior)!=1:
        raise ValueError('FUNCTIONAL_NO_EARLIER_REAL_TRIAL')
    received=[x for x in experience.get('perceived_cues',[])
              if type(x) is dict and
              x.get('id')==candidate.get('perceived_cue_ref')]
    if len(received)!=1:
        raise ValueError('FUNCTIONAL_CUE_NOT_ACTOR_PERCEIVED')
    operation=candidate.get('candidate_operation')
    novel=operation not in end.get('possible_means',[])
    if ((experience.get('felt_enactment') or {}).get('attempted_operation')
            !=operation):
        raise ValueError('FUNCTIONAL_NO_CURRENT_ENACTMENT')
    basis=None
    if novel:
        matches=[p for p in propose_actor_lived_correspondences(actor,experience,event_ref)
                 if p.get('dissimilar_means_basis') and
                 p['possible_end_ref']==end_ref and
                 p['prior_trial_ref']==candidate.get('prior_trial_ref') and
                 p['perceived_cue_ref']==candidate.get('perceived_cue_ref') and
                 p['candidate_operation']==operation]
        if len(matches)!=1 or matches[0]['dissimilar_means_basis']!=candidate.get('dissimilar_means_basis'):
            raise ValueError('FUNCTIONAL_NO_QUALIFIED_DISSIMILAR_MEANS')
        basis=copy(matches[0]['dissimilar_means_basis'])
    elif 'dissimilar_means_basis' in candidate:
        raise ValueError('FUNCTIONAL_FALSE_NOVEL_MEANS')
    if candidate.get('use_scope')!='ONE_QUALIFIED_PROSPECTIVE_TRIAL':
        raise ValueError('FUNCTIONAL_UNBOUNDED_GENERALIZATION')
    sig=signature(actor,received[0])
    if not sig:raise ValueError('FUNCTIONAL_UNDIFFERENTIATED_SIGN')
    ref=stable_id('functional_bridge',{
        'actor':actor['id'],'end':end_ref,'event':event_ref,
        'sign':received[0]['id'],'prior':prior[0]['id']})
    if any(b.get('id')==ref for b in actor.get('functional_bindings',[])):
        raise ValueError('FUNCTIONAL_DUPLICATE_BINDING')
    record={
        'id':ref,'actor':actor['id'],'possible_end_ref':end_ref,
        'origin_event':event_ref,'origin_experience_ref':experience.get('ref'),
        'origin_received_cue_ref':received[0]['id'],
        'prior_trial_history_ref':prior[0]['id'],
        'signature':sig,'scope':'ONE_QUALIFIED_PROSPECTIVE_TRIAL',
        'status':'POSSIBLE_FUNCTIONAL_SIMILARITY_NOT_BELIEF',
        'actor_explicit_concept':'NOT_INFERRED',
        'beneficiary_identity':'NOT_INFERRED',
        'objective_success':'UNKNOWN_NOT_A_CAUSAL_COMPARISON',
        'empirical_learning_law':'NOT_ESTABLISHED','grade':GRADE,
    }
    if basis is not None:
        record['dissimilar_means_basis']=basis
        record['candidate_operation']=operation
    actor.setdefault('functional_bindings',[]).append(record)
    return {'kind':'ACQUIRE_FUNCTIONAL_CORRESPONDENCE',
            'binding_ref':ref,'possible_end_ref':end_ref,
            'status':'ONE_TRIAL_POSSIBILITY_NOT_DURABLE_TRANSFER',
            'grade':GRADE}


def possible_functional_revisions(actor, experience, event_ref):
    """Historically earned local consolidation or inhibition of a lived means.

    The first exploratory trial is not its own consolidation. An independent
    later relevant episode must be lived, and the semantic owner may abstain.
    The old possibility and its attempted courses are never deleted.
    """
    aid=actor.get('id')
    operation=experience.get('own_action')
    clock=experience.get('clock')
    if (experience.get('actor')!=aid or type(clock) is not int
            or type(operation) is not str or not experience.get('participated')
            or (experience.get('felt_enactment') or {}).get('attempted_operation')!=operation):
        return []
    signs=[c for c in experience.get('perceived_cues',[])
           if type(c) is dict and c.get('source_actor')==aid
           and c.get('kind')=='performed_'+operation.lower()
           and type(c.get('id')) is str]
    if len(signs)!=1:return []
    rows=actor.get('lived_genesis_episodes',[])
    current=[e for e in rows if e.get('actor')==aid
             and e.get('event_ref')==event_ref
             and e.get('experience_ref')==experience.get('ref')
             and e.get('clock')==clock
             and e.get('location')==experience.get('location')
             and e.get('actor_felt_attempt')==operation
             and signs[0]['id'] in e.get('received_sign_refs',[])]
    if len(current)!=1:return []
    current=current[0]
    ends={e['id']:e for e in actor.get('possible_ends',[])
          if e.get('status')=='POSSIBLE_NOT_ACQUIRED_MOTIVE'}
    by_id={e['id']:e for e in rows if e.get('actor')==aid}
    by_event={(e.get('event_ref'),e.get('experience_ref')):e
              for e in rows if e.get('actor')==aid}
    candidates=[]
    for bridge in actor.get('functional_bindings',[])[-128:]:
        status=bridge.get('status')
        if status not in ('POSSIBLE_FUNCTIONAL_SIMILARITY_NOT_BELIEF',
                          'ACQUIRED_CONDITIONAL_FUNCTIONAL_MEANS'):
            continue
        basis=bridge.get('dissimilar_means_basis')
        end=ends.get(bridge.get('possible_end_ref'))
        if (type(basis) is not dict or not end or bridge.get('actor')!=aid
                or bridge.get('candidate_operation')!=operation
                or basis.get('later_location')!=current['location']
                or end.get('origin_material_object_ref') is not None
                or end.get('addressed_party_ref') is not None):
            continue
        history=bridge.get('revision_history',[])
        if any(h.get('event_ref')==event_ref for h in history):continue
        seed=by_id.get(basis.get('later_episode_ref'))
        if not seed or seed.get('event_ref')!=bridge.get('origin_event'):continue
        trials=[t for t in end.get('trial_history',[])
                if t.get('functional_bridge_ref')==bridge['id']
                and t.get('operation')==operation
                and t.get('event_ref')!=event_ref]
        if not trials:continue
        first=trials[0]
        tested=by_event.get((first.get('event_ref'),first.get('experience_ref')))
        if (not tested or tested.get('actor_felt_attempt')!=operation
                or tested.get('location')!=current['location']
                or not seed['clock']<tested['clock']<clock):
            continue
        shared=set(basis.get('shared_lived_relief_axes',[]))
        reproduced=sorted(shared & set(seed.get('received_relief',{}))
                          & set(tested.get('received_relief',{}))
                          & set(current.get('received_relief',{})))
        adverse=bool(current.get('unfinished_own_activity')
                     or current.get('personally_lived_adverse_course'))
        if status=='POSSIBLE_FUNCTIONAL_SIMILARITY_NOT_BELIEF':
            if (history or adverse or not reproduced
                    or first.get('actor_experienced_status')!='PERFORMED'
                    or experience.get('status')!='PERFORMED'
                    or (experience.get('own_practical_selection') or {}).get('possible_end_trial')):
                continue
            mode='CONSOLIDATE'
        else:
            if (not history or history[-1].get('mode')!='CONSOLIDATE'
                    or history[-1].get('clock',clock)>=clock or not adverse):
                continue
            mode='SUSPEND'
        candidates.append({
            'kind':'REVISE_FUNCTIONAL_CORRESPONDENCE',
            'binding_ref':bridge['id'],'mode':mode,
            'revision_basis':{
                'possible_end_ref':end['id'],
                'initial_episode_ref':seed['id'],
                'first_bridge_trial_ref':first['id'],
                'first_bridge_trial_episode_ref':tested['id'],
                'later_episode_ref':current['id'],
                'later_event_ref':event_ref,'later_experience_ref':experience['ref'],
                'later_received_sign_ref':signs[0]['id'],
                'operation':operation,'location':current['location'],
                'reproduced_relief_axes':reproduced,
                'later_incomplete':bool(current.get('unfinished_own_activity')),
                'later_adverse_axes':sorted(current.get('personally_lived_adverse_course',{})),
                'prior_status':status,
                'previous_revision_ref':history[-1]['id'] if history else None,
            },
        })
        if len(candidates)>=3:break
    return candidates


def admit_functional_revision(actor, experience, event_ref, candidate):
    """Same actor, same bridge identity, recomputed historical occasion."""
    if set(candidate)!={'kind','binding_ref','mode','revision_basis'}:
        raise ValueError('FUNCTIONAL_REVISION_UNQUALIFIED_FIELDS')
    matches=[c for c in possible_functional_revisions(actor,experience,event_ref)
             if c==candidate]
    if len(matches)!=1:raise ValueError('FUNCTIONAL_REVISION_NO_LIVED_BASIS')
    bridge=next(b for b in actor['functional_bindings'] if b['id']==candidate['binding_ref'])
    mode=candidate['mode']
    previous=bridge['status']
    status=('ACQUIRED_CONDITIONAL_FUNCTIONAL_MEANS' if mode=='CONSOLIDATE'
            else 'SUSPENDED_CONDITIONAL_FUNCTIONAL_MEANS')
    revision={'id':stable_id('functional_revision',{'binding':bridge['id'],
                  'event':event_ref,'mode':mode}),
              'event_ref':event_ref,'clock':experience['clock'],'mode':mode,
              'previous_status':previous,'new_status':status,
              'basis':copy(candidate['revision_basis']),'grade':GRADE}
    bridge.setdefault('revision_history',[]).append(revision)
    bridge['status']=status
    return {'kind':candidate['kind'],'binding_ref':bridge['id'],
            'revision_ref':revision['id'],'status':status,'grade':GRADE}


def _open_material_origin(owner,end):
    """A generic noticed possibility can retain an actual particular origin.

    An object-specific end, addressed end, private rehearsal or other typed
    end has its own source boundary. Never broaden one by analogy.
    """
    from .historical_new_direction import _view,_occurrence,_one
    a=_view(owner)
    if (end.get('origin_material_object_ref') is not None or end.get('addressed_party_ref') is not None
            or end.get('incidental_object_end_basis') or end.get('genesis_family')):return None
    op=end.get('eliciting_actor_action');event=end.get('origin_event');experience=end.get('experience_ref');sign=end.get('actor_perceived_cue_ref')
    if op not in end.get('possible_means',[]):return None
    encounter=_one([r for r in a['object_encounters'] if r.get('actor')==a['id']
        and r.get('event_ref')==event and r.get('experience_ref')==experience
        and r.get('perceived_cue_ref')==sign and r.get('source_kind')=='performed_'+str(op).lower()])
    if not encounter:return None
    obj=encounter.get('material_object_ref')
    actual=_occurrence(a,event,experience,op,obj,sign)
    return {**actual,'material_object_ref':obj} if actual else None


def open_situated_material_correspondences(constitution,access,end,candidate_actions):
    """Issue specific prospective material bindings, not automatic analogies.

    Reuse the present ordinary exact option and the earlier selected lived
    occurrence. A new visible object need not carry the origin's word/sign.
    Its possible personal relevance is a semantic choice, not a fact of
    similarity, a new acquired means, an object right or a settled motive.
    """
    if constitution.actor!=access.actor:return []
    origin=_open_material_origin(constitution,end)
    if not origin or origin['clock']>=access.world_clock:return []
    out=[]
    for option in candidate_actions:
        if option['action']!=origin['operation']:continue
        for alt in option.get('practical_alternatives',[]):
            if (alt.get('project_id') is not None or alt.get('actor')!=access.actor
                    or alt.get('as_of_clock')!=access.world_clock
                    or alt.get('grounds_status')!='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE'
                    or alt.get('binding_status')!='OBJECT_CURRENTLY_VISIBLE_NOT_EVIDENCE_OF_RIGHTS'):continue
            obj=alt['world_request'].get('material_object_ref')
            if obj==origin['material_object_ref']:continue
            signs=[c for c in access.cues if c.get('kind')=='material_object_present' and c.get('material_object_ref')==obj]
            if len(signs)!=1:continue
            # One open exploration per particular object; later trial and
            # further formation remain owned by the incumbent end history.
            if any(t.get('open_situated_correspondence_basis',{}).get('current_material_object_ref')==obj
                   for t in end.get('trial_history',[])):continue
            b={'actor':access.actor,'possible_end_ref':end['id'],'origin_occurrence':origin,
               'location':access.location,'as_of_clock':access.world_clock,'operation':option['action'],
               'current_material_object_ref':obj,'current_cue_ref':signs[0]['id'],
               'current_option_ref':alt['option_id'],'not_similarity_or_rights_or_motive':True}
            out.append({'id':stable_id('open_situated_correspondence',b),**b})
            if len(out)>=4:return out
    return out


def received_open_situated_material_correspondence(actor,end,trial,experience):
    b=trial.get('open_situated_correspondence_basis')
    sel=experience.get('own_practical_selection') or {}
    if not isinstance(b,dict) or b.get('id')!=stable_id('open_situated_correspondence',{k:v for k,v in b.items() if k!='id'}):return False
    return (b.get('actor')==actor['id'] and b.get('possible_end_ref')==end['id']
            and b.get('origin_occurrence')==_open_material_origin(actor,end)
            and b.get('as_of_clock')==experience.get('clock',-2)-1 and b.get('location')==experience.get('location')
            and b.get('operation')==trial.get('operation') and sel.get('possible_end_trial')==trial
            and sel.get('option_id')==b.get('current_option_ref')
            and sel.get('world_request')=={'operation':b['operation'],'addressed_party_ref':None,
                'material_object_ref':b['current_material_object_ref']})


def _open_social_origin(owner,end):
    """Requalify an earlier actually selected and answered ordinary call."""
    from .historical_new_direction import _view,_one
    from .historical_symbolic_means import performed_episode
    from .mediated_efficacy import preproject_vocal_basis
    from .types import digest
    a=_view(owner);aid=a['id']
    if not isinstance(owner,dict):a.update(role=owner.role,vocal_turn_experiences=owner.vocal_turn_experiences)
    if (a.get('role')!='child' or end.get('origin_material_object_ref') is not None
            or end.get('addressed_party_ref') is not None or end.get('incidental_object_end_basis')
            or end.get('genesis_family') or end.get('eliciting_actor_action')!='SIGNAL'
            or 'SIGNAL' not in end.get('possible_means',[])):return None
    event=end.get('origin_event');experience=end.get('experience_ref');sign=end.get('actor_perceived_cue_ref')
    t=_one([r for r in a.get('vocal_turn_experiences',[]) if r.get('actor')==aid
        and r.get('event_ref')==event and r.get('experience_ref')==experience
        and r.get('personally_received_response_sign_ref')==sign
        and r.get('source_route')=='ORDINARY_ACTOR_ADDRESSED_RESPONSIVE_LIFE'
        and r.get('childs_own_attempted_operation')=='SIGNAL'])
    if not t or type(t.get('clock')) is not int:return None
    other=t.get('independently_responding_other_ref');site=t.get('ordinary_location');clock=t['clock']
    if (not isinstance(other,str) or other==aid or not isinstance(site,str)
            or t.get('id')!=stable_id('social_vocal_turn',{'actor':aid,'event':event,'sign':sign,'other':other})):return None
    early=preproject_vocal_basis(a,site,clock-1)
    if (not early or early['id']!=t.get('ordinary_preproject_vocal_basis_ref')
            or early.get('anchor_actual_event_ref')!=t.get('originating_own_vocal_event_ref')):return None
    option=stable_id('preproject_addressed_vocal_trial',{'actor':aid,'clock':clock-1,'other':other,'ordinary_basis':early['id']})
    ep=_one([e for e in a['lived_genesis_episodes'] if e.get('actor')==aid and e.get('event_ref')==event
        and e.get('experience_ref')==experience and e.get('clock')==clock and e.get('location')==site
        and e.get('actor_felt_attempt')=='SIGNAL' and e.get('selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
        and e.get('selected_addressed_party_ref')==other and e.get('selected_practical_option_ref')==option
        and e.get('selected_project_refs')==[] and e.get('selected_possible_end_trial_ref') is None
        and sign in e.get('received_sign_refs',[])])
    p=_one([p for p in a['participation_history'] if p.get('actor')==aid and p.get('event_ref')==event
        and p.get('experience_ref')==experience and p.get('own_selected_addressed_party_ref')==other
        and p.get('joint_participation_perceived') is True and p.get('reciprocated_partner_actor_visible')==other])
    path=_one([p for p in a['evidence_paths'] if p.get('event')==event and p.get('experience_ref')==experience
        and p.get('practical_option_ref')==option and sign in p.get('received_cue_refs',[])])
    if not ep or not p or not path or not performed_episode(a,ep):return None
    return {'event_ref':event,'experience_ref':experience,'sign_ref':sign,'episode_ref':ep['id'],
            'vocal_turn_ref':t['id'],'vocal_turn_digest':digest(t),'clock':clock,'location':site,
            'other_ref':other,'ordinary_basis_ref':early['id'],'option_ref':option,'operation':'SIGNAL'}


def open_situated_social_correspondences(constitution,access,end,candidate_actions):
    """A different present Other can occasion a new actual exploratory address.

    No equivalence, transferred response, right, consent or motive follows.
    """
    from .mediated_efficacy import preproject_vocal_basis
    from .social_vocal_development import ordinary_vocal_actor_view
    origin=_open_social_origin(constitution,end)
    if not origin or constitution.actor!=access.actor or origin['clock']>=access.world_clock:return []
    early=preproject_vocal_basis(ordinary_vocal_actor_view(constitution),access.location,access.world_clock)
    if not early:return []
    out=[]
    for option in candidate_actions:
        if option['action']!='SIGNAL':continue
        for alt in option.get('practical_alternatives',[]):
            other=alt.get('world_request',{}).get('addressed_party_ref')
            if (not isinstance(other,str) or other in (origin['other_ref'],access.actor)
                    or alt.get('actor')!=access.actor or alt.get('as_of_clock')!=access.world_clock
                    or alt.get('project_id') is not None or alt.get('grounds_status')!='PREPROJECT_ORDINARY_VOCAL_EXPLORATION'
                    or alt.get('binding_status')!='QUALIFIED_AS_PRESENT' or alt.get('source_aggregate_ref')!=early['id']
                    or alt.get('world_request')!={'operation':'SIGNAL','addressed_party_ref':other,'material_object_ref':None}):continue
            signs=[c for c in access.cues if c.get('kind')=='coactor_present' and c.get('source_actor')==other]
            if len(signs)!=1 or any(t.get('open_situated_correspondence_basis',{}).get('current_other_ref')==other
                    for t in end.get('trial_history',[])):continue
            b={'actor':access.actor,'possible_end_ref':end['id'],'origin_occurrence':origin,
               'location':access.location,'as_of_clock':access.world_clock,'operation':'SIGNAL',
               'current_other_ref':other,'current_cue_ref':signs[0]['id'],'current_option_ref':alt['option_id'],
               'current_ordinary_basis_ref':early['id'],'not_similarity_or_consent_or_motive':True}
            out.append({'id':stable_id('open_situated_correspondence',b),**b})
            if len(out)>=4:return out
    return out


def received_open_situated_correspondence(actor,end,trial,experience):
    b=trial.get('open_situated_correspondence_basis')
    if not isinstance(b,dict):return False
    if 'current_other_ref' not in b:return received_open_situated_material_correspondence(actor,end,trial,experience)
    from .mediated_efficacy import preproject_vocal_basis
    origin=_open_social_origin(actor,end);other=b.get('current_other_ref');site=b.get('location');clock=b.get('as_of_clock')
    if (not origin or not isinstance(other,str) or other in (origin['other_ref'],actor['id'])
            or 'current_material_object_ref' in b or type(clock) is not int or origin['clock']>=clock
            or b.get('id')!=stable_id('open_situated_correspondence',{k:v for k,v in b.items() if k!='id'})):return False
    early=preproject_vocal_basis(actor,site,clock);sel=experience.get('own_practical_selection') or {}
    return (bool(early) and b.get('current_ordinary_basis_ref')==early['id']
            and b.get('actor')==actor['id'] and b.get('possible_end_ref')==end['id'] and b.get('origin_occurrence')==origin
            and clock==experience.get('clock',-2)-1 and site==experience.get('location')
            and b.get('operation')==trial.get('operation')=='SIGNAL' and sel.get('possible_end_trial')==trial
            and b.get('current_option_ref')==sel.get('option_id')==stable_id('preproject_addressed_vocal_trial',{
                'actor':actor['id'],'clock':clock,'other':other,'ordinary_basis':early['id']})
            and sel.get('world_request')=={'operation':'SIGNAL','addressed_party_ref':other,'material_object_ref':None})


def open_material_meaning_sources(owner,event_ref,experience_ref,*,trial_ref=None):
    """An actual open exploration can become a new particular investment.

    Require subsequent own selected inspection of the same particular, not
    the mere fact that an open trial was offered or externally requested.
    Keep origin, explored object and later own exercise distinct.
    """
    from .historical_new_direction import _view,_occurrence,_one
    from .types import digest
    a=_view(owner);aid=a['id']
    current=_one([e for e in a['lived_genesis_episodes'] if e.get('actor')==aid
        and e.get('event_ref')==event_ref and e.get('experience_ref')==experience_ref
        and e.get('actor_felt_attempt')=='INSPECT' and not e.get('selected_addressed_party_ref')])
    if not current:return []
    rows=[q for q in a['object_encounters'] if q.get('event_ref')==event_ref
          and q.get('experience_ref')==experience_ref and q.get('source_kind')=='performed_inspect'
          and any(s.get('cue_ref')==q.get('perceived_cue_ref') and s.get('source_actor')==aid
              and s.get('kind')=='performed_inspect' for s in current.get('personally_perceived_sign_sources',[]))]
    q=_one(rows)
    if not q:return []
    obj=q['material_object_ref'];later=_occurrence(a,event_ref,experience_ref,'INSPECT',obj,q['perceived_cue_ref'])
    if not later:return []
    out=[]
    for end in a['possible_ends']:
        origin=_open_material_origin(a,end)
        if not origin or origin['operation']!='INSPECT':continue
        for t in end.get('trial_history',[]):
            if trial_ref is not None and t.get('id')!=trial_ref:continue
            b=t.get('open_situated_correspondence_basis')
            if (not isinstance(b,dict) or b.get('id')!=stable_id('open_situated_correspondence',{k:v for k,v in b.items() if k!='id'})
                    or b.get('actor')!=aid or b.get('possible_end_ref')!=end['id'] or b.get('origin_occurrence')!=origin
                    or b.get('current_material_object_ref')!=obj or obj==origin['material_object_ref']
                    or t.get('operation')!='INSPECT' or t.get('actor_experienced_status')!='PERFORMED'
                    or t.get('eliciting_possible_end_ref')!=end['id'] or t.get('original_end_origin_event')!=end['origin_event']
                    or t.get('id')!=stable_id('lived_end_trial',{'actor':aid,'possible_end':end['id'],
                        'event':t.get('event_ref'),'option':t.get('original_situated_trial_ref')})):continue
            event=t['event_ref'];experience=t['experience_ref']
            ep=_one([e for e in a['lived_genesis_episodes'] if e.get('actor')==aid and e.get('event_ref')==event
                and e.get('experience_ref')==experience and e.get('selected_possible_end_trial_ref')==t['original_situated_trial_ref']])
            prior=_one([q for q in a['object_encounters'] if q.get('actor')==aid and q.get('event_ref')==event
                and q.get('experience_ref')==experience and q.get('material_object_ref')==obj and q.get('source_kind')=='performed_inspect'
                and ep and any(s.get('cue_ref')==q.get('perceived_cue_ref') and s.get('source_actor')==aid
                    and s.get('kind')=='performed_inspect' for s in ep.get('personally_perceived_sign_sources',[]))])
            if not prior or prior['perceived_cue_ref'] not in t.get('received_sign_refs',[]):continue
            explored=_occurrence(a,event,experience,'INSPECT',obj,prior['perceived_cue_ref'],trial=t['original_situated_trial_ref'])
            if (not explored or explored['option_ref']!=b.get('current_option_ref') or b.get('as_of_clock')!=explored['clock']-1
                    or not origin['clock']<explored['clock']<later['clock']
                    or explored['location']!=b.get('location') or explored['location']!=later['location']):continue
            row={'actor':aid,'material_object_ref':obj,'location':later['location'],'possible_end_ref':end['id'],
                 'origin_occurrence':origin,'trial_history_ref':t['id'],'trial_digest':digest(t),
                 'explored_occurrence':explored,'later_inspection':later,
                 'not_proof_of_similarity_or_rights_or_satisfaction':True,'grade':GRADE}
            out.append({'id':stable_id('open_material_meaning_basis',row),**row})
    return out


def possible_open_material_meanings(actor,experience,event_ref):
    if experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED':return []
    rows=open_material_meaning_sources(actor,event_ref,experience['ref'])
    return [{'basis_ref':b['id'],'material_object_ref':b['material_object_ref'],
             'current_inspection_sign_ref':b['later_inspection']['sign_ref'],
             'earlier_explored_object_ref':b['explored_occurrence']['encounter_ref'],
             'possible_orientations':['SUSTAIN','WITHHOLD','UNRESOLVED'],
             'not_automatic_interest_or_material_right':True,'grade':GRADE} for b in rows[-4:]]


def qualify_open_material_meaning(actor,experience,event_ref,candidate):
    from .historical_new_direction import _one
    if set(candidate)!={'kind','material_object_ref','orientation','personal_meaning','open_material_basis_ref'}:
        raise ValueError('OPEN_MATERIAL_MEANING_FIELDS')
    b=_one([b for b in open_material_meaning_sources(actor,event_ref,experience['ref'])[-4:]
            if b['id']==candidate.get('open_material_basis_ref') and b['material_object_ref']==candidate.get('material_object_ref')])
    meaning=candidate.get('personal_meaning')
    if not b or not isinstance(meaning,str) or not meaning.strip() or len(meaning)>1000:
        raise ValueError('OPEN_MATERIAL_MEANING_UNQUALIFIED')
    return copy(b)


def open_material_meaning_standing(owner,basis):
    if not isinstance(basis,dict):return False
    later=basis.get('later_inspection') or {}
    return basis in open_material_meaning_sources(owner,later.get('event_ref'),later.get('experience_ref'),trial_ref=basis.get('trial_history_ref'))


def project_functional_correspondences(constitution, access):
    if constitution.actor!=access.actor:
        raise ValueError('FUNCTIONAL_COMPOSITION_ACTOR_MISMATCH')
    active=[];readset=[]
    already_used={
        trial.get('functional_bridge_ref')
        for end in constitution.possible_ends
        for trial in end.get('trial_history',[])
        if type(trial) is dict and trial.get('functional_bridge_ref')
    }
    body={'body':constitution.body}
    for bridge in getattr(constitution,'functional_bindings',[]):
        reusable=bridge.get('status')=='ACQUIRED_CONDITIONAL_FUNCTIONAL_MEANS'
        if not reusable and (bridge.get('status')!='POSSIBLE_FUNCTIONAL_SIMILARITY_NOT_BELIEF'
                or bridge.get('id') in already_used):
            continue
        end=next((x for x in constitution.possible_ends
                  if x.get('id')==bridge.get('possible_end_ref')
                  and x.get('status')=='POSSIBLE_NOT_ACQUIRED_MOTIVE'),None)
        from .prospective_horizon import received_end_source_standing
        if not end or not received_end_source_standing(constitution,end):
            continue
        matches=[cue for cue in access.cues
                 if set(signature(body,cue))&set(bridge.get('signature',[]))]
        if not matches:
            continue
        projected={
            'binding_ref':bridge['id'],'possible_end_ref':end['id'],
            'current_perceived_candidate_refs':[
                c['id'] for c in matches if type(c.get('id')) is str],
            'prior_trial_history_ref':bridge['prior_trial_history_ref'],
            'would_require_qualified_trial':True,
            'not_sameness_proof':True,
            'not_actor_conscious_reason':True,
            'grade':GRADE,
        }
        if bridge.get('dissimilar_means_basis'):
            if access.location!=bridge['dissimilar_means_basis']['later_location']:
                continue
            projected['candidate_operation']=bridge['candidate_operation']
            projected['dissimilar_means_basis']=copy(bridge['dissimilar_means_basis'])
            if reusable:
                projected['conditional_means_revision_ref']=bridge['revision_history'][-1]['id']
                projected['reusable_contextual_means_not_motive']=True
        active.append(projected)
        readset.append(bridge['id'])
    return {'active':active,'readset':sorted(set(readset)),
            'identity_to_means_not_proved':True,'grade':GRADE}
