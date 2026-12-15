"""Matched actual child lives: differing caregiver private affect, same care.
Derivative of exact C17 native owner harness; no owner edit or live inference.
"""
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
# The archived selected test bundle does not need a tests namespace package.
s=s.replace('from tests.test_h39_m2_dependent_mobility import mobility_world','from test_h39_m2_dependent_mobility import mobility_world')
old="aid=p.get('actor',{}).get('id');stage=phase['name']"
new=old+"\n            if aid=='nadia':phase.setdefault('child_packets',[]).append((task,stage,deepcopy(p)))"
require(s.count(old)==1,'packet capture anchor');s=s.replace(old,new)
old="return {'task':task,'candidates':[affect(q,'WITHHOLD' if mode=='withhold' else 'APPROACH')]}"
new="v=affect(q,'WITHHOLD' if mode=='withhold' else 'APPROACH');v['personal_sense']='CAREGIVER_PRIVATE_'+mode;return {'task':task,'candidates':[v]}"
require(s.count(old)==1,'caregiver valuation anchor');s=s.replace(old,new)
old="            phase['name']='gap'"
new="            phase['after_call_child']=deepcopy(r.ledger.actor('nadia')[1])\n"+old
require(s.count(old)==1,'call capture anchor');s=s.replace(old,new)
old="            return initial_world"
new="            return {'initial_world':initial_world,'final_world':digest(r.ledger.world()[1]),'after_call_child':phase['after_call_child'],'final_child':deepcopy(r.ledger.actor('nadia')[1]),'child_packets':phase['child_packets'],'mother':deepcopy(r.ledger.actor('mother')[1])}"
require(s.count(old)==1,'end capture anchor');s=s.replace(old,new)
ns={'__name__':'j45_exact_native_derivative'};exec(compile(s,str(source),'exec'),ns)
with TemporaryDirectory() as d:
    case=ns['ReciprocalCareLife']();rows={mode:case.arm(Path(d)/mode,mode,extended=True) for mode in ('accept','withhold','decline_mother')}
    a=rows['accept'];b=rows['withhold'];c=rows['decline_mother']
    require(a['initial_world']==b['initial_world']==c['initial_world'],'matched initial world')
    require(a['final_world']==b['final_world'],'matched actual later world')
    require(a['mother']!=b['mother'],'different caregiver constitution')
    require(a['after_call_child']==b['after_call_child']==c['after_call_child'],'child after actual call')
    require(a['final_child']==b['final_child'],'identical child after actual matched care')
    require(a['child_packets']==b['child_packets'],'child semantic packets differ')
    require(all('CAREGIVER_PRIVATE_' not in json.dumps(x['child_packets']) for x in rows.values()),'private sense leaked')
    require(a['final_child']!=c['final_child'],'actual different care not erased')
    require('reciprocal-attention' in a['final_child']['forms'] and 'reciprocal-attention' not in c['final_child']['forms'],'downstream distinct formation')
    print(json.dumps({'initial_world':a['initial_world'],'matched_world':a['final_world'],'child_after_call':digest(a['after_call_child']),'child_final':digest(a['final_child']),'child_packets':digest(a['child_packets']),'packet_count':len(a['child_packets']),'decline_mother_child_final':digest(c['final_child']),'caregiver_private_distinct':True,'no_private_transfer':True,'actual_care_difference_distinguishes':True},sort_keys=True,separators=(',',':')))
