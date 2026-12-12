"""H307–310: originary material entrance and exact work-event ownership."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from um_sorok_organism.originary_world import POLICY,prepare_originary_world,initialize_originary_antecedent,originary_adult_context
from um_sorok_organism.material_provisioning import STOCK_POLICY,SUPPLY_GRANT_POLICY,actual_controllerless_stock_beat,actual_controllerless_stock_period,STOCK_KIND
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
from tests.test_h285_controllerless_stock import elected_service

def spec():
    return {'policy':POLICY,'source_ref':'actual fictional market entrance',
        'sites':{'market':{'source_ref':'market-site','historical_premise':'A public working place receiving material supplies.',
            'opening':{'food':0.,'stock':0.,'access':'public','stock_production_input':2.,
                'ordinary_lived_course':LIVED_COURSE_POLICY,
                'controllerless_stock_production':{'policy':STOCK_POLICY,'source_ref':'local work means',
                    'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.}}},
            'hall':{'source_ref':'hall-site','historical_premise':'Independent institutional store.',
                'opening':{'food':0.,'stock':2.,'access':'public'}}},
        'adult_locations':{'a':'market'},
        'institutional_supply_contracts':[{'id':'supply','source_ref':'public material grant charter',
             'policy':SUPPLY_GRANT_POLICY,'supplier_site':'hall','supplier':'hall_board',
             'buyer_site':'market','buyer':None,'commodity':'stock','first_due':3,'last_due':3,
             'interval':1,'units_per_delivery':2.,'unit_price':0.}]}

class StockOrigin(unittest.TestCase):
    def test_source_and_independent_boundary_from_sealed_entrance(self):
        s=spec();w=prepare_originary_world('w1',s,['a'])
        context=originary_adult_context(w,s,'a')
        self.assertEqual(context['own_material_opening']['stock_production_input'],2.)
        self.assertNotIn('institutional_supply_contracts',context)
        bad=deepcopy(w);bad['institutional_supply_contracts'][0]['units_per_delivery']=3.
        with self.assertRaises(ValueError):originary_adult_context(bad,s,'a')
        for mode in ('conflict','fake_due','false_donor','negative_input'):
            b=deepcopy(s)
            if mode=='conflict':
                b['institutions']={'merchant':{'source_ref':'merchant','historical_premise':'Controlled market',
                    'controls':'market','wage':1.,'claims_output':True,'opening_cash':2.}}
            elif mode=='fake_due':b['institutional_supply_contracts'][0]['first_due']=0
            elif mode=='false_donor':b['institutional_supply_contracts'][0]['supplier']='unknown'
            else:b['sites']['market']['opening']['stock_production_input']=-1
            with self.subTest(mode=mode),self.assertRaises(ValueError):prepare_originary_world('w1',b,['a'])
        with TemporaryDirectory() as d:
            # The incumbent test provider uses an ordinary work project;
            # fictional practice at workshop does not grant market work.
            svc=elected_service();db=str(Path(d)/'life')
            r=ConstitutiveRuntime(db,semantic=svc)
            try:
                initialize_originary_antecedent(r,[('a','A',{'answers':{'q':'yes'}})],s)
                self.assertEqual(r.step('a',requested_action='WORK')['status'],'PERFORMED')
                w=r.ledger.world()[1];g=actual_controllerless_stock_beat(w,'a',1)
                self.assertIsNotNone(g)
                self.assertEqual(g['claims'][0]['stock_units_produced'],2.)
                self.assertEqual(w['public_history'][-1]['controllerless_stock_group_ref'],g['id'])
                for mode in ('wrong_event','wrong_units','missing_group','foreign'):
                    b=deepcopy(w)
                    if mode=='wrong_event':b['public_history'][-1]['controllerless_stock_group_ref']='other'
                    elif mode=='wrong_units':b['controllerless_stock_history'][0]['claims'][0]['stock_units_produced']=1.
                    elif mode=='missing_group':b['controllerless_stock_history']=[]
                    self.assertIsNone(actual_controllerless_stock_beat(b,'foreign' if mode=='foreign' else 'a',1))
                r.background(2,[]);w=r.ledger.world()[1]
                self.assertEqual(w['sites']['market']['stock_production_input'],2.)
                self.assertEqual(w['sites']['hall']['stock'],0.)
                self.assertEqual(actual_controllerless_stock_beat(w,'a',1),g)
                self.assertEqual(r.step('a',requested_action='WORK')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['sites']['market']['stock'],4.)
                self.assertIsNotNone(actual_controllerless_stock_beat(w,'a',4))
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=svc)
            try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()
