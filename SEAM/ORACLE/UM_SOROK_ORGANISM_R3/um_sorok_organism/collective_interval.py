"""Particular plural practice across compressed historical time.

Only the existing actor exposure and world settlement owners warrant a
positive interval. A new personally received exercise can make that history
a developmental ingredient. No missing day, appraisal, Other's intention,
consent, or explanation of interruption is created.
"""
from .types import copy,digest,stable_id


def _one(rows):
    return rows[0] if len(rows)==1 else None


def _local_plural_ancestry(actor,q):
    from .expectation_afterlife import _own_ensemble_affect_source
    aid=actor['id'];source=q.get('source_ref');start=q.get('start_clock');end=q.get('end_clock')
    fraction=q.get('supported_exposure_fraction')
    nominal=q.get('source_qualified_exposure_fraction')
    if (q.get('actor')!=aid or q.get('grade')!='SOURCEFREE_CONDITIONED_AGGREGATE_PRACTICE'
            or q.get('support_configuration')!='PLURAL_COMPONENT_PRACTICE'
            or q.get('operation')!='SING' or q.get('individual_microevents_not_invented') is not True
            or not all(type(q.get(k)) is str and q[k] for k in (
                'id','source_ref','supported_period_practice_ref','plural_routine_group_ref','location'))
            or type(start) is not int or type(end) is not int or not start<end
            or type(fraction) not in (int,float) or type(nominal) not in (int,float)
            or not 0<fraction<=nominal<=1
            or q.get('id')!=stable_id('qualified_aggregate_practice',{'actor':aid,'source':source,
                'operation':'SING','start':start,'days':end-start,'fraction':fraction,
                'mode':'PLURAL_COMPONENT_PRACTICE'})
            or q.get('modeled_participation_days')!=round((end-start)*fraction,3)
            or sum(x.get('id')==q['id'] for x in actor.get('practice_exposures',[]))!=1):return None
    project_routine=_one([(p,r) for p in actor.get('projects',[])
                        for r in p.get('recurrent_routines',[]) if r.get('id')==source])
    if project_routine is None:return None
    project,r=project_routine;pid=project['id'];group=r.get('coactivity_group')
    if (r.get('actor')!=aid or r.get('project_ref')!=pid or r.get('operation')!='SING'
            or r.get('location')!=q['location'] or type(group) is not list
            or not 3<=len(group)<=5 or any(type(m) is not str or not m for m in group)
            or group!=sorted(set(group)) or aid not in group
            or type(r.get('admitted_clock')) is not int or type(r.get('through_clock')) is not int
            or not r['admitted_clock']<=start<end<=r['through_clock']):return None
    company=sorted(set(group)-{aid});basis=r.get('basis',{});xs=basis.get('exercises',[])
    if (basis.get('coactivity_group')!=group or len(xs)!=3
            or len({x.get('event_ref') for x in xs})!=3
            or len({x.get('ensemble_occurrence_ref') for x in xs})!=3):return None
    prior=[];last=-1
    for x in xs:
        ev=x.get('event_ref');ex=x.get('experience_ref')
        p=_one([p for p in actor.get('evidence_paths',[]) if p.get('event')==ev and p.get('experience_ref')==ex])
        e=_one([e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==ev and e.get('experience_ref')==ex])
        if not p or not e or p.get('routine_exercise_analytic_only')!=x:return None
        received=_own_ensemble_affect_source(actor,p,e)
        if (not received or received['company_refs']!=company or received['project_ref']!=pid
                or received['location']!=q['location'] or received['operation']!='SING'
                or type(e.get('clock')) is not int or not last<e['clock']<=r['admitted_clock']):return None
        last=e['clock'];prior.append({'episode_ref':e['id'],'episode_digest':digest(e),
                                     'source_digest':digest(received)})
    return {'actor':aid,'project_ref':pid,'location':q['location'],'company_refs':company,
            'routine_ref':source,'founding_episode_witnesses':prior}


def settled_plural_interval(world,actor,practice_ref):
    """Reconstruct one positive actual group dose without borrowing another's exposure."""
    from .ordinary_life import resolve_plural_practice_application,qualified_actor_period_practice_refs
    from .routine_sources import LIVED_CLASS,_qualify_plural_course_anchors
    try:
        q=_one([x for x in actor.get('practice_exposures',[]) if x.get('id')==practice_ref])
        if q is None:return None
        local=_local_plural_ancestry(actor,q)
        if local is None:return None
        source=q['source_ref'];src=world.get('routine_source_registry',{}).get(source,{})
        r=_one([r for p in actor.get('projects',[]) if p.get('id')==local['project_ref']
                for r in p.get('recurrent_routines',[]) if r.get('id')==source])
        if (src.get('id')!=source or src.get('evidence_class')!=LIVED_CLASS or src.get('actor')!=actor['id']
                or src.get('from_clock')!=r['admitted_clock'] or src.get('through_clock')!=r['through_clock']
                or src.get('basis_event_refs')!=[x['event_ref'] for x in r['basis']['exercises']]):return None
        _qualify_plural_course_anchors(world,r)
        period=_one([p for p in world.get('historical_periods',[]) if any(
            d.get('actual_practice_exposure_ref')==practice_ref for d in p.get('supported_practice_doses',[]))])
        if period is None or (period['start'],period['end'])!=(q['start_clock'],q['end_clock']):return None
        if practice_ref not in qualified_actor_period_practice_refs(world,actor,period['id'],location=q['location']):return None
        actual=resolve_plural_practice_application(world,period['id'],source)
        if (not actual or actual['actor']!=actor['id'] or actual['project_ref']!=local['project_ref']
                or actual['location']!=q['location'] or actual['operation']!='SING'
                or actual['roster']!=sorted([actor['id'],*local['company_refs']])
                or actual['group_ref']!=q['plural_routine_group_ref']
                or actual['own_supported_practice_ref']!=q['supported_period_practice_ref']
                or not actual['own_supported_hours']>0
                or (actual['from_clock'],actual['through_clock'])!=(q['start_clock'],q['end_clock'])
                or ('modeled_practice_hours' in q and q['modeled_practice_hours']!=actual['own_supported_hours'])):return None
        return {'practice_ref':practice_ref,'period_ref':period['id'],'dose_ref':actual['own_supported_practice_ref'],
                'own_supported_hours':actual['own_supported_hours'],'not_daily_occurrences_or_own_appraisal':True}
    except (KeyError,TypeError,ValueError,ArithmeticError):return None


def plural_interval_formation_sources(actor,event_ref,experience_ref,*,practice_ref=None):
    """Local basis; caller separately requires the world-backed settled source."""
    from .expectation_afterlife import _own_ensemble_affect_source
    p=_one([p for p in actor.get('evidence_paths',[]) if p.get('event')==event_ref and p.get('experience_ref')==experience_ref])
    e=_one([e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==event_ref and e.get('experience_ref')==experience_ref])
    if not p or not e:return []
    current=_own_ensemble_affect_source(actor,p,e)
    if not current or current['operation']!='SING':return []
    own=[s['cue_ref'] for s in e.get('personally_perceived_sign_sources',[])
         if s.get('source_actor')==actor['id'] and s.get('kind')=='performed_sing'
         and s.get('cue_ref') in p.get('received_cue_refs',[]) and s.get('cue_ref') in e.get('received_sign_refs',[])]
    if len(own)!=1:return []
    out=[]
    for q in actor.get('practice_exposures',[]):
        if practice_ref is not None and q.get('id')!=practice_ref:continue
        a=_local_plural_ancestry(actor,q)
        if (not a or q['end_clock']>=e['clock']
                or any(a[k]!=current[k] for k in ('actor','project_ref','location','company_refs'))):continue
        prior=a['founding_episode_witnesses'][-1]
        basis={'actor':actor['id'],'location':a['location'],'practice_ref':q['id'],'practice_digest':digest(q),
               'supported_period_practice_ref':q['supported_period_practice_ref'],'source_ref':q['source_ref'],
               'source_operation':'SING','modeled_participation_days':q['modeled_participation_days'],
               'anchor_ref':a['routine_ref'],'anchor_digest':digest(a),
               'prior_episode_ref':prior['episode_ref'],'prior_episode_digest':prior['episode_digest'],
               'receiving_episode_ref':e['id'],'receiving_episode_digest':digest(e),
               'receiving_operation':'SING','current_sign_ref':own[0],
               'plural_interval_scope':{k:copy(a[k]) for k in ('project_ref','location','company_refs')},
               'aggregate_not_microepisode_or_conscious_recollection':True}
        out.append({'id':stable_id('aggregate_formation_source',basis),**basis})
    return out
