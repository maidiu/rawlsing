from copy import deepcopy as copy
from pathlib import Path
import hashlib,json

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def stable_id(prefix,x):return prefix+':'+digest(x)
def _aid(owner):return owner['id']
def _get(owner,key,default=None):return owner.get(key,default)
# Controlled upstream source port; actual _source requires elected, performed,
# own sign, project action, bodily expenditure, and particular care receipt.
def _source(owner,e,operation):
    if e['actor']!=owner['id'] or e['actor_felt_attempt']!=operation or not e.get('fixture_qualified'):return None
    return {k:copy(e[k]) for k in ('episode_ref','event_ref','experience_ref','clock','location','project_ref','target')}
def _basis(aid,work,care):
    if not work or not care or work['clock']>=care['clock'] or work['location']!=care['location'] or work['project_ref']==care['project_ref']:return None
    b={'actor':aid,'work':work,'care':care,'not_objective_tradeoff_or_subjective_motive':True,'grade':'fixture'}
    return {'id':stable_id('historical_work_care_concern',b),**b}
s=Path(__file__).with_name('reader.py').read_text().strip();h=2166136261
for c in s.encode():h=((h^c)*16777619)&0xffffffff
if h!=0xc1db6e2:raise RuntimeError(hex(h))
exec(compile(s,'reader.py','exec'))

def episode(i,op,**changes):
    e={'actor':'A','episode_ref':f'p{i}','event_ref':f'e{i}','experience_ref':f'x{i}','clock':i,'actor_felt_attempt':op,'location':'home','project_ref':op.lower(),'target':'child' if op=='CARE' else None,'fixture_qualified':True}
    e.update(changes);return e

def history(ops):return [episode(i,op) for i,op in enumerate(ops)]
def read(rows,idx=-1):
    owner={'id':'A','lived_genesis_episodes':rows};before=copy(owner);e=rows[idx]
    result=_repeated_work_care_basis(owner,e['event_ref'],e['experience_ref'])
    if owner!=before:raise RuntimeError('mutation')
    return result

def check(label,actual,expected):
    if actual!=expected:raise RuntimeError((label,actual,expected))
    print(label,repr(actual))

base=history(['WORK','CARE']*3);b=read(base)
check('three exact pairs',len(b['recurrent_work_care_courses']),3)
check('five distinct prior episodes',b['prior_episode_refs'],['p0','p1','p2','p3','p4'])
check('two pairs no recurrence',read(base[2:]),None)
check('six same operations uneven rhythm not this pattern',read(history(['WORK','WORK','CARE','CARE','WORK','CARE'])),None)
check('unrelated ordinary interposition conserved',len(read(history(['WORK','REST','CARE','MOVE','WORK','CARE','WORK','REST','CARE']))['recurrent_work_care_courses']),3)
q=copy(base);q[2]['fixture_qualified']=False;check('unqualified intervening work breaks pattern',read(q),None)
q=copy(base);q[3]['target']='other';check('different care recipient breaks pattern',read(q),None)
q=copy(base);q[2]['project_ref']='new-work';check('different work project breaks pattern',read(q),None)
q=copy(base);q[3]['location']='shop';check('different site breaks pattern',read(q),None)
q=copy(base);q[2]['clock']=q[1]['clock'];check('nonchronological pair refused',read(q),None)
q=copy(base);q[2]['episode_ref']=q[0]['episode_ref'];check('duplicate episode identity refused',read(q),None)
q=copy(base);q[2]['event_ref']=q[0]['event_ref'];check('duplicate event identity refused',read(q),None)
check('58 unrelated intervening events within sample',len(read(history(['WORK','CARE']*2+['WORK']+['REST']*58+['CARE']))['recurrent_work_care_courses']),3)
check('59 unrelated intervening events lose oldest pair support',read(history(['WORK','CARE']*2+['WORK']+['REST']*59+['CARE'])),None)
check('earlier acquisition survives later unrelated history',read(base+[episode(i,'REST') for i in range(6,86)],5)==b,True)
# Later event identity collision is refused even at an earlier acquisition cut.
q=base+[episode(100,'REST',event_ref='e5',experience_ref='x5')];check('ambiguous current acquisition refused',read(q,5),None)
