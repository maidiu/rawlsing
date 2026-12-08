"""Disposable B mechanism proof only: selected purpose projections over one occurrence.
Apply to a copy of exact C401. Not a general or owner-authorized repair.
"""
import sys,hashlib
from pathlib import Path
base=Path(sys.argv[1])/'um_sorok_organism'
def change(file,sha,edits):
    f=base/file;b=f.read_bytes();git=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
    if git!=sha:raise ValueError('SOURCE_ID '+file+' '+git)
    s=b.decode()
    for old,new in edits:
        if s.count(old)!=1:raise ValueError('SOURCE_ANCHOR '+file+' '+old[:80])
        s=s.replace(old,new)
    f.write_text(s)
change('routine_sources.py','1a0ad18640b202ad7a47f59e96074cd899181c19',[
    ('def routine_exercise_receipt(actor,experience,event_ref):','def routine_exercise_receipt(actor,experience,event_ref,project_ref=None):'),
    ("    partner=experience.get('reciprocated_partner')\n    group=experience.get('own_ensemble_group_basis')", """    partner=experience.get('reciprocated_partner')
    group=experience.get('own_ensemble_group_basis')
    plural=type(refs) is list and len(refs)>1
    if plural:
        if (op not in ('REST','EAT') or partner is not None or group is not None
                or any(type(ref) is not str or not ref for ref in refs)
                or not 2<=len(refs)<=8 or len(set(refs))!=len(refs)
                or project_ref not in refs or not isinstance(sel.get('option_id'),str)
                or (sel.get('world_request') or {}).get('addressed_party_ref') is not None
                or (sel.get('world_request') or {}).get('material_object_ref') is not None):return None
    elif project_ref is not None and refs!=[project_ref]:return None"""),
    ("            or len(refs)!=1 or sel.get('possible_end_trial') is not None):", "            or (not plural and len(refs)!=1) or sel.get('possible_end_trial') is not None):"),
    ("    project=next((p for p in actor.get('projects',[]) if p['id']==refs[0]),None)","    project=next((p for p in actor.get('projects',[]) if p['id']==(project_ref if plural else refs[0])),None)"),
    ("          and x.get('intent_attribution')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE']", "          and x.get('intent_attribution')==('ACTOR_POLICY_SELECTED_MULTIPLE_PROJECT_COURSES' if plural else 'ACTOR_POLICY_SELECTED_PROJECT_COURSE')]"),
    ("            'clock':clock,'not_future_undertaking_or_observed_daily_history':True}\n\n\ndef possible_recurrent_routines", """            'clock':clock,'not_future_undertaking_or_observed_daily_history':True,
            **({'selected_project_refs':copy(refs),'practical_option_ref':sel['option_id']} if plural else {})}


def routine_exercise_projections(actor,experience,event_ref):
    # One occurrence, several qualifying project-indexed views. No second event.
    refs=(experience.get('own_practical_selection') or {}).get('selected_project_refs',[])
    if type(refs) is not list or len(refs)<2:return []
    rows=[routine_exercise_receipt(actor,experience,event_ref,p) for p in refs]
    return rows if all(rows) else []


def routine_exercises_on_path(actor,path):
    # Preserve old singleton representation. Plural records must requalify
    # as a whole against the existing actor-local path, episode and each course.
    one=path.get('routine_exercise_analytic_only')
    if one:return [one]
    rows=path.get('routine_exercise_projections_analytic_only',[])
    if not rows:return []
    def get(k,default=None):return actor.get(k,default) if isinstance(actor,dict) else getattr(actor,k,default)
    aid=get('id',get('actor'));refs=path.get('selected_project_refs');event=path.get('event');ex=path.get('experience_ref');op=path.get('own_action');option=path.get('practical_option_ref')
    if (type(refs) is not list or any(type(p) is not str or not p for p in refs)
            or not 2<=len(refs)<=8 or len(set(refs))!=len(refs) or type(rows) is not list
            or any(type(r) is not dict for r in rows) or [r.get('project_ref') for r in rows]!=refs
            or op not in ('REST','EAT') or path.get('purpose_status')!='ACTOR_POLICY_SELECTED_MULTIPLE_PROJECT_COURSES'
            or path.get('provisional_end_trial_ref_analytic_only') is not None or type(option) is not str):return []
    eps=[e for e in get('lived_genesis_episodes',[]) if e.get('actor')==aid and e.get('event_ref')==event and e.get('experience_ref')==ex
         and e.get('actor_felt_attempt')==op and e.get('selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
         and e.get('selected_practical_option_ref')==option and e.get('selected_project_refs')==refs and not e.get('selected_addressed_party_ref') and not e.get('selected_possible_end_trial_ref')]
    from .historical_symbolic_means import performed_episode
    if len(eps)!=1 or not performed_episode({'id':aid,'evidence_paths':get('evidence_paths',[]),'participation_history':get('participation_history',[])},eps[0]):return []
    for r in rows:
        if (r.get('actor')!=aid or r.get('event_ref')!=event or r.get('experience_ref')!=ex or r.get('operation')!=op
                or r.get('selected_project_refs')!=refs or r.get('practical_option_ref')!=option
                or r.get('clock')!=eps[0].get('clock') or r.get('location')!=eps[0].get('location')
                or any(r.get(k) is not None for k in ('recipient','coactivity_group','coactivity_partner'))):return []
        ps=[p for p in get('projects',[]) if p.get('id')==r['project_ref']]
        if len(ps)!=1:return []
        p=ps[0];ops=[o for o in p.get('operational_history',[]) if o.get('event')==event and o.get('operation')==op and o.get('performed_status')=='PERFORMED' and o.get('intent_attribution')=='ACTOR_POLICY_SELECTED_MULTIPLE_PROJECT_COURSES']
        lived=[l for l in p.get('lived_attempt_history',[]) if l.get('event')==event and l.get('attempted_operation')==op]
        if len(ops)!=1 or len(lived)!=1:return []
        out=ops[0].get('objective_outcome')
        if op=='REST' and (out!='BODY_RESTED' or r.get('food_origin') is not None):return []
        if op=='EAT' and {'ATE_OWNED_FOOD':'GIVER_HELD_FOOD','ATE_INDEPENDENT_FOOD_COMMONS':'MUTUAL_AID_FOOD','ATE_SHARED_HOUSEHOLD_FOOD':'SHARED_SITE_FOOD'}.get(out)!=r.get('food_origin'):return []
    return rows


def possible_recurrent_routines"""),
    ("    current=routine_exercise_receipt(actor,experience,event_ref)\n    if current is None:return []\n    project=", """    one=routine_exercise_receipt(actor,experience,event_ref)
    rows=[one] if one else routine_exercise_projections(actor,experience,event_ref)
    return [offer for current in rows for offer in _possible_recurrent_routine_for(actor,event_ref,current)]


def _possible_recurrent_routine_for(actor,event_ref,current):
    project="""),
    ("        row=path.get('routine_exercise_analytic_only')\n        if (not isinstance(row,dict)","        matched=[r for r in routine_exercises_on_path(actor,path) if r.get('project_ref')==current['project_ref']]\n        row=matched[0] if len(matched)==1 else None\n        if (not isinstance(row,dict)"),
    ("                   and x.get('intent_attribution')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'\n                   for x in project.get('operational_history',[])):","                   and x.get('intent_attribution')==('ACTOR_POLICY_SELECTED_MULTIPLE_PROJECT_COURSES' if 'selected_project_refs' in row else 'ACTOR_POLICY_SELECTED_PROJECT_COURSE')\n                   for x in project.get('operational_history',[])):"),
])
change('runtime.py','387b3155670d267d3971e895b89ae2cad5fbf4ac',[
    ("            if routine_exercise:\n                actors[aid]['evidence_paths'][-1]['routine_exercise_analytic_only']=routine_exercise", """            if routine_exercise:
                actors[aid]['evidence_paths'][-1]['routine_exercise_analytic_only']=routine_exercise
            else:
                from .routine_sources import routine_exercise_projections
                projections=routine_exercise_projections(actors[aid],experience,objective_ref)
                if projections:actors[aid]['evidence_paths'][-1]['routine_exercise_projections_analytic_only']=projections"""),
])
change('historical_routine_reorganization.py','7e24beba77e6bc6308613e6cd423d152bd75dbba',[
    ("              and (project is None or p.get('selected_project_refs')==[project])])", "              and (project is None or p.get('selected_project_refs')==[project] or (operation in ('REST','EAT') and project in (p.get('selected_project_refs') or [])))])"),
    ("    if not path or not e or type(option) is not str:return None\n    if not performed_episode", """    if not path or not e or type(option) is not str:return None
    if project is not None and path.get('selected_project_refs')!=[project]:
        from .routine_sources import routine_exercises_on_path
        if not any(r.get('project_ref')==project for r in routine_exercises_on_path(a,path)):return None
    if not performed_episode"""),
    ("    exercise=path.get('routine_exercise_analytic_only') or {}\n    if (exercise.get('actor')!=_aid(a)","""    from .routine_sources import routine_exercises_on_path
    for exercise in routine_exercises_on_path(a,path):
        yield from _source_rows_for_exercise(a,event,experience,clock,location,path,exercise)


def _source_rows_for_exercise(a,event,experience,clock,location,path,exercise):
    if (exercise.get('actor')!=_aid(a)"""),
    ("    if not paths or not paths[-1].get('routine_exercise_analytic_only'):return []", "    if not paths or not (paths[-1].get('routine_exercise_analytic_only') or paths[-1].get('routine_exercise_projections_analytic_only')):return []"),
])
