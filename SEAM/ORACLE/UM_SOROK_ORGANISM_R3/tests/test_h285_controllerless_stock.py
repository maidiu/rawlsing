"""H285–289 controllerless stock production through the actual material and period owners."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import unittest
from tests.test_convergence_adult_compression_entrance import service
from um_sorok_organism.parents import construct_parent
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import blank_world
from um_sorok_organism.material_provisioning import STOCK_KIND,STOCK_POLICY,actual_controllerless_stock_period
from um_sorok_organism.routine_sources import adult_trial_course_options

class ControllerlessStock(unittest.TestCase):
    def test_actual_detailed_conversion_no_wages_and_finite_means(self):
        with TemporaryDirectory() as d:
            svc=service();a=construct_parent('parent','Parent',{'answers':{'q':'yes'}},svc);a['location']='workshop'
            w=blank_world();site=w['sites']['workshop'];site.pop('controller',None)
            w['institutions']={k:v for k,v in w['institutions'].items() if v.get('controls')!='workshop'}
            site.update(access='public',stock=0.,stock_production_input=3.,
                controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'bounded fictional material conversion',
                    'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=svc)
            try:
                r.ledger.initialize(w,[a]);before=r.ledger.world()[1]
                self.assertEqual(r.step('parent',requested_action='WORK')['status'],'PERFORMED')
                self.assertEqual(r.step('parent',requested_action='WORK')['status'],'PERFORMED')
                self.assertEqual(r.step('parent',requested_action='WORK')['status'],'BLOCKED')
                w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['stock'],3.)
                self.assertEqual(w['sites']['workshop']['stock_production_input'],0.)
                self.assertEqual(w['accounts'],before['accounts'])
                self.assertFalse(w.get('wage_labor_periods'))
                self.assertEqual(len(w['controllerless_stock_history']),2)
                self.assertFalse(adult_trial_course_options(w,r.ledger.actor('parent')[1],2))
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
