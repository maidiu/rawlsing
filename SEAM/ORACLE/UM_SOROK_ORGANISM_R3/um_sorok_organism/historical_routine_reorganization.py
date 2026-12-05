"""A-F02: an actually revised recurrent course can generate a learned method.

Existing routine and reflective form owners retain the history. A modeled
period is an analytic condition, not remembered daily activity. A new form
can inform a fresh lawful revision; it cannot write a dose or force a choice.
"""
from math import isfinite
from .types import stable_id, digest, copy, GRADE
from .historical_symbolic_means import performed_episode


def _get(a,k,default=None):
    return a.get(k,default) if isinstance(a,dict) else getattr(a,k,default)


def _aid(a):return _get(a,'id',_get(a,'actor'))
def _one(rows):return rows[0] if len(rows)==1 else None


def _routines(a):
    return [(p,r) for p in _get(a,'projects',[]) for r in p.get('recurrent_routines',[])
            if r.get('actor')==_aid(a) and r.get('project_ref')==p['id']]


def _episode(a,event,experience,operation,option,project=None):
    path=_one([p for p in _get(a,'evidence_paths',[]) if p.get('event')==event
              and p.get('experience_ref')==experience and p.get('own_action')==operation
              and p.get('practical_option_ref')==option
              and p.get('provisional_end_trial_ref_analytic_only') is None
              and (project is None or p.get('selected_project_refs')==[project])])
    e=_one([x for x in _get(a,'lived_genesis_episodes',[]) if x.get('actor')==_aid(a)
           and x.get('event_ref')==event and x.get('experience_ref')==experience
           and x.get('actor_felt_attempt')==operation
           and x.get('selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
           and x.get('selected_practical_option_ref')==option])
    if not path or not e or type(option) is not str:return None
    if not performed_episode({'id':_aid(a),'evidence_paths':_get(a,'evidence_paths',[]),
                             'participation_history':_get(a,'participation_history',[])},e):return None
    return e,path



def _realized_course(a, routine, receipt):
    """Read the actual effect of a particular own historical course.

    An allocated practice window and even a realized bodily expenditure are
    not necessarily supported practice. The independent period owner may have
    withheld every unit of practice (e.g. material deprivation or inadequate
    support). Preserve that allocation and its load, but do not let them
    produce a newly learned psychological method as if practice occurred.
    For practice, bind the precise, positive actor-local aggregate exposure;
    never import another participant's reserves or the world audit as memory.
    Other material/recovery courses retain their distinct existing warrant.
    """
    from .routine_sources import ROUTINE_OPS
    hours = receipt.get('own_modeled_hours')
    refs = receipt.get('own_aggregate_effect_refs')
    if (receipt.get('coverage') != 'AGGREGATE_MODELED'
            or type(hours) not in (int, float) or not isfinite(hours) or hours <= 0
            or type(refs) is not list or not refs):
        return False
    if ROUTINE_OPS.get(routine['operation'], 'QUALIFIED_ROUTINE_PRACTICE') != 'QUALIFIED_ROUTINE_PRACTICE':
        return True
    supported = receipt.get('own_supported_practice_hours')
    fraction = receipt.get('own_supported_practice_fraction')
    dose = receipt.get('own_supported_practice_ref')
    if (type(supported) not in (int, float) or not isfinite(supported)
            or not 0 < supported <= hours
            or type(fraction) not in (int, float) or not isfinite(fraction)
            or not 0 < fraction <= 1 or type(dose) is not str or not dose):
        return False
    exposure = _one([e for e in _get(a, 'practice_exposures', [])
                     if e.get('id') in refs and e.get('actor') == _aid(a)
                     and e.get('source_ref') == routine['id']
                     and e.get('operation') == routine['operation']
                     and e.get('location') == routine['location']
                     and e.get('start_clock') == receipt.get('from_clock')
                     and e.get('end_clock') == receipt.get('through_clock')
                     and e.get('supported_period_practice_ref') == dose
                     and e.get('supported_exposure_fraction') == fraction
                     and e.get('grade') == 'SOURCEFREE_CONDITIONED_AGGREGATE_PRACTICE'
                     and e.get('individual_microevents_not_invented') is True])
    return exposure is not None


def _source_rows(a, event, experience, clock, location):
    """Read exact actor-local sources, no aggregate account exported as meaning."""
    if type(clock) is not int:return
    path=_one([p for p in _get(a,'evidence_paths',[]) if p.get('event')==event
              and p.get('experience_ref')==experience])
    if not path:return
    exercise=path.get('routine_exercise_analytic_only') or {}
    if (exercise.get('actor')!=_aid(a) or exercise.get('clock')!=clock
            or exercise.get('location')!=location):return
    later=_episode(a,event,experience,exercise.get('operation'),path.get('practical_option_ref'),exercise.get('project_ref'))
    if not later:return
    signs=[x['cue_ref'] for x in later[0].get('personally_perceived_sign_sources',[])
           if x.get('kind')=='performed_'+exercise['operation'].lower()
           and x.get('source_actor')==_aid(a) and x.get('cue_ref') in path.get('received_cue_refs',[])]
    if len(signs)!=1:return
    routines=_routines(a)
    lived=_one([r for p,r in routines if p['id']==exercise['project_ref']
                and r.get('operation')==exercise['operation'] and r.get('location')==location
                # Same enduring project and operation can have distinct lived
                # courses. Qualify the particular independently exercised one,
                # not all courses of that project or an arbitrary first match.
                and all(r.get(k)==exercise.get(k) for k in
                        ('coactivity_group','coactivity_partner','recipient','food_origin','market_seller'))
                and r.get('admitted_clock',clock)<clock and r.get('through_clock',0)>clock])
    if not lived:return
    for p,r in routines:
        if r['id']==lived['id'] or r.get('location')!=location:continue
        for rev in r.get('revisions',[]):
            b=rev.get('basis') or {};own=b.get('own_attempt') or {}
            if (b.get('actor')!=_aid(a) or b.get('routine_ref')!=r['id'] or b.get('project_ref')!=p['id']
                    or b.get('event_ref')!=rev.get('event_ref') or b.get('clock')!=rev.get('clock')
                    or type(rev.get('clock')) is not int or rev['clock']>=clock
                    or own.get('status')!='PERFORMED' or not own.get('selected_project_refs')):continue
            earlier=_episode(a,rev['event_ref'],b.get('experience_ref'),own.get('operation'),own.get('option_ref'))
            if (not earlier or earlier[0]['clock']!=rev['clock']
                    or earlier[0].get('location')!=location
                    or earlier[1].get('selected_project_refs')!=own['selected_project_refs']):continue
            receipts=[q for q in lived.get('modeled_course_receipts',[])
                if rev['clock']<=q.get('from_clock',-1)<q.get('through_clock',-1)<clock
                and _realized_course(a,lived,q)]
            # Require the actual realized distinct course AFTER the revision,
            # not a counterfactual claim that the revision caused all effects.
            if not receipts:continue
            receipt=receipts[-1]
            # A later revision of this same source cannot be silently credited
            # to an earlier one. The realized period begins under this version.
            if any(rev['clock']<v['clock']<=receipt['from_clock'] for v in r.get('revisions',[])):continue
            parent=rev.get('regulatory_method_ref')
            prior=_get(a,'forms',{}).get(parent,{}) if parent else {}
            inherited=(prior.get('routine_reorganization_basis') or {}).get('possible_operations',[])
            row={'actor':_aid(a),'location':location,'revision_ref':rev['id'],
                 'revision_digest':digest(rev),'revised_routine_ref':r['id'],
                 'revised_project_ref':p['id'],'revision_event_ref':rev['event_ref'],
                 'revision_clock':rev['clock'],'lived_routine_ref':lived['id'],
                 'lived_project_ref':exercise['project_ref'],'period_ref':receipt['period_ref'],
                 'period_receipt_digest':digest(receipt),'current_event_ref':event,
                 'current_experience_ref':experience,'current_clock':clock,'current_cue_ref':signs[0],
                 'current_episode_ref':later[0]['id'],'prior_method_ref':parent,
                 'possible_operations':sorted({own['operation'],exercise['operation'],*inherited}),
                 'not_recalled_modeled_days_or_counterfactual_cause':True,'grade':GRADE}
            row['id']=stable_id('historical_regulatory_method',row)
            yield row


def method_standing(a,form,seen=()):
    b=form.get('routine_reorganization_basis')
    if not b or form.get('actor')!=_aid(a) or form['id'] in seen:return False
    if form.get('origin')!=[b.get('current_event_ref')]:return False
    if not any(row==b for row in _source_rows(a,b.get('current_event_ref'),b.get('current_experience_ref'),
                    b.get('current_clock'),b.get('location'))):return False
    parent=b.get('prior_method_ref')
    if parent is not None:
        old=_get(a,'forms',{}).get(parent)
        if not old or not method_standing(a,old,(*seen,form['id'])):return False
    return True


def possible_regulatory_methods(actor,experience,event_ref):
    # Most ordinary encounters have no revised course at all. Do not scan
    # a long biography just to conclude that no method can be nominated.
    if not any(r.get('revisions') for _,r in _routines(actor)):return []
    paths=actor.get('evidence_paths',[])
    if not paths or not paths[-1].get('routine_exercise_analytic_only'):return []
    existing={f.get('routine_reorganization_basis',{}).get('revision_ref') for f in actor.get('forms',{}).values()}
    offers=[]
    for b in _source_rows(actor,event_ref,experience['ref'],experience['clock'],experience['location']):
        if b['revision_ref'] in existing:continue
        parent=b['prior_method_ref']
        if parent is not None:
            f=actor['forms'].get(parent)
            if not f or f.get('lifecycle')!='ACTIVE' or not method_standing(actor,f):continue
        # No aggregate dose, exact objective counterfactual, or remembered
        # history in the model-facing nomination: only opaque source handle.
        offers.append({'basis_ref':b['id'],'historical_source_ref':parent or b['revised_project_ref'],
                       'perceived_cue_ref':b['current_cue_ref'],'possible_operations':b['possible_operations'],
                       'prior_method_ref':parent,'optional_reorganization_not_schedule':True})
    return offers[:8]


def qualify_method(actor,experience,event_ref,proposal):
    offer=_one([q for q in possible_regulatory_methods(actor,experience,event_ref)
                if q['basis_ref']==proposal.get('routine_reorganization_basis_ref')])
    if (not offer or proposal.get('historical_source_ref')!=offer['historical_source_ref']
            or proposal.get('perceived_cue_ref')!=offer['perceived_cue_ref']
            or proposal.get('future_operation') not in offer['possible_operations']):
        raise ValueError('REGULATORY_METHOD_UNQUALIFIED_HISTORY')
    meaning=proposal.get('method_meaning')
    if type(meaning) is not str or not meaning.strip() or len(meaning)>512:
        raise ValueError('REGULATORY_METHOD_INVALID_MEANING')
    return next(b for b in _source_rows(actor,event_ref,experience['ref'],experience['clock'],experience['location'])
                if b['id']==offer['basis_ref'])


def available_methods(actor,basis):
    """Additional sources of interpretation, NOT a gate on ordinary offers."""
    own=basis.get('own_attempt') or {}
    if own.get('status')!='PERFORMED' or not own.get('selected_project_refs'):return []
    out=[]
    for f in _get(actor,'forms',{}).values():
        b=f.get('routine_reorganization_basis')
        if (not b or f.get('lifecycle')!='ACTIVE' or b['location']!=basis.get('location')
                or b['current_clock']>=basis.get('clock',0) or b['revised_routine_ref']==basis.get('routine_ref')
                or own.get('operation') not in b['possible_operations']
                or not method_standing(actor,f)):continue
        out.append({'method_ref':f['id'],'meaning_hypothesis':f['content'],
                    'not_required_or_a_new_dose':True})
    return out[:8]
