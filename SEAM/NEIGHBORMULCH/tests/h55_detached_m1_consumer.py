"""Public material cultural invitation, not an installed named end."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from test_h51_m2_ordinary_occasions import fixture
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import OFFER,ACCEPT,FLEX_POLICY,history,preproject_occasion_alternatives
from um_sorok_organism.constitution import actor_access

class PostedOccasion(unittest.TestCase):
    def test_public_notice_to_first_actual_invitation_and_activity(self):
        selected={};options={}
        def cb(task,p):
            if task=='actor_attempt':
                a=p['actor']['id'];op=selected.get(a,'WAIT');rows=[q for q in p['practical_options'] if q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION']
                options[a]=deepcopy(rows)
                for q in rows:
                    if q['operation']==op and (op!=OFFER or (q.get('occasion_terms')=={'activity':'SING','start':10,'end':14} and q['world_request']['addressed_party_ref']=='neighbor')):
                        return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':return {'task':task,'candidates':[]}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
            try:
                w,p=fixture();w['ordinary_occasion_charters']['song'].update(policy=FLEX_POLICY,start=10,end=30,public_notice_ref='song-poster')
                w['public_notices']=[{'id':'song-poster','location':'workshop','public':True,'effective_from':0,'effective_until':8,
                    'public_text':'Come sing here between times 10 and 30.','public_terms':['song','shared practice'],
                    'ordinary_occasion_terms':{'activity':'SING','start':10,'end':30}}]
                for a in p:a['projects']=[]
                r.ledger.initialize(w,p);w=r.ledger.world()[1];a=r.ledger.actor('father')[1]
                self.assertEqual(preproject_occasion_alternatives(w,a,actor_access(a,w),OFFER),[])
                rows=preproject_occasion_alternatives(w,a,actor_access(a,w),'INSPECT');self.assertEqual(len(rows),1);self.assertNotIn('occasion_terms',rows[0])
                selected['father']='INSPECT';x=r.step('father');self.assertEqual((x['attempt'],x['status']),('INSPECT','PERFORMED'))
                w=r.ledger.world()[1];a=r.ledger.actor('father')[1];self.assertTrue(preproject_occasion_alternatives(w,a,actor_access(a,w),OFFER))
                bad=deepcopy(w);bad['public_notices'][0]['ordinary_occasion_terms']['end']=29
                self.assertEqual(preproject_occasion_alternatives(bad,a,actor_access(a,bad),OFFER),[])
                bad=deepcopy(a);bad['participation_history']=[]
                self.assertEqual(preproject_occasion_alternatives(w,bad,actor_access(bad,w),OFFER),[])
                other=r.ledger.actor('neighbor')[1];self.assertEqual(preproject_occasion_alternatives(w,other,actor_access(other,w),OFFER),[])
                selected['father']=OFFER;x=r.step('father');self.assertEqual((x['attempt'],x['status']),(OFFER,'PERFORMED'))
                selected['neighbor']=ACCEPT;self.assertEqual(r.step('neighbor')['status'],'PERFORMED')
                w=r.ledger.world()[1];r.background(10-w['clock'],[]);w=r.ledger.world()[1]
                a=r.ledger.actor('father')[1];self.assertEqual(preproject_occasion_alternatives(w,a,actor_access(a,w),OFFER),[])
                selected.update(father='SING',neighbor='SING');self.assertEqual([r.step('father')['attempt'],r.step('neighbor')['attempt']],['SING','SING'])
                self.assertEqual(sum(len(v) for v in history(r.ledger.world()[1])[4].values()),2)
                self.assertTrue(all(not a['projects'] for a in r.ledger.actors().values()));self.assertTrue(r.verify()['valid'])
            finally:r.close()
