"""R2: historically situated activity-object-motive-means relations.

Leontiev/Sève distinction: technical success != fulfillment of the motive; a
single performed operation can belong to multiple contradictory activities.
This is a derived and then actor-owned *research* process, not native V3.
"""
from .types import copy, stable_id, digest, GRADE
from .distributed_power import accessible_human_counterparts
from .social_vocal_development import ordinary_vocal_actor_view, ordinary_vocal_basis_still_qualified



def _solo_vocal_sign(cue,other,location):
    """The public sign of an exercise, never the performer's private purpose."""
    return (type(cue) is dict and cue.get('kind')=='performed_sing'
            and cue.get('source_actor')==other
            and cue.get('modality')=='auditory'
            and cue.get('location')==location
            and 'solo_practice' in cue.get('tags',[])
            and type(cue.get('id')) is str)


def possible_lexical_project_revaluations(actor,experience,event_ref):
    """A received utterance can acquire significance for a lived undertaking.

    Reuse actor-owned project organization, not a lexical sentiment rule,
    new motive store, shared mind, or inferred trust in the words. The offer
    is a bounded source identity for optional semantic revaluation. It grants
    no new physical means, permission, or truth of another person's claim.
    """
    aid=actor.get('id');clock=experience.get('clock')
    if (experience.get('actor')!=aid or type(clock) is not int
            or experience.get('status')!='OBSERVED'
            or experience.get('participated') is not False):return []
    paths=[v for v in actor.get('evidence_paths',[])[-128:]
           if v.get('event')==event_ref
           and v.get('experience_ref')==experience.get('ref')
           and v.get('purpose_status')=='NO_ACTOR_AUTHORED_ATTEMPT']
    if len(paths)!=1:return []
    signs=[c for c in experience.get('perceived_cues',[])
           if c.get('kind') in ('performed_speak','heard_voice')
           and c.get('modality')=='auditory'
           and c.get('clock')==clock and c.get('location')==experience.get('location')
           and c.get('source_actor')!=aid
           and c.get('utterance_grade')=='SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE'
           and c.get('lexical_comprehension')=='SOURCEFREE_CAPACITY_ELIGIBLE'
           and type(c.get('spoken_text')) is str and c['spoken_text'].strip()
           and c.get('utterance_text_hash')==digest(c['spoken_text'])
           and c.get('id') in paths[0].get('received_cue_refs',[])]
    if len(signs)!=1:return []
    sign=signs[0];out=[]
    episodes=actor.get('lived_genesis_episodes',[])[-128:]
    prior_paths=actor.get('evidence_paths',[])[-128:]
    for project in actor.get('projects',[])[-128:]:
        if project.get('status','active')!='active':continue
        pid=project.get('id')
        if type(pid) is not str:continue
        lived=project.get('lived_attempt_history',[])[-32:]
        ops=project.get('operational_history',[])[-32:]
        for ep in reversed(episodes):
            if (ep.get('actor')!=aid or ep.get('event_ref')==event_ref
                    or type(ep.get('clock')) is not int or ep['clock']>=clock
                    or ep.get('selected_project_refs')!=[pid]
                    or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                    or ep.get('selected_possible_end_trial_ref') is not None):continue
            source=ep['event_ref'];operation=ep.get('actor_felt_attempt')
            actual=[v for v in ops if v.get('event')==source
                and v.get('project')==pid and v.get('operation')==operation
                and v.get('selected_at_actor_attempt') is True
                and v.get('intent_attribution')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE']
            personal=[v for v in lived if v.get('event')==source
                and v.get('project')==pid and v.get('attempted_operation')==operation
                and v.get('felt')=='SOMATIC_ATTEMPT_ONLY']
            receipts=[v for v in prior_paths if v.get('event')==source
                and v.get('experience_ref')==ep.get('experience_ref')
                and v.get('selected_project_refs')==[pid]]
            if not (len(actual)==len(personal)==len(receipts)==1):continue
            basis={'actor':aid,'project_ref':pid,'origin_event_ref':source,
                'origin_experience_ref':ep['experience_ref'],'prior_own_operation':operation,
                'received_event_ref':event_ref,'received_experience_ref':experience['ref'],
                'received_cue_ref':sign['id'],'received_words_hash':sign['utterance_text_hash'],
                'visually_eligible_source_ref':sign.get('source_actor'),
                **({'lexical_acquisition_route':sign['lexical_acquisition_route']}
                   if sign.get('lexical_acquisition_route') in (
                       'VOLUNTARILY_ADDRESSED_TO_SELF','AUDIBLE_NOT_ADDRESSED_TO_SELF') else {}),
                'previous_priority':project.get('priority',.4),
                'not_speaker_recognition_claim_truth_or_motive_fulfillment':True}
            out.append({'kind':'REORGANIZE_PROJECT','project_id':pid,
                'lexical_revaluation_basis':basis,
                'allowed_change':'PRIORITY_AND_FALLIBLE_PERSONAL_SIGNIFICANCE_ONLY',
                'project_object':project.get('object'),
                'no_change_is_lawful':True})
            break
        if len(out)>=8:break
    return out


def possible_productive_witness_reorganizations(actor,experience,event_ref):
    """A former co-performer's own undertaking may acquire a receptive means.

    A particular Other's personally heard solo vocal exercise can change what
    *this actor* does in an existing project previously enacted with them.
    No access to the Other's project, skill, initiative or private feeling.
    One offered reorganization is neither celebration nor mandatory approval.
    """
    aid=actor['id'];clock=experience.get('clock');loc=experience.get('location')
    if (experience.get('actor')!=aid or type(clock) is not int
            or type(loc) is not str or experience.get('status')!='OBSERVED'
            or experience.get('participated') is not False):return []
    signs=[c for c in experience.get('perceived_cues',[])
           if type(c.get('source_actor')) is str and c['source_actor']!=aid
           and _solo_vocal_sign(c,c['source_actor'],loc) and c.get('clock')==clock]
    if len(signs)!=1:return []
    sign=signs[0];other=sign['source_actor']
    paths=[x for x in actor.get('evidence_paths',[])
           if x.get('event')==event_ref and x.get('experience_ref')==experience.get('ref')
           and sign['id'] in x.get('received_cue_refs',[])
           and x.get('purpose_status')=='NO_ACTOR_AUTHORED_ATTEMPT']
    if len(paths)!=1:return []
    out=[]
    for p in actor.get('projects',[])[-128:]:
        if (p.get('status')!='active' or p.get('means') not in (['SING'],['SPEAK'])
                or p.get('addressed_party_ref') is not None
                or p.get('productive_witness_means') or p.get('dependency_conditional_means')
                or p.get('incidental_takeup_basis')):continue
        source_op=p['means'][0]
        matches=[]
        for h in p.get('operational_history',[]):
            if (h.get('project')!=p['id'] or h.get('operation')!=source_op
                    or h.get('performed_status')!='PERFORMED'
                    or h.get('selected_at_actor_attempt') is not True
                    or h.get('intent_attribution')!='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
                    or h.get('event')==event_ref):continue
            parts=[x for x in actor.get('participation_history',[])
                   if x.get('actor')==aid and x.get('event_ref')==h.get('event')
                   and x.get('own_attempted_operation')==source_op
                   and x.get('own_status')=='PERFORMED'
                   and x.get('joint_participation_perceived') is True
                   and x.get('reciprocated_partner_actor_visible')==other
                   and type(x.get('experienced_clock')) is int
                   and x['experienced_clock']<clock]
            if len(parts)!=1:continue
            part=parts[0]
            episodes=[x for x in actor.get('lived_genesis_episodes',[])
                      if x.get('actor')==aid and x.get('event_ref')==h['event']
                      and x.get('experience_ref')==part.get('experience_ref')
                      and x.get('clock')==part['experienced_clock']
                      and x.get('location')==loc and x.get('actor_felt_attempt')==source_op
                      and x.get('selected_project_refs')==[p['id']]
                      and x.get('selected_possible_end_trial_ref') is None
                      and not x.get('unfinished_own_activity')
                      and any(((source_op=='SING' and z.get('kind')=='performed_sing'
                                and z.get('source_actor') in (aid,other))
                               or (source_op=='SPEAK' and z.get('kind')=='performed_signal'
                                   and z.get('source_actor')==other))
                              and z.get('cue_ref') in part.get('received_cue_refs',[])
                              for z in x.get('personally_perceived_sign_sources',[]))]
            if len(episodes)!=1:continue
            ep=episodes[0]
            lived=[x for x in p.get('lived_attempt_history',[])
                   if x.get('event')==h['event'] and x.get('project')==p['id']
                   and x.get('attempted_operation')==source_op
                   and set(x.get('accessible_cue_refs',[]))&set(ep.get('received_sign_refs',[]))]
            if len(lived)==1:matches.append((part,ep))
        if not matches:continue
        part,ep=max(matches,key=lambda x:(x[1]['clock'],x[1]['id']))
        basis={'actor':aid,'project_ref':p['id'],'counterpart_ref':other,'location':loc,
               'joint_event_ref':ep['event_ref'],'joint_episode_ref':ep['id'],
               'joint_participation_ref':part['id'],'solo_event_ref':event_ref,
               'solo_experience_ref':experience['ref'],'solo_sign_ref':sign['id'],
               'no_other_motive_or_approval_inferred':True}
        if source_op=='SPEAK':
            basis.update({'source_route':'ACTUAL_RESPONSIVE_SPEECH_THEN_OTHER_SOLO_SOUND',
                          'source_response_operation':source_op,
                          'no_other_acquired_capacity_or_learning_inferred':True})
        out.append({'kind':'REORGANIZE_PROJECT','project_id':p['id'],
                    'means':[source_op,'ORIENT'],'productive_witness_basis':basis})
    return out[:3]


def productive_witness_standing(constitution, project, clock):
    """Requalify the admitted receptive means from the actor's exact own history.

    Reuse the original offer qualifier with the conserved historical sign
    projection. This is a source read, never a reconstructed lived episode.
    Failure removes only the acquired receptive means, not the older project.
    """
    from .modality_history import FIELD, qualified_modalities
    b=project.get('productive_witness_means')
    if not isinstance(b,dict) or b.get('actor')!=constitution.actor or b.get('project_ref')!=project.get('id'):return False
    history=[h for h in project.get('productive_witness_history',[]) if h.get('basis')==b and h.get('event_ref')==b.get('solo_event_ref') and h.get('experience_ref')==b.get('solo_experience_ref')]
    if len(history)!=1 or history[0].get('previous_means') not in (['SING'],['SPEAK']):return False
    old_means=history[0]['previous_means'];op=old_means[0]
    joint=[e for e in constitution.lived_genesis_episodes if e.get('id')==b.get('joint_episode_ref') and e.get('event_ref')==b.get('joint_event_ref') and e.get('actor')==constitution.actor]
    if len(joint)!=1:return False
    ep=joint[0]
    paths=[p for p in constitution.evidence_paths if p.get('event')==ep['event_ref'] and p.get('experience_ref')==ep['experience_ref'] and p.get('own_action')==op and p.get('purpose_status')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE' and p.get('selected_project_refs')==[project['id']] and p.get('practical_option_ref')==ep.get('selected_practical_option_ref')]
    if len(paths)!=1 or not set(ep.get('received_sign_refs',[]))<=set(paths[0].get('received_cue_refs',[])):return False
    solo=[p for p in constitution.evidence_paths if p.get('event')==b.get('solo_event_ref') and p.get('experience_ref')==b.get('solo_experience_ref') and p.get('purpose_status')=='NO_ACTOR_AUTHORED_ATTEMPT' and p.get('own_action') is None and b.get('solo_sign_ref') in p.get('received_cue_refs',[])]
    if len(solo)!=1:return False
    path=solo[0];ctx=path.get('received_local_vocal_context') or {};ref=b['solo_sign_ref'];other=b['counterpart_ref'];loc=b['location'];t=ctx.get('clock')
    if (ctx.get('cue_ref')!=ref or ctx.get('other_ref')!=other or ctx.get('location')!=loc or type(t) is not int or t>clock or 'auditory' not in qualified_modalities(constitution.actor,path) or [ref,'auditory'] not in path[FIELD]['received_sign_modalities']):return False
    signs=[z for z in path.get('lived_affect_signs_analytic_only',[]) if z.get('ref')==ref and z.get('source_actor')==other and z.get('kind')=='performed_sing' and 'solo_practice' in z.get('tags',[])]
    if len(signs)!=1:return False
    prior=copy(project);prior['means']=copy(old_means);prior['status']='active';prior.pop('productive_witness_means',None);prior.pop('productive_witness_history',None)
    view={'id':constitution.actor,'projects':[prior],'evidence_paths':constitution.evidence_paths,'participation_history':constitution.participation_history,'lived_genesis_episodes':constitution.lived_genesis_episodes}
    sign={'id':ref,'kind':signs[0]['kind'],'source_actor':other,'modality':'auditory','location':loc,'clock':t,'tags':copy(signs[0]['tags'])}
    source={'actor':constitution.actor,'ref':b['solo_experience_ref'],'clock':t,'location':loc,'status':'OBSERVED','participated':False,'perceived_cues':[sign]}
    return any(q.get('productive_witness_basis')==b for q in possible_productive_witness_reorganizations(view,source,b['solo_event_ref']))


def productive_witness_signs(project,access,constitution):
    """A receptive course is local and depends on a currently receivable act.

    The older productive course stays available independently. Silence, loss
    of access or an unrelated performer cannot be treated as fresh reception.
    """
    binding=project.get('productive_witness_means')
    if not isinstance(binding,dict) or binding.get('actor')!=access.actor:return []
    if binding.get('project_ref')!=project.get('id') or binding.get('location')!=access.location:return []
    if not productive_witness_standing(constitution,project,access.world_clock):return []
    return [c for c in access.cues
            if _solo_vocal_sign(c,binding.get('counterpart_ref'),access.location)
            and c.get('clock')==access.world_clock]


def productive_witness_option(project,access,cue):
    binding=project['productive_witness_means']
    basis={'actor':access.actor,'project_ref':project['id'],'clock':access.world_clock,
           'origin_event_ref':binding['solo_event_ref'],'cue_ref':cue['id'],
           'counterpart_ref':binding['counterpart_ref'],'location':access.location}
    return {**basis,'outward_sign':copy(cue),'attention_ref':stable_id('productive_witness_attention',basis),
            'not_other_conscious_purpose_or_approval':True,'grade':GRADE}


def received_local_vocal_context(actor,experience):
    """Conserve only personally heard, actually performed local solo sound.
    This is neither a semantic category nor the other's intention."""
    if experience.get('actor')!=actor.get('id'):return None
    clock=experience.get('clock');loc=experience.get('location')
    rows=[c for c in experience.get('perceived_cues',[])
          if type(c.get('source_actor')) is str and c['source_actor']!=actor['id']
          and _solo_vocal_sign(c,c['source_actor'],loc) and c.get('clock')==clock]
    if len(rows)!=1:return None
    c=rows[0]
    return {'cue_ref':c['id'],'other_ref':c['source_actor'],'clock':clock,'location':loc,
            'not_other_motive_or_invitation':True}


def _ordinary_project_own_sing(actor,project,location,clock):
    """Actual personally lived selected SING, not a project label."""
    out=[]
    for ep in actor.get('lived_genesis_episodes',[]):
        if (ep.get('actor')!=actor['id'] or ep.get('location')!=location
                or ep.get('actor_felt_attempt')!='SING' or ep.get('unfinished_own_activity')
                or ep.get('selected_project_refs')!=[project['id']]
                or ep.get('selected_possible_end_trial_ref') is not None
                or type(ep.get('clock')) is not int or ep['clock']>clock):continue
        paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==ep['event_ref']
               and p.get('experience_ref')==ep['experience_ref'] and p.get('own_action')=='SING'
               and p.get('selected_project_refs')==[project['id']]
               and p.get('purpose_status')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
               and p.get('practical_option_ref')==ep.get('selected_practical_option_ref')]
        acts=[h for h in project.get('operational_history',[]) if h.get('event')==ep['event_ref']
              and h.get('operation')=='SING' and h.get('performed_status')=='PERFORMED'
              and h.get('selected_at_actor_attempt') is True and h.get('project')==project['id']]
        signs=[z for z in ep.get('personally_perceived_sign_sources',[])
               if z.get('kind')=='performed_sing' and z.get('source_actor')==actor['id']
               and z.get('cue_ref') in ep.get('received_sign_refs',[])]
        if len(paths)==len(acts)==len(signs)==1:
            out.append((ep,signs[0]['cue_ref']))
    return out


def ordinary_project_actor_view(c):
    return {**ordinary_vocal_actor_view(c),'projects':c.projects,
            'lived_genesis_episodes':c.lived_genesis_episodes}


def _ordinary_transfer_sources(actor,p,location,clock):
    basis=p.get('ordinary_vocal_genesis_basis')
    if not basis or location==basis.get('location'):return []
    origin=basis['location']
    from .psychic_genesis import ordinary_productive_vocal_project_standing
    if not ordinary_productive_vocal_project_standing(actor,p,clock):return []
    old=_ordinary_project_own_sing(actor,p,origin,clock-1)
    if not old:return []
    home,home_sign=old[-1]
    rows=[]
    for path in actor.get('evidence_paths',[]):
        r=path.get('received_local_vocal_context')
        if (not r or r.get('location')!=location
                or type(r.get('clock')) is not int or not home['clock']<r['clock']<clock
                or r.get('cue_ref') not in path.get('received_cue_refs',[])
                or r.get('other_ref')==actor['id'] or type(r.get('other_ref')) is not str):continue
        rows.append({'project_ref':p['id'],'origin_location':origin,'location':location,
                     'origin_exercise_event_ref':home['event_ref'],
                     'origin_exercise_sign_ref':home_sign,
                     'local_received_event_ref':path['event'],
                     'local_received_experience_ref':path['experience_ref'],
                     'local_received_cue_ref':r['cue_ref'],'local_other_ref':r['other_ref']})
    return rows


def ordinary_vocal_project_site(actor,p,location,clock):
    basis=p.get('ordinary_vocal_genesis_basis')
    if not basis:return False
    from .psychic_genesis import ordinary_productive_vocal_project_standing
    if not ordinary_productive_vocal_project_standing(actor,p,clock):return False
    if basis.get('location')==location:return True
    # Transfer remains historical, local, and optional; never copy all
    # original counterpart or affective determinations into the new setting.
    for r in p.get('ordinary_vocal_context_transfers',[]):
        if r.get('location')!=location or r.get('project_ref')!=p['id']:continue
        # Match immutable source identities, even if later home activity occurs.
        source_path=[q for q in actor.get('evidence_paths',[])
                     if q.get('event')==r.get('local_received_event_ref')
                     and q.get('experience_ref')==r.get('local_received_experience_ref')
                     and q.get('received_local_vocal_context',{}).get('cue_ref')==r.get('local_received_cue_ref')
                     and q.get('received_local_vocal_context',{}).get('other_ref')==r.get('local_other_ref')
                     and q.get('received_local_vocal_context',{}).get('location')==location]
        old=[x for x,s in _ordinary_project_own_sing(actor,p,basis['location'],clock)
             if x['event_ref']==r.get('origin_exercise_event_ref') and s==r.get('origin_exercise_sign_ref')]
        ep=[x for x in actor.get('lived_genesis_episodes',[]) if x.get('event_ref')==r.get('probe_event_ref')
            and x.get('experience_ref')==r.get('probe_experience_ref')
            and x.get('location')==location and x.get('actor')==actor['id']
            and x.get('actor_felt_attempt')=='SING' and not x.get('unfinished_own_activity')
            and x.get('selected_project_refs')==[] and x.get('selected_possible_end_trial_ref') is None
            and type(x.get('clock')) is int and x['clock']<clock
            and any(z.get('cue_ref')==r.get('probe_sign_ref') and z.get('source_actor')==actor['id']
                    and z.get('kind')=='performed_sing' for z in x.get('personally_perceived_sign_sources',[]))]
        probe_paths=[q for q in actor.get('evidence_paths',[])
                     if q.get('event')==r.get('probe_event_ref')
                     and q.get('experience_ref')==r.get('probe_experience_ref')
                     and q.get('own_action')=='SING'
                     and q.get('selected_project_refs')==[]
                     and q.get('purpose_status')=='ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE'
                     and q.get('practical_option_ref')==r.get('probe_option_ref')
                     and not q.get('provisional_end_trial_ref_analytic_only')
                     and r.get('probe_sign_ref') in q.get('received_cue_refs',[])]
        if (len(source_path)==len(old)==len(ep)==len(probe_paths)==1
                and ep[0].get('selected_practical_option_ref')==r.get('probe_option_ref')
                and old[0]['clock']<source_path[0]['received_local_vocal_context']['clock']<ep[0]['clock']
                and ordinary_vocal_basis_still_qualified(actor,basis,basis['location'],clock)):
            return True
    return False


def ordinary_vocal_context_probe(c,access):
    from .organism import eligible
    if c.actor!=access.actor or not eligible(c.body,'SING')[0]:return None
    actor=ordinary_project_actor_view(c)
    present={q.get('source_actor') for q in access.cues if q.get('kind')=='coactor_present'}
    for p in c.projects:
        if p.get('status')!='active' or 'SING' not in p.get('means',[]):continue
        if ordinary_vocal_project_site(actor,p,access.location,access.world_clock):continue
        rows=[q for q in _ordinary_transfer_sources(actor,p,access.location,access.world_clock)
              if q['local_other_ref'] in present]
        if rows:
            row=rows[-1]
            return {'action':'SING','score':.03,'basis':[row['local_received_experience_ref']],
                    'source_event_refs':[row['origin_exercise_event_ref'],row['local_received_event_ref']],
                    'historical_support_statuses':['LOCAL_PROBE_NOT_TRANSFERRED_PROJECT'],
                    'opportunity':'ACTUALLY_HEARD_LOCAL_VOCAL_EXPLORATION','grade':GRADE}
    return None


def possible_ordinary_context_transfers(actor,experience,event_ref,*,world=None):
    from .social_vocal_development import _vocal_practice_view
    actor=_vocal_practice_view(actor,world)
    from .psychic_genesis import _own_vocal_episode
    own=_own_vocal_episode(actor,experience,event_ref)
    if own is None:return []
    cur,sign=own;loc=cur['location'];clock=cur['clock']
    present={q.get('source_actor') for q in experience.get('perceived_cues',[])
             if q.get('kind')=='coactor_present'}
    out=[]
    for p in actor.get('projects',[]):
        if p.get('status')!='active' or p.get('means')!=['SING']:continue
        if ordinary_vocal_project_site(actor,p,loc,clock):continue
        sources=[q for q in _ordinary_transfer_sources(actor,p,loc,clock)
                 if q['local_other_ref'] in present]
        if not sources:continue
        basis={**sources[-1],'probe_event_ref':event_ref,'probe_experience_ref':cur['experience_ref'],
               'probe_sign_ref':sign['id'],'probe_option_ref':cur['selected_practical_option_ref'],
               'no_automatic_transfer_of_motive_or_other_consent':True}
        out.append({'kind':'REORGANIZE_PROJECT','project_id':p['id'],
                    'ordinary_vocal_context_transfer':basis})
    return out[:3]


def _refunctioning_source(world,actor,project,form,event,experience_ref,*,view=None):
    """A prior undertaking's actual obstruction and later elected local means.

    Bounded to the ordinary, unaddressed historical undertaking owner. Typed
    end, symbolic, institutional and particular-recipient courses are not
    generalized here. Revalidate the actual source, not the current offer list.
    """
    from .historical_formation import (historical_form_standing, world_qualified_formation_view,
        project_free_formation_source_rows, qualified_exercised_occurrence)
    h=form.get('historical_formation') or {};u=project.get('historical_undertaking_basis') or {}
    old=actor.get('forms',{}).get(u.get('form_ref'),{});oh=old.get('historical_formation') or {}
    block=(h.get('exact_composition_world_receipts') or {}).get('intervening_block',{}).get('personal_receipt') or {}
    if (not u or not oh.get('exact_composition_world_receipts') or oh.get('new_undertaking_ref')!=project.get('id')
            or block.get('selected_project_refs')!=[project.get('id')] or project.get('addressed_party_ref') is not None
            or any(project.get(k) is not None for k in ('possible_end_ref','incidental_takeup_basis','material_object_ref',
                 'material_product_form_ref','expected_difference','dependency_conditional_means','productive_witness_means','provisioning_means_basis',
                 'commons_provisioning_basis','particular_repair_basis','symbolic_means_basis','witnessed_relational_basis',
                 'collective_opening_basis','resumed_care_basis','witnessed_autonomy_basis','ordinary_vocal_genesis_basis'))
            or any(u.get(k) for k in ('vocal_livelihood_basis','vocal_reproduction_basis','regulatory_method_uses',
                 'newly_composed_means','exercised_affect_source_ref','exercised_coregulation_source_ref','exercised_cultural_inquiry_source_ref'))
            or not any(q.get('project_ref')==project['id'] and q.get('source_form_ref')==old['id']
                       for q in h.get('exercised_formation_uses',[]))):return None
    if view is None:view=world_qualified_formation_view(world,actor)
    if not historical_form_standing(view,form) or not historical_form_standing(view,old):return None
    ep=[q for q in actor.get('lived_genesis_episodes',[]) if q.get('event_ref')==event and q.get('experience_ref')==experience_ref]
    if len(ep)!=1 or type(ep[0].get('clock')) is not int:return None
    ep=ep[0];op=ep.get('actor_felt_attempt')
    if not isinstance(op,str) or op==block.get('operation') or op not in form.get('enables',[]):return None
    uses=project_free_formation_source_rows(view,form,ep['location'],ep['clock']+1,[ep['id']])
    if len(uses)!=1:return None
    use=uses[0];occ=qualified_exercised_occurrence(world,view,use)
    if not occ:return None
    history=[q for q in project.get('operational_history',[]) if q.get('event')==block.get('event_ref')
        and q.get('project')==project['id'] and q.get('operation')==block['operation'] and q.get('performed_status')=='BLOCKED'
        and q.get('selected_at_actor_attempt') is True and q.get('intent_attribution')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE']
    if len(history)!=1:return None
    source={'actor':actor['id'],'project_ref':project['id'],'source_form_ref':form['id'],'source_form_digest':digest(h),
        'old_form_ref':old['id'],'old_undertaking_digest':digest(u),'block_episode_ref':block['episode_ref'],
        'blocked_operation':block['operation'],'blocked_project_occurrence_digest':digest(history[0]),
        'old_object':history[0]['practical_object'],'old_motive':history[0].get('motive_hypothesis'),
        'receiving_event_ref':event,'receiving_experience_ref':experience_ref,'receiving_use':use,
        'receiving_occurrence':occ,'operation':op,'location':ep['location'],
        'not_permission_or_conscious_reason':True}
    return {'id':stable_id('historical_project_refunctioning',source),**source}


def _renewed_project_source(world,actor,project,form,event,experience_ref,prior,*,view=None):
    """Renew one refunctioned making course after actual pooled replenishment.

    Exact immediate material dependency, not mere later abundance. The earlier
    refunctioning must itself have been elected and exercised. An independently
    acquired source of the original productive operation must be exercised in
    another existing undertaking; no means are granted by the renewal.
    """
    from .historical_formation import (world_qualified_formation_view,historical_form_standing,
        exercised_formation_source_rows,qualified_exercised_occurrence)
    from .material_provisioning import actual_controllerless_material_use,actual_controllerless_stock_beat
    from .ordinary_course_formation import _other_activity_receipt,_other_activity_world_witness
    if not _refunctioning_receipt_local(project,prior):return None
    b=prior['basis'];op=b['blocked_operation'];loc=b['location']
    if b.get('revision_mode') or op!='MAKE_OBJECT':return None
    if view is None:view=world_qualified_formation_view(world,actor)
    if b['id'] not in view.get('qualified_project_refunctioning_refs',[]):return None
    old=actor['forms'].get(b['old_form_ref']);rest=actor['forms'].get(b['source_form_ref'])
    if not old or not rest or not historical_form_standing(view,form):return None
    if form['id'] not in (old.get('historical_formation') or {}).get('exercised_form_source_refs',[]):return None
    eps=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==event and e.get('experience_ref')==experience_ref]
    if len(eps)!=1:return None
    ep=eps[0];clock=ep['clock']
    if ep['location']!=loc or ep.get('actor_felt_attempt')!=op:return None
    uses=[u for u in exercised_formation_source_rows(view,form,loc,clock+1,[ep['id']]) if u['project_ref']!=project['id']]
    if len(uses)!=1:return None
    use=uses[0];occ=qualified_exercised_occurrence(world,view,use)
    if not occ:return None
    earlier=[u for u in exercised_formation_source_rows(view,rest,loc,clock-1) if u['project_ref']==project['id']
        and (u.get('project_refunctioning_at_choice') or {}).get('receipt_ref')==prior['id']]
    if not earlier:return None
    exercised=earlier[0];earlier_occ=qualified_exercised_occurrence(world,view,exercised)
    if not earlier_occ:return None
    events=[e for e in world.get('public_history',[]) if e.get('primary_occurrence_cue_ref')==occ['own_sign_ref']]
    if len(events)!=1:return None
    pool=actual_controllerless_material_use(world,events[0].get('worked_material_object_ref'),clock)
    if not pool or pool['minimum_group_output_used']<=0:return None
    others=[]
    for path in actor.get('evidence_paths',[]):
        r=path.get('received_event_source_analytic_only') or {}
        if r.get('clock')!=clock-1 or r.get('location')!=loc:continue
        for sign in r.get('signs',[]):
            if sign.get('kind')!='performed_work':continue
            personal=_other_activity_receipt(actor,path,sign)
            if not personal:continue
            objective=_other_activity_world_witness(world,personal)
            producer=personal['receipt']['source_actor']
            group=actual_controllerless_stock_beat(world,producer,clock-1)
            if not objective or not group or group['id']!=pool['group_ref'] or group['site']!=loc:continue
            others.append({'personal_receipt':personal,'objective_witness_analytic_only':objective,'group_digest':digest(group)})
    if len(others)!=1:return None
    source={**{k:copy(b[k]) for k in ('actor','project_ref','old_form_ref','old_undertaking_digest','block_episode_ref',
                'blocked_operation','blocked_project_occurrence_digest','old_object','old_motive')},
        'revision_mode':'RENEW','previous_receipt_ref':prior['id'],'previous_operation':prior['revised']['means'][0],
        'source_form_ref':form['id'],'source_form_digest':digest(form['historical_formation']),
        'receiving_event_ref':event,'receiving_experience_ref':experience_ref,'receiving_use':use,'receiving_occurrence':occ,
        'earlier_revised_use':exercised,'earlier_revised_occurrence':earlier_occ,
        'received_replenishing_activity':others[0],'material_use_analytic_only':pool,
        'operation':op,'location':loc,'not_permission_or_conscious_reason':True}
    return {'id':stable_id('historical_project_refunctioning',source),**source}


def possible_historical_project_refunctionings(world,actor,experience,event_ref):
    if world is None or experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED':return []
    # Cheap preflight before invoking the historical readers.
    if not any((f.get('historical_formation') or {}).get('exact_intervening_block_ref') for f in actor['forms'].values()):return []
    out=[]
    for p in actor.get('projects',[]):
        if p.get('status','active')!='active' or not p.get('historical_undertaking_basis'):continue
        prior=p.get('historical_refunctioning')
        if prior and not _current_project_refunctioning(p,prior):continue
        for f in actor['forms'].values():
            if prior:
                if prior['basis'].get('revision_mode') or experience.get('own_action')!=prior['basis']['blocked_operation']:continue
                b=_renewed_project_source(world,actor,p,f,event_ref,experience['ref'],prior)
            else:
                if not (f.get('historical_formation') or {}).get('exact_intervening_block_ref'):continue
                b=_refunctioning_source(world,actor,p,f,event_ref,experience['ref'])
            if not b or (not prior and (p.get('means')!=[b['blocked_operation']] or p.get('object')!=b['old_object'] or p.get('motive')!=b['old_motive'])):continue
            out.append({'kind':'REORGANIZE_PROJECT','project_id':p['id'],'historical_refunctioning_basis_ref':b['id'],
                'actor':actor['id'],'receiving_experience_ref':experience['ref'],
                'source_form_ref':f['id'],'previous_object':p['object'],'previous_operation':b.get('previous_operation',b['blocked_operation']),
                **({'revision_mode':'RENEW','renewed_object':b['old_object'],'received_replenishing_sign':{k:copy(b['received_replenishing_activity']['personal_receipt']['receipt'][k]) for k in ('source_actor','sign_kind','sign_ref','clock','location')}} if prior else {}),
                'performed_local_new_operation':b['operation'],'location':b['location'],
                'not_new_permission_or_compulsory_change':True})
            if len(out)>=4:return out
    return out


def admit_historical_project_refunctioning(world,actor,experience,event_ref,candidate,project):
    ref=candidate.get('historical_refunctioning_basis_ref')
    offers=[q for q in possible_historical_project_refunctionings(world,actor,experience,event_ref)
        if q['project_id']==project['id'] and q['historical_refunctioning_basis_ref']==ref]
    if (len(offers)!=1 or set(candidate)!={'kind','project_id','historical_refunctioning_basis_ref','object','motive'}
            or any(type(candidate.get(k)) is not str or not candidate[k].strip() or len(candidate[k])>512 for k in ('object','motive'))
            or candidate['object']==project['object']):raise ValueError('HISTORICAL_PROJECT_REFUNCTIONING_UNQUALIFIED')
    f=actor['forms'][offers[0]['source_form_ref']]
    prior=project.get('historical_refunctioning')
    b=_renewed_project_source(world,actor,project,f,event_ref,experience['ref'],prior) if prior else _refunctioning_source(world,actor,project,f,event_ref,experience['ref'])
    if not b or (prior and candidate['object']!=b['old_object']):raise ValueError('HISTORICAL_PROJECT_REFUNCTIONING_UNQUALIFIED')
    previous={k:copy(project.get(k)) for k in ('object','motive','means','status')}
    revised={'object':candidate['object'],'motive':candidate['motive'],'means':[b['operation']],'status':'active'}
    body={'basis':b,'previous':previous,'revised':revised,'grade':GRADE}
    receipt={'id':stable_id('project_refunctioning_receipt',body),**body}
    project['historical_refunctioning']=receipt
    project.update(copy(revised))
    # Keep the old link for the old enacted history. Only the new link may
    # recruit the revised undertaking; the standing reader below enforces it.
    link={'source':f['id'],'target':project['id'],'relation':'RECRUITS_ACTIVITY','contexts':[b['location']],
        'origin':[event_ref],'evidence':copy(f['historical_formation']),'grade':GRADE}
    actor.setdefault('activity_links',[]).append(link)
    return receipt


def _retained_project_refunctionings(project):
    """Existing project history, not its current mutable purpose."""
    return [h['historical_refunctioning'] for h in project.get('history',[])
            if isinstance(h.get('historical_refunctioning'),dict)]


def _refunctioning_receipt_local(project,receipt):
    if not isinstance(receipt,dict) or set(receipt)!={'id','basis','previous','revised','grade'} or receipt.get('grade')!=GRADE:return False
    b=receipt.get('basis');previous=receipt.get('previous');revised=receipt.get('revised')
    if (not isinstance(b,dict) or b.get('project_ref')!=project.get('id') or not isinstance(b.get('receiving_use'),dict)
            or any(type(b.get(k)) is not str or not b[k] for k in ('id','actor','project_ref','source_form_ref','old_form_ref',
                'blocked_operation','old_object','operation','location','receiving_event_ref','receiving_experience_ref'))
            or not (b.get('old_motive') is None or isinstance(b.get('old_motive'),str))
            or (b['blocked_operation']==b['operation'])!=(b.get('revision_mode')=='RENEW')
            or type(b['receiving_use'].get('as_of_clock')) is not int or b.get('id')!=stable_id('historical_project_refunctioning',{k:v for k,v in b.items() if k!='id'})
            or receipt['id']!=stable_id('project_refunctioning_receipt',{k:v for k,v in receipt.items() if k!='id'})
            or (not b.get('revision_mode') and previous!={'object':b.get('old_object'),'motive':b.get('old_motive'),'means':[b.get('blocked_operation')],'status':'active'})
            or not isinstance(revised,dict) or set(revised)!={'object','motive','means','status'}
            or revised.get('means')!=[b.get('operation')] or revised.get('status')!='active'
            or any(type(revised.get(k)) is not str or not revised[k].strip() or len(revised[k])>512 for k in ('object','motive'))
            or revised['object']==previous['object']):return False
    if b.get('revision_mode'):
        prior=[r for r in _retained_project_refunctionings(project) if r.get('id')==b.get('previous_receipt_ref') and not (r.get('basis') or {}).get('revision_mode')]
        if (b['revision_mode']!='RENEW' or len(prior)!=1 or not _refunctioning_receipt_local(project,prior[0])
                or previous!=prior[0]['revised'] or b.get('previous_operation')!=previous['means'][0]
                or revised['object']!=prior[0]['previous']['object'] or b['old_object']!=revised['object']
                or prior[0]['basis']['receiving_use']['as_of_clock']>=b['receiving_use']['as_of_clock']):return False
    return len([h for h in project.get('history',[]) if h.get('event')==b.get('receiving_event_ref')
                and h.get('experience_ref')==b.get('receiving_experience_ref') and h.get('actor')==b.get('actor')
                and h.get('historical_refunctioning')==receipt])==1


def _current_project_refunctioning(project,receipt):
    rows=_retained_project_refunctionings(project)
    if not rows or not all(_refunctioning_receipt_local(project,r) for r in rows):return False
    clocks=[r['basis']['receiving_use']['as_of_clock'] for r in rows]
    return (len(clocks)==len(set(clocks)) and rows[clocks.index(max(clocks))]==receipt
            and all(project.get(k)==v for k,v in receipt['revised'].items()))


def project_refunctioning_at_choice(project,form_ref,operation,clock):
    """As-of historical meaning of a selected project course.

    None is genuinely pre-revision, False is malformed or mismatched.
    Do not use today's mutable purpose to reinterpret an earlier operation.
    """
    if type(clock) is not int:return False
    revisions=_retained_project_refunctionings(project)
    if any(not _refunctioning_receipt_local(project,r) for r in revisions):return False
    rows=[r for r in revisions if r['basis']['receiving_use']['as_of_clock']<=clock+1]
    # as_of_clock = receiving episode clock + 1; a future selected action
    # has choice clock >= the already settled receiving episode clock.
    if not rows:return None
    last=max(r['basis']['receiving_use']['as_of_clock'] for r in rows)
    rows=[r for r in rows if r['basis']['receiving_use']['as_of_clock']==last]
    if len(rows)!=1:return False
    r=rows[0];b=r['basis']
    if b.get('source_form_ref')!=form_ref or b.get('operation')!=operation:return False
    return {'receipt_ref':r['id'],'basis_ref':b['id'],'project_ref':project['id'],
        'source_form_ref':form_ref,'previous_object':r['previous']['object'],
        'previous_motive':r['previous']['motive'],'previous_operation':r['previous']['means'][0],
        **({'revision_mode':'RENEW','previous_receipt_ref':b['previous_receipt_ref']} if b.get('revision_mode')=='RENEW' else {}),
        'object':r['revised']['object'],'motive':r['revised']['motive'],'operation':operation,
        'not_a_conscious_reason_or_new_permission':True}


def qualified_project_refunctioning_refs(world,actor,*,view=None):
    # The common view supplies exact composition standing first, then
    # builds these historical receipts in temporal order. Avoid recursive
    # reconstruction of the whole view from a later project exercise.
    if view is None:
        from .historical_formation import world_qualified_formation_view
        return world_qualified_formation_view(world,actor)['qualified_project_refunctioning_refs']
    out=[];rows=[]
    for p in actor.get('projects',[]):
        for receipt in _retained_project_refunctionings(p):
            if _refunctioning_receipt_local(p,receipt):rows.append((p,receipt))
    rows.sort(key=lambda q:(q[1]['basis']['receiving_use']['as_of_clock'],q[1]['id']))
    for p,r in rows:
        b=r['basis'];f=actor.get('forms',{}).get(b.get('source_form_ref'))
        if not f:continue
        partial={**view,'qualified_project_refunctioning_refs':out}
        if b.get('revision_mode')=='RENEW':
            prior=next((q for q in _retained_project_refunctionings(p) if q.get('id')==b.get('previous_receipt_ref')),None)
            actual=_renewed_project_source(world,actor,p,f,b['receiving_event_ref'],b['receiving_experience_ref'],prior,view=partial)
        else:actual=_refunctioning_source(world,actor,p,f,b['receiving_event_ref'],b['receiving_experience_ref'],view=partial)
        if actual!=b:continue
        if len([l for l in actor.get('activity_links',[]) if l.get('source')==f['id'] and l.get('target')==p['id']
                and l.get('relation')=='RECRUITS_ACTIVITY' and l.get('contexts')==[b['location']]
                and l.get('origin')==[b['receiving_event_ref']] and l.get('evidence')==f['historical_formation']])!=1:continue
        out.append(b['id'])
    return sorted(set(out))


def eligible_activities(constitution, recruited_form_ids, encounter):
    """A project can have its own cues or be recruited through an acquired form.

    Contextual-only projects stay dormant absent real cues or a qualified
    FORM->ACTIVITY link. Noncontextual ordinary projects remain available.
    """
    actual_tags={str(t).lower() for c in encounter.cues for t in c.get('tags',[])}
    sources=set(recruited_form_ids)
    from .historical_cross_setting import cross_setting_link_available
    from .historical_work_care import work_care_link_available
    result=[]
    for p in constitution.projects:
        if p.get('status','active')!='active': continue
        from .ordinary_course_formation import ordinary_course_project_available
        if not ordinary_course_project_available(constitution,p,encounter):continue
        from .prospective_horizon import commons_care_project_available
        if not commons_care_project_available(constitution,p,encounter):continue
        undertaking=p.get('historical_undertaking_basis') or {}
        source_form=constitution.forms.get(undertaking.get('form_ref'),{})
        formation=source_form.get('historical_formation') or {}
        from .historical_formation import particular_repair_project_available
        if not particular_repair_project_available(constitution,p,encounter):continue
        if undertaking.get('vocal_livelihood_basis') or formation.get('vocal_livelihood_basis'):
            from .historical_formation import historical_form_standing
            b=formation.get('vocal_livelihood_basis')
            if (not b or b!=undertaking.get('vocal_livelihood_basis') or undertaking.get('vocal_livelihood_recruitment_mode')!=formation.get('vocal_livelihood_recruitment_mode') or b['work']['location']!=encounter.location
                    or p.get('means')!=['WORK'] or not historical_form_standing(constitution,source_form)):continue
        if undertaking.get('vocal_reproduction_basis') or formation.get('vocal_reproduction_basis'):
            from .historical_formation import historical_form_standing
            b=formation.get('vocal_reproduction_basis')
            if (not b or b!=undertaking.get('vocal_reproduction_basis') or b['vocal']['location']!=encounter.location
                    or p.get('means')!=['SING'] or not historical_form_standing(constitution,source_form)):continue
        if undertaking.get('regulatory_method_uses') or formation.get('regulatory_method_uses'):
            if undertaking.get('regulatory_method_uses')!=formation.get('regulatory_method_uses'):continue
        if undertaking and any(undertaking.get(key)!=formation.get(key)
                for key in ('exercised_form_source_refs','exercised_formation_uses','exercised_affect_source_ref','exercised_affect_use')):continue
        # A source-bound undertaking may not bypass the historical form reader
        # merely because its own contextual project has matching cues. Preserve
        # the opt-in dependency and congruence; legacy projects are unchanged.
        if (formation.get('retained_prior_episode_dependency') is True or
                'retained_prior_episode_dependency' in undertaking):
            if (not source_form or formation.get('retained_prior_episode_dependency') is not True
                    or undertaking.get('retained_prior_episode_dependency') is not True
                    or undertaking.get('explicit_prior_episode_witnesses')!=formation.get('explicit_prior_episode_witnesses')):continue
            from .historical_formation import historical_form_standing
            if not historical_form_standing(constitution,source_form):continue
        if formation.get('source_form_refs') or undertaking.get('regulatory_method_uses') or undertaking.get('exercised_form_source_refs') or undertaking.get('exercised_affect_source_ref') or formation.get('exercised_affect_source_ref'):
            from .historical_formation import historical_form_standing
            if not historical_form_standing(constitution,source_form):continue
        if p.get('source_product_takeup_basis') is not None:
            from .historical_productive_source import product_project_available
            if not product_project_available(constitution,p,encounter.location):continue
        from .bounded_adult_history import adult_basis_available
        if not adult_basis_available(constitution,p.get('adult_historical_basis')):continue
        if p.get('witnessed_relational_basis') is not None:
            from .historical_relational_formation import relational_basis_available
            if not relational_basis_available(constitution,encounter,p['witnessed_relational_basis']):continue
        if p.get('symbolic_means_basis') is not None:
            from .historical_symbolic_means import symbolic_basis_available
            if not symbolic_basis_available(constitution,encounter,p['symbolic_means_basis']):continue
        if p.get('collective_opening_basis') is not None:
            from .historical_collective_formation import collective_basis_available
            if not collective_basis_available(constitution,encounter,p['collective_opening_basis']):continue
        if p.get('resumed_care_basis') is not None:
            from .historical_recovery_formation import recovery_basis_available
            if not recovery_basis_available(constitution,encounter,p['resumed_care_basis']):continue
        if p.get('witnessed_autonomy_basis') is not None:
            from .historical_witnessed_autonomy import autonomy_basis_available
            if not autonomy_basis_available(constitution,encounter,p['witnessed_autonomy_basis']):continue
        ordinary=p.get('ordinary_vocal_genesis_basis')
        if ordinary is not None and not ordinary_vocal_project_site(
                ordinary_project_actor_view(constitution),p,
                encounter.location,encounter.world_clock):
            # Retain acquired wanting; do not grant its same-site course in
            # every unfamiliar context or on loss of historical source.
            continue
        from .reflective_regulation import ordinary_private_project_site
        if not ordinary_private_project_site(constitution,p,encounter):continue
        if p.get('possible_end_ref') is not None or p.get('incidental_takeup_basis') is not None:
            from .historical_new_direction import direction_project_available
            if not direction_project_available(constitution,p,encounter.location):continue
        if p.get('incidental_takeup_basis') is not None:
            if not any(c.get('kind')=='material_object_present'
                       and c.get('material_object_ref')==p.get('material_object_ref')
                       for c in encounter.cues):
                continue
        cue_match=bool(set(t.lower() for t in p.get('cue_terms',[])) & actual_tags)
        recruiting=[link for link in constitution.activity_links
            if link.get('relation')=='RECRUITS_ACTIVITY'
            and link.get('source') in sources and link.get('target')==p['id']
            and (not link.get('contexts') or encounter.location in link['contexts'])
            and cross_setting_link_available(constitution,encounter,link)
            and work_care_link_available(constitution,encounter,link)]
        if 'historical_refunctioning' in p or any('historical_refunctioning' in h for h in p.get('history',[])):
            receipt=p.get('historical_refunctioning') or {};b=receipt.get('basis',{})
            if (not _current_project_refunctioning(p,receipt)
                    or b.get('id') not in (getattr(constitution,'qualified_project_refunctioning_refs',None) or [])
                    or b.get('location')!=encounter.location):continue
            recruiting=[l for l in recruiting if l.get('source')==b.get('source_form_ref')]
            if not recruiting:continue
            cue_match=False
        if p.get('contextual_only') and not (cue_match or recruiting or p.get('incidental_takeup_basis') is not None): continue
        x=copy(p)
        # Retain the stored project and its means, but only project currently
        # available conditional courses into recruitment. An inaccessible
        # Other or a suspended means cannot cast a project-pressure vote.
        bindings=p.get('dependency_conditional_means',{})
        if bindings:
            present={c.get('source_actor') for c in encounter.cues
                     if c.get('kind')=='coactor_present'}
            x['means']=[m for m in p.get('means',[]) if m not in bindings or (
                bindings[m].get('status','ACTIVE')=='ACTIVE'
                and bindings[m].get('location')==encounter.location
                and (bindings[m].get('counterpart_ref') in present
                     or (m=='SIGNAL' and bindings[m].get('counterpart_ref')
                         in accessible_human_counterparts(encounter)))
                and any(j.get('id')==bindings[m].get('practice_ref')
                        and j.get('actor')==constitution.actor
                        and j.get('operation')==m
                        and j.get('coactor_ref')==bindings[m].get('counterpart_ref')
                        and j.get('status')=='ACQUIRED_CONDITIONAL_COORDINATION_NOT_DYAD_MASTERY'
                        for j in getattr(constitution,'joint_practices',[])))]
        if p.get('provisioning_means_basis') and encounter.location!=p['provisioning_means_basis']['provisioning_site']:
            x['means']=[m for m in x.get('means',[]) if m not in ('WORK','BUY_FOOD')]
        if p.get('commons_provisioning_basis') and encounter.location!=p['commons_provisioning_basis']['location']:
            x['means']=[m for m in x.get('means',[]) if m!='CONTRIBUTE_FOOD_COMMONS']
        if p.get('productive_witness_means') and not productive_witness_signs(p,encounter,constitution):
            x['means']=[m for m in x.get('means',[]) if m!='ORIENT']
        x['recruitment_basis']=['ACTIVITY_CUE'] if cue_match else []
        x['recruitment_basis'] += ['FORM_LINK:'+r['source'] for r in recruiting]
        x['motive']=p.get('motive','UNSPECIFIED_ACQUIRED_MOTIVE')
        x['object']=p['object']
        # This is an actor-accessible attempt trace, not an external verdict on
        # the project or its motive. An unfinished course remains recruitable.
        x['latest_lived_attempt']=copy(p.get('latest_lived_attempt'))
        result.append(x)
    return result


def record_activity_afterlife(actor, own_action, status, outcome, basis, event_ref,
                              object_delta=None, purpose_selection=None):
    """Preserve an *attempted* operation's separate objective activity courses.

    A blocked/partial attempt is historical conduct, not the absence of an
    activity. Only actor-selected project: bases may attach a proposed
    purpose. External action injection, shared means, and a successful world
    operation do not license objective fulfillment or psychic satisfaction.
    Returns audit receipts, not actor-experienced knowledge of the outcome.
    """
    if status not in ('PERFORMED', 'PARTIAL', 'BLOCKED'):
        raise ValueError('UNKNOWN_ACTIVITY_OPERATION_STATUS')
    project_ids={r.removeprefix('project:') for r in basis
                 if isinstance(r,str) and r.startswith('project:')}
    # A standalone explicit project-basis call is a *legacy caller assertion*.
    # The joined live runtime instead passes its selected-purpose receipt:
    # it is a historical error to read a pooled option's several courses as
    # several ACTUALLY ATTEMPTED ends.
    if purpose_selection is None:
        attribution='EXPLICIT_LEGACY_PROJECT_BASIS_ASSERTION'
    else:
        if not isinstance(purpose_selection,dict):
            raise ValueError('ACTIVITY_PURPOSE_BASIS_CONTRADICTION')
        ident=purpose_selection.get('project_id')
        status_kind=purpose_selection.get('status')
        if status_kind=='ACTOR_POLICY_SELECTED_PROJECT_COURSE':
            if (type(ident) is not str or project_ids!={ident}
                    or purpose_selection.get('project_ids',[ident])!=[ident]):
                raise ValueError('ACTIVITY_PURPOSE_BASIS_CONTRADICTION')
            project_ids={ident}
        elif status_kind=='ACTOR_POLICY_SELECTED_MULTIPLE_PROJECT_COURSES':
            refs=purpose_selection.get('project_ids')
            if (ident is not None or type(refs) is not list
                    or not 2<=len(refs)<=8
                    or any(type(x) is not str for x in refs)
                    or set(refs)!=project_ids or len(set(refs))!=len(refs)):
                raise ValueError('ACTIVITY_PURPOSE_BASIS_CONTRADICTION')
            project_ids=set(refs)
        elif status_kind in (
            'EXTERNALLY_INJECTED_NO_ATTESTED_ACTOR_PURPOSE',
            'ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE',
            # R3 issued an exploration, NOT an acquired project motive:
            # the selected event remains real activity without any falsely
            # attributed durable purpose.
            'ACTOR_POLICY_PROVISIONAL_END_TRIAL_NOT_DURABLE_MOTIVE'):
            if ident is not None or project_ids:
                raise ValueError('ACTIVITY_PURPOSE_BASIS_CONTRADICTION')
            project_ids=set()
        else:raise ValueError('ACTIVITY_PURPOSE_BASIS_CONTRADICTION')
        attribution=status_kind
        # REMONT R18 P004: a selected purpose is not merely a basis tag.
        # EVERY selected project must exist exactly once, and this exact
        # operation must be among its actual enabled means. Validate the
        # entire selection before writing even the first historical row.
        projects=actor.get('projects',[])
        for project_id in sorted(project_ids):
            matches=[p for p in projects if p.get('id')==project_id]
            if (len(matches)!=1 or own_action not in matches[0].get('means',[])):
                raise ValueError('ACTIVITY_SELECTED_MEANS_CONTRADICTION')
    # Also preflight event uniqueness for every selected project together:
    # a previously observed repeat must not append half a multi-project
    # selection before discovering the second project was duplicated.
    for project in actor.get('projects',[]):
        if project.get('id') in project_ids and any(
                h.get('event')==event_ref for h in
                project.get('operational_history',[])):
            raise ValueError('DUPLICATE_ACTIVITY_EVENT_FOR_PROJECT')
    histories=[]
    for project in actor.get('projects',[]):
        if project['id'] not in project_ids or own_action not in project.get('means',[]):
            continue
        # A repeated dispatch must not duplicate the same objective occurrence.
        if any(h.get('event')==event_ref for h in project.get('operational_history',[])):
            raise ValueError('DUPLICATE_ACTIVITY_EVENT_FOR_PROJECT')
        entry={'event':event_ref,'project':project['id'],
            'operation':own_action,'objective_outcome':outcome,'performed_status':status,
            'practical_object':project['object'],'motive_hypothesis':project.get('motive'),
            'object_transformation':copy(object_delta or {}),
            'operation_course':('INTERRUPTED_ATTEMPT' if status=='BLOCKED'
                 else 'PARTIAL_ATTEMPT' if status=='PARTIAL'
                 else 'PERFORMED_OPERATION'),
            'object_fulfillment':'NOT_INFERRED_FROM_OPERATION',
            'intent_attribution':attribution,
            'selected_at_actor_attempt':True if purpose_selection is not None else 'LEGACY_CALLER_ASSERTION',
            'other_eligible_project_courses_not_asserted':purpose_selection is not None,
            'objective_outcome_access':'WORLD_AUDIT_NOT_ACTOR_KNOWLEDGE',
            'motive_realized':'UNDETERMINED_BY_TECHNICAL_OUTCOME','grade':GRADE}
        histories.append(entry)
        project.setdefault('operational_history',[]).append(entry)
    actor.setdefault('activity_history',[]).extend(histories)
    return histories


def register_lived_activity_attempt(actor, experience, histories):
    """Write a *separate* personally undergone course, without world omniscience.

    A somatically accessible attempt may leave a revisable practical trace.
    Neither an external outcome nor an inferred motive is silently admitted
    into the actor's experienced constitution. Future situated recruitment can
    consult this actor-owned trace while original objective results stay audit.
    """
    felt=experience.get('felt_enactment') or {}
    if not felt or felt.get('objective_result_not_inferred') is not True:
        return []
    if felt.get('attempted_operation')!=experience.get('own_action'):
        return []
    visible=[c.get('id') for c in experience.get('perceived_cues',[]) if c.get('id')]
    lived=[]
    for h in histories:
        if h['operation']!=experience['own_action']:
            continue
        p=next((p for p in actor.get('projects',[]) if p['id']==h['project']),None)
        if p is None:continue
        trace={'event':h['event'],'project':h['project'],
               'attempted_operation':h['operation'],'felt':'SOMATIC_ATTEMPT_ONLY',
               'accessible_cue_refs':visible,
               'objective_outcome':'NOT_INFERRED',
               'motive_realized':'UNDETERMINED_BY_TECHNICAL_OUTCOME',
               'practical_continuation':'OPEN_FOR_FUTURE_INTERPRETATION',
               'grade':GRADE}
        p.setdefault('lived_attempt_history',[]).append(trace)
        p['latest_lived_attempt']=copy(trace)
        actor.setdefault('lived_activity_history',[]).append(trace)
        lived.append(trace)
    return lived


def possible_dependency_project_reorganizations(actor,experience,event_ref):
    """A blocked acquired undertaking can be reconstituted by a lived
    alternative, including renewed cooperation with the original Other.
    The new practical relation is conditional, not a right to care.
    """
    aid=actor.get('id');clock=experience.get('clock')
    selected=experience.get('own_practical_selection') or {}
    request=selected.get('world_request') or {}
    other=experience.get('reciprocated_partner')
    if (experience.get('actor')!=aid or type(clock) is not int
            or experience.get('own_action')!='SIGNAL'
            or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True
            or selected.get('actor')!=aid
            or selected.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or selected.get('possible_end_trial') is not None
            or selected.get('selected_project_refs')!=[]
            or request.get('operation')!='SIGNAL'
            or type(other) is not str or other==aid
            or request.get('addressed_party_ref')!=other
            or type(selected.get('option_id')) is not str):
        return []
    episodes=actor.get('lived_genesis_episodes',[])
    current=[x for x in episodes if x.get('actor')==aid
             and x.get('event_ref')==event_ref
             and x.get('experience_ref')==experience.get('ref')
             and x.get('clock')==clock
             and x.get('actor_felt_attempt')=='SIGNAL'
             and x.get('selected_addressed_party_ref')==other
             and x.get('selected_practical_option_ref')==selected['option_id']
             and x.get('received_relief',{}).get('nutrition')
             and x.get('received_sign_refs')
             and not x.get('unfinished_own_activity')]
    if len(current)!=1:return []
    now=current[0]
    participations=[x for x in actor.get('participation_history',[])
                    if x.get('actor')==aid and x.get('event_ref')==event_ref
                    and x.get('experience_ref')==experience.get('ref')
                    and x.get('joint_participation_perceived')
                    and x.get('reciprocated_partner_actor_visible')==other
                    and x.get('own_attempted_operation')=='SIGNAL'
                    and x.get('own_status')=='PERFORMED']
    if len(participations)!=1:return []
    out=[]
    for project in actor.get('projects',[])[-128:]:
        dep=project.get('takeup_evidence',{}).get('dependency_takeup_basis')
        if (not dep or project.get('status')!='active'
                or project.get('means')!=['EAT']
                or project.get('addressed_party_ref') is not None
                or project.get('dependency_conditional_means')):continue
        practice=[x for x in actor.get('joint_practices',[])
                  if x.get('id')==dep.get('dependency_practice_ref')
                  and x.get('actor')==aid and x.get('coactor_ref')==other
                  and x.get('operation')=='SIGNAL'
                  and x.get('location')==experience.get('location')
                  and x.get('status')=='ACQUIRED_CONDITIONAL_COORDINATION_NOT_DYAD_MASTERY']
        if len(practice)!=1:continue
        # The project must actually have met the contradiction; not just
        # a failed unrelated operation or an observer's speculation.
        courses=project.get('operational_history',[])
        if not courses:continue
        course=courses[-1]
        if (course.get('project')!=project['id']
                or course.get('operation')!='EAT'
                or course.get('performed_status')!='BLOCKED'
                or course.get('selected_at_actor_attempt') is not True):continue
        lived=[x for x in project.get('lived_attempt_history',[])
               if x.get('event')==course.get('event')
               and x.get('project')==project['id']
               and x.get('attempted_operation')=='EAT'
               and x.get('accessible_cue_refs')]
        failed=[x for x in episodes if x.get('actor')==aid
                and x.get('event_ref')==course.get('event')
                and x.get('actor_felt_attempt')=='EAT'
                and x.get('unfinished_own_activity')
                and x.get('location')==now.get('location')
                and type(x.get('clock')) is int and x['clock']<clock
                and not x.get('received_relief',{}).get('nutrition')]
        if len(lived)!=1 or len(failed)!=1:continue
        basis={'practice_ref':practice[0]['id'],'counterpart_ref':other,
               'location':now['location'],'blocked_project_event_ref':course['event'],
               'blocked_episode_ref':failed[0]['id'],'renewed_episode_ref':now['id'],
               'renewed_participation_ref':participations[0]['id'],
               'renewed_event_ref':event_ref,'selected_option_ref':selected['option_id'],
               'no_future_consent_or_motive_fulfillment_inferred':True}
        out.append({'kind':'REORGANIZE_PROJECT','project_id':project['id'],
                    'means':['EAT','SIGNAL'],
                    'object':'sustain nourishment through own and conditional shared means',
                    'motive':'PROVISIONAL_REORGANIZATION_OF_NOURISHMENT_UNDERTAKING',
                    'dependency_reorganization_basis':basis})
    return out[:3]


def possible_dependency_means_revisions(actor,experience,event_ref):
    """Local reversible change in a project-specific conditional means.

    Two comparable, actually lived courses after the last revision support
    optional suspension or reopening. Neither co-presence nor one refusal
    proves changed love or permanent unavailability. Unrelated operations
    are not evidence, but an intervening contrary addressed course interrupts
    the series. Keep the project, earlier practice and all receipts.
    """
    aid=actor.get('id');clock=experience.get('clock')
    sel=experience.get('own_practical_selection') or {}
    req=sel.get('world_request') or {}
    other=req.get('addressed_party_ref')
    if (experience.get('actor')!=aid or type(clock) is not int
            or experience.get('own_action')!='SIGNAL'
            or experience.get('participated') is not True
            or sel.get('actor')!=aid or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or sel.get('possible_end_trial') is not None
            or req.get('operation')!='SIGNAL'
            or type(other) is not str or other==aid
            or type(sel.get('option_id')) is not str):
        return []
    episodes=actor.get('lived_genesis_episodes',[])
    participation=actor.get('participation_history',[])
    out=[]
    for p in actor.get('projects',[])[-128:]:
        bound=p.get('dependency_conditional_means',{}).get('SIGNAL')
        if (not bound or p.get('status')!='active' or 'SIGNAL' not in p.get('means',[])
                or bound.get('counterpart_ref')!=other
                or bound.get('location')!=experience.get('location')):continue
        status=bound.get('status','ACTIVE')
        if status not in ('ACTIVE','SUSPENDED'):continue
        mode='SUSPEND' if status=='ACTIVE' else 'REOPEN'
        if sel.get('selected_project_refs')!=([p['id']] if mode=='SUSPEND' else []):continue
        # Scope and origin must be real existing actor-owned practice.
        practice=[j for j in actor.get('joint_practices',[])
                  if j.get('id')==bound.get('practice_ref') and j.get('actor')==aid
                  and j.get('coactor_ref')==other and j.get('operation')=='SIGNAL'
                  and j.get('location')==bound['location']
                  and j.get('status')=='ACQUIRED_CONDITIONAL_COORDINATION_NOT_DYAD_MASTERY']
        if len(practice)!=1:continue
        history=bound.get('revision_history',[])
        prior_ref=history[-1]['event_ref'] if history else bound['origin_event_ref']
        origins=[e for e in episodes if e.get('event_ref')==prior_ref and e.get('actor')==aid]
        if len(origins)!=1:continue
        after=origins[0]['clock']
        # Project attribution is a separate receipt, not inferred from SIGNAL.
        courses={x['event']:x for x in p.get('operational_history',[])
                 if x.get('project')==p['id'] and x.get('operation')=='SIGNAL'
                 and x.get('selected_at_actor_attempt') is True}
        rows=[]
        for e in episodes:
            if (e.get('actor')!=aid or e.get('location')!=bound['location']
                    or e.get('actor_felt_attempt')!='SIGNAL'
                    or e.get('selected_addressed_party_ref')!=other
                    or type(e.get('selected_practical_option_ref')) is not str
                    or e.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                    or not after<e['clock']<=clock):continue
            parts=[x for x in participation if x.get('actor')==aid
                   and x.get('event_ref')==e['event_ref']
                   and x.get('experience_ref')==e['experience_ref']
                   and x.get('own_attempted_operation')=='SIGNAL']
            if len(parts)!=1:
                rows.append((e,None,None));continue
            part=parts[0]
            failed=(e.get('unfinished_own_activity') and not e.get('received_relief',{}).get('nutrition')
                    and part.get('own_status') in ('PARTIAL','BLOCKED')
                    and not part.get('joint_participation_perceived')
                    and e.get('selected_project_refs')==[p['id']]
                    and e.get('selected_possible_end_trial_ref') is None
                    and e['event_ref'] in courses
                    and courses[e['event_ref']].get('performed_status') in ('PARTIAL','BLOCKED'))
            renewed=(not e.get('unfinished_own_activity') and e.get('received_relief',{}).get('nutrition')
                     and part.get('own_status')=='PERFORMED'
                     and part.get('joint_participation_perceived')
                     and part.get('reciprocated_partner_actor_visible')==other
                     and e.get('selected_project_refs')==[]
                     and e.get('selected_possible_end_trial_ref') is None
                     and e['event_ref'] not in courses)
            rows.append((e,part,'SUSPEND' if failed else 'REOPEN' if renewed else None))
        last=rows[-2:]
        if (len(last)!=2 or any(v[2]!=mode for v in last)
                or last[-1][0]['event_ref']!=event_ref
                or last[-1][0]['experience_ref']!=experience.get('ref')
                or last[-1][0]['selected_practical_option_ref']!=sel['option_id']
                or last[0][0]['clock']>=last[1][0]['clock']):continue
        basis={'mode':mode,'practice_ref':bound['practice_ref'],'counterpart_ref':other,
               'location':bound['location'],'previous_revision_event_ref':prior_ref,
               'episode_refs':[x[0]['id'] for x in last],
               'participation_refs':[x[1]['id'] for x in last],
               'event_refs':[x[0]['event_ref'] for x in last],
               'no_relationship_or_future_consent_inference':True}
        out.append({'kind':'REORGANIZE_PROJECT','project_id':p['id'],
                    'dependency_means_revision_basis':basis})
    return out[:3]


# Relations between ongoing activities are not additional universal drives.
def qualify_interactivity_deferral(alternatives, selected, deferred_id, location):
    if selected is None or selected.get('project_id') is None:
        raise ValueError('INTERACTIVITY_NO_SELECTED_COURSE')
    from .particular_interactivity import pair_extra
    offered=[x for x in alternatives if x['option_id']==deferred_id]
    if len(offered)==1:
        x=offered[0];extra=pair_extra(selected,x,location)
        if extra is not None:
            return {**extra,'selected_project':selected['project_id'],'selected_operation':selected['operation'],
                    'selected_option_ref':selected['option_id'],'deferred_project':x['project_id'],
                    'deferred_operation':x['operation'],'deferred_option_ref':x['option_id'],
                    'location':location,'not_a_performed_alternative_or_abandoned_motive':True}
    rows=[x for x in alternatives if x['option_id']==deferred_id
          and x.get('project_id') not in (None,selected['project_id'])
          and x['operation']!=selected['operation']
          and ((x.get('binding_status')=='NO_ADDRESSED_PARTY'
                and selected.get('binding_status')=='NO_ADDRESSED_PARTY'
                and not x.get('world_request',{}).get('material_object_ref')
                and not selected.get('world_request',{}).get('material_object_ref'))
               or _addressed_use_time_pair(selected,x))]
    if len(rows)!=1:raise ValueError('INTERACTIVITY_UNISSUED_DEFERRED_COURSE')
    x=rows[0]
    extra=({'course_relation_kind':'ADDRESSED_REPRODUCTIVE_USE_TIME',
            'selected_addressed_party_ref':selected.get('world_request',{}).get('addressed_party_ref'),
            'deferred_addressed_party_ref':x.get('world_request',{}).get('addressed_party_ref')}
           if _addressed_use_time_pair(selected,x) else {})
    return {**extra,'selected_project':selected['project_id'],'selected_operation':selected['operation'],
            'selected_option_ref':selected['option_id'],'deferred_project':x['project_id'],
            'deferred_operation':x['operation'],'deferred_option_ref':x['option_id'],
            'location':location,'not_a_performed_alternative_or_abandoned_motive':True}

def _interactivity_history(actor,selected,deferred,event_ref):
    paths={p['event']:p for p in actor.get('evidence_paths',[])}
    active={p['id'] for p in actor.get('projects',[]) if p.get('status','active')=='active'}
    if not {selected,deferred}<=active or selected==deferred:return None
    ex=actor.get('expectations',[])[-128:]
    for first in reversed(ex):
        if first.get('project_id')!=selected or first.get('actor')!=actor['id']:continue
        for other in reversed(ex):
            if (other.get('project_id')!=deferred or other.get('actor')!=actor['id']
                    or first.get('origin_event')!=other.get('origin_event')
                    or not first.get('shared_selected_operation_ref')
                    or first['shared_selected_operation_ref']!=other.get('shared_selected_operation_ref')):continue
            origin=paths.get(first['origin_event'],{})
            if (origin.get('purpose_status')!='ACTOR_POLICY_SELECTED_MULTIPLE_PROJECT_COURSES'
                    or not {selected,deferred}<=set(origin.get('selected_project_refs',[]))
                    or origin.get('practical_option_ref')!=first['shared_selected_operation_ref']):continue
            apps=[x.get('appraisal_history',[])[-1:] for x in (first,other)]
            if not all(apps):continue
            x,y=(v[0] for v in apps)
            if {x.get('appraisal'),y.get('appraisal')}!={'ACTOR_INTERPRETS_SUPPORTED','ACTOR_INTERPRETS_DISAPPOINTED'}:continue
            if not all(v.get('event') not in (event_ref,first['origin_event'])
                    and v.get('perceived_cue_ref') in paths.get(v.get('event'),{}).get('received_cue_refs',[])
                    and v.get('perceived_cue_ref') in v.get('actual_received_sign_refs',[])
                    for v in (x,y)):continue
            return {'shared_origin_event':first['origin_event'],
                    'selected_expectation_ref':first['id'],'deferred_expectation_ref':other['id'],
                    'selected_appraisal_event':x['event'],'deferred_appraisal_event':y['event'],
                    'selected_appraisal':x['appraisal'],'deferred_appraisal':y['appraisal']}
    return None

def possible_interactivity_relations(actor,experience,event_ref):
    sel=experience.get('own_practical_selection') or {}
    choice=sel.get('interactivity_deferral')
    if (not isinstance(choice,dict) or actor['id']!=experience.get('actor')
            or sel.get('actor')!=actor['id'] or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or experience.get('participated') is not True or experience.get('status')!='PERFORMED'
            or experience.get('own_action')!=choice.get('selected_operation')
            or sel.get('selected_project_refs')!=[choice.get('selected_project')]
            or choice.get('location')!=experience.get('location')):return []
    paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==event_ref
           and p.get('experience_ref')==experience.get('ref') and p.get('interactivity_deferral')==choice]
    if len(paths)!=1:return []
    cues=[x for x in experience.get('perceived_cues',[]) if x.get('source_actor')==actor['id']
          and x.get('kind')=='performed_'+experience['own_action'].lower()
          and x.get('id') in paths[0].get('received_cue_refs',[])]
    if len(cues)!=1:return []
    selected=choice['selected_project'];deferred=choice['deferred_project']
    from .particular_interactivity import KIND,basis_for,_reverse
    if choice.get('course_relation_kind')==KIND:
        active={p['id'] for p in actor.get('projects',[]) if p.get('status','active')=='active'}
        if not {selected,deferred}<=active:return []
        b=basis_for(actor,choice,event_ref,experience['ref'])
        if not b or b['received_own_sign_ref']!=cues[0]['id']:return []
        if any(q.get('basis',{}).get('course_relation_kind')==KIND
               and (all(q['basis'].get(k)==b[k] for k in ('location','selected_project','deferred_project',
                    'selected_operation','deferred_operation','selected_addressed_party_ref','deferred_addressed_party_ref'))
                    or _reverse(q['basis'],b))
               for p in actor['projects'] for q in p.get('interactivity_relations',[])):return []
        return [b]
    prior=(_addressed_interactivity_history(actor,choice,event_ref,experience)
           if choice.get('course_relation_kind')=='ADDRESSED_REPRODUCTIVE_USE_TIME'
           else _interactivity_history(actor,selected,deferred,event_ref))
    material=None
    if not prior:
        from .historical_vocal_livelihood import material_cultural_interactivity_basis
        material=material_cultural_interactivity_basis(actor,choice,event_ref,experience['ref'])
        if not material:return []
    p=next(p for p in actor['projects'] if p['id']==selected)
    if any(x['basis'].get('course_relation_kind')!=KIND
           and x['basis']['deferred_project']==deferred and x['basis']['location']==choice['location']
           for x in p.get('interactivity_relations',[])):return []
    if material:return [material]
    return [{**copy(choice),**prior,'actor':actor['id'],'origin_event':event_ref,
             'experience_ref':experience['ref'],'received_own_sign_ref':cues[0]['id'],'grade':GRADE}]

def admit_interactivity_relation(actor,experience,event_ref,candidate,issued_material_cultural_interactivity=()):
    if (set(candidate)!={'kind','basis','personal_sense'}
            or candidate['basis'] not in possible_interactivity_relations(actor,experience,event_ref)
            or type(candidate['personal_sense']) is not str
            or not 1<=len(candidate['personal_sense'].strip())<=400):
        raise ValueError('INTERACTIVITY_RELATION_UNQUALIFIED_HISTORY')
    b=candidate['basis']
    from .historical_vocal_livelihood import MATERIAL_CULTURAL_INTERACTIVITY
    if b.get('course_relation_kind')==MATERIAL_CULTURAL_INTERACTIVITY and b not in issued_material_cultural_interactivity:
        raise ValueError('UNISSUED_WORLD_BACKED_MATERIAL_CULTURAL_INTERACTIVITY')
    ident=stable_id('interactivity_relation',b)
    p=next(p for p in actor['projects'] if p['id']==b['selected_project'])
    p.setdefault('interactivity_relations',[]).append({'id':ident,'basis':copy(b),
        'personal_sense':candidate['personal_sense'],'status':'ACTIVE',
        'not_global_priority_or_lost_counterfactual':True,'grade':GRADE})
    return {'kind':candidate['kind'],'relation_ref':ident,'grade':GRADE}

def annotate_interactivity_relations(constitution,access,options):
    """Both activities remain possible; only their actual co-recruitment
    makes this particular relation available. No automatic winner."""
    alts=[x for o in options for x in o.get('practical_alternatives',[])]
    currents=[];readset=set()
    for p in constitution.projects[-128:]:
        for rec in p.get('interactivity_relations',[])[-16:]:
            b=rec.get('basis',{})
            if (rec.get('status')!='ACTIVE' or b.get('actor')!=constitution.actor
                    or b.get('selected_project')!=p['id'] or b.get('location')!=access.location
                    or rec.get('id')!=stable_id('interactivity_relation',b)):continue
            from .particular_interactivity import KIND
            # Exact addressed lexical refinements are not yet available here.
            if b.get('course_relation_kind')==KIND:continue
            from .historical_vocal_livelihood import material_cultural_interactivity_standing,MATERIAL_CULTURAL_INTERACTIVITY
            if not material_cultural_interactivity_standing(constitution,b):continue
            addressed=b.get('course_relation_kind')=='ADDRESSED_REPRODUCTIVE_USE_TIME'
            def matches(x,which):
                if (x.get('project_id')!=b[which+'_project']
                        or x['operation']!=b[which+'_operation']):return False
                if not addressed:return x.get('binding_status')=='NO_ADDRESSED_PARTY'
                other=b[which+'_addressed_party_ref']
                return (x.get('world_request',{}).get('addressed_party_ref')==other
                        and x.get('binding_status')==(
                            'QUALIFIED_AS_PRESENT' if other else 'NO_ADDRESSED_PARTY'))
            left=[x for x in alts if matches(x,'selected')]
            right=[x for x in alts if matches(x,'deferred')]
            if len(left)!=1 or len(right)!=1:continue
            row={'relation_ref':rec['id'],'selected_project':b['selected_project'],
                 'deferred_project':b['deferred_project'],'selected_option_ref':left[0]['option_id'],
                 'deferred_option_ref':right[0]['option_id'],'personal_sense':rec['personal_sense'],
                 **({'course_relation_kind':b['course_relation_kind'],
                     'selected_addressed_party_ref':b['selected_addressed_party_ref'],
                     'deferred_addressed_party_ref':b['deferred_addressed_party_ref']}
                    if addressed else {'course_relation_kind':MATERIAL_CULTURAL_INTERACTIVITY} if b.get('course_relation_kind')==MATERIAL_CULTURAL_INTERACTIVITY else {}),
                 'not_an_automatic_deferral':True,'grade':GRADE}
            for x in left+right:x.setdefault('interactivity_currents',[]).append(copy(row))
            currents.append({'kind':'INTERACTIVITY_HISTORICAL_CURRENT',**copy(row)})
            readset.add(rec['id'])
    return {'currents':currents,'readset':sorted(readset)}


def own_provisioning_receipt(actor,experience,world):
    """Analytic witness to actual own performed material conduct, not mind-reading.

    World claims use the pre-transition clock; only the actor's own received
    sign licenses this reference. No token genealogy of fungible money/food.
    """
    op=experience.get('own_action'); aid=actor['id']; clock=experience.get('clock')
    if (experience.get('actor')!=aid or op not in ('WORK','BUY_FOOD')
            or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True or type(clock) is not int):
        return None
    cues=[c for c in experience.get('perceived_cues',[])
          if c.get('kind')=='performed_'+op.lower() and c.get('source_actor')==aid]
    if len(cues)!=1:return None
    claims=[c for c in world.get('material_claims',[])
            if c.get('clock')==clock-1 and c.get('site')==experience.get('location')
            and ((op=='WORK' and c.get('worker')==aid and c.get('wage',0)>0
                  and c.get('worker_control_of_output') is False)
                 or (op=='BUY_FOOD' and c.get('buyer')==aid
                     and c.get('kind')=='FOOD_PURCHASE' and c.get('price_paid',0)>0
                     and c.get('goods_transferred')==1))]
    if len(claims)!=1:return None
    return {'operation':op,'actor':aid,'clock':clock,'site':experience['location'],
            'cue_ref':cues[0]['id'],'material_claim_ref':stable_id('material_claim_witness',claims[0]),
            'not_conscious_accounting_or_earmarked_income':True}


def possible_provisioning_reorganizations(actor,experience,event_ref):
    """Prior wage and purchase can become means of a particular care project.

    Current personally enacted feeding must be independently selected for that
    project and materially performed using held food. Prior actual receipts
    qualify a semantic occasion, not proof these particular wages bought this
    exact food or that work/care have no conflicting significance.
    """
    aid=actor['id']; sel=experience.get('own_practical_selection') or {}
    refs=sel.get('selected_project_refs',[])
    if (experience.get('actor')!=aid or experience.get('own_action')!='FEED'
            or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True
            or sel.get('actor')!=aid or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or len(refs)!=1 or sel.get('possible_end_trial') is not None):
        return []
    target=(sel.get('world_request') or {}).get('addressed_party_ref')
    feed=[x for x in actor.get('performed_feeding_events',[])
          if x.get('event_ref')==event_ref and x.get('giver')==aid
          and x.get('recipient')==target and x.get('material_food_source')=='GIVER_HELD_FOOD'
          and x.get('original_action_was_actor_selected') is True
          and x.get('applied_nutrition_change',0)>0]
    if len(feed)!=1:return []
    paths=actor.get('evidence_paths',[])
    now=[x for x in paths if x.get('event')==event_ref and
         x.get('experience_ref')==experience['ref'] and
         feed[0].get('received_action_sign_ref') in x.get('received_cue_refs',[])]
    if len(now)!=1:return []
    prior=[]
    for x in paths:
        v=x.get('own_provisioning_receipt_analytic_only') or {}
        if (v.get('actor')==aid and v.get('cue_ref') in x.get('received_cue_refs',[])
                and type(v.get('clock')) is int and v['clock']<experience['clock']
                and x.get('own_action')==v.get('operation')):
            prior.append((x,v))
    buys=[(x,v) for x,v in prior if v['operation']=='BUY_FOOD']
    if not buys:return []
    purchase,pv=max(buys,key=lambda x:x[1]['clock'])
    works=[(x,v) for x,v in prior if v['operation']=='WORK'
           and v['clock']<pv['clock'] and v['site']==pv['site']]
    if not works:return []
    work,wv=max(works,key=lambda x:x[1]['clock'])
    projects=[x for x in actor.get('projects',[]) if x.get('id')==refs[0]
              and x.get('status','active')=='active' and x.get('means') in (
                  ['FEED'],['FEED','CONTRIBUTE_FOOD_COMMONS'])
              and ('CONTRIBUTE_FOOD_COMMONS' not in x['means'] or x.get('commons_provisioning_basis'))
              and x.get('addressed_party_ref')==target
              and not x.get('provisioning_means_basis')]
    if len(projects)!=1:return []
    basis={'actor':aid,'recipient_ref':target,'work_event_ref':work['event'],
           'purchase_event_ref':purchase['event'],'feeding_event_ref':event_ref,
           'feeding_receipt_ref':feed[0]['id'],'work_claim_ref':wv['material_claim_ref'],
           'purchase_claim_ref':pv['material_claim_ref'],'provisioning_site':pv['site'],
           'not_proof_of_earmarked_money_or_motive_fulfillment':True}
    return [{'kind':'REORGANIZE_PROJECT','project_id':refs[0],
             'means':copy(projects[0]['means'])+['WORK','BUY_FOOD'],'provisioning_means_basis':basis}]


def own_commons_receipt(actor,experience,world,event_ref):
    """The existing material commons producer, actually exercised by this actor.

    A real contribution can change later practical means. The receipt is
    actor-local and analytic; no token earmarking, political ideology or
    unperformed feeding is inferred.
    """
    aid=actor['id'];clock=experience.get('clock');site=experience.get('location')
    sel=experience.get('own_practical_selection') or {}
    if (experience.get('actor')!=aid or type(clock) is not int
            or experience.get('own_action')!='CONTRIBUTE_FOOD_COMMONS'
            or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True
            or sel.get('actor')!=aid or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or (sel.get('world_request') or {}).get('operation')!='CONTRIBUTE_FOOD_COMMONS'):
        return None
    signs=[x for x in experience.get('perceived_cues',[])
           if x.get('kind')=='performed_contribute_food_commons'
           and x.get('source_actor')==aid and x.get('clock')==clock
           and x.get('location')==site
           and x.get('description')=='INDEPENDENT_FOOD_COMMONS_ENLARGED']
    rows=[x for x in world.get('food_commons_history',[])
          if x.get('giver')==aid and x.get('site')==site and x.get('clock')==clock
          and x.get('actor_selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
          and x.get('food_debited_from_private_holdings')==1
          and x.get('food_credited_to_independent_commons')==1]
    if len(signs)!=1 or len(rows)!=1:return None
    return {'actor':aid,'event_ref':event_ref,'experience_ref':experience['ref'],
            'clock':clock,'site':site,'cue_ref':signs[0]['id'],'commons_ref':rows[0]['id'],
            'not_a_proof_of_earmarked_food_or_collective_ideology':True}


def possible_commons_provisioning_reorganizations(actor,experience,event_ref):
    """Actual blocked care, own material contribution and actual later feeding.

    The project can acquire a new *means* through its own material history,
    not because a model supplies a political slogan. Preserve the end, other
    historically acquired means, and the former unfinished activity.
    """
    aid=actor['id'];site=experience.get('location');clock=experience.get('clock')
    sel=experience.get('own_practical_selection') or {}
    refs=sel.get('selected_project_refs',[])
    if (experience.get('actor')!=aid or type(clock) is not int
            or experience.get('own_action')!='FEED' or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True
            or sel.get('actor')!=aid or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or len(refs)!=1 or sel.get('possible_end_trial') is not None):return []
    target=(sel.get('world_request') or {}).get('addressed_party_ref')
    if type(target) is not str or target==aid:return []
    projects=[x for x in actor.get('projects',[])
              if x.get('id')==refs[0] and x.get('status','active')=='active'
              and x.get('addressed_party_ref')==target and 'FEED' in x.get('means',[])
              and 'CONTRIBUTE_FOOD_COMMONS' not in x.get('means',[])
              and not x.get('commons_provisioning_basis')]
    if len(projects)!=1:return []
    project=projects[0]
    paths=actor.get('evidence_paths',[])
    feed=[x for x in actor.get('performed_feeding_events',[])
          if x.get('event_ref')==event_ref and x.get('giver')==aid
          and x.get('recipient')==target and x.get('site')==site
          and x.get('material_food_source')=='MUTUAL_AID_FOOD'
          and x.get('original_action_was_actor_selected') is True
          and x.get('applied_nutrition_change',0)>0]
    if len(feed)!=1:return []
    now=[p for p in paths if p.get('event')==event_ref and p.get('experience_ref')==experience['ref']
         and p.get('selected_project_refs')==refs
         and p.get('practical_option_ref')==sel.get('option_id')
         and feed[0].get('received_action_sign_ref') in p.get('received_cue_refs',[])]
    if len(now)!=1:return []
    prior=[]
    for x in actor.get('material_dependency_encounters',[]):
        if (x.get('actor')!=aid or x.get('location')!=site
                or x.get('own_operation_attempted')!='FEED'
                or type(x.get('clock')) is not int or x['clock']>=clock):continue
        own=[p for p in paths if p.get('event')==x.get('event_ref')
             and p.get('experience_ref')==x.get('experience_ref')
             and p.get('selected_project_refs')==refs
             and x.get('received_nonperformance_sign_ref') in p.get('received_cue_refs',[])]
        episodes=[e for e in actor.get('lived_genesis_episodes',[])
                  if e.get('event_ref')==x.get('event_ref') and e.get('actor')==aid
                  and e.get('experience_ref')==x.get('experience_ref')
                  and e.get('selected_addressed_party_ref')==target
                  and e.get('selected_project_refs')==refs
                  and e.get('unfinished_own_activity')
                  and e.get('selected_practical_option_ref') is not None]
        if len(own)==len(episodes)==1:prior.append(x)
    if not prior:return []
    # Qualify a complete obstruction -> contribution -> actual feeding course.
    # A new, independent obstruction after a contribution does not erase the
    # earlier lived history. Still require a qualified obstruction BEFORE the
    # contribution; never use a later refusal as retrospective authorization.
    donations=[]
    for path in paths:
        x=path.get('own_commons_receipt_analytic_only',{})
        if (x.get('actor')==aid and x.get('site')==site
                and x.get('event_ref')==path.get('event')
                and x.get('experience_ref')==path.get('experience_ref')
                and x.get('cue_ref') in path.get('received_cue_refs',[])
                and type(x.get('clock')) is int and x['clock']<clock
                and any(b['clock']<x['clock'] for b in prior)):
            donations.append(x)
    if not donations:return []
    donation=max(donations,key=lambda x:x['clock'])
    blocked=max((b for b in prior if b['clock']<donation['clock']),
                key=lambda x:x['clock'])
    basis={'actor':aid,'location':site,'recipient_ref':target,
           'blocked_feeding_ref':blocked['id'],'blocked_event_ref':blocked['event_ref'],
           'actual_commons_ref':donation['commons_ref'],'contribution_event_ref':donation['event_ref'],
           'feeding_event_ref':event_ref,'feeding_receipt_ref':feed[0]['id'],
           'not_proof_of_earmarked_food_or_abandoned_other_means':True}
    return [{'kind':'REORGANIZE_PROJECT','project_id':project['id'],
             'means':copy(project['means'])+['CONTRIBUTE_FOOD_COMMONS'],
             'commons_provisioning_basis':basis}]


def _addressed_use_time_pair(selected,deferred):
    """The exact two alternatives coexist, neither automatically dominates.

    Extend the existing deferral owner to one actually addressed care course
    versus one nonaddressed material course. No imagined access, unavailable
    recipient, future promise or arbitrary object identity.
    """
    pair=[selected,deferred]
    care=[x for x in pair if x['operation'] in ('CARE','FEED')
          and x.get('binding_status')=='QUALIFIED_AS_PRESENT'
          and type(x.get('world_request',{}).get('addressed_party_ref')) is str]
    material=[x for x in pair if x['operation'] in (
              'CONTRIBUTE_FOOD_COMMONS','WORK','BUY_FOOD','EAT','REST')
              and x.get('binding_status')=='NO_ADDRESSED_PARTY'
              and x.get('world_request',{}).get('addressed_party_ref') is None]
    return len(care)==len(material)==1 and not any(
        x.get('world_request',{}).get('material_object_ref') for x in pair)


def _addressed_interactivity_history(actor,choice,event_ref,experience):
    """Actual reverse allocation of the same two projects is evidence of
    their distinct practical courses, not proof of conflict or priority."""
    aid=actor['id'];site=choice['location'];clock=experience.get('clock')
    if type(clock) is not int:return None
    projects={p['id']:p for p in actor.get('projects',[]) if p.get('status','active')=='active'}
    s=choice['selected_project'];d=choice['deferred_project']
    if not {s,d}<=set(projects):return None
    paths=actor.get('evidence_paths',[])
    def actual(p,project,operation):
        return (p.get('selected_project_refs')==[project]
                and p.get('own_action')==operation
                and any(x.get('event')==p.get('event') and x.get('project')==project
                        and x.get('operation')==operation and x.get('performed_status')=='PERFORMED'
                        and x.get('selected_at_actor_attempt') is True
                        for x in projects[project].get('operational_history',[])))
    current=[p for p in paths if p.get('event')==event_ref
             and p.get('experience_ref')==experience.get('ref')
             and p.get('interactivity_deferral')==choice
             and actual(p,s,choice['selected_operation'])]
    if len(current)!=1:return None
    previous=[]
    for p in paths:
        b=p.get('interactivity_deferral',{})
        if (b.get('course_relation_kind')!='ADDRESSED_REPRODUCTIVE_USE_TIME'
                or b.get('location')!=site or p.get('event')==event_ref
                or b.get('selected_project')!=d or b.get('deferred_project')!=s
                or b.get('selected_operation')!=choice['deferred_operation']
                or b.get('deferred_operation')!=choice['selected_operation']
                or b.get('selected_addressed_party_ref')!=choice['deferred_addressed_party_ref']
                or b.get('deferred_addressed_party_ref')!=choice['selected_addressed_party_ref']
                or not actual(p,d,choice['deferred_operation'])):continue
        lived=[e for e in actor.get('lived_genesis_episodes',[])
               if e.get('event_ref')==p.get('event') and e.get('actor')==aid
               and e.get('experience_ref')==p.get('experience_ref') and e.get('location')==site
               and e.get('selected_practical_option_ref')==b.get('selected_option_ref')
               and type(e.get('clock')) is int and e['clock']<clock
               and not e.get('unfinished_own_activity')]
        if len(lived)==1:previous.append((p,lived[0]))
    if not previous:return None
    p,e=max(previous,key=lambda x:x[1]['clock'])
    return {'earlier_reverse_deferral_event_ref':p['event'],
            'earlier_reverse_deferral_experience_ref':p['experience_ref'],
            'earlier_reverse_deferral_episode_ref':e['id'],
            'earlier_selected_project':d,
            'not_proof_of_foregone_outcome_or_fixed_priority':True}
