"""R97 read-only instrumentation of exact HA project-consequence native court.
No source edits, no injected receipts, no altered packet or reader return.
"""
import hashlib, json, pathlib, sys, unittest
from unittest.mock import patch
from um_sorok_organism import historical_formation as h
from um_sorok_organism.types import canonical
from tests.test_ha_lxxxviii_project_consequence import ProjectConsequence
p=pathlib.Path("tests/test_ha_lxxxviii_project_consequence.py")
b=p.read_bytes()
if hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()!="5c5feedd7b12394750ec99617419a3fbf821506c":raise ValueError("SOURCE_PIN")
a=h.attach_comparison_formation_offers
w=h._private_comparison_witness
def attach(packet,compared,private,**kw):
    result=a(packet,compared,private,**kw)
    if compared or private or packet.get('experience',{}).get('own_action') in ('WAIT','WORK'):
        print('R97_PACKET',json.dumps({'operation':packet.get('experience',{}).get('own_action'),
          'clock':packet.get('clock'),'raw_bytes':len(canonical(packet).encode()),
          'compared_count':len(compared),'private_count':len(private),
          'admitted_compared':len(result.get('historically_possible_compared_formed_exercises',[])),
          'admitted_private':len(result.get('historically_exercised_private_integration_sources',[])),
          'source_keys':sorted(packet.keys())},sort_keys=True),flush=True)
    return result
def witness(owner,aid,ref,event,experience):
    result=w(owner,aid,ref,event,experience)
    records=[r for m in owner.get('memories',[]) for r in m.get('private_rehearsals',[]) if r.get('id')==ref]
    from um_sorok_organism.reflective_regulation import private_comparison_standing
    print('R97_WITNESS',json.dumps({'record_count':len(records),'standing':[private_comparison_standing(owner,aid,r) for r in records],
      'realization_modes':[r.get('realization_mode') for r in records],
      'clock':[r.get('clock') for r in records],
      'source_clocks':[[q.get('option',{}).get('as_of_clock') for q in r.get('comparison_sources',[])] for r in records],
      'witness':bool(result)},sort_keys=True),flush=True)
    return result
with patch.object(h,'attach_comparison_formation_offers',attach),patch.object(h,'_private_comparison_witness',witness):
    suite=unittest.TestSuite([ProjectConsequence('test_comparison_project_formation_changes_later_material_activity')])
    result=unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not result.wasSuccessful())
