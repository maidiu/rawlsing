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
    if routine.get('controllerless_work_anchor'):
        # This reader nominates a positive realized course, not every lived
        # effort or frustration. Keep zero-output history in its owner.
        produced=receipt.get('own_stock_production_model')
        return (routine['operation']=='WORK' and type(produced) in (int,float)
                and isfinite(produced) and produced>0)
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



def _course_for_exercise(a, exercise, clock):
    """Resolve particular own selected course, not a generic project label."""
    return _one([r for p,r in _routines(a) if p['id']==exercise.get('project_ref')
                and r.get('operation')==exercise.get('operation')
                and r.get('location')==exercise.get('location')
                and bool(r.get('controllerless_work_anchor'))==bool(exercise.get('controllerless_work_anchor'))
                and all(r.get(k)==exercise.get(k) for k in
                        ('coactivity_group','coactivity_partner','recipient','food_origin','market_seller'))
                and r.get('admitted_clock',clock)<clock and r.get('through_clock',0)>clock])



def retained_method_meaning(form):
    """Identity of the acquired means, not a claim of current self-explanation."""
    return {'method_ref':form['id'], 'meaning_digest':digest(form['content']),
            'formation_digest':digest(form['routine_reorganization_basis']),
            'not_new_interpretation_or_conscious_report':True}


def _retained_application_standing(a, form, revision):
    meaning=revision.get('retained_regulatory_meaning')
    if meaning is not None and (meaning!=retained_method_meaning(form)
            or revision.get('interpretive_hypothesis')!=form['content']):return False
    reuse=revision.get('reused_regulatory_application')
    if reuse is None:return True
    if meaning is None:return False
    return any(row==reuse for row in reusable_method_applications(a,form,revision['basis'])) and (
        revision.get('mode')==reuse['mode'] and
        revision.get('effective_dose')=={'state':'ACTIVE',**reuse['dose']})


def _settled_method_uses(a, form, site, before_clock, *, original_applications_only=False):
    """Prior actor-selected applications and their exact independently realized courses.

    Preserve distinct source and current access. Do not require the method to
    remain active after its actual application. A cross-site historical use
    is valid only with its own conserved, reconstructable transfer witness.
    """
    b=form.get('routine_reorganization_basis') or {}
    if (type(before_clock) is not int or not b or form.get('actor')!=_aid(a)
            or b.get('current_clock',before_clock)>=before_clock):return
    for p,r in _routines(a):
        if r.get('location')!=site:continue
        for rev in r.get('revisions',[]):
            if original_applications_only and 'reused_regulatory_application' in rev:continue
            if (rev.get('regulatory_method_ref')!=form['id'] or not b['current_clock']<rev.get('clock',-1)<before_clock):continue
            rb=rev.get('basis') or {};ro=rb.get('own_attempt') or {}
            ep=_episode(a,rev.get('event_ref'),rb.get('experience_ref'),ro.get('operation'),ro.get('option_ref'))
            if (not ep or ep[0].get('clock')!=rev['clock'] or ep[0].get('location')!=site
                    or rb.get('actor')!=_aid(a) or rb.get('routine_ref')!=r['id']
                    or rb.get('project_ref')!=p['id'] or rb.get('clock')!=rev['clock']
                    or rb.get('event_ref')!=rev.get('event_ref') or ro.get('status')!='PERFORMED'
                    or ep[1].get('selected_project_refs')!=ro.get('selected_project_refs')
                    or ro.get('operation') not in b['possible_operations']):continue
            if not ro.get('selected_project_refs'):
                if (not _statement_dependencies(a,b) or b['location']!=site
                        or not _statement_origin_actor_standing(a,rev,*ep)):continue
                revisions=_get(a,'qualified_statement_method_revision_refs')
                if revisions is not None and rev['id'] not in revisions:continue
            if not _retained_application_standing(a,form,rev):continue
            if b['location']!=site:
                transfer=cross_setting_method_basis(a,form,rb)
                if transfer is None or rev.get('regulatory_method_transfer_basis')!=transfer:continue
            for q in r.get('modeled_course_receipts',[]):
                if (q.get('routine_revision_ref')==rev['id']
                        and rev['clock']<=q.get('from_clock',-1)<q.get('through_clock',-1)<before_clock
                        and _realized_course(a,r,q)):
                    refs=_get(a,'qualified_statement_method_application_refs')
                    if _statement_dependencies(a,b) and refs is not None and q.get('revision_material_application_ref') not in refs:continue
                    yield r,rev,q,ep[0]


def reusable_method_applications(a,form,basis):
    """An already exercised parameterization can be selected again.

    Restrict to the same own routine and site, an actually realized earlier
    explicit resize, and a different presently legal dose. Re-issue against
    the current offer. The history is a possible means, never a command or
    a promise that the independently allocated period will be realized.
    No replay of a former semantic request and no automatic revision.
    """
    from .routine_sources import effective_routine_dose
    own=basis.get('own_attempt') or {};clock=basis.get('clock');site=basis.get('location')
    if (type(clock) is not int or not site or basis.get('actor')!=_aid(a)
            or own.get('status')!='PERFORMED' or not own.get('selected_project_refs')
            or own.get('operation') not in form.get('routine_reorganization_basis',{}).get('possible_operations',[])):
        return []
    target=_one([r for _,r in _routines(a) if r['id']==basis.get('routine_ref') and r['location']==site])
    if not target:return []
    ceiling=effective_routine_dose({k:v for k,v in target.items() if k!='revisions'})
    ceiling={k:v for k,v in ceiling.items() if k!='state'}
    prior={k:v for k,v in basis.get('prior_effective_dose',{}).items() if k!='state'}
    rows=[];seen=set()
    for r,rev,q,_ in _settled_method_uses(a,form,site,clock,original_applications_only=True):
        if r['id']!=target['id'] or rev.get('mode')!='RESIZE':continue
        dose={k:v for k,v in rev.get('effective_dose',{}).items() if k!='state'}
        if (set(dose)!=set(ceiling) or dose==prior or any(type(v) not in (int,float)
                or not isfinite(v) or not 0<v<=ceiling[k] for k,v in dose.items())):continue
        key=digest(dose)
        if key in seen:continue
        seen.add(key)
        receipt={'actor':_aid(a),'method_ref':form['id'],'routine_ref':r['id'],
                 'prior_revision_ref':rev['id'],'prior_revision_digest':digest(rev),
                 'prior_period_ref':q['period_ref'],'prior_period_digest':digest(q),
                 'current_basis_digest':digest(basis),'mode':'RESIZE','dose':dose,
                 'not_current_settlement_or_required_choice':True}
        rows.append({'application_ref':stable_id('reusable_regulatory_application',receipt),**receipt})
        if len(rows)>=8:break
    return rows


def exercised_method_source_rows(a, form, site, clock, episode_refs=None):
    """Earlier exercised means as a possible source of *different* formations.

    No new operation is licensed here. The receiving formation must meet its
    own historical, material and bodily constraints. Persist exact use rather
    than an analyst's similarity between two meanings or a current cue match.
    """
    if not method_standing(a,form):return []
    rows=[]
    for r,rev,q,ep in _settled_method_uses(a,form,site,clock):
        if episode_refs is not None and ep['id'] not in episode_refs:continue
        body={'actor':_aid(a),'method_ref':form['id'],'location':site,'as_of_clock':clock,
              'episode_ref':ep['id'],'revision_ref':rev['id'],'revision_digest':digest(rev),
              'routine_ref':r['id'],'period_ref':q['period_ref'],'period_receipt_digest':digest(q),
              'not_permission_or_causal_self_explanation':True,'grade':GRADE}
        rows.append((rev['clock'],q['through_clock'],{'id':stable_id('exercised_regulatory_method_source',body),**body}))
    # One deterministic latest qualifying receipt per prior actual use.
    return [row for _,_,row in sorted(rows,key=lambda x:(x[0],x[1],x[2]['id']),reverse=True)]


def possible_exercised_method_sources(actor, experience, event_ref):
    """Bounded semantic handles to actual own earlier uses; no aggregate audit."""
    if (experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED'
            or not experience.get('participated') or not experience.get('own_practical_selection')):return []
    rows=[]
    for f in actor.get('forms',{}).values():
        if not f.get('routine_reorganization_basis') or not _statement_projection_allows(actor,f['routine_reorganization_basis']):continue
        uses=exercised_method_source_rows(actor,f,experience['location'],experience['clock'])
        if uses:
            row=uses[0]
            rows.append({'method_ref':f['id'],'prior_episode_ref':row['episode_ref'],
                         'meaning_hypothesis':f['content'],
                         'optional_source_not_new_operation_or_required_formation':True,
                         **({'world_backed_statement_origin':True} if _statement_dependencies(actor,f['routine_reorganization_basis']) else {})})
    return rows[:8]


def method_formation_sources_standing(a, formation):
    """Requalify explicit historical method dependencies at the first consumer."""
    forms=_get(a,'forms',{});refs=formation.get('source_form_refs',[])
    uses=formation.get('regulatory_method_uses',[])
    if type(refs) is not list or type(uses) is not list:return False
    # An absent original form must not be treated as an independent method.
    required={fid for fid in refs if (forms.get(fid) or {}).get('routine_reorganization_basis')}
    if any(type(u) is not dict for u in uses):return False
    if len(uses)!=len(required) or {u.get('method_ref') for u in uses}!=required:return False
    for u in uses:
        if u.get('actor')!=_aid(a) or u.get('episode_ref') not in {e['ref'] for e in formation.get('prior_episodes',[])}:return False
        f=forms.get(u['method_ref'])
        if not f or u not in exercised_method_source_rows(a,f,u.get('location'),u.get('as_of_clock'),[u.get('episode_ref')]):return False
    return True


def cross_setting_method_basis(a, form, basis):
    """Qualified re-recruitment, not automatic portability of a technique.

    A prior enacted use with an independently realized course must precede
    the fresh selected local exercise AND its own earlier positive period.
    The form stays historically located; the optional use is bound to this
    new occasion. No other actor's reserves, remembered days or permissions.
    Can be rebuilt as of the original revision even after later revisions.
    """
    b=form.get('routine_reorganization_basis') or {};own=basis.get('own_attempt') or {}
    clock=basis.get('clock');site=basis.get('location')
    if (type(clock) is not int or b.get('location')==site or not site
            or b.get('current_clock',clock)>=clock or own.get('status')!='PERFORMED'
            or own.get('operation') not in b.get('possible_operations',[])
            or form.get('actor')!=_aid(a) or basis.get('actor')!=_aid(a)):
        return None
    current=_episode(a,basis.get('event_ref'),basis.get('experience_ref'),own.get('operation'),own.get('option_ref'))
    if not current or current[0].get('location')!=site or current[0].get('clock')!=clock:return None
    if current[1].get('selected_project_refs')!=own.get('selected_project_refs'):return None
    exercise=current[1].get('routine_exercise_analytic_only') or {}
    if (exercise.get('actor')!=_aid(a) or exercise.get('location')!=site
            or exercise.get('operation')!=own.get('operation') or exercise.get('clock')!=clock
            or own.get('selected_project_refs')!=[exercise.get('project_ref')]):return None
    local=_course_for_exercise(a,exercise,clock)
    if not local:return None
    local_receipts=[q for q in local.get('modeled_course_receipts',[])
                    if local['admitted_clock']<=q.get('from_clock',-1)<q.get('through_clock',-1)<clock
                    and _realized_course(a,local,q)]
    if not local_receipts:return None
    # Earlier exact use at the formation site must precede the local course.
    uses=[(rev['clock'],q['through_clock'],r['id'],rev,q)
          for r,rev,q,_ in _settled_method_uses(a,form,b['location'],local['admitted_clock'])]
    if not uses:return None
    _,_,rid,rev,q=max(uses,key=lambda x:(x[0],x[1],x[2]))
    receipt=local_receipts[-1]
    body={'actor':_aid(a),'method_ref':form['id'],'origin_location':b['location'],
          'origin_revision_ref':rev['id'],'origin_revision_digest':digest(rev),
          'origin_routine_ref':rid,'origin_period_ref':q['period_ref'],
          'origin_receipt_digest':digest(q),'location':site,
          'local_routine_ref':local['id'],'local_period_ref':receipt['period_ref'],
          'local_receipt_digest':digest(receipt),'local_episode_ref':current[0]['id'],
          'local_event_ref':basis['event_ref'],'target_routine_ref':basis['routine_ref'],
          'not_transfer_of_world_permission_or_remembered_days':True,'grade':GRADE}
    return {'id':stable_id('regulatory_method_local_recruitment',body),**body}


def _statement_origin_actor_standing(a, revision, episode, path):
    """MINE-B R36: personally performed project-free desk inspection, not a fabricated project."""
    from .prospective_course_statement import notice_ref
    b=revision.get('basis') or {};q=b.get('own_course_statement_basis');own=b.get('own_attempt') or {}
    if type(q) is not dict:return False
    t=b.get('clock');site=b.get('location');aid=_aid(a)
    if type(t) is not int or t<1 or type(site) is not str:return False
    presence='public_notice_visible:'+notice_ref(site)+':'+str(t-1)
    option=stable_id('own_course_statement_inspection',{'actor':aid,'clock':t-1,'presence':presence})
    cue=q.get('statement_cue_ref');e=b.get('event_ref');x=b.get('experience_ref')
    if (own.get('operation')!='INSPECT' or own.get('status')!='PERFORMED' or own.get('selected_project_refs')!=[]
            or own.get('option_ref')!=option or path.get('practical_option_ref')!=option
            or path.get('selected_project_refs')!=[] or episode.get('selected_project_refs')!=[]
            or episode.get('selected_practical_option_ref')!=option
            or type(cue) is not str or cue not in path.get('received_cue_refs',[])
            or cue not in episode.get('received_sign_refs',[])
            or q.get('inspected_at_clock')!=t or q.get('statement_event_ref')!=e
            or q.get('statement_experience_ref')!=x or q.get('course',{}).get('source_ref')!=b.get('routine_ref')
            or q.get('not_current_perception_or_motive') is not True):return False
    signs=[s for s in episode.get('personally_perceived_sign_sources',[]) if s.get('cue_ref')==cue
           and s.get('kind')=='performed_inspect' and s.get('source_actor')==aid]
    parts=[p for p in _get(a,'participation_history',[]) if p.get('actor')==aid and p.get('event_ref')==e
           and p.get('experience_ref')==x and p.get('own_attempted_operation')=='INSPECT'
           and p.get('own_status')=='PERFORMED' and p.get('experienced_clock')==t
           and cue in p.get('received_cue_refs',[])]
    return (len(signs)==len(parts)==1 and parts[0]['id']==q.get('statement_participation_ref')
            ==stable_id('participation',{'actor':aid,'event':e,'experience':x,'operation':'INSPECT'}))


def qualified_statement_method_revision_refs(world,actor):
    """Transient exact world qualification; no world ledger copied into actor or model."""
    out=[]
    for _,r in _routines(actor):
        src=world.get('routine_source_registry',{}).get(r['id'],{})
        if src.get('actor')!=_aid(actor):continue
        for rev in r.get('revisions',[]):
            if rev.get('basis',{}).get('own_course_statement_basis') is None:continue
            if sum(q==rev for q in src.get('revisions',[]))!=1:continue
            # Unrelated ordinary/care histories must not import the optional
            # statement owner. A reached exact statement still requires it.
            from .prospective_course_statement import statement_revision_standing
            try:
                if statement_revision_standing(world,actor,rev):out.append(rev['id'])
            except (KeyError,ValueError,TypeError):continue
    return sorted(set(out))


def _course_receipt_key(routine_ref,receipt_digest):
    return stable_id('qualified_statement_method_course',{'routine_ref':routine_ref,'receipt_digest':receipt_digest})


def _stock_course_ancestry(world,actor,r,src):
    """Rejoin actual original own exercises without consulting current permission.

    A materially settled period alone does not establish actor-local genesis.
    Reuse the routine owner's original exact anchor qualification; do not
    demand renewed work, a current contract or another lived episode.
    """
    from .routine_sources import _controllerless_work_anchors
    try:
        return (r.get('controllerless_work_anchor') is True
                and _controllerless_work_anchors(world,actor,r)==src['controllerless_work_anchors'])
    except (KeyError,ValueError,TypeError,AttributeError,ArithmeticError):return False


def _actual_course_receipt(world,actor,r,q):
    """Rejoin a retained modeled course to the incumbent independent owners.

    Only exact historical prefix and actual effective process count; a future
    revision or a raw allocation claim cannot manufacture an earlier effect.
    Typed effect readers remain authoritative. No new physiological law.
    """
    from .routine_sources import ROUTINE_OPS,LIVED_CLASS,effective_routine_dose
    from .material_provisioning import STOCK_KIND,actual_controllerless_stock_period
    from .ordinary_life import _period_effect_rows,qualified_actor_period_practice_refs
    try:
        p=_one([x for x in world.get('historical_periods',[]) if x['id']==q['period_ref']])
        a=_one([x for x in world.get('historical_time_allocations',[]) if x['id']==q['allocation_ref']])
        if not p or not a or q.get('coverage')!='AGGREGATE_MODELED':return False
        start,end=p['start'],p['end']
        if (q['allocation_ref']!=p['qualified_material_time_allocation_ref']
                or (start,end)!=(q['from_clock'],q['through_clock'])
                or (start,end)!=(a['start_clock'],a['end_clock']) or start>=end):return False
        src=world.get('routine_source_registry',{}).get(r['id'],{})
        if (src.get('id')!=r['id'] or src.get('actor')!=actor['id'] or src.get('evidence_class')!=LIVED_CLASS
                or src.get('process',{}).get('routine_project_ref')!=r['project_ref']
                or src.get('operation')!=r['operation'] or src.get('location')!=r['location']):return False
        revisions=[v for v in r.get('revisions',[]) if v['clock']<=start]
        if revisions!=[v for v in src.get('revisions',[]) if v['clock']<=start]:return False
        ref=revisions[-1]['id'] if revisions else None
        if q.get('routine_revision_ref')!=ref:return False
        dose=effective_routine_dose({**r,'revisions':revisions})
        kind=ROUTINE_OPS.get(r['operation'],'QUALIFIED_ROUTINE_PRACTICE')
        if bool(r.get('controllerless_work_anchor'))!=(src.get('kind')==STOCK_KIND):return False
        if src.get('kind')==STOCK_KIND:
            if (r['operation']!='WORK' or not r.get('controllerless_work_anchor')
                    or not src.get('controllerless_work_anchors')
                    or src.get('process',{}).get('kind')!=STOCK_KIND
                    or not _stock_course_ancestry(world,actor,r,src)):return False
            kind=STOCK_KIND
        proc=_one([x for x in p['processes'] if type(x) is dict and x.get('source_ref')==r['id']])
        if (not proc or proc.get('actor')!=actor['id'] or proc.get('kind')!=kind or proc.get('location')!=r['location']
                or proc.get('routine_revision_ref')!=ref or dose['state']!='ACTIVE'
                or not 0<proc['hours_per_active_day']<=dose['hours_per_active_day']
                or not 0<proc['provisional_exposure_fraction']<=dose['provisional_exposure_fraction']
                or round((end-start)*proc['hours_per_active_day']*proc['provisional_exposure_fraction'],5)!=q['own_modeled_hours']):return False
        effects=_period_effect_rows(world,p,a,actor['id']);refs=set(q['own_aggregate_effect_refs'])
        if not refs or not _realized_course(actor,r,q):return False
        if kind==STOCK_KIND:
            # The same operation label is not the same material relation.
            # A positive production witness must be the exact settled own
            # input/output result, not an allocated window or a wage claim.
            row=actual_controllerless_stock_period(world,p['id'],r['id'])
            return bool(row and row['worker']==actor['id'] and row['site']==r['location']
                and row['modeled_labor_hours']==q['own_modeled_hours']
                and row['stock_units_produced']>0
                and row['stock_units_produced']==q.get('own_stock_production_model')
                and refs=={row['id']} and row['id'] in {x['ref'] for x in effects if x['role']=='STOCK_WORK'})
        if kind=='QUALIFIED_REST_RECOVERY':
            row=_one([x for x in a.get('rest_recovery_periods',[]) if x.get('source_ref')==r['id'] and x.get('actor')==actor['id'] and x.get('location')==r['location']])
            return bool(row and row['id']==stable_id('period_rest_recovery',{'allocation':a['id'],'source':r['id']})
                and refs=={row['id']} and row['id'] in {x['ref'] for x in effects if x['role']=='OWN_REST_RECOVERY'}
                and row['actual_rest_recovery_model']==q.get('own_rest_recovery_model'))
        if kind=='QUALIFIED_ROUTINE_PRACTICE':
            practice=set(qualified_actor_period_practice_refs(world,actor,p['id'],location=r['location']))
            exposures={x['id'] for x in actor.get('practice_exposures',[]) if x.get('source_ref')==r['id'] and x['id'] in practice}
            loads={x['id'] for x in a.get('lived_practice_loads',[]) if x.get('actor')==actor['id'] and any(v.get('source_ref')==r['id'] for v in x.get('claims',[]))}
            return bool(refs&exposures and refs<=exposures|loads)
        owners={'QUALIFIED_REPRODUCTIVE_CARE':('reproductive_labor_periods','CARE_GIVEN'),
                'QUALIFIED_MATERIAL_FEEDING':('material_provisioning_periods','PROVISION_GIVEN'),
                'QUALIFIED_WAGE_LABOR':('wage_labor_periods','WAGE_WORK'),
                'QUALIFIED_SELF_MEAL':('material_self_meal_periods','OWN_MEAL'),
                'QUALIFIED_FOOD_PURCHASE':('material_purchase_periods','OWN_PURCHASE')}
        if kind not in owners:return False
        owner,role=owners[kind]
        owned={x['id'] for x in world.get(owner,[]) if x.get('source_ref')==r['id'] and x.get('start_clock')==start and x.get('end_clock')==end}
        return refs<=(owned&{x['ref'] for x in effects if x['role']==role})
    except (KeyError,ValueError,TypeError):return False


def qualified_statement_method_course_refs(world,actor,revision_refs):
    if not revision_refs:return []
    return sorted({_course_receipt_key(r['id'],digest(q)) for _,r in _routines(actor)
        for q in r.get('modeled_course_receipts',[]) if _actual_course_receipt(world,actor,r,q)})


def qualified_statement_method_application_refs(world,actor,course_refs,revision_refs):
    """Join exact settled application independently of original acquisition."""
    from .routine_sources import resolve_routine_revision_material_application
    refs=[];standing=set(course_refs)
    for _,r in _routines(actor):
        for q in r.get('modeled_course_receipts',[]):
            ref=q.get('revision_material_application_ref')
            rev=_one([v for v in r.get('revisions',[]) if v.get('id')==q.get('routine_revision_ref')])
            f=actor.get('forms',{}).get((rev or {}).get('regulatory_method_ref'),{})
            if (not ref or _course_receipt_key(r['id'],digest(q)) not in standing
                    or not _statement_dependencies(actor,f.get('routine_reorganization_basis',{}))):continue
            if rev.get('basis',{}).get('own_course_statement_basis') is not None and rev['id'] not in revision_refs:continue
            try:
                app=resolve_routine_revision_material_application(world,actor,ref)
                if app and app.get('disposition')=='REVISED_DOSE_SETTLED' and app.get('revision_ref')==rev['id']:refs.append(ref)
            except (KeyError,ValueError,TypeError):continue
    return sorted(set(refs))


def statement_method_world_view(world,actor):
    revisions=qualified_statement_method_revision_refs(world,actor)
    courses=qualified_statement_method_course_refs(world,actor,revisions)
    return {**actor,'qualified_statement_method_revision_refs':revisions,
            'qualified_statement_method_course_refs':courses,
            'qualified_statement_method_application_refs':qualified_statement_method_application_refs(world,actor,courses,revisions)}


def _statement_dependencies(a,b,seen=()):
    """Exact own statement origins, including method ancestry; raw local read only."""
    ref=b.get('revision_ref');r=_one([r for _,r in _routines(a) if r['id']==b.get('revised_routine_ref')])
    rev=_one([q for q in (r or {}).get('revisions',[]) if q.get('id')==ref])
    if rev is None:return set()
    deps={ref} if rev.get('basis',{}).get('own_course_statement_basis') is not None else set()
    parent=b.get('prior_method_ref')
    if parent and parent not in seen:
        old=_get(a,'forms',{}).get(parent,{})
        deps|=_statement_dependencies(a,old.get('routine_reorganization_basis',{}),(*seen,parent))
    return deps


def _statement_projection_allows(a,b,*,local_replay=False):
    deps=_statement_dependencies(a,b)
    if not deps:return True
    refs=_get(a,'qualified_statement_method_revision_refs')
    courses=_get(a,'qualified_statement_method_course_refs')
    return (local_replay and refs is None and courses is None) or (refs is not None and courses is not None and deps<=set(refs)
        and _course_receipt_key(b.get('lived_routine_ref'),b.get('period_receipt_digest')) in courses)


def method_world_standing(world,a,form):
    view=statement_method_world_view(world,a)
    return method_standing(view,form)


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
    lived=_course_for_exercise(a,exercise,clock)
    if not lived:return
    for p,r in routines:
        if r['id']==lived['id'] or r.get('location')!=location:continue
        for rev in r.get('revisions',[]):
            b=rev.get('basis') or {};own=b.get('own_attempt') or {}
            if (b.get('actor')!=_aid(a) or b.get('routine_ref')!=r['id'] or b.get('project_ref')!=p['id']
                    or b.get('event_ref')!=rev.get('event_ref') or b.get('clock')!=rev.get('clock')
                    or type(rev.get('clock')) is not int or rev['clock']>=clock
                    or own.get('status')!='PERFORMED' or (not own.get('selected_project_refs') and b.get('own_course_statement_basis') is None)):continue
            earlier=_episode(a,rev['event_ref'],b.get('experience_ref'),own.get('operation'),own.get('option_ref'))
            if (not earlier or earlier[0]['clock']!=rev['clock']
                    or earlier[0].get('location')!=location
                    or earlier[1].get('selected_project_refs')!=own['selected_project_refs']):continue
            if b.get('own_course_statement_basis') is not None and not _statement_origin_actor_standing(a,rev,*earlier):continue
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
            if parent and (prior.get('routine_reorganization_basis') or {}).get('location')!=location:
                transfer=cross_setting_method_basis(a,prior,b)
                if transfer is None or rev.get('regulatory_method_transfer_basis')!=transfer:continue
            if parent and (not prior or not _retained_application_standing(a,prior,rev)):continue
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
    if not _statement_projection_allows(a,b,local_replay=True):return False
    if form.get('origin')!=[b.get('current_event_ref')]:return False
    if not any(row==b for row in _source_rows(a,b.get('current_event_ref'),b.get('current_experience_ref'),
                    b.get('current_clock'),b.get('location'))):return False
    parent=b.get('prior_method_ref')
    if parent is not None:
        old=_get(a,'forms',{}).get(parent)
        if not old or not method_standing(a,old,(*seen,form['id'])):return False
    return True


def possible_regulatory_methods(actor,experience,event_ref,*,local_replay=False):
    # Most ordinary encounters have no revised course at all. Do not scan
    # a long biography just to conclude that no method can be nominated.
    if not any(r.get('revisions') for _,r in _routines(actor)):return []
    paths=actor.get('evidence_paths',[])
    if not paths or not paths[-1].get('routine_exercise_analytic_only'):return []
    existing={f.get('routine_reorganization_basis',{}).get('revision_ref') for f in actor.get('forms',{}).values()}
    offers=[]
    for b in _source_rows(actor,event_ref,experience['ref'],experience['clock'],experience['location']):
        if b['revision_ref'] in existing or not _statement_projection_allows(actor,b,local_replay=local_replay):continue
        parent=b['prior_method_ref']
        if parent is not None:
            f=actor['forms'].get(parent)
            if not f or f.get('lifecycle')!='ACTIVE' or not method_standing(actor,f):continue
        # No aggregate dose, exact objective counterfactual, or remembered
        # history in the model-facing nomination: only opaque source handle.
        offers.append({'basis_ref':b['id'],'historical_source_ref':parent or b['revised_project_ref'],
                       'perceived_cue_ref':b['current_cue_ref'],'possible_operations':b['possible_operations'],
                       'prior_method_ref':parent,'optional_reorganization_not_schedule':True,
                       **({'world_backed_statement_origin':True} if _statement_dependencies(actor,b) else {})})
    return offers[:8]


def qualify_method(actor,experience,event_ref,proposal,*,issued_statement_methods=()):
    offer=_one([q for q in possible_regulatory_methods(actor,experience,event_ref,local_replay=True)
                if q['basis_ref']==proposal.get('routine_reorganization_basis_ref')])
    if (not offer or proposal.get('historical_source_ref')!=offer['historical_source_ref']
            or proposal.get('perceived_cue_ref')!=offer['perceived_cue_ref']
            or proposal.get('future_operation') not in offer['possible_operations']):
        raise ValueError('REGULATORY_METHOD_UNQUALIFIED_HISTORY')
    if offer.get('world_backed_statement_origin') and offer not in issued_statement_methods:
        raise ValueError('REGULATORY_METHOD_UNISSUED_STATEMENT_ORIGIN')
    meaning=proposal.get('method_meaning')
    if type(meaning) is not str or not meaning.strip() or len(meaning)>512:
        raise ValueError('REGULATORY_METHOD_INVALID_MEANING')
    return next(b for b in _source_rows(actor,event_ref,experience['ref'],experience['clock'],experience['location'])
                if b['id']==offer['basis_ref'])


def available_methods(actor,basis,*,local_replay=False,current_statement_qualified=False):
    """Additional sources of interpretation, NOT a gate on ordinary offers."""
    own=basis.get('own_attempt') or {}
    if own.get('status')!='PERFORMED':return []
    project_free=not own.get('selected_project_refs')
    if project_free:
        if not (current_statement_qualified or local_replay):return []
        ep=_episode(actor,basis.get('event_ref'),basis.get('experience_ref'),own.get('operation'),own.get('option_ref'))
        if not ep or not _statement_origin_actor_standing(actor,{'basis':basis},*ep):return []
    out=[]
    for f in _get(actor,'forms',{}).values():
        b=f.get('routine_reorganization_basis')
        if (not b or f.get('lifecycle')!='ACTIVE'
                or b['current_clock']>=basis.get('clock',0) or b['revised_routine_ref']==basis.get('routine_ref')
                or own.get('operation') not in b['possible_operations']
                or not method_standing(actor,f) or not _statement_projection_allows(actor,b,local_replay=local_replay)):continue
        cross=b['location']!=basis.get('location')
        if project_free and (cross or not _statement_dependencies(actor,b)):continue
        if cross and cross_setting_method_basis(actor,f,basis) is None:continue
        applications=reusable_method_applications(actor,f,basis)
        out.append({'method_ref':f['id'],'meaning_hypothesis':f['content'],
                    **({'reusable_applications':[{'application_ref':x['application_ref'],'mode':x['mode'],'dose':copy(x['dose'])} for x in applications]} if applications else {}),
                    **({'requalified_at_new_site':True} if cross else {}),
                    'not_required_or_a_new_dose':True,
                    **({'world_backed_statement_origin':True} if _statement_dependencies(actor,b) else {})})
    return out[:8]


def statement_method_issuers(methods=(),applications=(),uses=()):
    return {'issued_statement_methods':[copy(q) for q in methods if q.get('world_backed_statement_origin') is True],
            'issued_statement_method_applications':[copy(q) for q in applications if any(m.get('world_backed_statement_origin') is True for m in q.get('historically_available_regulatory_methods',[]))],
            'issued_statement_method_uses':[copy(q) for q in uses if q.get('world_backed_statement_origin') is True]}
