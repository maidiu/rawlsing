"""One material life with finite workplace protection and bodily support.
Provisional fictional body/economic coefficients, not medical calibration.
"""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.bodily_vulnerability import EXPOSURE_POLICY,SUPPORT_POLICY,history,_record_id
from test_h37_m2_food_production_household import household,semantic,wage_source
from test_h38_m2_institutional_supply import contract,HALL,WORK


def exposed_household(protection=1,recovery=1):
    w,people=household(inputs=40,initial_food=8)
    s=w['sites']['workshop'];s.update(protective_stock=protection,recovery_stock=recovery)
    s['occupational_exposure']={'id':'work-exposure','source_ref':'authored-material-exposure','policy':EXPOSURE_POLICY,
        'controller':'workshop_steward','opening_stock':protection,'first_clock':0,'through_clock':30,
        'settlement_interval':2,'units_per_beat':1.,'units_per_hour':.5,'illness_per_unprotected_unit':.5}
    s['bodily_support']={'id':'recovery-resource','source_ref':'authored-finite-support','policy':SUPPORT_POLICY,
        'controller':'workshop_steward','opening_stock':recovery,'unit_price':.25,'illness_relief_per_use':.6}
    w['accounts']['workshop_steward']=100.;w['sites']['hall']['controller']='hall_board'
    w['accounts']['hall_board']=0.;w['sites']['hall']['protective_stock']=4.
    w['sites']['hall']['recovery_stock']=2.
    return w,people

class BodilyLivelihood(unittest.TestCase):
    def test_work_wage_food_and_bodily_support_are_not_substitutable(self):
        for recovery in (0,1):
            with self.subTest(recovery=recovery),tempfile.TemporaryDirectory() as d:
                db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=semantic({}))
                try:
                    w,people=exposed_household(recovery=recovery);r.ledger.initialize(w,people);opening_cash=sum(w['accounts'].values())
                    self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                    self.assertEqual(r.ledger.actor('father')[1]['body']['illness'],0.)
                    self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                    self.assertEqual(r.ledger.actor('father')[1]['body']['illness'],.5)
                    self.assertEqual(r.step('father',requested_action='REST')['status'],'PERFORMED')
                    self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                    self.assertEqual(r.ledger.actor('father')[1]['body']['illness'],1.)
                    self.assertEqual(r.ledger.world()[1]['accounts']['father'],.75)
                    with self.assertRaisesRegex(ValueError,'ACTOR_ACTION_BODILY_INELIGIBLE:ILLNESS_LIMIT'):
                        r.step('father',requested_action='WORK')
                    self.assertEqual(r.step('father',requested_action='USE_BODILY_SUPPORT',object_ref='recovery-resource')['status'],'PERFORMED' if recovery else 'BLOCKED')
                    a=r.ledger.actor('father')[1];self.assertEqual(a['body']['illness'],.4 if recovery else 1.)
                    self.assertEqual(r.step('father',requested_action='REST')['status'],'PERFORMED')
                    if recovery:self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                    else:
                        with self.assertRaisesRegex(ValueError,'ACTOR_ACTION_BODILY_INELIGIBLE:ILLNESS_LIMIT'):
                            r.step('father',requested_action='WORK')
                    w=r.ledger.world()[1];self.assertEqual(w['accounts']['father'],.75);self.assertAlmostEqual(sum(w['accounts'].values()),opening_cash)
                    self.assertEqual(w['sites']['workshop']['recovery_stock'],0.)
                    self.assertEqual(len(w['bodily_material_history']),5 if recovery else 3)
                    history(w);self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                    # Removing even a zero-cost protected receipt cannot silently
                    # turn a previous actual hazardous work act into an omission.
                    bad=deepcopy(w);bad['bodily_material_history'].pop(0)
                    with self.assertRaises(ValueError):history(bad)
                    bad=deepcopy(w);row=bad['bodily_material_history'][1];row['opening_protection']=2.;row['id']=_record_id({k:v for k,v in row.items() if k!='id'})
                    with self.assertRaises(ValueError):history(bad)
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=semantic({}));self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);r.close()
    def test_aggregate_competing_exposure_and_actual_delivery_boundary(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=semantic({}))
            try:
                w,people=exposed_household(protection=2);w['institutional_supply_contracts']=[contract('protection-delivery',HALL,WORK,units=2,first=2,last=4,interval=2,commodity='protective_stock')]
                r.ledger.initialize(w,people)
                p=[wage_source(r,aid,0,8,2) for aid in ('father','neighbor')]
                prior=r.ledger.world()[1]
                with self.assertRaisesRegex(ValueError,'SPLIT_AT_OCCUPATIONAL_EXPOSURE'):r.background(3,p)
                self.assertEqual(r.ledger.world()[1],prior)
                r.background(2,p);w=r.ledger.world()[1];rows=w['bodily_material_history'];self.assertEqual(len(rows),2)
                self.assertEqual([x['consumed_units'] for x in rows],[1.,1.]);self.assertEqual([x['illness_after'] for x in rows],[.5,.5]);self.assertEqual(w['sites']['workshop']['protective_stock'],2.)
                self.assertEqual(w['accounts']['father'],.125);self.assertEqual(w['accounts']['neighbor'],.125)
                self.assertEqual(len(w['public_history']),0)
                r.background(2,p);w=r.ledger.world()[1];self.assertEqual([r.ledger.actor(a)[1]['body']['illness'] for a in ('father','neighbor')],[1.,1.])
                self.assertEqual(w['sites']['workshop']['protective_stock'],2.)
                r.background(2,p);w=r.ledger.world()[1];self.assertEqual(len(w['wage_labor_periods']),4);self.assertEqual(len(w['bodily_material_history']),4)
                self.assertEqual({x['actor'] for x in w['historical_periods'][-1]['bodily_withheld_processes']},{'father','neighbor'})
                self.assertEqual(w['sites']['workshop']['protective_stock'],2.)
                self.assertEqual(r.ledger.actor('nadia')[1]['age_days'],6)
                self.assertEqual(len(w['public_history']),0);history(w);self.assertTrue(r.verify()['valid'])
            finally:r.close()
if __name__=='__main__':unittest.main()
