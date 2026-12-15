"""New independently issued cultural openings during already lived history."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.ordinary_occasions import (ISSUANCE_POLICY,drop_in_ref,history,charters,
    post_sourcefree_open_occasion,read_personally_received_cultural_contacts)
from um_sorok_organism.practical_inquiry import notices_present
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from tests.test_h438_new_carrier_route import initial
from tests.test_h122_open_ordinary_life import model


def issue(now=6):
    return {'policy':ISSUANCE_POLICY,'source_ref':'independent-new-song-gathering',
        'at_world_clock':now,'issuer':'workshop_steward','program':{
            'id':'new-song','site':'workshop','activity':'SING','start':8,'end':12,'places':4},
        'public_text':'A new local singing gathering from 8 through 12. Open to local participants.',
        'visible_until':12}


class OpenOccasionIssuance(unittest.TestCase):
    def test_later_issuance_neither_automatic_receipt_nor_attendance(self):
        for arm in ('absent','unread','read'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                db=Path(d)/'life';state={'notice':None,'inspect':False}
                def choose(task,p):
                    if task=='actor_attempt' and p['actor']['id']=='b':
                        rows=p.get('practical_options',[])
                        if state['inspect']:
                            chosen=[q for q in rows if q.get('operation')=='INSPECT'
                                    and (q.get('world_request') or {}).get('material_object_ref')==state['notice']]
                            if arm=='read' and chosen:return {'task':task,'practical_option_id':chosen[0]['option_id']}
                            return {'task':task,'action':'WAIT'}
                        chosen=[q for q in rows if q.get('operation')=='SING'
                                and (q.get('world_request') or {}).get('material_object_ref')==drop_in_ref('new-song')
                                and q.get('occasion_basis')=='OWN_INSPECTED_PUBLIC_TERMS']
                        if chosen:return {'task':task,'practical_option_id':chosen[0]['option_id']}
                    return model(task,p)
                svc=ValidatingSemanticService(CallbackLLMProvider(choose))
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    w=initial();r.ledger.initialize(w,[adult('a','A'),adult('b','B'),adult('c','C','workshop')])
                    def advance(t):
                        self.assertEqual(r.continue_mixed_history(t,ordinary_span=100,detail_beats=1,
                            period_processes=[])['status'],'MODELED_HISTORY_CUT_REACHED')
                    self.assertEqual(r.step('b',requested_action='INSPECT',object_ref='song-poster')['status'],'PERFORMED')
                    advance(4)
                    self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('evening',4))['status'],'PERFORMED')
                    contacts=read_personally_received_cultural_contacts(r.ledger,'b',4,5)['contacts']
                    self.assertEqual(len(contacts),1)
                    self.assertEqual(r.step('b',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                    before=deepcopy(r.ledger.world()[1]);people=deepcopy(r.ledger.actors());self.assertEqual(before['clock'],6)
                    if arm!='absent':
                        x=r.post_sourcefree_open_occasion(issue());state['notice']=x['notice_ref']
                        self.assertEqual(x['status'],'POSTED_SOURCEFREE')
                        w=r.ledger.world()[1]
                        self.assertEqual(r.ledger.actors(),people)
                        self.assertEqual(w.get('ordinary_occasion_history'),before.get('ordinary_occasion_history'))
                        self.assertEqual(w['ordinary_occasion_charters']['evening'],before['ordinary_occasion_charters']['evening'])
                        self.assertEqual(w['public_history'],before['public_history'])
                        self.assertEqual(w['cues'],before['cues'])
                        self.assertEqual(r.post_sourcefree_open_occasion(issue())['status'],'ALREADY_POSTED')
                        bad=deepcopy(w);bad['ordinary_occasion_issuances']=[]
                        with self.assertRaises(ValueError):charters(bad)
                        self.assertFalse(any(n['id']==state['notice'] for n in notices_present(bad,'workshop',6)))
                    state['inspect']=True
                    x=r.step('b');state['inspect']=False
                    self.assertEqual((x['attempt'],x['status']),('INSPECT' if arm=='read' else 'WAIT','PERFORMED'))
                    advance(8)
                    x=r.step('b');self.assertEqual((x['attempt'],x['status']),('SING' if arm=='read' else 'WAIT','PERFORMED'))
                    w=r.ledger.world()[1]
                    self.assertEqual(set(history(w)[-1].get(drop_in_ref('new-song'),{})),{'b'} if arm=='read' else set())
                    self.assertEqual(read_personally_received_cultural_contacts(r.ledger,'b',4,5)['contacts'],contacts)
                    other=read_personally_received_cultural_contacts(r.ledger,'c',8,9)['contacts']
                    self.assertEqual(len(other),1 if arm=='read' else 0)
                    self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_invalid_issuance_atomic(self):
        w=initial();w['clock']=6;w['positions']={a:'home' for a in ('a','b','c')}
        for mode in ('past','duplicate','wrong_issuer','future_post','too_many'):
            q=issue()
            if mode=='past':q['program']['start']=6
            elif mode=='duplicate':q['program']['id']='evening'
            elif mode=='wrong_issuer':q['issuer']='hall_board'
            elif mode=='future_post':q['at_world_clock']=7
            else:q['program']['places']=33
            bad=deepcopy(w)
            with self.subTest(mode=mode),self.assertRaises(ValueError):post_sourcefree_open_occasion(bad,q)
            self.assertEqual(bad,w)

if __name__=='__main__':unittest.main()
