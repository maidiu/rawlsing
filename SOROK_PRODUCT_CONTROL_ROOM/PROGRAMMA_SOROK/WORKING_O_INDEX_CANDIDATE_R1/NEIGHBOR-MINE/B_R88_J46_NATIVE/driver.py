"""Reciprocal privacy: differing child affect, same actual selected care and acts."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import hashlib,json,sys
from um_sorok_organism.types import digest

def require(ok,why):
    if not ok:raise RuntimeError(why)

source=Path(sys.argv[1])/'tests'/'test_convergence_reciprocal_care_life.py'
s=source.read_text();h=hashlib.sha1(f'blob {len(s.encode())}\0'.encode()+s.encode()).hexdigest()
require(h=='3ffb3b536fa402b356ca77e4759b81ebfc2c4699',('source',h))
s=s.replace('from tests.test_h39_m2_dependent_mobility import mobility_world','from test_h39_m2_dependent_mobility import mobility_world')
old="aid=p.get('actor',{}).get('id');stage=phase['name']"
new=old+"\n            if aid=='mother':phase.setdefault('mother_packets',[]).append((task,stage,deepcopy(p)))"
require(s.count(old)==1,'packet capture anchor');s=s.replace(old,new)
old="q,=rows;return {'task':task,'candidates':[affect(q,'WITHHOLD' if stage=='later' else 'APPROACH')]}"
new="q,=rows;v=affect(q,'WITHHOLD' if stage=='later' else 'APPROACH');\n                    if stage=='call':v['personal_sense']='CHILD_PRIVATE_RELIEF_AFTER_CALL'\n                    return {'task':task,'candidates':[v]}"
require(s.count(old)==1,'child valuation anchor');s=s.replace(old,new)
old="            phase['name']='gap'"
new="            phase['after_call_mother']=deepcopy(r.ledger.actor('mother')[1])\n"+old
require(s.count(old)==1,'call capture anchor');s=s.replace(old,new)
old="            return initial_world"
new="            return {'initial_world':initial_world,'final_world':digest(r.ledger.world()[1]),'after_call_mother':phase['after_call_mother'],'final_mother':deepcopy(r.ledger.actor('mother')[1]),'mother_packets':phase['mother_packets'],'child':deepcopy(r.ledger.actor('nadia')[1])}"
require(s.count(old)==1,'end capture anchor');s=s.replace(old,new)
ns={'__name__':'j46_exact_native_derivative'};exec(compile(s,str(source),'exec'),ns)
with TemporaryDirectory() as d:
    case=ns['ReciprocalCareLife']();a,b=[case.arm(Path(d)/mode,mode,extended=True) for mode in ('accept','decline_child')]
    require(a['initial_world']==b['initial_world'],'matched call world')
    require(a['final_world']==b['final_world'],'matched actual later world')
    require(a['child']!=b['child'],'distinct child constitution')
    require(a['after_call_mother']==b['after_call_mother'],'mother after actual call')
    require(a['final_mother']==b['final_mother'],'mother final after matched acts')
    require(a['mother_packets']==b['mother_packets'],'mother semantic packet differs')
    require('CHILD_PRIVATE_RELIEF_AFTER_CALL' not in json.dumps(a['mother_packets']),'private child sense leaked')
    print(json.dumps({'initial_world':a['initial_world'],'matched_world':a['final_world'],'mother_after_call':digest(a['after_call_mother']),'mother_final':digest(a['final_mother']),'mother_packets':digest(a['mother_packets']),'packet_count':len(a['mother_packets']),'child_accept':digest(a['child']),'child_decline':digest(b['child']),'private_child_distinct':True,'no_private_transfer':True},sort_keys=True,separators=(',',':')))
