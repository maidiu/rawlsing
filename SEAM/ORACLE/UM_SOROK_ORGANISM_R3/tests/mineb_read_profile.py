"""Exact same-state comparison, counting actual function body calls (not cache hits)."""
import json,sys,time,hashlib
from pathlib import Path
from copy import deepcopy
from um_sorok_organism import expectation_afterlife as e
from um_sorok_organism.types import digest
p=Path(sys.argv[1]);a=json.loads(p.read_text());before=digest(a)
if before!='7682999454b595d9a9ca41aae727a45dbdab0b7f108d19713bd7abe88e3ec8a7':raise ValueError('wrong actual snapshot')
names={'_course_pressure_receipt','_course_affect_pair','_course_revision_prefix','_course_reconstitution_basis','_course_reconstitution_basis_checked','exercised_affect_source_rows','_affect_history_step','_singing_path'}
counts={}
def profile(frame,event,arg):
 if event=='call' and frame.f_code.co_filename==e.__file__ and frame.f_code.co_name in names:
  k=frame.f_code.co_name;counts[k]=counts.get(k,0)+1
def read():
 projected=[e.project_course_affect(a,x,f) for x in a['expectations'] for f in x.get('affective_organizations',[]) if f.get('basis',{}).get('singing_course_context')]
 return {'projected':projected,'exercise_sources':e.exercised_affect_source_rows(a,'home',92)}
sys.setprofile(profile);v=read();sys.setprofile(None)
if digest(a)!=before:raise ValueError('read mutated source')
t=time.perf_counter();v2=read();seconds=time.perf_counter()-t
if v2!=v:raise ValueError('repeat diverged')
if hasattr(e,'_course_read_scope') and e._course_read_scope.get() is not None:raise ValueError('cache escaped read')
# Same object mutation, not just a new copied owner.
rs=sorted([r for x in a['expectations'] for r in x.get('course_value_revisions',[])],key=lambda r:r['basis']['clock']);paths=a['evidence_paths'];ev=rs[1]['basis']['related_exercised_affect_use']['event_ref'];a['evidence_paths']=[p for p in paths if p['event']!=ev];cut=read();a['evidence_paths']=paths
if cut==v or read()!=v:raise ValueError('cut/restore failed')
if digest(a)!=before:raise ValueError('source mutated')
# A read raises, then the same exact source must be usable in a new scope.
if hasattr(e,'_course_read_scope'):
 original=e._affect_history
 def fail(*args,**kw):raise RuntimeError('injected read failure')
 e._affect_history=fail
 try:
  try:read()
  except RuntimeError as err:
   if str(err)!='injected read failure':raise
  else:raise ValueError('exception not reached')
 finally:e._affect_history=original
 if e._course_read_scope.get() is not None or read()!=v:raise ValueError('cache escaped exception')
# Only record hashes and compact counts; not raw actor data.
print(json.dumps({'actor_sha256':before,'read_sha256':digest(v),'cut_sha256':digest(cut),'read_restored':True,'counts':counts,'unprofiled_seconds':seconds,'exercise_sources':len(v['exercise_sources'])},sort_keys=True,indent=2))
