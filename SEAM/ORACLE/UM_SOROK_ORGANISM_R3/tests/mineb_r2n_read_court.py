"""Use actual R2n twelve-encounter actor. No synthetic additional history."""
import json,sys,time,hashlib
from copy import deepcopy
from pathlib import Path
from um_sorok_organism import expectation_afterlife as e
from um_sorok_organism.types import digest
p=Path(sys.argv[1]);a=json.loads(p.read_text());initial=digest(a)
if initial!='135c626dfdc762cf09788d455d311eab84b67c6ed74344c0782a55ab4158066d':raise ValueError('wrong actual snapshot')
def ck(v,msg):
 if not v:raise ValueError(msg)
rs=sorted([r for x in a['expectations'] for r in x.get('course_value_revisions',[])],key=lambda r:r['basis']['clock']);ck(len(rs)==12,'revision count')
def carriers():return [(x,f) for x in a['expectations'] for f in x.get('affective_organizations',[]) if f.get('basis',{}).get('singing_course_context')]
def view(c=None):return [e._course_revision_prefix(a,x,f,before_clock=c) for x,f in carriers()]
def read():return {'prefix':view(),'projected':[e.project_course_affect(a,x,f) for x,f in carriers()],'sources':e.exercised_affect_source_rows(a,'home',158)}
start=time.perf_counter();full=read();elapsed=time.perf_counter()-start
ck(sum(map(len,full['prefix']))==12,'full prefix');ck(len(full['sources'])==11,'exercised sources')
# Actual history, each precise receiving cutoff and each dependency cut.
checks=[]
for i,r in enumerate(rs):
 c=r['basis']['clock'];before=view(c);after=view(c+1)
 ck(sum(map(len,before))==i and sum(map(len,after))==i+1,'exact clock boundary')
 checks.append([c,digest(before),digest(after)])
paths=a['evidence_paths'];cuts=[]
for i,r in enumerate(rs[1:],start=1):
 ev=r['basis']['related_exercised_affect_use']['event_ref'];a['evidence_paths']=[x for x in paths if x['event']!=ev]
 v=view();ck(sum(map(len,v))==i,'transitive dependency cut '+str(i));cuts.append([i,ev,digest(v)])
 a['evidence_paths']=paths;ck(view()==full['prefix'],'restore exact prefix')
# Actual duplicate path and changed temporal receipt must fail closed.
r=rs[4];ev=r['basis']['related_exercised_affect_use']['event_ref'];path=next(x for x in paths if x['event']==ev)
a['evidence_paths']=paths+[deepcopy(path)];ck(sum(map(len,view()))==4,'duplicate path accepted');dup=digest(view());a['evidence_paths']=paths
u=r['basis']['related_exercised_affect_use'];old=u['as_of_clock'];u['as_of_clock']=old+1;ck(sum(map(len,view()))==4,'wrong as of accepted');changed=digest(view());u['as_of_clock']=old
ck(read()==full and digest(a)==initial,'read changed owner')
# Compare low Python-stack budget on the same actual source. It is a stress
# discriminator, not a claim of default production stack failure.
limits={}
for limit in (60,80,100,150,300):
 old_limit=sys.getrecursionlimit();sys.setrecursionlimit(limit)
 try:
  try:result=read()
  except RecursionError:limits[str(limit)]='RECURSION_LIMIT'
  else:limits[str(limit)]='EXACT' if result==full else 'DIVERGED'
 finally:sys.setrecursionlimit(old_limit)
 ck(limits[str(limit)]!='DIVERGED','low stack changed output')
 ck(e._course_read_scope.get() is None,'scope escaped')
 ck(read()==full,'low stack poisoned next read')
# Inject a real reader exception, require finally-cleanup, then exact restore.
orig=e._course_pressure_receipt
def fail(*a,**kw):raise RuntimeError('read interruption')
e._course_pressure_receipt=fail
try:
 try:read()
 except RuntimeError as x:ck(str(x)=='read interruption','wrong error')
 else:raise ValueError('no error')
finally:e._course_pressure_receipt=orig
ck(e._course_read_scope.get() is None and read()==full,'error poisoned scope')
# Mutate an old returned source record (not the durable source).
full['sources'][0]['id']='forged';new=read();ck(new['sources'][0]['id']!='forged','result alias escaped')
ck(digest(a)==initial,'owner mutated')
print(json.dumps({'actor_sha256':initial,'read_sha256':digest(new),'sources':len(new['sources']),'cutoff':checks,'cuts':cuts,'duplicate':dup,'changed_clock':changed,'limits':limits,'elapsed_seconds_single':elapsed,'after_exception':True},sort_keys=True,indent=2))
