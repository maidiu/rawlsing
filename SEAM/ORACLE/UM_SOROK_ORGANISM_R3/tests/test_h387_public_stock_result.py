"""H387–390: a material interruption does not itself constitute awareness."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import blank_world,adult
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_provisioning import STOCK_POLICY,STOCK_INTERRUPTION_POLICY
from um_sorok_organism.practical_inquiry import (POSTED_STOCK_RESULT_POLICY,STOCK_RESULT_TERM,
    stock_result_publication,personally_lived_stock_result_notice,notices_present)
from um_sorok_organism.ordinary_life import read_actor_lived_course
from um_sorok_organism.semantics import ValidatingSemanticService,CallbackLLMProvider
from tests.test_h363_polycentric_stock import contract

class PublicStockResult(unittest.TestCase):
    def test_actual_disclosure_receipt_and_nonformation(self):
        for read in (True,False):
            with self.subTest(read=read),TemporaryDirectory() as d:
                stage={'notice':None}
                def policy(task,p):
                    if task=='actor_attempt':
                        rows=[q for q in p['practical_options'] if q.get('grounds_status')=='ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE'
                              and q['world_request']['material_object_ref']==stage['notice']]
                        return {'task':task,'practical_option_id':rows[0]['option_id']} if read and rows else {'task':task,'action':'WAIT'}
                    if task=='development':return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                svc=ValidatingSemanticService(CallbackLLMProvider(policy))
                w=blank_world();w['institutions'].pop('workshop_steward');w['sites']['workshop'].pop('controller')
                for site,stock in (('workshop',4.),('home',0.)):
                    w['sites'][site].update(stock=stock,stock_production_input=0.,
                        controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'local pool '+site,
                            'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
                w['institutional_supply_contracts']=[contract('ab','workshop','home',1,2,2.)]
                db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B','home'),adult('c','C','home')])
                    cut=r.post_sourcefree_stock_interruption({'policy':STOCK_INTERRUPTION_POLICY,'source_ref':'future interruption',
                        'at_world_clock':0,'contract_ref':'ab','first_withheld':1,'last_withheld':1})
                    spec={'policy':POSTED_STOCK_RESULT_POLICY,'source_ref':'independent public disclosure','at_world_clock':1,
                          'contract_ref':'ab','delivery_clock':1,'location':'home','effective_until':3}
                    with self.assertRaises(ValueError):r.post_sourcefree_stock_result_notice(spec)
                    self.assertEqual(r.step('a',requested_action='WAIT')['status'],'PERFORMED')
                    w=r.ledger.world()[1];before=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                    self.assertFalse(notices_present(w,'home',1))
                    for key,value in (('delivery_clock',2),('location','hall'),('contract_ref','unknown'),('at_world_clock',0)):
                        bad=deepcopy(spec);bad[key]=value
                        with self.assertRaises(ValueError):r.post_sourcefree_stock_result_notice(bad)
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),before)
                    result=r.post_sourcefree_stock_result_notice(spec);stage['notice']=result['notice_ref']
                    w=r.ledger.world()[1];notice,source=stock_result_publication(w,stage['notice'])
                    self.assertEqual(notice['public_terms'],[STOCK_RESULT_TERM,'circulation:incoming','circulation_result:withheld'])
                    self.assertIn('delivered 0.0 units',notice['public_text'])
                    self.assertEqual(w['sites'],before[0][1]['sites']);self.assertEqual(r.ledger.actors(),before[1])
                    self.assertFalse(any(STOCK_RESULT_TERM in q.get('tags',[]) for q in w['cues']))
                    out=r.step('b');self.assertEqual(out['attempt'],'INSPECT' if read else 'WAIT')
                    self.assertEqual(out['status'],'PERFORMED')
                    w=r.ledger.world()[1];actors=r.ledger.actors()
                    self.assertEqual(w['sites']['home']['stock_production_input'],2.)
                    signs=[q for q in w['cues'] if STOCK_RESULT_TERM in q.get('tags',[]) and q['kind']=='performed_inspect']
                    self.assertEqual(len(signs),int(read))
                    if read:
                        cue,=signs;personal=personally_lived_stock_result_notice(w,actors['b'],cue['id'])
                        self.assertIsNotNone(personal);self.assertIn('delivered 0.0 units',personal['words_as_received'])
                        self.assertIsNone(personally_lived_stock_result_notice(w,actors['c'],cue['id']))
                        self.assertNotIn(source['settlement_ref_analyst_only'],str(cue))
                        bad=deepcopy(w);bad['posted_stock_result_sources'][0]['settlement_digest_analyst_only']='wrong'
                        self.assertIsNone(stock_result_publication(bad,stage['notice']))
                        self.assertFalse(notices_present(bad,'home',2))
                        self.assertIsNone(personally_lived_stock_result_notice(bad,actors['b'],cue['id']))
                    self.assertEqual(r.step('a',requested_action='WAIT')['status'],'PERFORMED')
                    self.assertEqual(r.step('a',requested_action='WAIT')['status'],'PERFORMED')
                    w=r.ledger.world()[1];self.assertFalse(notices_present(w,'home',4))
                    self.assertEqual(stock_result_publication(w,stage['notice']),(notice,source))
                    timeline=read_actor_lived_course(r.ledger,'b',1,4)['timeline']
                    rows=[x['received_stock_circulation_publication'] for q in timeline for x in q.get('received_sign_sources',[])
                          if 'received_stock_circulation_publication' in x]
                    self.assertEqual(len(rows),int(read))
                    if read:
                        self.assertEqual(rows[0]['words_as_received'],personal['words_as_received'])
                        self.assertEqual(personally_lived_stock_result_notice(w,r.ledger.actor('b')[1],cue['id']),personal)
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                    self.assertEqual(r.post_sourcefree_stock_result_notice(spec)['status'],'ALREADY_POSTED')
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),snap)
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()
