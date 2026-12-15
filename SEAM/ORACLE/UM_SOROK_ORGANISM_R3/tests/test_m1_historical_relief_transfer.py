"""Receipt-level tests for the shared R19 historical relief reader.

Synthetic finite world records, not an executed whole-life demonstration.
The native wage provenance reader is exercised for actual micro wage claims.
"""
import unittest
from copy import deepcopy
from um_sorok_organism.types import stable_id
from um_sorok_organism.labor_dependency import qualified_elected_relief_transfer

CHOSEN='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
REGIME='work-regime'
POOL=stable_id('independent_worker_relief_pool',{'regime':REGIME})


def transfer_ref(payer,recipient,clock,kind,amount):
    return stable_id('sourcefree_labor_account_transfer',{'payer':payer,'receiver':recipient,
        'clock':clock,'amount':amount,'kind':kind})


def fixture():
    w={'clock':10,'institutions':{'employer':{}},'accounts':{POOL:0},
       'work_regimes':{'shop':{'id':REGIME,'site':'shop','controller':'employer',
           'eligible_workers':['worker','donor'],'authorized_delegates':['delegate'],
           'relief_pool_ref':POOL,'enforcement_service_ref':'service','suspensions':[]}},
       'public_history':[],'material_claims':[]}
    def payment(payer,recipient,clock,kind,amount,actor,action,outcome,sign,policy=None,target=None):
        ref=transfer_ref(payer,recipient,clock,kind,amount)
        w['material_claims'].append({'payer':payer,'recipient':recipient,'clock':clock,'kind':kind,
             'amount':amount,'source_ref':REGIME,'actor_selection_source':CHOSEN})
        w['public_history'].append({'actor':actor,'action':action,'status':'PERFORMED','clock':clock,
             'outcome':outcome,'target':target,'primary_occurrence_cue_ref':sign,
             'institutional_policy_ref':policy or ref})
        return ref
    # Actual paid claims at their native prior-beat timestamps.
    w['material_claims'].append({'worker':'donor','site':'shop','controller':'employer','clock':1,'wage':.25})
    payment('donor',POOL,3,'ACTUAL_WAGE_FUNDED_RELIEF',.25,'donor','CONTRIBUTE_WAGE_RELIEF',
            'WORKER_RELIEF_POOL_MATERIALLY_FUNDED','fund-1')
    def sanction(clock):
        ref=stable_id('work_suspension',{'worker':'worker','regime':REGIME,'clock':clock})
        service=payment('employer','service',clock,'FINANCED_EMPLOYER_LABOR_SANCTION',1.,'delegate',
                        'SUSPEND_WAGE_WORK','SANCTION','sanction-'+str(clock),ref,'worker')
        w['work_regimes']['shop']['suspensions'].append({'id':ref,'worker':'worker','delegate':'delegate',
           'controller':'employer','clock':clock,'start_clock':clock,'through_clock':clock+3,
           'service_payment_ref':service,'actor_selection_source':CHOSEN})
    sanction(4)
    payment(POOL,'worker',5,'TEMPORARY_WORKER_RELIEF_DRAW',.25,'worker','DRAW_WAGE_RELIEF',
            'REAL_WAGE_RELIEF_TRANSFERRED','draw-1')
    w['material_claims'].append({'worker':'donor','site':'shop','controller':'employer','clock':5,'wage':.25})
    payment('donor',POOL,7,'ACTUAL_WAGE_FUNDED_RELIEF',.25,'donor','CONTRIBUTE_WAGE_RELIEF',
            'WORKER_RELIEF_POOL_MATERIALLY_FUNDED','fund-2')
    sanction(8)
    payment(POOL,'worker',9,'TEMPORARY_WORKER_RELIEF_DRAW',.25,'worker','DRAW_WAGE_RELIEF',
            'REAL_WAGE_RELIEF_TRANSFERRED','draw-2')
    return w


class HistoricalReliefTransfer(unittest.TestCase):
    def read(self,w,clock=9,sign='draw-2'):
        return qualified_elected_relief_transfer(w,'worker','shop',clock,sign)

    def test_exact_independent_later_transfer_and_prefix(self):
        w=fixture();before=deepcopy(w)
        first=self.read(w,5,'draw-1');second=self.read(w)
        self.assertIsNotNone(first);self.assertIsNotNone(second)
        self.assertEqual(len(first['historically_settled_pool_prefix_refs']),2)
        self.assertEqual(len(second['historically_settled_pool_prefix_refs']),4)
        self.assertEqual(first['historically_settled_pool_prefix_refs'],second['historically_settled_pool_prefix_refs'][:2])
        self.assertNotEqual(first['financed_suspension_refs'],second['financed_suspension_refs'])
        self.assertEqual(w,before)
        # Present money is not historical funding or entitlement.
        w['accounts'][POOL]=100.
        self.assertEqual(self.read(w),second)

    def test_later_constituent_cuts_preserve_original(self):
        for kind,clock in (('FINANCED_EMPLOYER_LABOR_SANCTION',8),
                           ('ACTUAL_WAGE_FUNDED_RELIEF',7),('TEMPORARY_WORKER_RELIEF_DRAW',9)):
            with self.subTest(kind=kind):
                w=fixture();first=self.read(w,5,'draw-1')
                w['material_claims']=[q for q in w['material_claims']
                    if not(q.get('kind')==kind and q['clock']==clock)]
                self.assertIsNone(self.read(w));self.assertEqual(self.read(w,5,'draw-1'),first)
        for field,clock in (('public_history',7),('public_history',8),('public_history',9)):
            w=fixture();first=self.read(w,5,'draw-1')
            w[field]=[q for q in w[field] if q['clock']!=clock]
            self.assertIsNone(self.read(w));self.assertEqual(self.read(w,5,'draw-1'),first)

    def test_no_future_or_unearned_wage_funding(self):
        w=fixture();w['material_claims']=[q for q in w['material_claims']
            if not(q.get('worker')=='donor' and q['clock']==5)]
        self.assertIsNone(self.read(w))
        self.assertIsNotNone(self.read(w,5,'draw-1'))
        w['material_claims'].append({'worker':'donor','site':'shop','controller':'employer','clock':9,'wage':100.})
        self.assertIsNone(self.read(w))
        w['accounts'][POOL]=100.;self.assertIsNone(self.read(w))

    def test_exact_draw_and_duplicate_receipts(self):
        for field,value in (('amount',0.),('source_ref','other'),('payer','other'),
                            ('actor_selection_source','EXTERNALLY_REQUESTED')):
            w=fixture();q=next(q for q in w['material_claims'] if q.get('kind')=='TEMPORARY_WORKER_RELIEF_DRAW' and q['clock']==9)
            q[field]=value;self.assertIsNone(self.read(w))
        w=fixture();q=next(q for q in w['material_claims'] if q.get('kind')=='ACTUAL_WAGE_FUNDED_RELIEF' and q['clock']==7)
        w['material_claims'].append(deepcopy(q));self.assertIsNone(self.read(w))
        w=fixture();w['public_history'].append(deepcopy(w['public_history'][-1]));self.assertIsNone(self.read(w))
        w=fixture();self.assertIsNone(self.read(w,9,'draw-1'));self.assertIsNone(self.read(w,9,None))


if __name__=='__main__':unittest.main()
