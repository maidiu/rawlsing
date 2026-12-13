"""H237–239: actual standing authorization, independent shared cash allocation,
and subsequent use of one purse. Neither automatic payment nor failed funding
is a newly lived personal act or inferred household assent.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h40_m2_household_reproduction import household_world
from test_h37_m2_food_production_household import semantic
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.household_reproduction import (_history,actual_household_standing_settlement,
    personally_lived_household_activity,settle_household_boundary,STANDING_ALLOCATION_FIELDS)
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice
from um_sorok_organism.types import stable_id

def proposal(w,site,requirements):
    return {'offer_id':'particular-context','at_world_clock':w['clock'],'location':site,
        'kind':'ordinary_contact','tags':['ordinary'],'description':'A sign from nearby.',
        'required_actor_locations':{},'required_context':requirements}

class StandingHouseholdAllocation(unittest.TestCase):
    def test_simultaneous_actual_partial_allocation_and_distinct_purse_use(self):
        for opening in (.3,0.):
            with self.subTest(opening=opening),TemporaryDirectory() as d:
                db=Path(d)/'life';svc=semantic({})
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    w,people=household_world();w['accounts'].update(mother=opening,**{'second-purse':0.})
                    c=w['household_reproduction_charters']['household'];c['standing_interval']=4
                    w['sites']['hall'].update(shared_household_food=True,provisioning_rule='PROPORTIONAL_DECLARED_CLAIMS_R1',access='public')
                    second=deepcopy(c);second.update(id='second',source_ref='second-household',site='hall',
                        purse='second-purse',standing_interval=2)
                    w['household_reproduction_charters']['second']=second
                    w['sites']['workshop'].update(food=2,food_price=.15)
                    r.ledger.initialize(w,people);total=sum(r.ledger.world()[1]['accounts'].values())
                    def step(op,obj=None):
                        return r.step('mother',requested_action=op,object_ref=obj)
                    self.assertEqual(step('PLEDGE_HOUSEHOLD_CASH','household')['status'],'PERFORMED')
                    self.assertEqual(step('MOVE','hall')['status'],'PERFORMED')
                    self.assertEqual(step('PLEDGE_HOUSEHOLD_CASH','second')['status'],'PERFORMED')
                    r.background(2);w=r.ledger.world()[1];self.assertEqual(w['clock'],5)
                    rows=[q for q in w['household_support_history'] if q['kind']=='STANDING_CASH_SETTLEMENT']
                    self.assertEqual(len(rows),2)
                    self.assertEqual(len({q['standing_allocation_ref'] for q in rows}),1)
                    self.assertEqual({q['standing_claim_count'] for q in rows},{2})
                    self.assertEqual([q['cash_paid'] for q in rows],[opening/2]*2)
                    self.assertEqual([q['cash_unfunded'] for q in rows],[.25-opening/2]*2)
                    self.assertEqual(len(w['public_history']),3)
                    self.assertEqual(w['accounts']['mother'],0.)
                    self.assertEqual(w['accounts']['household-purse'],opening/2)
                    self.assertEqual(w['accounts']['second-purse'],opening/2)
                    own=personally_lived_household_activity(w,r.ledger.actor('mother')[1],'household')
                    self.assertEqual([q['operation'] for q in own],['PLEDGE_HOUSEHOLD_CASH'])
                    row=next(q for q in rows if q['household']=='household')
                    basis=actual_household_standing_settlement(w,'household',row['id'])
                    self.assertEqual(basis['cash_paid'],opening/2)
                    self.assertEqual(basis['cash_requested'],.25)
                    self.assertIsNone(actual_household_standing_settlement(w,'second',row['id']))
                    q={'kind':'RECENT_HOUSEHOLD_STANDING_SETTLEMENT','household_ref':'household',
                        'settlement_ref':row['id'],'max_age':2,'minimum':.15,'maximum':.15}
                    def verdict(q,site='home'):
                        w=r.ledger.world()[1]
                        return qualify_contingent_world_notice(w,r.ledger.actors(),proposal(w,site,[q]))
                    good='ELIGIBLE_SOURCEFREE_NOTICE_ONLY';bad='INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED'
                    self.assertEqual(verdict(q)['status'],good if opening else bad)
                    self.assertEqual(verdict(q,'hall')['status'],bad)
                    trial=deepcopy(w);self.assertEqual(settle_household_boundary(trial),[])
                    self.assertEqual(trial,w)
                    for flaw in ('omit','paid','mixed','opening'):
                        altered=deepcopy(w);a=next(q for q in altered['household_support_history'] if q['id']==row['id'])
                        if flaw=='omit':altered['household_support_history'].remove(a)
                        else:
                            if flaw=='paid':a.update(cash_paid=.05,cash_unfunded=.2)
                            elif flaw=='mixed':
                                for k in STANDING_ALLOCATION_FIELDS:a.pop(k)
                            else:a['standing_payer_opening']=.5
                            a['id']=stable_id('household_support',{k:v for k,v in a.items() if k!='id'})
                        with self.assertRaises(ValueError):_history(altered)
                    # Legacy evidence is not silently promoted to the new
                    # allocation grade even though old rows remain readable.
                    legacy=deepcopy(w)
                    for a in legacy['household_support_history']:
                        if a['kind']=='STANDING_CASH_SETTLEMENT':
                            for k in STANDING_ALLOCATION_FIELDS:a.pop(k)
                            a['id']=stable_id('household_support',{k:v for k,v in a.items() if k!='id'})
                    _history(legacy)
                    old=next(q for q in legacy['household_support_history']
                             if q['kind']=='STANDING_CASH_SETTLEMENT' and q['household']=='household')
                    self.assertIsNone(actual_household_standing_settlement(legacy,'household',old['id']))
                    self.assertEqual(step('MOVE','home')['status'],'PERFORMED')
                    self.assertEqual(step('MOVE','workshop')['status'],'PERFORMED')
                    self.assertEqual(step('BUY_HOUSEHOLD_FOOD','household')['status'],'PERFORMED' if opening else 'BLOCKED')
                    w=r.ledger.world()[1];self.assertEqual(w['accounts']['household-purse'],0.)
                    self.assertEqual(w['accounts']['second-purse'],opening/2)
                    self.assertEqual(actual_household_standing_settlement(w,'household',row['id']),basis)
                    self.assertEqual(verdict(q)['status'],bad)
                    self.assertAlmostEqual(sum(w['accounts'].values()),total)
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
