"""Independent institutional endings change actual opportunities, not biographies by fiat."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.institutional_lifecycle import POLICY,history,phase_at,settle_boundary
from um_sorok_organism.material_provisioning import institutional_supply_contracts
from test_h47_m2_bodily_livelihood import exposed_household
from test_h37_m2_food_production_household import semantic,wage_source
from test_h38_m2_institutional_supply import contract,HALL,WORK,MARKET


def lifecycle_world():
    w,people=exposed_household(protection=40)
    w['sites']['market']={'food':0,'stock':0,'access':'public','controller':'market_board'}
    w['institutions']['market_board']={'controls':'market','wage':.25,'claims_output':True};w['accounts']['market_board']=100.
    w['sites']['hall']['stock']=20.
    w['institutional_supply_contracts']=[contract('work-input',HALL,WORK,first=2,last=12,interval=2,units=2),contract('market-input',HALL,MARKET,first=2,last=12,interval=2,units=1)]
    w['institutional_lifecycle_charters']={'workshop':{'id':'workplace-life','policy':POLICY,'source_ref':'authored-workplace-history','controller':'workshop_steward',
        'operations':['WORK','BUY_FOOD','MAKE_OBJECT','BUY_HOUSEHOLD_FOOD','CARE','FEED'],'restrict_entry':True,'restrict_supply':True,
        'transitions':[{'id':'suspension','clock':2,'state':'SUSPENDED','notice':{'location':'home','public_text':'The workshop is temporarily closed.','visible_days':5}},
                       {'id':'resumption','clock':6,'state':'OPERATING','notice':{'location':'home','public_text':'The workshop has reopened.','visible_days':3}},
                       {'id':'cessation','clock':10,'state':'ENDED','notice':{'location':'home','public_text':'The workshop has ceased operating.','visible_days':10}}]}}
    return w,people

class InstitutionalLifecycle(unittest.TestCase):
    def test_aggregate_labor_supply_and_public_history_across_actual_lifecycle(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=semantic({}))
            try:
                w,people=lifecycle_world();r.ledger.initialize(w,people);p=wage_source(r,'father',0,20,4);opening_cash=sum(w['accounts'].values())
                prior=r.ledger.world()[1]
                with self.assertRaisesRegex(ValueError,'HISTORICAL_TIME_SPLIT_AT_INSTITUTIONAL_LIFECYCLE'):r.background(3,[p])
                self.assertEqual(r.ledger.world()[1],prior)
                out=r.continue_mixed_history(12,cadence_origin=0,ordinary_span=30,detail_beats=1,period_processes=[p]);self.assertEqual(out['status'],'MODELED_HISTORY_CUT_REACHED')
                w=r.ledger.world()[1];self.assertEqual([x['clock'] for x in history(w)],[2,6,10]);self.assertEqual(phase_at(w,'workshop')['phase'],'ENDED')
                self.assertEqual([(x['start_clock'],x['end_clock']) for x in w['wage_labor_periods']],[(0,2),(6,8),(8,10)])
                rows=[x for x in w['institutional_supply_history'] if x['contract_ref']=='work-input'];self.assertEqual([x['delivered_units'] for x in rows],[0.,0.,2.,2.,0.,0.])
                self.assertEqual([x.get('lifecycle_withheld_units',0) for x in rows],[2.,2.,0,0,2.,2.]);self.assertEqual([x['cash_shortfall_units'] for x in rows],[0.]*6)
                self.assertEqual([x['delivered_units'] for x in w['institutional_supply_history'] if x['contract_ref']=='market-input'],[1.]*6)
                self.assertEqual(w['positions']['father'],'workshop');self.assertEqual(w['positions']['nadia'],'home');self.assertEqual(len(w['public_history']),0)
                self.assertEqual(len([x for x in w['public_notices'] if 'lifecycle_transition_ref' in x]),3)
                self.assertEqual(r.ledger.actor('father')[1].get('notice_exposures',[]),[]);self.assertAlmostEqual(sum(w['accounts'].values()),opening_cash)
                self.assertEqual(settle_boundary(deepcopy(w)),[]);self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                for defect in ('transition','notice','policy','supply'):
                    bad=deepcopy(w)
                    if defect=='transition':bad['institutional_lifecycle_history'].pop(0)
                    elif defect=='notice':bad['public_notices'].pop(0)
                    elif defect=='policy':bad['institutional_lifecycle_charters']['workshop']['restrict_entry']=False
                    else:bad['institutional_supply_history'][0 if bad['institutional_supply_history'][0]['contract_ref']=='work-input' else 1]['lifecycle_transition_refs']=['fabricated']
                    with self.assertRaises(ValueError):(institutional_supply_contracts(bad) if defect=='supply' else history(bad))
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=semantic({}));self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);r.close()
    def test_micro_boundary_egress_and_actual_notice_inspection(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=semantic({}))
            try:
                w,people=lifecycle_world();r.ledger.initialize(w,people)
                self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['clock'],2);self.assertEqual(phase_at(w,'workshop')['phase'],'SUSPENDED');self.assertEqual(len(history(w)),1)
                # Existing bodily rest and egress remain lawful; no forced eviction.
                self.assertEqual(r.step('father',requested_action='REST')['status'],'PERFORMED')
                self.assertEqual(r.step('father',requested_action='WORK')['status'],'BLOCKED')
                self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                w=r.ledger.world()[1];notice=next(x for x in w['public_notices'] if 'lifecycle_transition_ref' in x)
                self.assertEqual(r.ledger.actor('father')[1].get('notice_exposures',[]),[])
                self.assertEqual(r.step('father',requested_action='INSPECT',object_ref=notice['id'])['status'],'PERFORMED')
                self.assertEqual(phase_at(r.ledger.world()[1],'workshop')['phase'],'OPERATING')
                self.assertEqual(r.ledger.actor('father')[1]['notice_exposures'][-1]['public_notice_ref'],notice['id'])
                self.assertEqual(r.step('father',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                r.step('father',requested_action='REST');r.step('father',requested_action='WAIT')
                self.assertEqual(phase_at(r.ledger.world()[1],'workshop')['phase'],'ENDED')
                self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                self.assertEqual(r.step('father',requested_action='MOVE',object_ref='workshop')['status'],'BLOCKED');self.assertTrue(r.verify()['valid'])
            finally:r.close()
if __name__=='__main__':unittest.main()
