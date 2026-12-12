"""H336–340: actual local material discovery, not an omniscient causal explanation."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import blank_world,adult
from um_sorok_organism.parents import construct_parent
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_provisioning import (STOCK_POLICY,SUPPLY_GRANT_POLICY,stock_input_notice_ref,
    qualified_stock_input_sign,actual_stock_shortage,actual_controllerless_stock_beat)
from tests.test_h285_controllerless_stock import elected_service

class StockInquiry(unittest.TestCase):
    def test_blocked_work_own_actual_inspection_after_supply_and_later_work(self):
        with TemporaryDirectory() as d:
            svc=elected_service();db=str(Path(d)/'life');a=construct_parent('a','A',{'answers':{'q':'yes'}},svc);a['location']='workshop'
            b=adult('b','B','workshop')
            w=blank_world();site=w['sites']['workshop'];site.pop('controller');w['institutions'].pop('workshop_steward')
            notice=stock_input_notice_ref('workshop')
            site.update(stock=0.,stock_production_input=0.,controllerless_stock_input_notice_ref=notice,
                controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'local material surface',
                    'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
            w['public_notices']=[{'id':notice,'location':'workshop','public':True,
                'public_terms':['local_stock_input_inquiry'],'public_text':'Local work input may be inspected.'}]
            w['sites']['hall']['stock']=2.
            w['institutional_supply_contracts']=[{'id':'grant','source_ref':'explicit future supply',
                'policy':SUPPLY_GRANT_POLICY,'supplier_site':'hall','supplier':'hall_board','buyer_site':'workshop',
                'buyer':None,'commodity':'stock','first_due':2,'last_due':2,'interval':1,'units_per_delivery':2.,'unit_price':0.}]
            r=ConstitutiveRuntime(db,semantic=svc)
            try:
                r.ledger.initialize(w,[a,b])
                self.assertEqual(r.step('a',requested_action='WORK')['status'],'BLOCKED')
                w=r.ledger.world()[1];short=actual_stock_shortage(w,'a','workshop',1)
                self.assertIsNotNone(short)
                # Inspection crosses the grant boundary; it reports opening
                # stock, not the newly delivered closing stock.
                self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=notice)['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['stock_production_input'],2.)
                cue=next(c for c in w['cues'] if c.get('stock_input_inspection') and c['clock']==2)
                self.assertEqual(cue['stock_input_inspection']['available_input_units'],0.)
                self.assertTrue(qualified_stock_input_sign(w,r.ledger.actor('a')[1],cue,'workshop'))
                self.assertFalse(qualified_stock_input_sign(w,r.ledger.actor('b')[1],cue,'workshop'))
                self.assertTrue(any(cue['id'] in p.get('received_cue_refs',[]) for p in r.ledger.actor('a')[1]['evidence_paths']))
                self.assertFalse(any(cue['id'] in p.get('received_cue_refs',[]) for p in r.ledger.actor('b')[1]['evidence_paths']))
                self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=notice)['status'],'PERFORMED')
                w=r.ledger.world()[1];cue2=next(c for c in w['cues'] if c.get('stock_input_inspection') and c['clock']==3)
                self.assertEqual(cue2['stock_input_inspection']['available_input_units'],2.)
                self.assertFalse(qualified_stock_input_sign(w,r.ledger.actor('a')[1],cue,'workshop'))
                self.assertEqual(actual_stock_shortage(w,'a','workshop',1),short)
                self.assertEqual(r.step('a',requested_action='WORK')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertIsNotNone(actual_controllerless_stock_beat(w,'a',4))
                self.assertEqual(actual_stock_shortage(w,'a','workshop',1),short)
                bad=deepcopy(w);bad['controllerless_stock_shortages'][0]['opening']['opening_input']=1.
                self.assertIsNone(actual_stock_shortage(bad,'a','workshop',1))
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=svc)
            try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()
