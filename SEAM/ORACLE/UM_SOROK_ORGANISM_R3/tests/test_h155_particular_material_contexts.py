"""H155: independently changed material, institutional and care conditions
qualify a particular source-free occasion without assigning a meaning to it.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice
from um_sorok_organism.institutional_lifecycle import POLICY as LIFE
from um_sorok_organism.ordinary_mobility import POLICY as ROUTE
from tests.test_h37_m2_food_production_household import household,semantic
from tests.test_h42_m2_dependent_care import fixture,do,offer

def proposal(w,site,requirements):
    return {'offer_id':'particular-context','at_world_clock':w['clock'],'location':site,
        'kind':'ordinary_contact','tags':['ordinary'],'description':'A sign from nearby.',
        'required_actor_locations':{},'required_context':requirements}

def available(w,people,p):
    return qualify_contingent_world_notice(w,people,p)

class ParticularMaterialContexts(unittest.TestCase):
    def test_actual_work_changes_occasion_without_inferred_worker_motive(self):
        with TemporaryDirectory() as d:
            for worked in (True,False):
                r=ConstitutiveRuntime(str(Path(d)/str(worked)),semantic=semantic({}))
                try:
                    w,people=household(inputs=2,initial_food=0)
                    w['institutional_lifecycle_charters']={'workshop':{'id':'work-life','policy':LIFE,
                        'source_ref':'conditional material institution','controller':'workshop_steward',
                        'operations':['WORK'],'restrict_entry':True,'restrict_supply':False,
                        'transitions':[{'id':'close','clock':3,'state':'SUSPENDED'},
                                       {'id':'reopen','clock':6,'state':'OPERATING'}]}}
                    w['ordinary_route_network']={'policy':ROUTE,'source_ref':'road','edges':[
                        {'id':'way-home','origin':'workshop','destination':'home','first_clock':0,'last_clock':7,'modes':['ACTOR']}]}
                    r.ledger.initialize(w,people)
                    self.assertEqual(r.step('father',requested_action='WORK' if worked else 'WAIT')['status'],'PERFORMED')
                    w=r.ledger.world()[1];a=r.ledger.actors()
                    requirements=[{'kind':'CURRENT_SITE_RESOURCE','resource':'food','minimum':2,'maximum':2},
                        {'kind':'CURRENT_INSTITUTIONAL_PHASE','charter_ref':'work-life','phase':'OPERATING'},
                        {'kind':'CURRENT_ROUTE_EDGE','route_ref':'way-home','destination_ref':'home','mode':'ACTOR'}]
                    p=proposal(w,'workshop',requirements)
                    x=available(w,a,p)
                    self.assertEqual(x['status'],'ELIGIBLE_SOURCEFREE_NOTICE_ONLY' if worked else 'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
                    snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    out=r.offer_contingent_world_notice(p)
                    if worked:
                        self.assertEqual(out['status'],'ADMITTED_SOURCEFREE_NOTICE_ONLY')
                        self.assertEqual(r.ledger.actors(),a)
                        self.assertEqual(r.ledger.world()[1]['sites']['workshop']['food'],2)
                        cue=r.ledger.world()[1]['cues'][-1]
                        self.assertNotIn('qualified_context_analyst_only',cue)
                        self.assertNotIn('quantity',cue)
                    else:
                        self.assertEqual(out['status'],'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                    now=r.ledger.world()[1]['clock'];r.background(3-now,[])
                    w=r.ledger.world()[1];a=r.ledger.actors()
                    q=proposal(w,'workshop',[{'kind':'CURRENT_INSTITUTIONAL_PHASE','charter_ref':'work-life','phase':'SUSPENDED'}])
                    x=available(w,a,q)
                    self.assertEqual(x['status'],'ELIGIBLE_SOURCEFREE_NOTICE_ONLY')
                    self.assertIsNotNone(x['qualified_context_analyst_only'][0]['basis']['transition_receipt_ref'])
                    bad=deepcopy(w);bad['institutional_lifecycle_history']=[]
                    with self.assertRaises(ValueError):available(bad,a,q)
                    self.assertEqual(available(w,a,proposal(w,'workshop',[requirements[1]]))['status'],'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
                    r.background(3,[])
                    w=r.ledger.world()[1];a=r.ledger.actors()
                    self.assertEqual(available(w,a,proposal(w,'workshop',[requirements[1]]))['status'],'ELIGIBLE_SOURCEFREE_NOTICE_ONLY')
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_only_actual_independent_care_authorization_not_offer_or_care(self):
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'care'),semantic=semantic({}))
            try:
                w,people=fixture();r.ledger.initialize(w,people)
                self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED')
                pred={'kind':'ACTIVE_DELEGATED_CARE','program_ref':'nursery','provider_ref':'neighbor','child_ref':'nadia'}
                def current():
                    w=r.ledger.world()[1];return available(w,r.ledger.actors(),proposal(w,'workshop',[pred]))
                self.assertEqual(current()['status'],'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
                x,o=offer(r);self.assertEqual(x['status'],'PERFORMED')
                self.assertEqual(current()['status'],'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
                self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'PERFORMED')
                x=current();self.assertEqual(x['status'],'ELIGIBLE_SOURCEFREE_NOTICE_ONLY')
                basis=x['qualified_context_analyst_only'][0]['basis']
                self.assertTrue(basis['not_actual_care_or_future_consent'])
                self.assertEqual(do(r,'neighbor','END_DEPENDENT_CARE',obj=basis['grant_ref'])['status'],'PERFORMED')
                self.assertEqual(current()['status'],'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_malformed_ranges_and_unknown_routes_refused(self):
        w,people=household(inputs=2);actors={a['id']:a for a in people}
        for minimum,maximum in ((True,2),(-1,2),(3,2),(0,float('inf'))):
            with self.subTest(minimum=minimum,maximum=maximum),self.assertRaises(ValueError):
                available(w,actors,proposal(w,'workshop',[{'kind':'CURRENT_SITE_RESOURCE','resource':'stock','minimum':minimum,'maximum':maximum}]))
        self.assertEqual(available(w,actors,proposal(w,'workshop',[{'kind':'CURRENT_ROUTE_EDGE','route_ref':'not-authored','destination_ref':'home','mode':'ACTOR'}]))['status'],'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
