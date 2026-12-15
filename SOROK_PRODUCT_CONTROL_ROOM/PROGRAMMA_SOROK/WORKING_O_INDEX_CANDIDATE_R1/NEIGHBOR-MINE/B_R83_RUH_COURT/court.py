from pathlib import Path
import sys, types, hashlib
from copy import deepcopy
from collections import Counter
import json
root=Path(__file__).parent
# Isolate actual projection and aggregation from upstream native receipt qualification.
pkg=types.ModuleType('fixture'); pkg.__path__=[]; sys.modules['fixture']=pkg
for n, attrs in [('historical_formation',{'historical_form_standing_reader':lambda actor: lambda f: True}),('expectation_afterlife',{'_lived_receipt':lambda *a: None})]:
    m=types.ModuleType('fixture.'+n); m.__dict__.update(attrs); sys.modules[m.__name__]=m
scope={'__name__':'fixture.slow','__package__':'fixture','Counter':Counter,'canonical':lambda x:json.dumps(x,sort_keys=True,separators=(',',':')),'_receipt':lambda actor,path,*args:deepcopy(path.get('qualified_row'))}
for name,expected in [('recurrence_excerpt.py','dc2b8edc'),('slow_excerpt.py','3222fb7d')]:
    code=(root/name).read_text().strip(); h=2166136261
    for c in code.encode(): h=((h^c)*16777619)&0xffffffff
    if f'{h:08x}'!=expected:raise RuntimeError((name,len(code),hex(h)))
    exec(compile(code,name,'exec'),scope)
read=scope['_recurrence_at_receipt']
def path(i, operation='REST', company=(), config='care', qualified=True):
    row={'actor':'A','event_ref':f'e{i}','experience_ref':f'x{i}','episode_ref':f'p{i}','episode_digest':f'd{i}','clock':i,'location':'home','operation':operation,'perceived_company':list(company),'sources':[{'family':'COACTIVATION','receipt_ref':f'r{i}','receipt_digest':f'rd{i}','configuration':[{'form_ref':'F','meaning_digest':config,'situated_role':'MEDIATED'}]}]}
    return {'event':f'e{i}','experience_ref':f'x{i}','own_action':operation,'situated_coactivation_analytic_only':{'location':'home'},'qualified_row':row if qualified else None}
def examine(paths, current=1000, latest=True):
    actor={'id':'A','evidence_paths':deepcopy(paths),'lived_genesis_episodes':[]}
    before=deepcopy(actor)
    out=read(actor,f'e{current}',f'x{current}',current,'home',require_latest=latest)
    if actor!=before:raise RuntimeError('mutation')
    return out
def check(label, actual, expected):
    if actual!=expected:raise RuntimeError((label,actual,expected))
    print(label,repr(actual))
current=path(1000)
prior=[path(0),path(4),path(8)]
check('one prior not recurrent',examine(prior[:1]+[current]),[])
check('three actual qualified prior supports',examine(prior+[current])[0]['sampled_prior_support_count'],3)
check('six equivalent prior supports distinguished',examine([path(i) for i in range(0,24,4)]+[current])[0]['sampled_prior_support_count'],6)
fill=[path(100+i,operation='WALK') for i in range(61)]
check('60 unrelated paths conserve 3 supports',examine(prior+fill[:60]+[current])[0]['sampled_prior_support_count'],3)
check('61 unrelated paths exclude third old support',examine(prior+fill+[current]),[])
check('unqualified receipt excluded',examine([*prior[:2],path(8,qualified=False),current]),[])
check('different company is not same configuration scope',examine([*prior[:2],path(8,company=('B',)),current]),[])
check('historical receiving cut unaffected by later unrelated paths',examine(prior+[current,path(1001,'WALK')],latest=False)[0]['sampled_prior_support_count'],3)
check('latest gate refuses old receiving cut',examine(prior+[current,path(1001,'WALK')]),[])
check('current equivalent but contradictory qualified contrast retained',len(examine(prior+[path(12,config='threat'),current])[0]['prior_qualified_contrasts']),1)
