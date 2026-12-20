"""A new temporal proposal is a historical response, not retroactive assent."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from test_h51_m2_ordinary_occasions import fixture,invite,do
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import OFFER,ACCEPT,DECLINE,FLEX_POLICY,window_request,counter_request,history,preproject_occasion_alternatives
from um_sorok_organism.constitution import actor_access

class LinkedCounterproposal(unittest.TestCase):
    def test_reciprocal_rescheduling_without_preexisting_project(self):
        selected={}
        def cb(task,p):
            if task=='actor_attempt':
                op=selected.get(p['actor']['id'],'WAIT')
                for q in p['practical_options']:
                    if q.get('operation')==op and q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION':
                        if op!=OFFER or q['occasion_terms']=={'activity':'SING','start':18,'end':22}:
                            return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':return {'task':task,'candidates':[]}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            for response in (ACCEPT,DECLINE):
                selected.clear();r=ConstitutiveRuntime(str(Path(d)/response),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                try:
                    w,p=fixture();w['ordinary_occasion_charters']['song'].update(policy=FLEX_POLICY,start=10,end=30)
                    p[2]['location']='workshop'
                    for a in p:a['projects']=[]
                    r.ledger.initialize(w,p);prior=invite(r,'father','neighbor',window_request('song',10,14))
                    selected['neighbor']=DECLINE;self.assertEqual(r.step('neighbor')['status'],'PERFORMED')
                    w=r.ledger.world()[1];n=r.ledger.actor('neighbor')[1]
                    alternatives=preproject_occasion_alternatives(w,n,actor_access(n,w),OFFER)
                    self.assertTrue(all(q['occasion_predecessor_ref']==prior for q in alternatives));self.assertGreater(len(alternatives),1)
                    bad=deepcopy(n);bad['participation_history']=[]
                    self.assertEqual(preproject_occasion_alternatives(w,bad,actor_access(bad,w),OFFER),[])
                    self.assertEqual(do(r,'mother',OFFER,'father',counter_request(prior,18,22))['status'],'BLOCKED')
                    self.assertEqual(do(r,'neighbor',OFFER,'father',counter_request(prior,10,14))['status'],'BLOCKED')
                    # At clock 4 midpoint of [10,30] still supplies [18,22].
                    selected['neighbor']=OFFER;x=r.step('neighbor');self.assertEqual((x['attempt'],x['status']),(OFFER,'PERFORMED'))
                    w=r.ledger.world()[1];_,offers,accepted,closed,_=history(w);new=next(q for q in offers.values() if q.get('counteroffer_of')==prior)
                    self.assertEqual(closed[prior]['operation'],DECLINE);self.assertFalse(accepted)
                    self.assertEqual((new['start'],new['end']),(18,22))
                    self.assertTrue(any(c.get('occasion_predecessor_ref')==prior for c in actor_access(r.ledger.actor('father')[1],w).cues))
                    selected['father']=response;self.assertEqual(r.step('father')['status'],'PERFORMED')
                    w=r.ledger.world()[1];self.assertEqual(do(r,'neighbor',OFFER,'father',counter_request(prior,20,24))['status'],'BLOCKED')
                    bad=deepcopy(w);next(q for q in bad['ordinary_occasion_history'] if q['id']==new['id']).pop('counteroffer_of')
                    with self.assertRaises(ValueError):history(bad)
                    w=r.ledger.world()[1];r.background(18-w['clock'],[]);selected.update(father='SING',neighbor='SING')
                    self.assertEqual([r.step('father')['attempt'],r.step('neighbor')['attempt']],['SING','SING'] if response==ACCEPT else ['WAIT','WAIT'])
                    self.assertTrue(r.verify()['valid']);self.assertTrue(all(not a['projects'] for a in r.ledger.actors().values()))
                finally:r.close()
