"""Read-local rebase of the exact J42 variant region to authenticated C17."""
from pathlib import Path
import shutil,hashlib,sys
root=Path(__file__).resolve().parent;old,new,variant=map(lambda x:Path(x).resolve(),sys.argv[1:]);dst=root/'source'
if dst in (old,new,variant):raise ValueError('owner checkout forbidden')
rel='um_sorok_organism/relational_metabolism.py'
def read(p,expected):
    s=(p/rel).read_text();h=hashlib.sha1(f'blob {len(s.encode())}\0'.encode()+s.encode()).hexdigest()
    if h!=expected:raise ValueError(('unexpected source',p,h))
    return s
base=read(old,'5a6068369eae80d0ff4173e7e9ab3348e3c25448')
joined=read(new,'d159a85d17c60d9c902754c93df96c965f8f5625')
candidate=read(variant,'667852cc88f0600ffdf8e338f2283a17de136cea')
a='def _relocated_care_lifecycle_source(';b='def admit_care_authority_lifecycle('
def split(s):
    i=s.index(a);j=s.index(b);return s[:i],s[i:j],s[j:]
p,q,r=split(base);u,v,w=split(joined);x,y,z=split(candidate)
if q!=v or p!=x or r!=z:raise ValueError('nontrivial overlapping change')
if dst.exists():raise ValueError('use fresh disposable destination')
shutil.copytree(new,dst);(dst/rel).write_text(u+y+w)
