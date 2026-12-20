import json,sys,time,statistics
from um_sorok_organism import expectation_afterlife as e
from um_sorok_organism.types import digest
a=json.load(open(sys.argv[1]));assert digest(a)=='135c626dfdc762cf09788d455d311eab84b67c6ed74344c0782a55ab4158066d'
cs=[(x,f) for x in a['expectations'] for f in x.get('affective_organizations',[]) if f.get('basis',{}).get('singing_course_context')]
def read():return [e.project_course_affect(a,x,f) for x,f in cs]
base=read();depth=0;peak=0;calls=0
names={}
def prof(f,ev,arg):
 global depth,peak,calls
 if ev=='call':
  depth+=1;peak=max(depth,peak);calls+=1
  if f.f_code.co_filename==e.__file__:names[f.f_code.co_name]=names.get(f.f_code.co_name,0)+1
 elif ev=='return':depth-=1
sys.setprofile(prof);v=read();sys.setprofile(None)
if v!=base:raise ValueError('profile divergence')
results={}
for limit in (25,30,35,40,45,50,55,60):
 old=sys.getrecursionlimit();sys.setrecursionlimit(limit)
 try:
  try:r=read()
  except RecursionError:results[str(limit)]='RECURSION_LIMIT'
  else:results[str(limit)]='EXACT' if r==base else 'DIVERGED'
 finally:sys.setrecursionlimit(old)
 if e._course_read_scope.get() is not None:raise ValueError('scope escape')
 if read()!=base:raise ValueError('poisoned read')
t=[]
for i in range(9):
 s=time.perf_counter();r=read();t.append(time.perf_counter()-s)
 if r!=base:raise ValueError('repeat diverged')
print(json.dumps({'read_sha256':digest(base),'depth':peak,'call_count':calls,'body_counts':{k:v for k,v in names.items() if k in ('_course_revision_prefix','_course_revision_prefix_body','_course_reconstitution_basis_checked','_singing_path','_course_pressure_receipt')},'limits':results,'median_seconds':statistics.median(t)},indent=2,sort_keys=True))
