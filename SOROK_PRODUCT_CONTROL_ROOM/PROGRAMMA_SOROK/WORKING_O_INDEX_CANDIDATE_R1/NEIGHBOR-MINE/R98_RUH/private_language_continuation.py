"""R98: actual deferred actor-limited self-language, not a forged marker.
Exact HA native court derivative. Only semantic selection/expression changed.
"""
import hashlib, pathlib, unittest, sys
p=pathlib.Path("tests/test_ha_lxxxviii_project_consequence.py")
b=p.read_bytes()
if hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()!="5c5feedd7b12394750ec99617419a3fbf821506c":raise ValueError("SOURCE_PIN")
s=b.decode()
changes=[
("if task=='expression':return {'task':task,'surface':'Ordinary life.'}","if task=='expression':\n                if p.get('expression_phase')=='PRIVATE_SELF_LANGUAGE_AFTER_SETTLEMENT':return {'task':task,'private_self_language':PRIVATE}\n                return {'task':task,'surface':'Ordinary life.'}"),
("'private_rehearsal_companion_id':plain(SECOND),'private_rehearsal_content':PRIVATE}","'private_rehearsal_companion_id':plain(SECOND),'private_rehearsal_realization':'ACTOR_LIMITED_SELF_LANGUAGE'}"),
("step(r,'compare','WAIT')","step(r,'compare','WAIT')\n            recs=[q for m in actor(r).get('memories',[]) for q in m.get('private_rehearsals',[])]\n            self.assertTrue(any(q.get('realization_mode')=='ACTOR_LIMITED_SELF_LANGUAGE' for q in recs))\n            print('R98_REALIZATION',mode,flush=True)"),
("self.assertTrue(r.verify()['valid']);return","self.assertTrue(r.verify()['valid']);print('R98_FORGE_REFUSED',mode,flush=True);return"),
("self.assertEqual(stock(r),old+2 if formed else old)","self.assertEqual(stock(r),old+2 if formed else old)\n            print('R98_LATER',mode,'WORK' if formed else 'WAIT',old,stock(r),flush=True)")
]
for old,new in changes:
    if s.count(old)!=1:raise ValueError('ANCHOR '+old)
    s=s.replace(old,new)
ns={'__name__':'r98_ha_derivative'}
exec(compile(s,str(p),'exec'),ns)
suite=unittest.TestSuite([ns['ProjectConsequence']('test_comparison_project_formation_changes_later_material_activity')])
result=unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not result.wasSuccessful())
