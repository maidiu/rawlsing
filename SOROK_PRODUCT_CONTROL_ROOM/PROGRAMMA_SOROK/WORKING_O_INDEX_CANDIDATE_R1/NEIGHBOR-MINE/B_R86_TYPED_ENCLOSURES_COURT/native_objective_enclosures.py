"""Three actual receipt types in deliberately constructed alternate enclosures.
Native C final source unchanged. Exact IE149 excerpt verified separately.
"""
import hashlib,json,tempfile
from pathlib import Path
from um_sorok_organism.types import copy
from um_sorok_organism.semantics import _semantic_private_settlement_projection as owner
from ie149_projection_excerpt import _semantic_private_settlement_projection as ie149
from typed_objective_projection import project
p=Path(__file__).with_name('ie149_projection_excerpt.py');s=p.read_text().strip();h=2166136261
for ch in s:h=((h^ord(ch))*16777619)&0xffffffff
if (len(s),h)!=(1941,0xd21d7690):raise RuntimeError('IE149 function mismatch')
p=Path(__file__).with_name('native_reopening_afterlife.py');b=p.read_bytes()
if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!='a3a70bb3c5633d762d0b8e64ea4773759cda4ad2':raise RuntimeError('B derivative mismatch')
base={'__file__':__file__,'__name__':'base_fixture'}
exec(compile(b.decode().split("ns={'__name__':'reopening_derivative'",1)[0],str(p),'exec'),base)
KEYS=('objective_settlements','objective_work_obstruction','objective_work_reopening')
RECEIPTS={}
def capture(x):
    if isinstance(x,dict):
        for k,v in x.items():
            if k in KEYS and isinstance(v,dict) and 'id' in v:RECEIPTS.setdefault(k,{})[v['id']]=copy(v)
            capture(v)
    elif isinstance(x,list):
        for v in x:capture(v)
base['subst']("                        blocked_world=digest(world)\n                        currents=", "                        capture(a)\n                        blocked_world=digest(world)\n                        currents=")
ns={'__name__':'enclosure_derivative','RESULTS':[],'capture':capture}
exec(compile(base['s'],str(base['p']),'exec'),ns)
for mode in ('obstruction_reopening','obstruction_reopening_decline'):
    with tempfile.TemporaryDirectory() as d:ns['WorkCareLife']().recurrent_arm(Path(d)/'life.db',mode)
if set(RECEIPTS)!=set(KEYS):raise RuntimeError(RECEIPTS.keys())
results=[]
for key,rows in sorted(RECEIPTS.items()):
    for row in rows.values():
        # Not a native actual enclosure: the court deliberately duplicates an
        # actually acquired full receipt at alternate paths to test projection.
        packet={key:copy(row),'alternate':{'unknown_slot':copy(row),'list':[copy(row)]},'own':{'kind':'performed_work','description':'ATTEMPT_NOT_COMPLETED','not_actor_knowledge_of_hidden_cause':True},'received_wage':{'kind':'own_paid_wage','paid_amount':.25}}
        before=copy(packet);out={}
        for name,fn in (('owner',owner),('IE149',ie149),('B_schema',project)):
            q=fn(packet);marked=lambda x:x=={'id':row['id'],'audit_only_details_withheld':True}
            n=sum(marked(v) for v in (q[key],q['alternate']['unknown_slot'],q['alternate']['list'][0]))
            expected=1 if name=='owner' or (name=='IE149' and key!='objective_settlements') else 3
            if n!=expected or q['own']!=packet['own'] or q['received_wage']!=packet['received_wage'] or packet!=before:raise RuntimeError((name,key,n,expected))
            out[name]=n
        # Similar-looking actual personal record remains unchanged; do not
        # treat not_actor_knowledge_of_hidden_cause alone as audit-only.
        bad={**row,'id':'unqualified'}
        if key!='objective_settlements' and project({'local':bad})['local']!=bad:raise RuntimeError('unqualified shape mistaken for exact receipt')
        results.append({'receipt_kind':key,'marked_of_three':out})
print(json.dumps({'actual_receipt_shapes':results,'life':ns['RESULTS']},indent=2,sort_keys=True))
