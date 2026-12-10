"""Personally qualified first occasion, no project or presumed experience."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from test_h51_m2_ordinary_occasions import fixture,invite,do
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import ACCEPT,DECLINE,history,preproject_occasion_alternatives
from um_sorok_organism.constitution import actor_access

class PreprojectOccasion(unittest.TestCase):
    def test_first_response_and_later_activity_without_project(self):
        selected={};offered={}
        def cb(task,p):
            if task=='actor_attempt':
                a=p['actor']['id'];op=selected.get(a,'WAIT');rows=[q for q in p['practical_options'] if q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION']
                offered[a]=deepcopy(rows)
                for q in rows:
                    if q['operation']==op:return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':return {'task':task,'candidates':[]}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            for response in (ACCEPT,DECLINE,'WAIT'):
                selected.clear();offered.clear();r=ConstitutiveRuntime(str(Path(d)/response),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                try:
                    w,p=fixture()
                    for a in p:a['projects']=[]
                    r.ledger.initialize(w,p);ref=invite(r,'father','neighbor','song');w=r.ledger.world()[1]
                    a=r.ledger.actor('neighbor')[1];e=actor_access(a,w)
                    self.assertEqual(len(preproject_occasion_alternatives(w,a,e,ACCEPT)),1)
                    self.assertEqual(preproject_occasion_alternatives(w,r.ledger.actor('mother')[1],actor_access(r.ledger.actor('mother')[1],w),ACCEPT),[])
                    broken=deepcopy(a);broken['body']['language']=0
                    self.assertEqual(preproject_occasion_alternatives(w,broken,actor_access(broken,w),ACCEPT),[])
                    selected['neighbor']=response;x=r.step('neighbor');self.assertEqual(x['attempt'],response)
                    w=r.ledger.world()[1];r.background(14-w['clock'],[]);w=r.ledger.world()[1]
                    if response==ACCEPT:
                        n=r.ledger.actor('neighbor')[1];bad=deepcopy(n);bad['participation_history']=[]
                        self.assertEqual(preproject_occasion_alternatives(w,bad,actor_access(bad,w),'SING'),[])
                        self.assertEqual(len(preproject_occasion_alternatives(w,n,actor_access(n,w),'SING')),1)
                    if response==ACCEPT:
                        # A generic SING proposal must not acquire an externally supplied booking.
                        selected['father']='SING'
                        before=r.ledger.world()
                        with self.assertRaisesRegex(ValueError,'ORDINARY_OCCASION_CANNOT_BE_EXTERNALLY_REBOUND'):
                            r.step('father',object_ref=ref)
                        self.assertEqual(r.ledger.world(),before)
                    selected.update(father='SING',neighbor='SING');x=r.step('father');y=r.step('neighbor')
                    self.assertEqual([x['attempt'],y['attempt']],['SING','SING'] if response==ACCEPT else ['WAIT','WAIT'])
                    self.assertEqual(sum(len(v) for v in history(r.ledger.world()[1])[4].values()),2 if response==ACCEPT else 0)
                    self.assertTrue(all(not a['projects'] for a in r.ledger.actors().values()));self.assertTrue(r.verify()['valid'])
                finally:r.close()

if __name__=='__main__':unittest.main()
