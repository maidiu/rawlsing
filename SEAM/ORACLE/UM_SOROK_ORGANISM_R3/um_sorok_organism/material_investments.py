"""SORACLE R12 — material things are historically real and personally plural.

One object can materially persist while distinct actors acquire incompatible
investments in it. A real person-specific encounter supports a semantic
hypothesis, but no objective maker/owner record proves pride, affection, shame
or a conscious reason. Invested meaning belongs to the existing actor
development owner. Once admitted, it changes later qualified *attempts*,
never the object owner's rights, production history or physical condition.
"""
from .types import stable_id, copy, digest, GRADE
from .organism import eligible

ORIENTATIONS=frozenset({'SUSTAIN','WITHHOLD','UNRESOLVED'})

# The acquisition's origin qualifies its standing, not a permanent restriction
# on its future productivity. All three consumers use the same family boundary.
_MATERIAL_PLAY_SOURCE_BASES = (
    'material_play_investment_basis', 'material_play_reconstitution_basis',
    'cross_object_play_basis', 'material_affect_play_basis',
)


def _is_material_play_source(record):
    return any(k in record for k in _MATERIAL_PLAY_SOURCE_BASES)


def _affect_play_source_meaning(record):
    # Preserve the actual particular parent meaning without changing old IDs.
    if 'material_affect_play_basis' not in record:
        return {}
    return {'prior_affect_play_meaning': record.get('affect_play_meaning')}



def retain_personal_object_encounter(actor,experience,event_ref):
    if actor.get('id')!=experience.get('actor') or not event_ref:
        raise ValueError('OBJECT_ENCOUNTER_FOREIGN_ACTOR')
    signs=[x for x in experience.get('perceived_cues',[])
           if isinstance(x,dict) and type(x.get('material_object_ref')) is str]
    receipts=[]
    for cue in signs:
        obj=cue['material_object_ref']
        rid=stable_id('object_experience',{
            'actor':actor['id'],'event':event_ref,
            'cue':cue.get('id'),'object':obj})
        if any(x.get('id')==rid for x in actor.get('object_encounters',[])):
            continue
        attempted=(experience.get('felt_enactment') or {}).get(
            'attempted_operation')
        row={
            'id':rid,'actor':actor['id'],
            'material_object_ref':obj,'event_ref':event_ref,
            'experience_ref':experience.get('ref'),
            'perceived_cue_ref':cue.get('id'),
            'personally_attempted_operation':attempted,
            'received_public_description':cue.get('description'),
            'source_kind':cue.get('kind'),
            **({'received_material_variation':{
                'act_ref':cue['ordinary_object_act_ref'],
                'surface':copy(cue['material_surface_features']),
                'source_actor_as_received':cue.get('source_actor'),
                'modality':'visual',
                'not_own_act_or_other_motive_inferred':True}}
                if cue.get('modality')=='visual'
                and type(cue.get('ordinary_object_act_ref')) is str
                and type(cue.get('material_surface_features')) is dict else {}),
            'objective_owner':'NOT_INFERRED_FROM_RECEPTION',
            'other_people_meaning':'UNKNOWN_NOT_OBSERVED',
            'actor_love_shame_valuation':'NOT_ESTABLISHED',
            'grade':GRADE,
        }
        if cue.get('kind') in ('performed_accept_artifact_loan','performed_return_artifact_loan'):
            # Actual received outward source only, not complete custody history.
            row.update(received_source_actor=cue.get('source_actor'),
                       received_clock=cue.get('clock'),received_location=cue.get('location'))
        actor.setdefault('object_encounters',[]).append(row)
        receipts.append({'kind':'RETAIN_OBJECT_ENCOUNTER','ref':rid,
                         'material_object_ref':obj,'grade':GRADE})
    return receipts


def _material_variation_course(owner,obj,*,limit=12):
    """Retained personally received variations, never today's object face."""
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    def rows(key):return owner.get(key,[]) if isinstance(owner,dict) else getattr(owner,key,[])
    from .modality_history import FIELD,qualified_modalities
    out=[]
    for q in rows('object_encounters'):
        v=q.get('received_material_variation');ev=q.get('event_ref');ex=q.get('experience_ref');cue=q.get('perceived_cue_ref')
        if (q.get('actor')!=aid or q.get('material_object_ref')!=obj
                or type(v) is not dict or v.get('modality')!='visual'
                or type(v.get('act_ref')) is not str or type(v.get('surface')) is not dict
                or v.get('not_own_act_or_other_motive_inferred') is not True
                or q.get('id')!=stable_id('object_experience',{'actor':aid,'event':ev,'cue':cue,'object':obj})):
            continue
        paths=[p for p in rows('evidence_paths') if p.get('event')==ev and p.get('experience_ref')==ex]
        if len(paths)!=1:continue
        path=paths[0]
        if (cue not in path.get('received_cue_refs',[]) or 'visual' not in qualified_modalities(aid,path)
                or [cue,'visual'] not in path.get(FIELD,{}).get('received_sign_modalities',[])
                or not any(c.get('ref')==cue and c.get('kind')==q.get('source_kind')
                    and c.get('source_actor')==v.get('source_actor_as_received')
                    for c in path.get('lived_affect_signs_analytic_only',[]))):continue
        out.append({'encounter_ref':q['id'],'encounter_digest':digest(q),
            'experience_ref':ex,'event_ref':ev,'own_attempt_as_felt':q.get('personally_attempted_operation'),
            'received_material_variation':copy(v)})
    return out[-limit:] if limit is not None else out


def _qualified_variation(owner,obj,basis,event_ref,experience_ref,*,limit=12):
    if (type(basis) is not list or not 2<=len(basis)<=12
            or any(type(x) is not str for x in basis) or len(basis)!=len(set(basis))):return None
    selected=[q for q in _material_variation_course(owner,obj,limit=limit) if q['encounter_ref'] in basis]
    if ([q['encounter_ref'] for q in selected]!=basis
            or len({q['event_ref'] for q in selected})<2
            or selected[-1]['event_ref']!=event_ref or selected[-1]['experience_ref']!=experience_ref
            or len({digest(q['received_material_variation']['surface']) for q in selected})<2):return None
    return selected


def possible_object_investments(actor,experience):
    """An LLM may abduce, select none, or preserve opposed interpretations."""
    if actor.get('id')!=experience.get('actor'):
        raise ValueError('OBJECT_PROPOSAL_FOREIGN_ACTOR')
    received={c.get('material_object_ref') for c in
              experience.get('perceived_cues',[])
              if isinstance(c,dict) and
              type(c.get('material_object_ref')) is str}
    proposals=[]
    for obj in sorted(received):
        episodes=[x for x in actor.get('object_encounters',[])
                  if x.get('material_object_ref')==obj]
        if not episodes:continue
        proposals.append({
            'material_object_ref':obj,
            'first_person_source_refs':[x['id'] for x in episodes[-12:]],
            'actual_first_person_operations':[
                x.get('personally_attempted_operation') for x in episodes[-12:]],
            'own_received_material_variation_course':_material_variation_course(actor,obj),
            'historically_possible_play_trial_investments':material_play_investment_bases(actor,obj,
                episodes[-1]['event_ref'],experience.get('ref'))[-12:],
            'historically_possible_play_reconstitutions':possible_material_play_reconstitutions(actor,obj,
                episodes[-1]['event_ref'],experience.get('ref')),
            'historically_possible_cross_object_play_meanings':possible_cross_object_play_meanings(actor,obj,
                episodes[-1]['event_ref'],experience.get('ref')),
            'candidate_meanings':['SUSTAIN','WITHHOLD','UNRESOLVED',
                                  'NO_DURABLE_ACQUISITION'],
            'recipient_not_required_to_love_own_work':True,
            'producer_not_assumed_owner':True,
            'inferences_about_past_causes':'UNRESOLVED',
            'scientific_rule':'NOT_ESTABLISHED',
            'grade':GRADE,
        })
    return proposals[:6]


def _material_play_end_bases(owner,obj,event_ref,experience_ref,*,limit=12,pair=None):
    """An actor's performed play and a later, independently made variation.

    Reuse the personally received visual material course. A witnessing
    actor need not have attempted anything in the second event, so do not
    manufacture a personally lived attempt episode for that reception.
    This is a qualified possible end, not proof of a new desire.
    """
    from .ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    def rows(key):return owner.get(key,[]) if isinstance(owner,dict) else getattr(owner,key,[])
    course=_material_variation_course(owner,obj,limit=limit)
    if pair is not None:
        course=[q for q in course if q['encounter_ref'] in pair]
    ids=[q['encounter_ref'] for q in course]
    if len(ids)!=len(set(ids)):return []
    positions={ref:i for i,ref in enumerate(ids)}
    encounters={}
    for q in rows('object_encounters'):
        rid=q.get('id')
        if rid not in positions:continue
        if rid in encounters:return []
        encounters[rid]=q
    current=[q for q in course if q['event_ref']==event_ref and q['experience_ref']==experience_ref]
    earlier=[]
    for q in course:
        ev=q['event_ref'];ex=q['experience_ref'];v=q['received_material_variation']
        if ev==event_ref:continue
        op=q['own_attempt_as_felt'];enc=encounters[q['encounter_ref']]
        if (type(op) is not str or op not in MATERIAL_PLAY_ACTIVITIES
                or v.get('source_actor_as_received')!=aid
                or enc.get('source_kind')!='performed_'+op.lower()):continue
        cue=enc['perceived_cue_ref']
        ps=[x for x in rows('participation_history') if x.get('id')==stable_id('participation',{
            'actor':aid,'event':ev,'experience':ex,'operation':op})
            and x.get('actor')==aid and x.get('event_ref')==ev and x.get('experience_ref')==ex
            and x.get('own_attempted_operation')==op and x.get('own_status')=='PERFORMED'
            and cue in x.get('received_cue_refs',[])]
        es=[x for x in rows('lived_genesis_episodes') if x.get('id')==stable_id('personally_lived_genesis_episode',{
            'actor':aid,'event':ev,'experience':ex})
            and x.get('actor')==aid and x.get('event_ref')==ev and x.get('experience_ref')==ex
            and x.get('actor_felt_attempt')==op and x.get('unfinished_own_activity') is False
            and cue in x.get('received_sign_refs',[])]
        if len(ps)!=1 or len(es)!=1 or ps[0].get('experienced_clock')!=es[0].get('clock'):continue
        earlier.append((q,ps[0],es[0]))
    out=[]
    for later in current:
        v=later['received_material_variation'];enc=encounters[later['encounter_ref']]
        other=v.get('source_actor_as_received')
        if (type(other) is not str or not other or other==aid
                or enc.get('source_kind') not in {'performed_'+op.lower() for op in MATERIAL_PLAY_ACTIVITIES}):continue
        for prior,part,episode in earlier:
            # The receipt ledger order is historical order. The second
            # event may be a pure observation, not an own attempted act.
            if positions[prior['encounter_ref']]>=positions[later['encounter_ref']]:continue
            prev=prior['received_material_variation']
            if prev['act_ref']==v['act_ref'] or prev['surface']==v['surface']:continue
            basis={'actor':aid,'material_object_ref':obj,'origin_event':event_ref,
                'origin_experience_ref':experience_ref,'perceived_cue_ref':enc['perceived_cue_ref'],
                'earlier_own_encounter':copy(prior),'earlier_participation_ref':part['id'],
                'earlier_participation_digest':digest(part),'earlier_episode_ref':episode['id'],
                'earlier_episode_digest':digest(episode),'later_other_encounter':copy(later),
                'other_as_received':other,'not_shared_intention_or_world_permission':True}
            out.append({'id':stable_id('material_play_end_basis',basis),**basis})
    return out


def possible_material_play_end_bases(actor,experience,event_ref):
    if actor.get('id')!=experience.get('actor'):return []
    received=[q for q in experience.get('perceived_cues',[]) if isinstance(q,dict)
              and type(q.get('material_object_ref')) is str]
    out=[]
    for obj in sorted({q['material_object_ref'] for q in received}):
        for b in _material_play_end_bases(actor,obj,event_ref,experience.get('ref')):
            if any(q.get('id')==b['perceived_cue_ref'] and q.get('material_object_ref')==obj
                   and q.get('source_actor')==b['other_as_received'] for q in received):
                out.append(b)
    return out[-12:]


def material_play_end_standing(owner,end):
    """Loss of either operative historical source does not erase the raw end."""
    b=end.get('material_play_end_basis')
    if type(b) is not dict:return False
    obj=end.get('origin_material_object_ref')
    if (type(obj) is not str or end.get('origin_event')!=b.get('origin_event')
            or end.get('experience_ref')!=b.get('origin_experience_ref')
            or end.get('actor_perceived_cue_ref')!=b.get('perceived_cue_ref')
            or obj!=b.get('material_object_ref')):return False
    from .ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
    means=end.get('possible_means')
    if (type(means) is not list or not means or any(type(op) is not str or op not in MATERIAL_PLAY_ACTIVITIES for op in means)
            or len(means)!=len(set(means)) or end.get('genesis_family') is not None
            or any(end.get(k) is not None for k in ('ordinary_course_end_basis',
                'incidental_object_end_basis','origin_ambient_feature_ref'))):return False
    # Exact historical witnesses, not a moving last-N window, govern
    # already acquired standing. The proposal projection alone is bounded.
    a=b.get('earlier_own_encounter');z=b.get('later_other_encounter')
    if type(a) is not dict or type(z) is not dict:return False
    pair=(a.get('encounter_ref'),z.get('encounter_ref'))
    if not all(type(x) is str and x for x in pair) or pair[0]==pair[1]:return False
    return b in _material_play_end_bases(owner,obj,b['origin_event'],b['origin_experience_ref'],limit=None,pair=pair)


def _performed_material_course(owner,variation,op,*,trial=None):
    """Join actual personal operation, received variation and frozen selection."""
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    def rows(key):return owner.get(key,[]) if isinstance(owner,dict) else getattr(owner,key,[])
    ev=variation['event_ref'];ex=variation['experience_ref']
    matches=[q for q in rows('object_encounters') if q.get('id')==variation['encounter_ref']]
    if len(matches)!=1:return None
    enc=matches[0];cue=enc['perceived_cue_ref']
    if (variation.get('own_attempt_as_felt')!=op
            or variation['received_material_variation'].get('source_actor_as_received')!=aid
            or enc.get('source_kind')!='performed_'+op.lower()):return None
    paths=[p for p in rows('evidence_paths') if p.get('event')==ev and p.get('experience_ref')==ex]
    ps=[q for q in rows('participation_history') if q.get('id')==stable_id('participation',{
        'actor':aid,'event':ev,'experience':ex,'operation':op})
        and q.get('actor')==aid and q.get('event_ref')==ev and q.get('experience_ref')==ex
        and q.get('own_attempted_operation')==op and q.get('own_status')=='PERFORMED'
        and cue in q.get('received_cue_refs',[])]
    es=[q for q in rows('lived_genesis_episodes') if q.get('id')==stable_id('personally_lived_genesis_episode',{
        'actor':aid,'event':ev,'experience':ex})
        and q.get('actor')==aid and q.get('event_ref')==ev and q.get('experience_ref')==ex
        and q.get('actor_felt_attempt')==op and q.get('unfinished_own_activity') is False
        and cue in q.get('received_sign_refs',[])]
    if len(paths)!=1 or len(ps)!=1 or len(es)!=1:return None
    path=paths[0];part=ps[0];episode=es[0];clock=episode.get('clock')
    if (type(clock) is not int or part.get('experienced_clock')!=clock
            or path.get('own_action')!=op or path.get('selected_project_refs')!=[]
            or episode.get('selected_project_refs')!=[]):return None
    option=path.get('practical_option_ref')
    if (type(option) is not str or episode.get('selected_practical_option_ref')!=option):return None
    prior=path.get('provisional_end_trial_ref_analytic_only')
    if trial is not None:
        if (prior!=trial.get('original_situated_trial_ref') or not prior
                or episode.get('selected_possible_end_trial_ref')!=prior
                or option!=trial.get('selected_occasion_option_ref')
                or cue not in trial.get('received_sign_refs',[])):return None
        terms=trial.get('selected_occasion_terms')
        request=trial.get('selected_occasion_world_request')
    else:
        if prior is not None or episode.get('selected_possible_end_trial_ref') is not None:return None
        selected=path.get('selected_material_play_course_analytic_only')
        if (type(selected) is not dict or selected.get('option_id')!=option
                or selected.get('selection_status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'):return None
        terms=selected.get('occasion_terms');request=selected.get('world_request')
    if (type(terms) is not dict or terms.get('activity')!=op
            or terms.get('activity_object_ref')!=enc.get('material_object_ref')
            or type(request) is not dict or request.get('operation')!=op
            or request.get('addressed_party_ref') is not None
            or type(request.get('material_object_ref')) is not str):return None
    return {'encounter':copy(variation),'cue_ref':cue,'clock':clock,'option_ref':option,
        'occasion_terms':copy(terms),'world_request':copy(request),
        'participation_ref':part['id'],'participation_digest':digest(part),
        'episode_ref':episode['id'],'episode_digest':digest(episode)}


def material_play_investment_bases(owner,obj,event_ref,experience_ref,*,limit=12):
    """A real trial and a distinct later independent play can become value.

    Earlier origin standing, actual attempted/received material act, and
    present own selection are all necessary. None mandates a new attitude.
    """
    from .ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    def rows(key):return owner.get(key,[]) if isinstance(owner,dict) else getattr(owner,key,[])
    current=[q for q in _material_variation_course(owner,obj,limit=limit)
             if q['event_ref']==event_ref and q['experience_ref']==experience_ref]
    # Prior exact trials are never lost merely because later history grows.
    all_rows=_material_variation_course(owner,obj,limit=None)
    out=[]
    for q in current:
        op=q.get('own_attempt_as_felt')
        if type(op) is not str or op not in MATERIAL_PLAY_ACTIVITIES:continue
        later=_performed_material_course(owner,q,op)
        if not later:continue
        for end in rows('possible_ends'):
            if (end.get('origin_material_object_ref')!=obj or not material_play_end_standing(owner,end)
                    or op not in end.get('possible_means',[])):continue
            for trial in end.get('trial_history',[]):
                ev=trial.get('event_ref');ex=trial.get('experience_ref');tid=trial.get('original_situated_trial_ref')
                if (trial.get('actor_experienced_status')!='PERFORMED' or ev in (event_ref,end['origin_event'])
                        or trial.get('operation')!=op or trial.get('source_material_object_ref')!=obj
                        or trial.get('eliciting_possible_end_ref')!=end.get('id')
                        or trial.get('original_end_origin_event')!=end['origin_event']
                        or type(tid) is not str or trial.get('id')!=stable_id('lived_end_trial',{
                            'actor':aid,'possible_end':end['id'],'event':ev,'option':tid})):continue
                for prior in all_rows:
                    if prior['event_ref']!=ev or prior['experience_ref']!=ex:continue
                    earlier=_performed_material_course(owner,prior,op,trial=trial)
                    if (not earlier or earlier['clock']>=later['clock']
                            or earlier['world_request']['material_object_ref']==later['world_request']['material_object_ref']
                            or prior['received_material_variation']['act_ref']==q['received_material_variation']['act_ref']):continue
                    basis={'actor':aid,'material_object_ref':obj,'origin_event':event_ref,
                        'origin_experience_ref':experience_ref,'possible_end_ref':end['id'],
                        'end_origin_basis_ref':end['material_play_end_basis']['id'],
                        'trial_ref':trial['id'],'trial_digest':digest(trial),'prior_trial_course':earlier,
                        'later_independent_course':later,'not_motive_fulfillment_or_world_permission':True}
                    out.append({'id':stable_id('material_play_investment_basis',basis),**basis})
    return out


def play_material_exercise_choices(rows,alternative):
    """Particular elected investment, not an explanation of why play occurs."""
    from .ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
    terms=alternative.get('occasion_terms') or {};req=alternative.get('world_request') or {}
    op=alternative.get('operation');obj=terms.get('activity_object_ref')
    if (type(op) is not str or op not in MATERIAL_PLAY_ACTIVITIES
            or alternative.get('grounds_status')!='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION'
            or alternative.get('occasion_basis')!='OWN_INSPECTED_PUBLIC_TERMS'
            or alternative.get('project_id') is not None or req.get('addressed_party_ref') is not None
            or req.get('operation')!=op or type(req.get('material_object_ref')) is not str
            or terms.get('activity')!=op or type(obj) is not str):return []
    return [{'investment_ref':q['id'],'investment_digest':digest(q),'orientation':q['orientation'],
             **({'cross_object_play_meaning':q.get('cross_object_play_meaning'),
                 'meaning_not_verified_causal_explanation':True} if 'cross_object_play_basis' in q else {}),
             **({'affect_play_meaning':q.get('affect_play_meaning'),
                 'meaning_not_verified_causal_explanation':True} if 'material_affect_play_basis' in q else {}),
             'not_resolution_of_other_investments':True}
            for q in rows if q.get('actor')==alternative.get('actor')
            and q.get('material_object_ref')==obj and q.get('status')=='ACTIVE'
            and _is_material_play_source(q)]


def freeze_material_play_exercise(actor,alternative,location,clock,*,selected_investment_ref):
    if (type(selected_investment_ref) is not str or not selected_investment_ref
            or alternative.get('actor')!=actor['id'] or alternative.get('as_of_clock')!=clock):return None
    rows=[q for q in actor.get('material_investments',[]) if q.get('id')==selected_investment_ref]
    if len(rows)!=1:return None
    row=rows[0];choices=play_material_exercise_choices(rows,alternative)
    if any(k in row and row[k].get('location')!=location for k in ('cross_object_play_basis','material_affect_play_basis')):return None
    if (len(choices)!=1 or choices[0] not in alternative.get('material_exercise_choices',[])
            or row['id'] not in alternative.get('source_investment_refs',[])
            or not material_investment_standing(actor,row)):return None
    b={'actor':actor['id'],'material_object_ref':row['material_object_ref'],
        'location':location,'as_of_clock':clock,'option_ref':alternative['option_id'],
        'operation':alternative['operation'],'investment_ref':row['id'],'investment_digest':digest(row),
        'orientation':row['orientation'],'world_request':copy(alternative['world_request']),
        'occasion_terms':copy(alternative['occasion_terms']),
        'not_a_causal_self_explanation':True}
    return {'id':stable_id('selected_material_play_exercise',b),**b}


def _material_play_reconstitution_pairs(owner,obj,event_ref,experience_ref,*,limit=12,expected=None):
    """Exact local source pairs; parent standing is a separate iterative read.

    Only a genuinely selected and performed exercise can support this route.
    Later receipt of another's materially different act need not be own action.
    The child investment coexists with its parent, even if they conflict.
    """
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    def rows(k):return owner.get(k,[]) if isinstance(owner,dict) else getattr(owner,k,[])
    from .ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
    course=_material_variation_course(owner,obj,limit=None)
    ids=[q['encounter_ref'] for q in course]
    if len(ids)!=len(set(ids)):return []
    positions={ref:i for i,ref in enumerate(ids)}
    current=[q for q in (course[-limit:] if limit is not None else course)
             if q['event_ref']==event_ref and q['experience_ref']==experience_ref]
    encounters={q['id']:q for q in rows('object_encounters') if q.get('id') in positions}
    if sum(q.get('id') in positions for q in rows('object_encounters'))!=len(encounters):return []
    out=[]
    for path in rows('evidence_paths'):
        selected=path.get('selected_material_play_exercise_analytic_only')
        if type(selected) is not dict or (expected is not None and selected!=expected.get('selected_exercise')):continue
        if (selected.get('id')!=stable_id('selected_material_play_exercise',{k:v for k,v in selected.items() if k!='id'})
                or selected.get('actor')!=aid or selected.get('material_object_ref')!=obj
                or selected.get('not_a_causal_self_explanation') is not True
                or type(selected.get('as_of_clock')) is not int):continue
        op=selected.get('operation')
        if type(op) is not str or op not in MATERIAL_PLAY_ACTIVITIES:continue
        parents=[q for q in rows('material_investments') if q.get('id')==selected.get('investment_ref')]
        if len(parents)!=1:continue
        parent=parents[0]
        if (parent.get('actor')!=aid or parent.get('material_object_ref')!=obj or parent.get('status')!='ACTIVE'
                or parent.get('orientation')!=selected.get('orientation') or digest(parent)!=selected.get('investment_digest')
                or not _is_material_play_source(parent)):continue
        for prior in course:
            if prior['event_ref']!=path.get('event') or prior['experience_ref']!=path.get('experience_ref'):continue
            exercise=_performed_material_course(owner,prior,op)
            if (not exercise or exercise['option_ref']!=selected.get('option_ref')
                    or exercise['clock']!=selected['as_of_clock']+1
                    or exercise['world_request']!=selected.get('world_request')
                    or exercise['occasion_terms']!=selected.get('occasion_terms')
                    or parent.get('origin_event')==prior['event_ref']):continue
            episodes=[q for q in rows('lived_genesis_episodes') if q.get('id')==exercise['episode_ref']]
            if len(episodes)!=1 or episodes[0].get('location')!=selected.get('location'):continue
            parent_positions=[positions[q] for q in parent.get('source_personal_encounter_refs',[]) if q in positions]
            if not parent_positions or max(parent_positions)>=positions[prior['encounter_ref']]:continue
            for later in current:
                v=later['received_material_variation'];prev=prior['received_material_variation']
                other=v.get('source_actor_as_received');enc=encounters[later['encounter_ref']]
                if (positions[later['encounter_ref']]<=positions[prior['encounter_ref']]
                        or later['event_ref']==prior['event_ref'] or type(other) is not str or not other or other==aid
                        or enc.get('source_kind') not in {'performed_'+x.lower() for x in MATERIAL_PLAY_ACTIVITIES}
                        or v['act_ref']==prev['act_ref'] or v['surface']==prev['surface']):continue
                b={'actor':aid,'material_object_ref':obj,'origin_event':event_ref,
                    'origin_experience_ref':experience_ref,'prior_investment_ref':parent['id'],
                    'prior_investment_digest':digest(parent),'selected_exercise':copy(selected),
                    'actual_exercise':exercise,'later_other_encounter':copy(later),
                    'other_as_received':other,**_affect_play_source_meaning(parent),
                    'not_inferred_cause_or_necessary_revaluation':True}
                basis={'id':stable_id('material_play_reconstitution_basis',b),**b}
                if expected is None or basis==expected:out.append((basis,parent))
    return out


def possible_material_play_reconstitutions(owner,obj,event_ref,experience_ref):
    read=_material_standing_reader(owner)
    return [b for b,parent in _material_play_reconstitution_pairs(owner,obj,event_ref,experience_ref)
            if read(parent)][-12:]


def _cross_object_play_pairs(owner,obj,event_ref,experience_ref,*,limit=12,expected=None):
    """Earlier actually exercised concern as possible constituent of new meaning.

    Require distinct independently performed receiving activity. Do not infer
    object equivalence, transfer of ability, identical value or causal motive.
    """
    from .ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    def rows(key):return owner.get(key,[]) if isinstance(owner,dict) else getattr(owner,key,[])
    ids=[q.get('id') for q in rows('object_encounters')]
    if len(ids)!=len(set(ids)):return []
    positions={ref:i for i,ref in enumerate(ids)}
    current=[q for q in _material_variation_course(owner,obj,limit=limit)
             if q['event_ref']==event_ref and q['experience_ref']==experience_ref]
    if not current:return []
    out=[]
    for path in rows('evidence_paths'):
        selected=path.get('selected_material_play_exercise_analytic_only')
        if type(selected) is not dict or (expected is not None and selected!=expected.get('selected_exercise')):continue
        source=selected.get('material_object_ref');operation=selected.get('operation')
        if (type(source) is not str or source==obj or type(operation) is not str
                or operation not in MATERIAL_PLAY_ACTIVITIES
                or selected.get('actor')!=aid or type(selected.get('as_of_clock')) is not int
                or selected.get('not_a_causal_self_explanation') is not True
                or selected.get('id')!=stable_id('selected_material_play_exercise',{k:v for k,v in selected.items() if k!='id'})):continue
        parents=[q for q in rows('material_investments') if q.get('id')==selected.get('investment_ref')]
        if len(parents)!=1:continue
        parent=parents[0]
        if (parent.get('actor')!=aid or parent.get('material_object_ref')!=source
                or parent.get('status')!='ACTIVE' or parent.get('orientation')!=selected.get('orientation')
                or digest(parent)!=selected.get('investment_digest')
                or not _is_material_play_source(parent)):continue
        refs=parent.get('source_personal_encounter_refs',[])
        if type(refs) is not list or not refs or any(type(q) is not str or q not in positions for q in refs):continue
        for prior in _material_variation_course(owner,source,limit=None):
            if (prior['event_ref']!=path.get('event') or prior['experience_ref']!=path.get('experience_ref')
                    or parent.get('origin_event')==prior['event_ref'] or max(positions[q] for q in refs)>=positions[prior['encounter_ref']]):continue
            exercise=_performed_material_course(owner,prior,operation)
            if (not exercise or exercise['clock']!=selected['as_of_clock']+1 or exercise['option_ref']!=selected.get('option_ref')
                    or exercise['world_request']!=selected.get('world_request')
                    or exercise['occasion_terms']!=selected.get('occasion_terms')):continue
            es=[q for q in rows('lived_genesis_episodes') if q.get('id')==exercise['episode_ref']]
            if len(es)!=1 or es[0].get('location')!=selected.get('location'):continue
            for later in current:
                op=later.get('own_attempt_as_felt')
                if (type(op) is not str or op not in MATERIAL_PLAY_ACTIVITIES
                        or prior['event_ref']==event_ref or positions[prior['encounter_ref']]>=positions[later['encounter_ref']]):continue
                receiving=_performed_material_course(owner,later,op)
                if (not receiving or exercise['clock']>=receiving['clock']
                        or exercise['world_request']['material_object_ref']==receiving['world_request']['material_object_ref']
                        or prior['received_material_variation']['act_ref']==later['received_material_variation']['act_ref']):continue
                rs=[q for q in rows('lived_genesis_episodes') if q.get('id')==receiving['episode_ref']]
                if len(rs)!=1 or type(rs[0].get('location')) is not str:continue
                b={'actor':aid,'material_object_ref':obj,'source_material_object_ref':source,
                    'origin_event':event_ref,'origin_experience_ref':experience_ref,'location':rs[0]['location'],
                    'prior_investment_ref':parent['id'],'prior_investment_digest':digest(parent),
                    'selected_exercise':copy(selected),'actual_source_exercise':exercise,'actual_receiving_activity':receiving,
                    **({'prior_cross_object_play_meaning':parent.get('cross_object_play_meaning')} if 'cross_object_play_basis' in parent else {}),
                    **_affect_play_source_meaning(parent),
                    'not_equivalence_transfer_or_necessary_meaning':True}
                basis={'id':stable_id('cross_object_play_basis',b),**b}
                if expected is None or expected==basis:out.append((basis,parent))
    return out


def possible_cross_object_play_meanings(owner,obj,event_ref,experience_ref):
    read=_material_standing_reader(owner)
    return [b for b,parent in _cross_object_play_pairs(owner,obj,event_ref,experience_ref) if read(parent)][-12:]


def material_affect_play_bases(owner,obj,event_ref,experience_ref,*,expected=None):
    """A later actual elected play course under a particular prior valuation.

    Co-recruitment is not proof of motive or use. The new concern is a
    separate acquisition, not a revision of either remembered concern.
    Restrict the initial entrance to the qualified cross-object pair affect.
    """
    from .expectation_afterlife import lived_affect_standing
    from .ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    def get(k,default):return owner.get(k,default) if isinstance(owner,dict) else getattr(owner,k,default)
    paths=[p for p in get('evidence_paths',[]) if p.get('event')==event_ref and p.get('experience_ref')==experience_ref]
    if len(paths)!=1:return []
    path=paths[0];out=[]
    refs=path.get('pre_event_affective_recruitment_analytic_only',[])
    if type(refs) is not list or any(type(q) is not str for q in refs) or len(set(refs))!=len(refs):return []
    forms=get('forms',{})
    # Avoid scanning the variation history for every ordinary object if
    # none of its particular valuations was recruited before this event.
    def particular(fid):
        f=forms.get(fid);a=f.get('lived_affect') if isinstance(f,dict) else None
        b=a.get('basis') if isinstance(a,dict) else None
        s=b.get('material_affect_scope') if isinstance(b,dict) else None
        return (isinstance(s,dict) and s.get('material_object_ref')==obj
                and b.get('source_kind')=='PRIVATE_COMPARISON'
                and isinstance(s.get('cross_object_ancestry'),dict))
    refs=[fid for fid in refs if particular(fid)]
    if not refs:return []
    for variation in _material_variation_course(owner,obj,limit=None):
        if variation.get('event_ref')!=event_ref or variation.get('experience_ref')!=experience_ref:continue
        op=variation.get('own_attempt_as_felt')
        if type(op) is not str or op not in MATERIAL_PLAY_ACTIVITIES:continue
        course=_performed_material_course(owner,variation,op)
        if not course:continue
        eps=[q for q in get('lived_genesis_episodes',[]) if q.get('id')==course['episode_ref']]
        if len(eps)!=1 or type(eps[0].get('location')) is not str:continue
        loc=eps[0]['location']
        for fid in refs:
            if expected is not None and fid!=expected.get('affect_ref'):continue
            f=forms.get(fid,{})
            affect=f.get('lived_affect') or {};b=affect.get('basis') or {};scope=b.get('material_affect_scope')
            if (f.get('actor')!=aid or f.get('id')!=fid or affect.get('id')!=fid
                    or b.get('source_kind')!='PRIVATE_COMPARISON' or type(scope) is not dict
                    or type(scope.get('cross_object_ancestry')) is not dict or scope.get('material_object_ref')!=obj
                    or type(b.get('clock')) is not int or b['clock']>=course['clock']
                    or b.get('location')!=loc or not lived_affect_standing(owner,f)):continue
            record={'actor':aid,'material_object_ref':obj,'origin_event':event_ref,
                    'origin_experience_ref':experience_ref,'location':loc,'affect_ref':fid,
                    'affect_constitution_digest':digest(affect),'material_affect_scope':copy(scope),
                    'later_independent_course':course,'receiving_path_digest':digest(path),
                    'not_necessary_causal_use_or_revision':True}
            basis={'id':stable_id('material_affect_play_basis',record),**record}
            if expected is None or basis==expected:out.append(basis)
    # Historical standing uses exact expected basis, independent of roster bound.
    return out[-8:] if expected is None else out


def _revisable_material_basis(record):
    bases=[record[k] for k in ('material_revision_basis','open_material_basis',
            'reciprocal_material_basis','own_product_reencounter_basis') if k in record]
    if len(bases)!=1 or any(k in record for k in ('material_variation_basis',
            'material_play_investment_basis','material_play_reconstitution_basis','cross_object_play_basis')):return None
    b=bases[0]
    if not isinstance(b,dict):return None
    t=b.get('later_inspection') or {};clock=t.get('clock');site=b.get('location')
    return (site,clock) if isinstance(site,str) and type(clock) is int else None


def _revision_exercise(orientation):
    return {'SUSTAIN':'REPAIR','WITHHOLD':'INSPECT','UNRESOLVED':'INSPECT'}.get(orientation)


def material_exercise_choices(rows,alternative,location,clock):
    """Issue distinct historically available concerns, not a winning orientation."""
    if (alternative.get('project_id') is not None
            or alternative.get('grounds_status')!='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE'):
        return []
    operation=alternative.get('operation')
    obj=alternative.get('world_request',{}).get('material_object_ref')
    if operation not in ('REPAIR','INSPECT') or not isinstance(obj,str):return []
    from .types import digest
    out=[]
    for r in rows:
        scope=_revisable_material_basis(r)
        if (not scope or r.get('status')!='ACTIVE' or r.get('material_object_ref')!=obj
                or scope[0]!=location or scope[1]>clock or _revision_exercise(r.get('orientation'))!=operation):continue
        out.append({'investment_ref':r['id'],'investment_digest':digest(r),'orientation':r['orientation'],
                    'not_resolution_of_other_investments':True})
    return out


def freeze_open_material_exercise(actor,alternative,location,clock,*,selected_investment_ref=None):
    """An exact selected material exercise can retain a standing particular investment.

    Availability at selection is not a report of why the actor chose it.
    """
    from .types import digest
    refs=alternative.get('source_investment_refs',[])
    directions=alternative.get('acquired_object_orientations',[]);operation=alternative.get('operation')
    explicit=selected_investment_ref is not None
    if not explicit:
        if len(directions)!=1 or len(refs)!=1 or operation!=_revision_exercise(directions[0]):return None
        selected_investment_ref=refs[0]
    if (operation not in ('REPAIR','INSPECT') or alternative.get('project_id') is not None
            or alternative.get('grounds_status')!='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE'
            or selected_investment_ref not in refs):return None
    rows=[r for r in actor.get('material_investments',[]) if r.get('id')==selected_investment_ref]
    if len(rows)!=1:return None
    r=rows[0];obj=alternative['world_request'].get('material_object_ref')
    qualified=material_exercise_choices(rows,alternative,location,clock)
    if (len(qualified)!=1 or r.get('actor')!=actor['id'] or r.get('orientation') not in directions
            or not material_investment_standing(actor,r)):return None
    if explicit and qualified[0] not in alternative.get('material_exercise_choices',[]):return None
    b={'actor':actor['id'],'object_ref':obj,'location':location,'as_of_clock':clock,
       'option_ref':alternative['option_id'],'investment_ref':r['id'],'investment_digest':digest(r),
       **({'operation':operation} if operation!='REPAIR' else {}),
       **({'explicit_selected_investment_ref':selected_investment_ref} if explicit else {}),
       'not_a_causal_self_explanation':True}
    return {'id':stable_id('selected_open_material_exercise',b),**b}


def _open_material_revision_pairs(owner,event_ref,experience_ref,*,investment_ref=None,expected_basis=None):
    """A later selected inspection can reconstitute one earlier investment.

    Earlier actual repair or inspection and later perception are distinct.
    This internal operation verifies the local receipt only. The caller must
    independently establish the returned parent's complete standing.
    """
    from .historical_new_direction import _view,_occurrence,_one
    from .types import digest
    a=_view(owner);aid=a['id'];records=owner.get('material_investments',[]) if isinstance(owner,dict) else owner.material_investments
    q=_one([r for r in a['object_encounters'] if r.get('actor')==aid and r.get('event_ref')==event_ref
            and r.get('experience_ref')==experience_ref and r.get('source_kind')=='performed_inspect'])
    if not q:return []
    obj=q['material_object_ref'];later=_occurrence(a,event_ref,experience_ref,'INSPECT',obj,q['perceived_cue_ref'])
    if not later:return []
    out=[]
    for p in a['evidence_paths']:
        b=p.get('selected_open_material_exercise_analytic_only')
        if expected_basis is not None and b!=expected_basis.get('selected_exercise'):continue
        if (not isinstance(b,dict) or b.get('id')!=stable_id('selected_open_material_exercise',{k:v for k,v in b.items() if k!='id'})
                or b.get('actor')!=aid or b.get('object_ref')!=obj or b.get('location')!=later['location']
                or ('explicit_selected_investment_ref' in b and b['explicit_selected_investment_ref']!=b.get('investment_ref'))
                or (investment_ref is not None and b.get('investment_ref')!=investment_ref)):continue
        r=_one([r for r in records if r.get('id')==b.get('investment_ref')])
        scope=_revisable_material_basis(r) if r else None;operation=b.get('operation','REPAIR')
        if (not scope or operation!=_revision_exercise(r.get('orientation'))
                or operation not in ('REPAIR','INSPECT') or r.get('material_object_ref')!=obj
                or scope[0]!=later['location'] or type(b.get('as_of_clock')) is not int
                or not scope[1]<=b['as_of_clock']<later['clock']-1
                or digest(r)!=b.get('investment_digest')):continue
        seen=_one([q for q in a['object_encounters'] if q.get('actor')==aid and q.get('event_ref')==p.get('event')
                and q.get('experience_ref')==p.get('experience_ref') and q.get('material_object_ref')==obj
                and q.get('source_kind')=='performed_'+operation.lower()])
        if not seen:continue
        exercise=_occurrence(a,p['event'],p['experience_ref'],operation,obj,seen['perceived_cue_ref'])
        if (not exercise or exercise['option_ref']!=b.get('option_ref') or exercise['location']!=later['location']
                or exercise['clock']!=b['as_of_clock']+1
                or not scope[1]<exercise['clock']<later['clock']):continue
        x={'actor':aid,'material_object_ref':obj,'location':later['location'],'prior_investment_ref':r['id'],
           'prior_investment_digest':digest(r),'selected_exercise':copy(b),
           ('actual_repair' if operation=='REPAIR' else 'actual_inspection_exercise'):exercise,'later_inspection':later,
           'not_automatic_satisfaction_or_verified_causal_explanation':True,'grade':GRADE}
        row={'id':stable_id('open_material_revision_basis',x),**x}
        if expected_basis is None or expected_basis==row:out.append((row,r))
    return out


def open_material_revision_sources(owner,event_ref,experience_ref,*,investment_ref=None,_seen=frozenset(),_reader=None):
    read=_reader if _reader is not None else _material_standing_reader(owner)
    return [b for b,parent in _open_material_revision_pairs(owner,event_ref,experience_ref,investment_ref=investment_ref)
            if read(parent,_seen)]


def possible_open_material_revisions(actor,experience,event_ref):
    if experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED':return []
    read=_material_standing_reader(actor)
    replaced={r['material_revision_basis']['prior_investment_ref'] for r in actor.get('material_investments',[])
              if 'material_revision_basis' in r and read(r)}
    return [{'basis_ref':b['id'],'material_object_ref':b['material_object_ref'],'prior_investment_ref':b['prior_investment_ref'],
             'possible_orientations':sorted(ORIENTATIONS),'not_required_change_or_erasure':True}
            for b in open_material_revision_sources(actor,event_ref,experience['ref'],_reader=read) if b['prior_investment_ref'] not in replaced][-4:]


def qualify_open_material_revision(actor,experience,event_ref,candidate):
    from .historical_new_direction import _one
    if set(candidate)!={'kind','material_object_ref','orientation','personal_meaning','material_revision_basis_ref'}:
        raise ValueError('OPEN_MATERIAL_REVISION_FIELDS')
    offered=possible_open_material_revisions(actor,experience,event_ref)
    ref=candidate.get('material_revision_basis_ref');obj=candidate.get('material_object_ref');meaning=candidate.get('personal_meaning')
    if (not any(b['basis_ref']==ref and b['material_object_ref']==obj for b in offered)
            or not isinstance(meaning,str) or not meaning.strip() or len(meaning)>1000):raise ValueError('OPEN_MATERIAL_REVISION_UNQUALIFIED')
    b=_one([b for b in open_material_revision_sources(actor,event_ref,experience['ref']) if b['id']==ref])
    if not b:raise ValueError('OPEN_MATERIAL_REVISION_UNQUALIFIED')
    return b


def admit_material_investment(actor,experience,event_ref,candidate):
    if experience.get('actor')!=actor.get('id') or not event_ref:
        raise ValueError('OBJECT_INVESTMENT_FOREIGN_ACTOR')
    obj=candidate.get('material_object_ref')
    orientation=candidate.get('orientation')
    if type(obj) is not str or orientation not in ORIENTATIONS:
        raise ValueError('OBJECT_INVESTMENT_UNQUALIFIED')
    valid_cues=[x for x in experience.get('perceived_cues',[])
                if isinstance(x,dict) and
                x.get('material_object_ref')==obj and x.get('id')]
    if not valid_cues:
        raise ValueError('OBJECT_INVESTMENT_NOT_ACTOR_EXPERIENCED')
    prior=[x for x in actor.get('object_encounters',[])
           if x.get('material_object_ref')==obj and
           x.get('event_ref')==event_ref]
    if not prior:
        raise ValueError('OBJECT_INVESTMENT_NO_ACTUAL_PERSONAL_SOURCE')
    # Independently typed developmental sources must never be co-admitted
    # as one investment. Untyped ordinary investments remain lawful.
    typed=('material_variation_basis','material_play_investment_basis','material_play_reconstitution_basis',
           'material_revision_basis_ref','open_material_basis_ref','reciprocal_material_basis_ref',
           'own_product_reencounter_basis_ref')
    if 'own_product_reencounter_basis_ref' in candidate and sum(k in candidate for k in typed)!=1:
        raise ValueError('OWN_PRODUCT_REENCOUNTER_MIXED_BASIS')
    affect_play=None;affect_meaning=None
    if 'material_affect_play_basis' in candidate or 'affect_play_meaning' in candidate:
        if set(candidate)!={'kind','material_object_ref','orientation','material_affect_play_basis','affect_play_meaning'}:
            raise ValueError('MATERIAL_AFFECT_PLAY_MIXED_BASIS')
        affect_play=candidate.get('material_affect_play_basis');affect_meaning=candidate.get('affect_play_meaning')
        if (type(affect_play) is not dict or type(affect_meaning) is not str
                or not affect_meaning.strip() or len(affect_meaning)>512
                or affect_play not in material_affect_play_bases(actor,obj,event_ref,experience.get('ref'))):
            raise ValueError('MATERIAL_AFFECT_PLAY_NOT_QUALIFIED')
    variation_basis=None
    if 'material_variation_basis' in candidate:
        if any(k in candidate for k in ('material_revision_basis_ref','open_material_basis_ref','reciprocal_material_basis_ref','personal_meaning')):
            raise ValueError('OBJECT_VARIATION_MIXED_BASIS')
        variation_basis=_qualified_variation(actor,obj,candidate['material_variation_basis'],event_ref,experience.get('ref'))
        if variation_basis is None:raise ValueError('OBJECT_VARIATION_NOT_ACTUALLY_RECEIVED')
    play_basis=None
    if 'material_play_investment_basis' in candidate:
        if any(k in candidate for k in ('material_variation_basis','material_revision_basis_ref',
                'open_material_basis_ref','reciprocal_material_basis_ref','personal_meaning')):
            raise ValueError('MATERIAL_PLAY_INVESTMENT_MIXED_BASIS')
        play_basis=candidate['material_play_investment_basis']
        if type(play_basis) is not dict or play_basis not in material_play_investment_bases(actor,obj,event_ref,experience.get('ref'))[-12:]:
            raise ValueError('MATERIAL_PLAY_INVESTMENT_NOT_QUALIFIED')
    play_revision=None
    if 'material_play_reconstitution_basis' in candidate:
        if any(k in candidate for k in ('material_play_investment_basis','material_variation_basis',
                'material_revision_basis_ref','open_material_basis_ref','reciprocal_material_basis_ref','personal_meaning')):
            raise ValueError('MATERIAL_PLAY_RECONSTITUTION_MIXED_BASIS')
        play_revision=candidate['material_play_reconstitution_basis']
        if type(play_revision) is not dict or play_revision not in possible_material_play_reconstitutions(actor,obj,event_ref,experience.get('ref')):
            raise ValueError('MATERIAL_PLAY_RECONSTITUTION_NOT_QUALIFIED')
    cross=None;cross_meaning=None
    if 'cross_object_play_basis' in candidate or 'cross_object_play_meaning' in candidate:
        if any(k in candidate for k in ('material_play_investment_basis','material_play_reconstitution_basis',
                'material_variation_basis','material_revision_basis_ref','open_material_basis_ref',
                'reciprocal_material_basis_ref','own_product_reencounter_basis_ref','personal_meaning')):
            raise ValueError('CROSS_OBJECT_PLAY_MIXED_BASIS')
        cross=candidate.get('cross_object_play_basis');cross_meaning=candidate.get('cross_object_play_meaning')
        if (type(cross_meaning) is not str or not cross_meaning.strip() or len(cross_meaning)>512
                or type(cross) is not dict or cross not in possible_cross_object_play_meanings(actor,obj,event_ref,experience.get('ref'))):
            raise ValueError('CROSS_OBJECT_PLAY_NOT_QUALIFIED')
    reciprocal=None;open_basis=None;revision=None;reencounter=None
    if 'own_product_reencounter_basis_ref' in candidate:
        from .historical_productive_reciprocity import qualify_own_product_reencounter
        reencounter=qualify_own_product_reencounter(actor,experience,event_ref,candidate)
    elif 'material_revision_basis_ref' in candidate:
        revision=qualify_open_material_revision(actor,experience,event_ref,candidate)
    elif 'open_material_basis_ref' in candidate:
        from .functional_correspondence import qualify_open_material_meaning
        open_basis=qualify_open_material_meaning(actor,experience,event_ref,candidate)
    elif 'reciprocal_material_basis_ref' in candidate or 'personal_meaning' in candidate:
        from .historical_productive_reciprocity import qualify_reciprocal_material_meaning
        reciprocal=qualify_reciprocal_material_meaning(actor,experience,event_ref,candidate)
    # Admit incompatible affects separately; no forced coherent 'true attitude'.
    record={
        'id':stable_id('material_investment',{'actor':actor['id'],
              'event':event_ref,'object':obj,'orientation':orientation,
              'source':prior[-1]['id']}),
        'actor':actor['id'],'material_object_ref':obj,
        'orientation':orientation,'origin_event':event_ref,
        'experience_ref':experience.get('ref'),
        'source_personal_encounter_refs':[x['id'] for x in prior],
        **({'material_variation_basis':variation_basis} if variation_basis is not None else {}),
        **({'material_play_investment_basis':copy(play_basis)} if play_basis is not None else {}),
        **({'material_play_reconstitution_basis':copy(play_revision)} if play_revision is not None else {}),
        **({'cross_object_play_basis':copy(cross),'cross_object_play_meaning':cross_meaning} if cross is not None else {}),
        **({'material_affect_play_basis':copy(affect_play),'affect_play_meaning':affect_meaning} if affect_play is not None else {}),
        'self_understanding':'NOT_IMPUTED_BY_ANALYST',
        'actual_object_ownership':'WORLD_FACT_NOT_MODIFIED',
        'other_actor_investment':'UNKNOWN_AND_INDEPENDENT',
        'material_protection_right':'NOT_CONFERRED_BY_VALUE',
        'status':'ACTIVE','sourcefree_semantic_hypothesis':True,
        'grade':GRADE,
    }
    if reciprocal is not None:
        record.update(reciprocal_material_basis=reciprocal,personal_meaning=candidate['personal_meaning'],
                      personal_meaning_not_verified_explanation=True)
    if reencounter is not None:
        record.update(own_product_reencounter_basis=reencounter,personal_meaning=candidate['personal_meaning'],
                      personal_meaning_not_verified_explanation=True)
    if open_basis is not None:
        record.update(open_material_basis=open_basis,personal_meaning=candidate['personal_meaning'],
                      personal_meaning_not_verified_explanation=True)
    if revision is not None:
        record.update(material_revision_basis=revision,personal_meaning=candidate['personal_meaning'],
                      personal_meaning_not_verified_explanation=True)
    if any(x.get('id')==record['id'] for x in actor.get('material_investments',[])):
        raise ValueError('OBJECT_DUPLICATE_INVESTMENT')
    actor.setdefault('material_investments',[]).append(record)
    return {'kind':'INVEST_MATERIAL_OBJECT',
            'investment_ref':record['id'],
            'material_object_ref':obj,
            'not_a_public_description':True,'grade':GRADE}


def _local_material_investment_standing(owner, record):
    """An acquired meaning requires its own actual personal reception."""
    from .historical_productive_reciprocity import reciprocal_basis_standing
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    def rows(key):return owner.get(key,[]) if isinstance(owner,dict) else getattr(owner,key,[])
    obj=record.get('material_object_ref');ev=record.get('origin_event');ex=record.get('experience_ref')
    refs=record.get('source_personal_encounter_refs')
    if (record.get('actor')!=aid or record.get('orientation') not in ORIENTATIONS
            or not all(isinstance(x,str) and x for x in (obj,ev,ex))
            or not isinstance(refs,list) or not refs or not all(isinstance(x,str) for x in refs)
            or len(set(refs))!=len(refs)
            or record.get('id')!=stable_id('material_investment',{'actor':aid,'event':ev,
                'object':obj,'orientation':record['orientation'],'source':refs[-1]})):return False
    paths=[p for p in rows('evidence_paths') if p.get('event')==ev and p.get('experience_ref')==ex]
    if len(paths)!=1:return False
    encounters=[q for q in rows('object_encounters') if q.get('actor')==aid and q.get('event_ref')==ev
                and q.get('experience_ref')==ex and q.get('material_object_ref')==obj]
    if [q.get('id') for q in encounters]!=refs:return False
    for q in encounters:
        sign=q.get('perceived_cue_ref')
        if (not isinstance(sign,str) or sign not in paths[0].get('received_cue_refs',[])
                or q['id']!=stable_id('object_experience',{'actor':aid,'event':ev,'cue':sign,'object':obj})
                or not any(c.get('ref')==sign and c.get('kind')==q.get('source_kind')
                           for c in paths[0].get('lived_affect_signs_analytic_only',[]))):return False
    if 'material_affect_play_basis' in record or 'affect_play_meaning' in record:
        b=record.get('material_affect_play_basis');meaning=record.get('affect_play_meaning')
        if (type(b) is not dict or type(meaning) is not str or not meaning.strip() or len(meaning)>512
                or any(k in record for k in ('cross_object_play_basis','cross_object_play_meaning',
                    'material_play_investment_basis','material_play_reconstitution_basis','material_variation_basis',
                    'material_revision_basis','open_material_basis','reciprocal_material_basis',
                    'own_product_reencounter_basis','personal_meaning'))
                or b.get('origin_event')!=ev or b.get('origin_experience_ref')!=ex or b.get('material_object_ref')!=obj
                or len(material_affect_play_bases(owner,obj,ev,ex,expected=b))!=1):return False
        return True
    if 'cross_object_play_basis' in record or 'cross_object_play_meaning' in record:
        b=record.get('cross_object_play_basis');meaning=record.get('cross_object_play_meaning')
        if (type(b) is not dict or type(meaning) is not str or not meaning.strip() or len(meaning)>512
                or any(k in record for k in ('material_play_investment_basis','material_play_reconstitution_basis',
                    'material_variation_basis','material_revision_basis','open_material_basis','reciprocal_material_basis','own_product_reencounter_basis','personal_meaning'))
                or b.get('origin_event')!=ev or b.get('origin_experience_ref')!=ex or b.get('material_object_ref')!=obj):return False
    if 'own_product_reencounter_basis' in record:
        from .historical_productive_reciprocity import own_product_reencounter_standing
        b=record['own_product_reencounter_basis'];meaning=record.get('personal_meaning')
        if (any(k in record for k in ('material_revision_basis','open_material_basis','reciprocal_material_basis',
                'material_variation_basis','material_play_investment_basis','material_play_reconstitution_basis'))
                or not isinstance(b,dict) or not isinstance(meaning,str) or not meaning.strip()
                or b.get('material_object_ref')!=obj or not isinstance(b.get('later_inspection'),dict)
                or b['later_inspection'].get('event_ref')!=ev
                or b['later_inspection'].get('experience_ref')!=ex
                or b['later_inspection'].get('encounter_ref') not in refs
                or not own_product_reencounter_standing(owner,b)):return False
        return True
    if 'material_play_reconstitution_basis' in record:
        b=record['material_play_reconstitution_basis']
        if (type(b) is not dict or any(k in record for k in ('material_play_investment_basis','material_variation_basis',
                'material_revision_basis','open_material_basis','reciprocal_material_basis','personal_meaning'))
                or b.get('origin_event')!=ev or b.get('origin_experience_ref')!=ex
                or b.get('material_object_ref')!=obj):return False
    if 'material_play_investment_basis' in record:
        b=record['material_play_investment_basis']
        if (type(b) is not dict or any(k in record for k in ('material_variation_basis','material_revision_basis',
                'open_material_basis','reciprocal_material_basis','personal_meaning'))
                or b not in material_play_investment_bases(owner,obj,ev,ex,limit=None)):return False
    if 'material_variation_basis' in record:
        b=record['material_variation_basis']
        if (any(k in record for k in ('material_revision_basis','open_material_basis','reciprocal_material_basis','personal_meaning'))
                or not isinstance(b,list) or any(not isinstance(x,dict) for x in b)
                or _qualified_variation(owner,obj,[x.get('encounter_ref') for x in b],ev,ex,limit=None)!=b):return False
    if 'material_revision_basis' in record:
        b=record['material_revision_basis'];meaning=record.get('personal_meaning')
        if (not isinstance(b,dict) or 'open_material_basis' in record or 'reciprocal_material_basis' in record
                or not isinstance(meaning,str) or not meaning.strip() or b.get('material_object_ref')!=obj
                or not isinstance(b.get('prior_investment_ref'),str)
                or b.get('later_inspection',{}).get('event_ref')!=ev
                or b.get('later_inspection',{}).get('experience_ref')!=ex
                or b.get('later_inspection',{}).get('encounter_ref') not in refs):return False
    elif 'open_material_basis' in record:
        from .functional_correspondence import open_material_meaning_standing
        b=record['open_material_basis'];meaning=record.get('personal_meaning')
        if ('reciprocal_material_basis' in record or not isinstance(b,dict) or not isinstance(meaning,str)
                or not meaning.strip() or b.get('material_object_ref')!=obj
                or b.get('later_inspection',{}).get('event_ref')!=ev or b.get('later_inspection',{}).get('experience_ref')!=ex
                or b.get('later_inspection',{}).get('encounter_ref') not in refs
                or not open_material_meaning_standing(owner,b)):return False
    elif 'reciprocal_material_basis' in record or 'personal_meaning' in record:
        b=record.get('reciprocal_material_basis');meaning=record.get('personal_meaning')
        if (not isinstance(b,dict) or not isinstance(meaning,str) or not meaning.strip()
                or b.get('material_object_ref')!=obj or not isinstance(b.get('later_inspection'),dict)
                or b['later_inspection'].get('event_ref')!=ev
                or b['later_inspection'].get('experience_ref')!=ex
                or b['later_inspection'].get('encounter_ref') not in refs
                or not reciprocal_basis_standing(owner,b)):return False
    return True


def _material_standing_reader(owner):
    """One ephemeral read of the existing history; no persistent cache.

    Iterate source ancestry, rather than recursively re-reading every older
    exercise. Exact receipt pairs are checked before descending. Memoization
    is local to this immutable read, keyed by the full record digest, and
    cannot survive a new composition, source cut or developmental mutation.
    """
    from .types import digest
    memo={}
    def read(record, excluded=frozenset()):
        # A caller-specified exclusion is a traversal constraint, not a
        # standing result which may safely be reused by another traversal.
        use_memo=not excluded
        seen=set(excluded);chain=[];current=record;valid=False
        while isinstance(current,dict):
            ref=current.get('id')
            if not isinstance(ref,str) or ref in seen:break
            key=(ref,digest(current))
            if use_memo and key in memo:
                valid=memo[key];break
            seen.add(ref);chain.append(key)
            if not _local_material_investment_standing(owner,current):break
            basis=current.get('cross_object_play_basis')
            if basis is not None:
                pairs=_cross_object_play_pairs(owner,current['material_object_ref'],current['origin_event'],
                    current['experience_ref'],limit=None,expected=basis)
            elif (basis:=current.get('material_play_reconstitution_basis')) is not None:
                pairs=_material_play_reconstitution_pairs(owner,current['material_object_ref'],
                    current['origin_event'],current['experience_ref'],limit=None,expected=basis)
            else:
                basis=current.get('material_revision_basis')
                if basis is None:
                    valid=True;break
                pairs=_open_material_revision_pairs(owner,current['origin_event'],current['experience_ref'],
                    investment_ref=basis['prior_investment_ref'],expected_basis=basis)
            if len(pairs)!=1:break
            current=pairs[0][1]
        if use_memo:
            for key in chain:memo[key]=valid
        return valid
    return read


def material_investment_standing(owner,record,*,_seen=frozenset()):
    """Requalify the complete historical chain, with no recursive depth limit."""
    return _material_standing_reader(owner)(record,_seen)


def standing_material_investments(owner,present,location):
    records=owner.get('material_investments',[]) if isinstance(owner,dict) else getattr(owner,'material_investments',[])
    read=_material_standing_reader(owner)
    admitted=[x for x in records if x.get('material_object_ref') in present and x.get('status')=='ACTIVE' and read(x)
              and all(k not in x or x[k].get('location')==location for k in
                      ('reciprocal_material_basis','open_material_basis','material_revision_basis','own_product_reencounter_basis','cross_object_play_basis','material_affect_play_basis'))]
    replaced={r['material_revision_basis']['prior_investment_ref'] for r in admitted if 'material_revision_basis' in r}
    return [r for r in admitted if r['id'] not in replaced]


def recruit_material_investments(constitution,access):
    if constitution.actor!=access.actor:
        raise ValueError('OBJECT_INVESTMENT_COMPOSITION_FOREIGN_ACTOR')
    present={c.get('material_object_ref') for c in access.cues
             if isinstance(c,dict) and
             c.get('kind')=='material_object_present'}
    admitted=standing_material_investments(constitution,present,access.location)
    groups={}
    for x in admitted:
        groups.setdefault(x['material_object_ref'],[]).append(x)
    currents=[]
    for obj,rows in sorted(groups.items()):
        directions={x['orientation'] for x in rows}
        currents.append({
            'kind':'MATERIAL_OBJECT_HISTORICAL_INVESTMENT_RECRUITED',
            'material_object_ref':obj,
            'admitted_investment_refs':[r['id'] for r in rows],
            'concurrent_orientations':sorted(directions),
            'unresolved_competition':(
                'SUSTAIN' in directions and 'WITHHOLD' in directions),
            'world_object_owner_and_condition_not_modified':True,
            'conscious_attitude_not_necessarily_available':True,
            'grade':GRADE})
    return {'currents':currents,
            'readset':[r['id'] for r in admitted],
            'grouped':groups,'grade':GRADE}


def invested_material_action_options(constitution,access):
    recruited=recruit_material_investments(constitution,access)
    out=[]
    if not eligible(constitution.body,'REPAIR')[0]:
        return {'proposals':[],'recruitment':recruited}
    for obj,rows in sorted(recruited['grouped'].items()):
        directions={r['orientation'] for r in rows}
        if 'SUSTAIN' not in directions:continue
        out.append({
            'action':'REPAIR','score':.19,
            'object_ref':obj,
            'basis':['historical_object_investment:'+r['id'] for r in rows],
            'competing_actor_orientations':sorted(directions),
            'unresolved_conflict':('WITHHOLD' in directions),
            'object_affect_not_world_right':True,
            'grade':GRADE})
    return {'proposals':out,'recruitment':recruited}


def annotate_material_alternatives(option,invested,constitution=None,access=None):
    """Retain opposing investments at the PARTICULAR object alternative."""
    for alt in option.get('practical_alternatives',[]):
        ref=alt.get('world_request',{}).get('material_object_ref')
        rows=invested['recruitment']['grouped'].get(ref,[])
        if not rows:continue
        alt['acquired_object_orientations']=sorted(
            set(x['orientation'] for x in rows))
        alt['source_investment_refs']=[x['id'] for x in rows]
        alt['opposed_object_orientation_unresolved']=(
            'SUSTAIN' in alt['acquired_object_orientations'] and
            'WITHHOLD' in alt['acquired_object_orientations'])
        alt['not_a_world_permission_or_actor_self_report']=True
        if constitution is not None and access is not None:
            choices=material_exercise_choices(rows,alt,access.location,constitution.clock)
            if choices:alt['material_exercise_choices']=choices
        meanings=[{'investment_ref':r['id'],'personal_meaning':r['personal_meaning'],
                   'orientation':r['orientation'],'not_verified_causal_explanation':True}
                  for r in rows if 'reciprocal_material_basis' in r]
        if meanings:alt['acquired_reciprocal_material_meanings']=meanings
        open_meanings=[{'investment_ref':r['id'],'personal_meaning':r['personal_meaning'],
                        'orientation':r['orientation'],'not_verified_causal_explanation':True}
                       for r in rows if 'open_material_basis' in r]
        if open_meanings:alt['acquired_open_material_meanings']=open_meanings
        reencountered=[{'investment_ref':r['id'],'personal_meaning':r['personal_meaning'],
                        'orientation':r['orientation'],'custody_and_cause_not_established':True}
                       for r in rows if 'own_product_reencounter_basis' in r]
        if reencountered:alt['acquired_own_product_reencounter_meanings']=reencountered
        revised=[{'investment_ref':r['id'],'prior_investment_ref':r['material_revision_basis']['prior_investment_ref'],
                  'personal_meaning':r['personal_meaning'],'orientation':r['orientation'],'not_verified_causal_explanation':True}
                 for r in rows if 'material_revision_basis' in r]
        if revised:alt['acquired_revised_material_meanings']=revised
    return option


def choose_qualified_material_care(options):
    """One unopposed recruited object, not a universal care/ownership reflex."""
    if any(o.get('project_courses') for o in options):
        return None
    candidates=[a for o in options if o.get('action')=='REPAIR'
                for a in o.get('practical_alternatives',[])
                if a.get('acquired_object_orientations')==['SUSTAIN']
                and not a.get('opposed_object_orientation_unresolved')]
    if len({x['option_id'] for x in candidates})!=1:
        return None
    a=candidates[0]
    return {'action':'REPAIR','practical_option_id':a['option_id'],
            'project_id':None,
            'semantic_grade':'SOURCEFREE_ACQUIRED_OBJECT_MEANING_TRIAL',
            'no_conscious_reason_or_material_ownership_inferred':True}
