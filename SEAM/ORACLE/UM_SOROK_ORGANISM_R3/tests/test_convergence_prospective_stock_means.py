"""Late conversion terms do not mint stock, feedstock, or actor history."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_provisioning import STOCK_POLICY,SUPPLY_GRANT_POLICY


class ProspectiveStockMeans(unittest.TestCase):
    def test_zero_input_and_atomic_rejection(self):
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'))
            try:
                w=blank_world();s=w['sites']['workshop'];s.pop('controller',None)
                w['institutions']={k:v for k,v in w['institutions'].items() if v.get('controls')!='workshop'}
                s['stock']=3.
                r.ledger.initialize(w,[adult('a','A')])
                r.step('a',requested_action='WAIT')
                before=r.ledger.world()[1];people=r.ledger.actors()
                spec={'at_world_clock':before['clock'],'location':'workshop',
                      'contract':{'policy':STOCK_POLICY,'source_ref':'explicit new conversion terms',
                                  'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.},
                      'input_grants':[]}
                badgrant={'policy':SUPPLY_GRANT_POLICY,'buyer_site':'workshop',
                          'first_due':before['clock']}
                for bad in ({**spec,'at_world_clock':before['clock']-1},
                            {**spec,'input_grants':[badgrant]},
                            {**spec,'contract':{**spec['contract'],'stock_units_per_hour':0.}}):
                    with self.assertRaises(ValueError):r.post_sourcefree_stock_means(bad)
                    self.assertEqual(r.ledger.world()[1],before)
                self.assertEqual(r.post_sourcefree_stock_means(spec)['status'],'POSTED_SOURCEFREE')
                w=r.ledger.world()[1]
                self.assertEqual(w['sites']['workshop']['stock'],3.)
                self.assertEqual(w['sites']['workshop']['stock_production_input'],0.)
                self.assertEqual(w['clock'],before['clock'])
                self.assertEqual(w['public_history'],before['public_history'])
                self.assertEqual(w['accounts'],before['accounts'])
                self.assertEqual(r.ledger.actors(),people)
                self.assertEqual(r.post_sourcefree_stock_means(spec)['status'],'ALREADY_POSTED')
                self.assertEqual(r.ledger.world()[1],w)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
