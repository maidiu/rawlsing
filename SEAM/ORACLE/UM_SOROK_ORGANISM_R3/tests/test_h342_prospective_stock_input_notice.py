"""Current-cut inscription through incumbent notice owner; actual later election."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import unittest
from um_sorok_organism.types import blank_world,adult
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_provisioning import STOCK_POLICY,stock_input_notice_ref,stock_input_desk
from um_sorok_organism.practical_inquiry import POSTED_STOCK_INPUT_POLICY,POSTED_DESTINATION_POLICY
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService

class ProspectiveStockInputNotice(unittest.TestCase):
    def test_current_cut_actual_inspection_and_replay(self):
        with TemporaryDirectory() as d:
            stage={'inspect':False}
            def policy(task,p):
                if task=='actor_attempt':
                    options=[q for q in p['practical_options'] if q.get('grounds_status')=='ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE']
                    return {'task':task,'practical_option_id':options[0]['option_id']} if stage['inspect'] and options else {'task':task,'action':'WAIT'}
                if task=='development':return {'task':task,'candidates':[]}
                if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                raise AssertionError(task)
            svc=ValidatingSemanticService(CallbackLLMProvider(policy));db=str(Path(d)/'life')
            r=ConstitutiveRuntime(db,semantic=svc)
            try:
                w=blank_world();s=w['sites']['workshop'];s.pop('controller',None)
                w['institutions']={k:v for k,v in w['institutions'].items() if v.get('controls')!='workshop'}
                r.ledger.initialize(w,[adult('a','A','workshop')])
                r.step('a')
                r.post_sourcefree_stock_means({'at_world_clock':r.ledger.world()[1]['clock'],'location':'workshop',
                    'contract':{'policy':STOCK_POLICY,'source_ref':'new fictional means','stock_units_per_hour':.5,
                                'stock_units_per_detailed_act':2.},'input_grants':[]})
                before=r.ledger.world()[1];people=r.ledger.actors()
                spec={'policy':POSTED_STOCK_INPUT_POLICY,'source_ref':'actual independent inscription',
                    'at_world_clock':before['clock'],'id':stock_input_notice_ref('workshop'),'location':'workshop',
                    'public_text':'Local work input may be inspected.','public_terms':['local_stock_input_inquiry'],
                    'effective_until':None}
                for bad in ({**spec,'at_world_clock':before['clock']-1},{**spec,'id':'fake'},
                            {**spec,'public_text':'Invented stock is ready.'},{**spec,'policy':POSTED_DESTINATION_POLICY}):
                    with self.assertRaises(ValueError):r.post_sourcefree_stock_input_notice(bad)
                self.assertEqual(r.ledger.world()[1],before)
                self.assertEqual(r.post_sourcefree_stock_input_notice(spec)['status'],'POSTED_SOURCEFREE')
                w=r.ledger.world()[1]
                self.assertEqual(r.ledger.actors(),people)
                for key in ('clock','public_history','cues','accounts'):self.assertEqual(w[key],before[key])
                self.assertEqual(w['sites']['workshop']['stock_production_input'],0.)
                self.assertFalse(w.get('stock_input_inspections'))
                self.assertEqual(r.post_sourcefree_stock_input_notice(spec)['status'],'ALREADY_POSTED')
                tampered=deepcopy(w);tampered['public_notices'][0]['public_text']='tampered'
                with self.assertRaises(ValueError):stock_input_desk(tampered,'workshop')
                r.step('a') # voluntary non-inspection
                stage['inspect']=True
                self.assertEqual(r.step('a')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(w['stock_input_inspections'][-1]['inspection']['available_input_units'],0.)
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=svc)
            try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()
