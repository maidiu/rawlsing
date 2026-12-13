"""Actual carrier expenditure changes later independent life, not actor motives."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.ordinary_mobility import route_available,route_fare_plan,feasible_dependent_transport
from test_h39_m2_dependent_mobility import mobility_world
from test_h37_m2_food_production_household import semantic
from test_h157_material_cultural_availability import world as object_world
from um_sorok_organism.types import adult
from tests.test_h130_ordinary_cultural_series import model
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService


def price_route(w,edge,amount):
    edge['modes']=[m for m in edge['modes'] if m!='HUMAN']
    edge['fare']={'source_ref':'fictional-carrier-fare-'+edge['id'],'provider':'transport_board','amount':amount}
    return edge


def travel_world():
    w,people=mobility_world()
    w['institutions']['transport_board']={'kind':'DECLARED_TRANSPORT_SERVICE'}
    w['accounts']['transport_board']=0.
    edges=w['ordinary_route_network']['edges']
    outbound=edges[0];price_route(w,outbound,.5)
    old=edges[1];old['last_clock']=5;price_route(w,old,.5)
    later=deepcopy(old);later['id']='return-after-price-change';later['first_clock']=6;later['last_clock']=1000
    price_route(w,later,.25);edges.append(later)
    return w,people


class PaidOrdinaryMobility(unittest.TestCase):
    def test_actual_travel_purchase_other_activity_and_affordable_later_return(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=semantic({}))
            try:
                w,people=travel_world();cash=sum(w['accounts'].values())
                r.ledger.initialize(w,people)
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['accounts']['mother'],.5)
                self.assertEqual(w['accounts']['transport_board'],.5)
                self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                self.assertEqual(r.step('mother',requested_action='BUY_FOOD')['status'],'PERFORMED')
                self.assertEqual(r.step('neighbor',requested_action='SING')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['clock'],4);self.assertEqual(w['accounts']['mother'],.25)
                self.assertEqual(w['accounts']['father'],.25)
                self.assertIsNone(feasible_dependent_transport(w,r.ledger.actors(),'workshop','mother','nadia','home'))
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='home')['status'],'BLOCKED')
                w=r.ledger.world()[1];self.assertEqual(w['positions']['mother'],'workshop');self.assertEqual(w['positions']['nadia'],'workshop')
                self.assertEqual(len(w['ordinary_mobility_history']),1);self.assertEqual(w['accounts']['transport_board'],.5)
                self.assertEqual(r.step('mother',requested_action='REST')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['clock'],6)
                self.assertIsNotNone(feasible_dependent_transport(w,r.ledger.actors(),'workshop','mother','nadia','home'))
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='home')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(w['accounts']['mother'],0.);self.assertEqual(w['accounts']['transport_board'],.75)
                self.assertEqual(w['positions']['nadia'],'home');self.assertEqual(w['positions']['father'],'workshop')
                self.assertEqual([q['fare_settlement']['amount'] for q in w['ordinary_mobility_history']],[.5,.25])
                self.assertEqual([q['settlement']['amount'] for q in w['material_claims'] if q.get('kind')=='TRANSPORT_FARE'],[.5,.25])
                self.assertFalse(any(q['actor']=='nadia' and q['action']=='MOVE' for q in w['public_history']))
                self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                for mutation in ('removed_claim','changed_fare','changed_receipt','forged_claim'):
                    bad=deepcopy(w)
                    if mutation=='removed_claim':bad['material_claims']=[q for q in bad['material_claims'] if q.get('kind')!='TRANSPORT_FARE']
                    elif mutation=='changed_fare':bad['ordinary_route_network']['edges'][0]['fare']['amount']=.25
                    elif mutation=='changed_receipt':bad['ordinary_mobility_history'][0]['fare_settlement']['payer_after']=.9
                    else:bad['material_claims'].append(deepcopy(next(q for q in bad['material_claims'] if q.get('kind')=='TRANSPORT_FARE')))
                    with self.assertRaises(ValueError):route_available(bad,'home','workshop','ACTOR')
                self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=semantic({}))
            try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_independent_earned_means_and_adult_crossing(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=semantic({}))
            try:
                w,people=travel_world();r.ledger.initialize(w,people)
                self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'BLOCKED')
                w=r.ledger.world()[1];self.assertEqual(w['positions']['father'],'workshop')
                self.assertFalse(w.get('ordinary_mobility_history'));self.assertEqual(w['accounts']['transport_board'],0.)
                for _ in range(2):self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['accounts']['father'],0.);self.assertEqual(w['accounts']['transport_board'],.5)
                self.assertEqual(w['positions']['father'],'home');self.assertEqual(w['ordinary_mobility_history'][0]['mode'],'ACTOR')
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_object_carry_cannot_bypass_same_priced_carrier_route(self):
        with tempfile.TemporaryDirectory() as d:
            for enough in (False,True):
                r=ConstitutiveRuntime(str(Path(d)/str(enough)),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w=object_world();w['institutions']['transport_board']={'kind':'DECLARED_TRANSPORT_SERVICE'}
                    w['accounts'].update({'transport_board':0.,'a':.5 if enough else 0.})
                    e={'id':'carry-road','origin':'home','destination':'workshop','first_clock':0,'last_clock':100,'modes':['OBJECT','ACTOR']}
                    w['ordinary_route_network']={'policy':'SOURCEFREE_ORDINARY_ROUTE_NETWORK_R1','source_ref':'authored-road','edges':[price_route(w,e,.5)]}
                    r.ledger.initialize(w,[adult(a,a.upper()) for a in ('a','b','c')])
                    result=r.step('a',requested_action='CARRY_OBJECT',target='workshop',object_ref='tile')
                    w=r.ledger.world()[1]
                    self.assertEqual(result['status'],'PERFORMED' if enough else 'BLOCKED')
                    self.assertEqual(w['positions']['a'],'workshop' if enough else 'home')
                    self.assertEqual(w['material_objects']['tile']['location'],'workshop' if enough else 'home')
                    self.assertEqual(w['accounts']['transport_board'],.5 if enough else 0.)
                    self.assertEqual(len(w.get('ordinary_mobility_history',[])),int(enough))
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_no_human_fare_or_unknown_provider_or_unrepresentable_amount(self):
        for mutation in ('human','provider','amount','zero','source'):
            with self.subTest(mutation=mutation):
                w,_=travel_world();e=w['ordinary_route_network']['edges'][0]
                if mutation=='human':e['modes'].append('HUMAN')
                elif mutation=='provider':e['fare']['provider']='missing'
                elif mutation=='amount':e['fare']['amount']=.000001
                elif mutation=='zero':e['fare']['amount']=0.
                else:e['fare']['source_ref']=''
                with self.assertRaises(ValueError):route_available(w,'home','workshop','ACTOR')


if __name__=='__main__':unittest.main()
