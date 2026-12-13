"""HA LVIX: mixed resolution actually invokes the native election transaction."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import blank_world
from um_sorok_organism.parents import construct_parent
from um_sorok_organism.routine_sources import LIVED_CLASS
from um_sorok_organism.continuity_clock import _elected_history_baseline
from um_sorok_organism.material_provisioning import STOCK_POLICY
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
from tests.test_h285_controllerless_stock import elected_service


class MixedElection(unittest.TestCase):
    def test_partition_does_not_supply_an_unselected_routine(self):
        registry={};active=[]
        for ref,actor,kind,op,grade,extra in (
                ('own','a','QUALIFIED_WAGE_LABOR','WORK',LIVED_CLASS,{}),
                ('care','a','QUALIFIED_REPRODUCTIVE_CARE','CARE',LIVED_CLASS,{}),
                ('company','a','QUALIFIED_ROUTINE_PRACTICE','SING',LIVED_CLASS,
                 {'coactivity_partner':'b','mode':'RECIPROCAL_COMPONENT_PRACTICE'}),
                ('other','b','QUALIFIED_WAGE_LABOR','WORK',LIVED_CLASS,{}),
                ('fixture','a','QUALIFIED_OTHER_OBLIGATION','WORK','FIXTURE',{}),
                ('unsupported','a','QUALIFIED_ROUTINE_PRACTICE','PRACTICE',LIVED_CLASS,
                 {'coactivity_partner':'b','mode':'RECIPROCAL_COMPONENT_PRACTICE'})):
            p={'source_ref':ref,'actor':actor,'kind':kind,**extra}
            active.append(p)
            registry[ref]={'actor':actor,'operation':op,'evidence_class':grade,'process':p}
        w={'routine_source_registry':registry}
        original=deepcopy((w,active))
        baseline,reserved=_elected_history_baseline(w,active,['a'])
        self.assertEqual(reserved,['own','care','company'])
        self.assertEqual([p['source_ref'] for p in baseline],['other','fixture','unsupported'])
        self.assertEqual((w,active),original)
        self.assertEqual(_elected_history_baseline(w,active,[]),(active,[]))

    def test_native_material_difference_on_same_living_antecedent(self):
        for elect in (True,False):
            with self.subTest(elect=elect),TemporaryDirectory() as d:
                svc=elected_service(elect);db=str(Path(d)/'life')
                a=construct_parent('a','A',{'answers':{'q':'yes'}},svc);a['location']='workshop'
                w=blank_world();site=w['sites']['workshop'];site.pop('controller',None)
                w['institutions']={k:v for k,v in w['institutions'].items() if v.get('controls')!='workshop'}
                site.update(access='public',stock=0.,stock_production_input=4.,
                    ordinary_lived_course=LIVED_COURSE_POLICY,
                    controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'bounded fictional material conversion',
                        'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(w,[a])
                    self.assertEqual(r.step('a')['status'],'PERFORMED')
                    old=r.ledger.world()[1];history=deepcopy(old['public_history'])
                    out=r.continue_mixed_history(3,ordinary_span=30,electing_actor_ids=['a'])
                    self.assertEqual(out['status'],'MODELED_HISTORY_CUT_REACHED')
                    self.assertTrue(all(q['kind']=='QUALIFIED_ORDINARY_INTERVAL' for q in out['segments']))
                    self.assertTrue(all(q['prospective_policy_election_refs'] for q in out['segments']))
                    w=r.ledger.world()[1]
                    self.assertEqual(w['public_history'],history)
                    self.assertEqual(w['sites']['workshop']['stock'],4. if elect else 2.)
                    self.assertEqual(w['sites']['workshop']['stock_production_input'],0. if elect else 2.)
                    snap=(r.ledger.world(),r.ledger.actors())
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()

if __name__=='__main__':unittest.main()
