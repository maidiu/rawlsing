"""Optional common concern across two personally exercised, distinct courses.

Reuse the actor's native lived episode, settled participation, project afterlife
and M2's source-qualified routine-exercise receipt. No portable group consent,
new store, inferred common motive, or generalization of a bodily technique.
A form can connect differentiated activities without collapsing their settings.
"""
from .types import copy, stable_id, GRADE


def _get(owner,key,default=None):
    return owner.get(key,default) if isinstance(owner,dict) else getattr(owner,key,default)


def _aid(owner):
    return _get(owner,'id',_get(owner,'actor'))


def _one(rows):
    return rows[0] if len(rows)==1 else None


def _source(owner,path):
    """Requalify a particular actually selected and sensed plural exercise.

    The actor-local routine receipt is issued before development by the
    existing runtime; its exact origin is conserved rather than reconstructed
    from compressed practice hours or a merely invited roster.
    """
    aid=_aid(owner);row=path.get('routine_exercise_analytic_only')
    if not isinstance(row,dict) or row.get('actor')!=aid or row.get('operation')!='SING':return None
    group=row.get('coactivity_group');pid=row.get('project_ref');ev=row.get('event_ref');ex=row.get('experience_ref')
    if (not isinstance(group,list) or not 3<=len(group)<=5 or
            any(not isinstance(m,str) for m in group) or group!=sorted(set(group)) or aid not in group
            or not isinstance(pid,str) or not isinstance(ev,str) or not isinstance(ex,str)
            or not isinstance(row.get('location'),str) or type(row.get('clock')) is not int
            or not isinstance(row.get('ensemble_occurrence_ref'),str)
            or row.get('recipient') is not None or row.get('coactivity_partner') is not None
            or path.get('event')!=ev or path.get('experience_ref')!=ex or path.get('own_action')!='SING'
            or path.get('purpose_status')!='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
            or path.get('selected_project_refs')!=[pid] or not path.get('practical_option_ref')):return None
    paths=[p for p in _get(owner,'evidence_paths',[]) if p.get('event')==ev and p.get('experience_ref')==ex]
    if len(paths)!=1 or paths[0]!=path:return None
    ep=_one([e for e in _get(owner,'lived_genesis_episodes',[]) if e.get('actor')==aid
        and e.get('event_ref')==ev and e.get('experience_ref')==ex])
    if (not ep or ep.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':ev,'experience':ex})
            or ep.get('clock')!=row['clock'] or ep.get('location')!=row['location']
            or ep.get('actor_felt_attempt')!='SING' or ep.get('unfinished_own_activity')
            or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or ep.get('selected_project_refs')!=[pid] or ep.get('selected_addressed_party_ref') is not None
            or ep.get('selected_possible_end_trial_ref') is not None
            or ep.get('selected_practical_option_ref')!=path['practical_option_ref']):return None
    participation=_one([p for p in _get(owner,'participation_history',[]) if p.get('actor')==aid
        and p.get('event_ref')==ev and p.get('experience_ref')==ex and p.get('own_attempted_operation')=='SING'])
    if not participation or participation.get('own_status')!='PERFORMED':return None
    project=_one([p for p in _get(owner,'projects',[]) if p.get('id')==pid])
    if (not project or project.get('addressed_party_ref') is not None or project.get('means')!=['SING']):return None
    # The earlier act remains historical even if its undertaking later ends;
    # current availability is independently decided on the local project.
    actual=_one([a for a in project.get('operational_history',[]) if a.get('event')==ev
        and a.get('project')==pid and a.get('operation')=='SING' and a.get('performed_status')=='PERFORMED'
        and a.get('selected_at_actor_attempt') is True and a.get('intent_attribution')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
        and a.get('objective_outcome')=='PLURAL_VOCAL_ACTIVITY_PERFORMED'])
    personal=_one([a for a in project.get('lived_attempt_history',[]) if a.get('event')==ev
        and a.get('project')==pid and a.get('attempted_operation')=='SING' and a.get('felt')=='SOMATIC_ATTEMPT_ONLY'])
    if not actual or not personal:return None
    signs=ep.get('personally_perceived_sign_sources',[])
    received=set(path.get('received_cue_refs',[])) & set(ep.get('received_sign_refs',[])) & set(personal.get('accessible_cue_refs',[]))
    refs=[]
    for member in group:
        if member==aid:continue
        # The current/previous plural exercise receipt already requires all
        # other actual contributors heard/seen through their specific signs.
        performed=_one([s for s in signs if s.get('source_actor')==member
            and s.get('kind') in ('performed_sing','performed_ensemble_sing','performed_ensemble_join','performed_ensemble_make_space')
            and s.get('cue_ref') in received])
        present=_one([s for s in signs if s.get('source_actor')==member and s.get('kind')=='coactor_present'
                     and s.get('cue_ref') in received])
        if not performed or not present:return None
        refs.extend([performed['cue_ref'],present['cue_ref']])
    if len(refs)!=len(set(refs)):return None
    return {'exercise':copy(row),'episode_ref':ep['id'],'received_sign_refs':refs}


def _basis(earlier,later):
    a,b=earlier['exercise'],later['exercise']
    if (a['actor']!=b['actor'] or a['clock']>=b['clock'] or a['location']==b['location']
            or a['project_ref']==b['project_ref'] or a['coactivity_group']==b['coactivity_group']
            or a['ensemble_occurrence_ref']==b['ensemble_occurrence_ref']):return None
    body={'actor':a['actor'],'sources':[earlier,later],'grade':GRADE,
          'different_actual_settings_and_courses_not_shared_motive':True}
    return {'id':stable_id('cross_setting_concern',body),**body}


def _possible_cross_setting_bases(actor,experience,event_ref):
    # No extra history hydration on ordinary non-ensemble development.
    paths=actor.get('evidence_paths',[]);path=paths[-1] if paths else {}
    if (path.get('event')!=event_ref or path.get('experience_ref')!=experience.get('ref')
            or experience.get('actor')!=actor['id'] or not experience.get('own_ensemble_group_basis')):return []
    later=_source(actor,path)
    if later is None:return []
    row=later['exercise'];group=experience['own_ensemble_group_basis']
    if (row['coactivity_group']!=group.get('members') or row['ensemble_occurrence_ref']!=group.get('ensemble_occurrence_ref')
            or row['location']!=experience.get('location') or row['clock']!=experience.get('clock')):return []
    # Do not offer an identical pair repeatedly after it has constituted a form.
    for p in reversed(paths[:-1]):
        r=p.get('routine_exercise_analytic_only')
        if not isinstance(r,dict) or r.get('operation')!='SING' or r.get('location')==row['location'] or r.get('project_ref')==row['project_ref'] or r.get('coactivity_group')==row['coactivity_group']:continue
        earlier=_source(actor,p)
        if earlier is None:continue
        basis=_basis(earlier,later)
        if basis is None:continue
        pair={(x['exercise']['project_ref'],x['exercise']['location'],tuple(x['exercise']['coactivity_group'])) for x in basis['sources']}
        if any({(x['exercise']['project_ref'],x['exercise']['location'],tuple(x['exercise']['coactivity_group']))
                for x in b.get('sources',[])}==pair for f in actor.get('forms',{}).values()
                if (b:=(f.get('historical_formation') or {}).get('cross_setting_concern_basis'))):return []
        return [basis]
    return []


def possible_cross_setting_concerns(actor,experience,event_ref):
    # Transport handles to the actor's own episodes, not the analytic routine
    # row, world occurrence identity, policy ledger, or others' choices.
    return [{'id':b['id'],'courses':[{
        'project_ref':s['exercise']['project_ref'],'location':s['exercise']['location'],
        'personally_encountered_members':copy(s['exercise']['coactivity_group']),
        'episode_ref':s['episode_ref'],'received_sign_refs':copy(s['received_sign_refs'])}
        for s in b['sources']], 'optional_common_concern_not_group_motive':True}
        for b in _possible_cross_setting_bases(actor,experience,event_ref)]


def cross_setting_basis_standing(owner,basis):
    if not isinstance(basis,dict) or basis.get('actor')!=_aid(owner):return False
    src=basis.get('sources')
    if not isinstance(src,list) or len(src)!=2 or any(not isinstance(s,dict) or not isinstance(s.get('exercise'),dict) for s in src):return False
    rebuilt=[]
    for s in src:
        r=s['exercise'];p=_one([p for p in _get(owner,'evidence_paths',[]) if p.get('event')==r.get('event_ref') and p.get('experience_ref')==r.get('experience_ref')])
        if p is None:return False
        fresh=_source(owner,p)
        if fresh!=s:return False
        rebuilt.append(fresh)
    return _basis(*rebuilt)==basis


def qualify_cross_setting_concern(actor,experience,event_ref,candidate,form,formation):
    basis=_one([b for b in _possible_cross_setting_bases(actor,experience,event_ref)
                if b['id']==candidate.get('cross_setting_concern_basis_ref')])
    if not basis:raise ValueError('CROSS_SETTING_CONCERN_UNQUALIFIED_SOURCE')
    earlier,later=basis['sources'];rows=[s['exercise'] for s in basis['sources']]
    locations={r['location'] for r in rows};projects={r['project_ref'] for r in rows}
    scope=form.get('scope',{})
    if (form.get('kind') not in ('RELATIONAL_INVESTMENT','TENSION') or form.get('enables')!=['SING']
            or form.get('cues')!=['coactor'] or set(scope)!= {'locations'} or set(scope['locations'])!=locations
            or len(scope['locations'])!=2 or set(formation.get('activity_refs',[]))!=projects
            or candidate.get('new_undertaking') is not None
            or candidate.get('source_links') or formation.get('source_form_refs')
            or any(t.get('action')!='SING' for t in form.get('tendencies',[]))
            or earlier['episode_ref'] not in {p['ref'] for p in formation['prior_episodes']}
            or not set(later['received_sign_refs'])<={s['ref'] for s in formation['received_signs']}):
        raise ValueError('CROSS_SETTING_CONCERN_UNQUALIFIED_LOCAL_COURSES')
    return copy(basis)


def _local(owner,access,basis):
    if not cross_setting_basis_standing(owner,basis):return None
    row=_one([s['exercise'] for s in basis['sources'] if s['exercise']['location']==access.location])
    if row is None:return None
    present={c.get('source_actor') for c in access.cues if c.get('kind')=='coactor_present'}
    # Bounded exact local group opportunity. This affects only this new form,
    # never otherwise lawful invitations or standing original activities.
    if present != set(row['coactivity_group'])-{_aid(owner)}:return None
    p=_one([p for p in _get(owner,'projects',[]) if p.get('id')==row['project_ref']])
    return row if p and p.get('status','active')=='active' else None


def cross_setting_basis_available(owner,access,basis):
    return basis is None or _local(owner,access,basis) is not None


def cross_setting_link_available(owner,access,link):
    """Check the first consumer even if a stored link's context is altered."""
    evidence=link.get('evidence') or {};basis=evidence.get('cross_setting_concern_basis')
    source=_get(owner,'forms',{}).get(link.get('source'),{})
    original=(source.get('historical_formation') or {}).get('cross_setting_concern_basis')
    if basis is None and original is None:return True
    if not basis or basis!=original:return False
    row=_local(owner,access,basis)
    return bool(row and link.get('target')==row['project_ref'] and link.get('contexts')==[row['location']]
                and link.get('origin')==[basis['sources'][1]['exercise']['event_ref']])
