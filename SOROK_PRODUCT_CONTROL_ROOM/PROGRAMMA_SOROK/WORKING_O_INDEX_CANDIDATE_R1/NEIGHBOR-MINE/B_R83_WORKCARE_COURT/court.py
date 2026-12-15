from copy import deepcopy as copy
from pathlib import Path
import hashlib,json

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def stable_id(prefix,x):return prefix+':'+digest(x)
def _aid(actor):return actor['id']
def _one(rows):return rows[0] if len(rows)==1 else None
def _recurrent_possible(actor,experience,event_ref):return [actor['fixture_basis']]
def work_care_standing(actor,b):return True
s=Path(__file__).with_name('reader.py').read_text();a=s.index('def _world_receipt_shape(')
for v,h0 in [(s[:a].strip(),'8eb4aa69'),(s[a:].strip(),'affb2222')]:
    h=2166136261
    for c in v.encode():h=((h^c)*16777619)&0xffffffff
    if f'{h:08x}'!=h0:raise RuntimeError((hex(h),h0))
exec(compile(s,'reader.py','exec'))

def check(label,actual,expected):
    if actual!=expected:raise RuntimeError((label,actual,expected))
    print(label,repr(actual))

pairs=[];pub=[];claims=[]
for i in range(3):
    w={'episode_ref':f'w{i}','event_ref':f'ew{i}','clock':4*i+1,'location':'home','target':None,'own_sign_ref':f'ws{i}','project_ref':'work'}
    c={'episode_ref':f'c{i}','event_ref':f'ec{i}','clock':4*i+2,'location':'home','target':'child','own_sign_ref':f'cs{i}','project_ref':'care','presence_ref':f'presence{i}'}
    pairs.append({'work':w,'care':c})
    for op,row in [('WORK',w),('CARE',c)]:
        pub.append({'actor':'A','action':op,'status':'PERFORMED','clock':row['clock'],'target':row['target'],'primary_occurrence_cue_ref':row['own_sign_ref'],**({'material_claim_ref':i+1} if op=='WORK' else {})})
    claims.append({'worker':'A','site':'home','clock':w['clock']-1,'controller':'boss','worker_control_of_output':False,'wage':10,'wage_due':10,'wage_unpaid':0})
b={'actor':'A','id':'basis','work':pairs[-1]['work'],'care':pairs[-1]['care'],'recurrent_work_care_courses':pairs,'prior_episode_refs':['w0','c0','w1','c1','w2']}
actor={'id':'A','fixture_basis':b,'forms':{}}
world={'public_history':pub,'material_claims':claims}
def arm(pay):
    w=copy(world)
    for q in w['material_claims']:q.update(wage=pay,wage_unpaid=10-pay)
    return w
paid,partial,unpaid=arm(10),arm(4),arm(0)
rec=lambda w:_world_recurrent_work_care_receipt(w,actor,b)
for label,w in [('PAID',paid),('PARTIAL_PAYMENT',partial),('UNPAID',unpaid)]:
    check('objective '+label,[x['settlement_kind'] for x in rec(w)['settlements']],[label]*3)
    check('shape '+label,_world_receipt_shape(rec(w),b),True)
check('three distinct receipts',len({rec(w)['id'] for w in (paid,partial,unpaid)}),3)
offer=lambda w:possible_recurrent_work_care_concerns(actor,{},'ec2',world=w)
check('same actor-local offers across different unreceived objective books',offer(paid)==offer(partial)==offer(unpaid),True)
check('personal offer has no objective receipt', 'objective_settlements' in offer(paid)[0],False)
check('no world no recurrent offer',possible_recurrent_work_care_concerns(actor,{},'ec2'),[])
# Exact packet assembly shapes from runtime.py L2533-2538 and L872-875,
# supplied an already admitted form containing the exact issuer basis.
# No claim runtime/compose has been executed in this fixture.
def formed(w):
    basis=issue_world_recurrent_work_care(w,actor,{},'ec2')[0]
    return {'id':'F','content':'same local meaning','historical_formation':{'work_care_basis':basis}}
def dev_packet(w):return {'actor_forms':copy({'F':formed(w)})}
def act_packet(w):return {'situated':{'recruited':[copy(formed(w))]}}
check('full development actor_forms carries objective class',[dev_packet(w)['actor_forms']['F']['historical_formation']['work_care_basis']['objective_settlements']['settlements'][0]['settlement_kind'] for w in (paid,partial,unpaid)],['PAID','PARTIAL_PAYMENT','UNPAID'])
check('full actor situated recruited form carries objective class',[act_packet(w)['situated']['recruited'][0]['historical_formation']['work_care_basis']['objective_settlements']['settlements'][0]['settlement_kind'] for w in (paid,partial,unpaid)],['PAID','PARTIAL_PAYMENT','UNPAID'])
owned={**actor,'forms':{'F':formed(paid)}}
check('original exact world qualifies',qualified_recurrent_work_care_refs(paid,owned),['basis'])
check('changed objective claim does not stand as old history',qualified_recurrent_work_care_refs(unpaid,owned),[])
more=copy(paid);more['material_claims'].append({'worker':'A','clock':100});check('later unrelated claim retains old exact receipt',qualified_recurrent_work_care_refs(more,owned),['basis'])
for label,change in [('self controlled',lambda w:w['material_claims'][0].update(worker_control_of_output=True)),('wrong worker',lambda w:w['material_claims'][0].update(worker='B')),('inconsistent paid due',lambda w:w['material_claims'][0].update(wage=9)),('missing care receipt',lambda w:w['public_history'].pop(1)),('duplicate public occurrence',lambda w:w['public_history'].append(copy(w['public_history'][0]))),('duplicate same worker claim',lambda w:w['material_claims'].append(copy(w['material_claims'][0]))),('wrong claim index',lambda w:w['public_history'][0].update(material_claim_ref=2))]:
    w=copy(paid);change(w);check(label,rec(w),None)
check('actor source unchanged',actor['forms'],{})
