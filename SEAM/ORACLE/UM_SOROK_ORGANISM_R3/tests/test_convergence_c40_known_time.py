"""BG22 / H57: received time is not a private charter.

Actual sourcefree native selection; no reconstruction of the other psyche.
Original H54 detached test is preserved as an adverse historical expectation.
"""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from test_h51_m2_ordinary_occasions import fixture,invite
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import OFFER,ACCEPT,DECLINE,CANCEL,FLEX_POLICY,window_request,history,preproject_occasion_alternatives
from um_sorok_organism.constitution import actor_access

class PersonallyKnownTime(unittest.TestCase):
    def arm(self,mode):
        selected={}
        def cb(task,p):
            if task=='actor_attempt':
                op,terms=selected.get(p['actor']['id'],('WAIT',None))
                rows=[q for q in p.get('practical_options',[]) if q.get('operation')==op
                    and q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION'
                    and (terms is None or q.get('occasion_terms')==terms)]
                if rows:
                    self.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise RuntimeError(task)
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
            try:
                w,p=fixture();w['ordinary_occasion_charters']['song'].update(policy=FLEX_POLICY,start=10,end=30,public_notice_ref='song-poster')
                w['public_notices']=[{'id':'song-poster','location':'workshop','public':True,'effective_from':0,'effective_until':8,
                    'public_text':'Come sing here between times 10 and 30.','public_terms':['song','shared practice'],
                    'ordinary_occasion_terms':{'activity':'SING','start':10,'end':30}}]
                for a in p:a['projects']=[]
                r.ledger.initialize(w,p);ref=invite(r,'father','neighbor',window_request('song',10,14))
                selected['neighbor']=(DECLINE,None);self.assertEqual(r.step('neighbor')['attempt'],DECLINE)
                def rows():
                    w=r.ledger.world()[1];n=r.ledger.actor('neighbor')[1]
                    return [q for q in preproject_occasion_alternatives(w,n,actor_access(n,w),OFFER)
                        if q.get('occasion_basis')=='OWN_DECLINE_AND_RECEIVED_INVITATION']
                narrow=rows();self.assertTrue(narrow)
                self.assertTrue(all(10<=q['occasion_terms']['start']<q['occasion_terms']['end']<=14 for q in narrow))
                if mode=='inspect':
                    selected['neighbor']=('INSPECT',None);self.assertEqual(r.step('neighbor')['status'],'PERFORMED')
                    self.assertTrue(any(q['occasion_terms']['end']>14 for q in rows()))
                    desired={'activity':'SING','start':18,'end':22}
                else:
                    desired={'activity':'SING','start':10,'end':12}
                self.assertEqual(sum(q['occasion_terms']==desired for q in rows()),1)
                # Exact route choice: a public-notice proposal and a linked
                # counterproposal can share terms after inspection.
                original=cb
                def choose_counter(task,p):
                    if task=='actor_attempt' and p['actor']['id']=='neighbor':
                        qs=[q for q in p['practical_options'] if q.get('occasion_basis')=='OWN_DECLINE_AND_RECEIVED_INVITATION' and q['occasion_terms']==desired]
                        self.assertEqual(len(qs),1);return {'task':task,'practical_option_id':qs[0]['option_id']}
                    return original(task,p)
                r.semantic=ValidatingSemanticService(CallbackLLMProvider(choose_counter))
                self.assertEqual(r.step('neighbor')['attempt'],OFFER)
                r.semantic=ValidatingSemanticService(CallbackLLMProvider(cb))
                w=r.ledger.world()[1];_,offers,accepted,closed,_=history(w)
                new=next(q for q in offers.values() if q.get('counteroffer_of')==ref)
                self.assertEqual((new['start'],new['end']),(desired['start'],desired['end']))
                self.assertEqual(closed[ref]['operation'],DECLINE);self.assertFalse(accepted)
                selected['father']=(ACCEPT,desired);self.assertEqual(r.step('father')['attempt'],ACCEPT)
                r.background(desired['start']-r.ledger.world()[1]['clock'],[])
                selected.update(father=('SING',desired),neighbor=('SING',desired))
                self.assertEqual([r.step('father')['attempt'],r.step('neighbor')['attempt']],['SING','SING'])
                self.assertEqual(set(history(r.ledger.world()[1])[4][new['id']]),{'father','neighbor'})
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_actual_narrow_and_own_inspected_wider_envelope(self):
        for mode in ('unread','inspect'):
            with self.subTest(mode=mode):self.arm(mode)
