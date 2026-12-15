"""Same received cultural history, changed fare, and optional particular inquiry."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.ordinary_route_interruptions import FARE_REVISION_POLICY
from um_sorok_organism.practical_inquiry import (
    POSTED_CARRIER_FARE_POLICY,CARRIER_FARE_TERM,notices_present,
    personally_lived_carrier_fare_notice,post_sourcefree_carrier_fare_notice)
from um_sorok_organism.ordinary_occasions import drop_in_ref,history,read_personally_received_cultural_contacts
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult
from tests.test_h438_new_carrier_route import initial,edge
from tests.test_h122_open_ordinary_life import model


class FareCulturalLife(unittest.TestCase):
    def test_changed_fare_is_neither_automatic_knowledge_nor_automatic_encounter(self):
        outcomes={}
        for arm in ('raised_read','raised_unread','raised_unpublished','unchanged'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                packets=[];state={'notice':None,'inquire':False}
                def choose(task,p):
                    if task=='actor_attempt' and p['actor']['id']=='b':
                        opts=p.get('practical_options',[])
                        if state['inquire']:
                            rows=[q for q in opts if q.get('operation')=='INSPECT' and
                                  (q.get('world_request') or {}).get('material_object_ref')==state['notice']]
                            packets.append(deepcopy(rows))
                            if arm=='raised_read' and rows:
                                return {'task':task,'practical_option_id':rows[0]['option_id']}
                            return {'task':task,'action':'WAIT'}
                        rows=[q for q in opts if q.get('operation')=='SING' and
                              q.get('occasion_basis')=='OWN_INSPECTED_PUBLIC_TERMS' and
                              q.get('personally_received_singing_contexts')]
                        if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                    return model(task,p)
                svc=ValidatingSemanticService(CallbackLLMProvider(choose))
                db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    w=initial()
                    w['ordinary_route_network']['edges'].append(edge('return','workshop','home',0,100))
                    r.ledger.initialize(w,[adult(a,a.upper()) for a in ('a','b','c')])
                    def advance(t):
                        self.assertEqual(r.continue_mixed_history(t,ordinary_span=100,detail_beats=1,
                            period_processes=[])['status'],'MODELED_HISTORY_CUT_REACHED')
                    self.assertEqual(r.step('b',requested_action='INSPECT',object_ref='song-poster')['status'],'PERFORMED')
                    advance(4)
                    self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('evening',4))['status'],'PERFORMED')
                    contacts=read_personally_received_cultural_contacts(r.ledger,'b',4,5)['contacts']
                    self.assertEqual(len(contacts),1)
                    self.assertEqual(r.step('b',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                    old=deepcopy(r.ledger.world()[1]);actors=deepcopy(r.ledger.actors())
                    self.assertEqual(old['clock'],6)
                    if arm!='unchanged':
                        fare=r.post_sourcefree_carrier_fare_revision({'policy':FARE_REVISION_POLICY,
                            'source_ref':'independently-increased-return-fare','route_ref':'return',
                            'provider':'transport_board','at_world_clock':6,'effective_clock':19,
                            'prior_fare_source_ref':'fare-return','amount':.5})
                        self.assertEqual(fare['status'],'POSTED_SOURCEFREE')
                        self.assertEqual(r.ledger.actors(),actors)
                        if arm in ('raised_read','raised_unread'):
                            spec={'policy':POSTED_CARRIER_FARE_POLICY,'source_ref':'carrier-public-board',
                                  'at_world_clock':6,'fare_revision_ref':fare['source']['id'],
                                  'location':'workshop','effective_until':30}
                            bad=deepcopy(r.ledger.world()[1]);snapshot=deepcopy(bad)
                            with self.assertRaises(ValueError):post_sourcefree_carrier_fare_notice(bad,{**spec,'location':'home'})
                            self.assertEqual(bad,snapshot)
                            result=r.post_sourcefree_carrier_fare_notice(spec)
                            self.assertEqual(result['status'],'POSTED_SOURCEFREE')
                            state['notice']=result['notice_ref']
                            self.assertEqual(r.post_sourcefree_carrier_fare_notice(spec)['status'],'ALREADY_POSTED')
                            self.assertEqual(r.ledger.actors(),actors)
                            forged=deepcopy(r.ledger.world()[1])
                            forged['posted_carrier_fare_sources']=[]
                            self.assertFalse(any(n['id']==state['notice'] for n in notices_present(forged,'workshop',6)))
                    state['inquire']=True
                    x=r.step('b')
                    self.assertEqual((x['attempt'],x['status']),('INSPECT' if arm=='raised_read' else 'WAIT','PERFORMED'))
                    state['inquire']=False
                    self.assertEqual(bool(packets[-1]),arm in ('raised_read','raised_unread'))
                    if packets[-1]:
                        self.assertNotIn('cash units',str(packets[-1]))
                        self.assertNotIn('independently-increased-return-fare',str(packets[-1]))
                    w=r.ledger.world()[1]
                    exposure=[q for q in r.ledger.actor('b')[1].get('notice_exposures',[]) if q['public_notice_ref']==state['notice']]
                    self.assertEqual(len(exposure),int(arm=='raised_read'))
                    if exposure:
                        cue=exposure[0]['received_cue_ref']
                        received=personally_lived_carrier_fare_notice(w,r.ledger.actor('b')[1],cue)
                        self.assertIsNotNone(received)
                        self.assertIn('0.5 cash units',received['words_as_received'])
                        self.assertIsNone(personally_lived_carrier_fare_notice(w,r.ledger.actor('a')[1],cue))
                    advance(19)
                    allowed=arm=='unchanged'
                    x=r.step('b',requested_action='MOVE',object_ref='home')
                    self.assertEqual(x['status'],'PERFORMED' if allowed else 'BLOCKED')
                    w=r.ledger.world()[1]
                    self.assertEqual(w['ordinary_mobility_history'][0],old['ordinary_mobility_history'][0])
                    self.assertEqual(w['accounts']['transport_board'],.5 if allowed else .25)
                    self.assertEqual(len(w['ordinary_mobility_history']),2 if allowed else 1)
                    x=r.step('b')
                    self.assertEqual((x['attempt'],x['status']),('SING' if allowed else 'WAIT','PERFORMED'))
                    w=r.ledger.world()[1]
                    self.assertEqual(set(history(w)[-1].get(drop_in_ref('evening',18),{})),{'b'} if allowed else set())
                    self.assertEqual(read_personally_received_cultural_contacts(r.ledger,'b',4,5)['contacts'],contacts)
                    self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                    outcomes[arm]=(bool(exposure),x['attempt'])
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()
        self.assertEqual(outcomes,{'raised_read':(True,'WAIT'),'raised_unread':(False,'WAIT'),
                                   'raised_unpublished':(False,'WAIT'),'unchanged':(False,'SING')})

if __name__=='__main__':unittest.main()
