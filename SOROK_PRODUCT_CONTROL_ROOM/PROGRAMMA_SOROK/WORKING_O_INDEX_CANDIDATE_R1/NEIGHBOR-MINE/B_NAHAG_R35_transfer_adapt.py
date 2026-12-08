"""Disposable extension of exact B plural adaptation; cross-site local source reader."""
import hashlib,sys
from pathlib import Path
p=Path(sys.argv[1])/'um_sorok_organism'/'historical_routine_reorganization.py'
b=p.read_bytes()
if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!='a654c287ad4902066b0fee09c61d1cd45b575c37':raise ValueError('SOURCE_ID')
s=b.decode();old="""    exercise=current[1].get('routine_exercise_analytic_only') or {}
    if (exercise.get('actor')!=_aid(a) or exercise.get('location')!=site
            or exercise.get('operation')!=own.get('operation') or exercise.get('clock')!=clock
            or own.get('selected_project_refs')!=[exercise.get('project_ref')]):return None
    local=_course_for_exercise(a,exercise,clock)
    if not local:return None
    local_receipts=[q for q in local.get('modeled_course_receipts',[])
                    if local['admitted_clock']<=q.get('from_clock',-1)<q.get('through_clock',-1)<clock
                    and _realized_course(a,local,q)]
    if not local_receipts:return None"""
new="""    from .routine_sources import routine_exercises_on_path
    qualifying=[]
    for exercise in routine_exercises_on_path(a,current[1]):
        if (exercise.get('actor')!=_aid(a) or exercise.get('location')!=site
                or exercise.get('operation')!=own.get('operation') or exercise.get('clock')!=clock
                or own.get('selected_project_refs')!=exercise.get('selected_project_refs',[exercise.get('project_ref')])):continue
        local=_course_for_exercise(a,exercise,clock)
        if not local:continue
        local_receipts=[q for q in local.get('modeled_course_receipts',[])
                        if local['admitted_clock']<=q.get('from_clock',-1)<q.get('through_clock',-1)<clock
                        and _realized_course(a,local,q)]
        if local_receipts:qualifying.append((local,local_receipts))
    # No lexical-first selection or borrowing an unselected local course.
    # The limited REST/EAT construction admits one material course per operation.
    if len(qualifying)!=1:return None
    local,local_receipts=qualifying[0]"""
if s.count(old)!=1:raise ValueError('ANCHOR')
p.write_text(s.replace(old,new))
