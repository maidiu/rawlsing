"""Derive H10 actual recovery-to-new-undertaking court; preserve existing assertions."""
import hashlib,sys,tempfile,json
from pathlib import Path
raw=Path(sys.argv[1]).read_bytes()
if hashlib.sha256(raw).hexdigest()!='1126bdd1384c3ced184489721ab9548f4db0a5effd11e8d72fb6d6fd1ea52915':raise ValueError('BASE_SHA')
s=raw.decode()
def rep(old,new):
    global s
    if s.count(old)!=1:raise ValueError('ANCHOR '+old[:80])
    s=s.replace(old,new)
rep('prior=True, denied=False):','prior=True, denied=False, course="single", repaired=False):')
rep("                stage=state['stage']", """                stage=state['stage']
                if stage=='train':
                    schedule={'single':['recovery'],'plural':['recovery','care-capacity'],'reverse':['care-capacity','recovery'],'mixed':['recovery','care-capacity'] if state['train_index']==1 else ['recovery'],'second':['care-capacity']}[course]
                    return {'task':task,'action':'REST','project_ids':schedule}""")
rep("                    if acquire and offer['basis']['operation']=='REST':", "                    if acquire and offer['basis']['operation']=='REST' and offer['basis']['project_ref']==('care-capacity' if course=='second' else 'recovery'):")
rep("{'id':'work','object':'livelihood'", "{'id':'care-capacity','object':'remain able to care for Nadia','means':['REST'],'status':'active'},\n                {'id':'work','object':'livelihood'")
rep("            for _ in range(3):self.assertEqual(rt.step('mother')['attempt'],'REST')", "            for i in range(3):\n                state['train_index']=i\n                self.assertEqual(rt.step('mother')['attempt'],'REST')")
rep("            self.assertEqual(after['lived_genesis_episodes'],pre['lived_genesis_episodes'])", """            self.assertEqual(after['lived_genesis_episodes'],pre['lived_genesis_episodes'])
            self.assertEqual(len(rests),1)
            allocation=rt.ledger.world()[1]['historical_time_allocations'][-1]
            self.assertEqual(len(allocation['rest_recovery_periods']),1)
            effect=allocation['rest_recovery_periods'][0]
            self.assertEqual(effect['actual_rest_recovery_model'],.3)
            self.assertGreaterEqual(after['body']['rest'],.125)
            snapshot=(rt.ledger.world()[1],rt.ledger.actors());rt.close();rt=open_rt()
            self.assertEqual((rt.ledger.world()[1],rt.ledger.actors()),snapshot)""")
rep("            self.assertEqual(bool(state['offers']),prior)\n            formed=nominate and prior", "            qualified=prior and (repaired or course in ('single','second'))\n            self.assertEqual(bool(state['offers']),qualified)\n            formed=nominate and qualified")
rep("                sever=deepcopy(a);sever['projects'][0]['recurrent_routines'][0]['modeled_course_receipts']=[]", "                sever=deepcopy(a);next(r for p in sever['projects'] for r in p.get('recurrent_routines',[]) if r['id']==basis['routine_ref'])['modeled_course_receipts']=[]")
rep("            self.assertTrue(rt.verify()['valid'])\n        finally:rt.close()\n\n    def test_recovered", """            self.assertTrue(rt.verify()['valid'])
            return {'course':course,'prior':prior,'nominate':nominate,'recovered':effect['actual_rest_recovery_model'],'period_hours':effect['modeled_hours'],'offers':len(state['offers']),'formed':formed,'later_care':result['attempt'],'maintenance_options':len(state['options'][-1])}
        finally:rt.close()

    def test_recovered""")
ns={'__name__':'derived_h10'};exec(compile(s,'<derived_h10>','exec'),ns)
repaired=sys.argv[2]=='repaired';results=[]
with tempfile.TemporaryDirectory() as d:
    for k,kw in [('single',{}),('plural',{}),('reverse',{}),('mixed',{}),('second',{}),('plural',{'nominate':False}),('plural',{'prior':False})]:
        results.append(ns['RecoveryFormation']().arm(Path(d)/str(len(results)),course=k,repaired=repaired,**kw))
print(json.dumps(results,sort_keys=True,indent=2))
