"""Separate caregiver expenditure and child bodily replenishment, no inferred action."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.bodily_vulnerability import REPLENISH_POLICY,history,_record_id
from test_h42_m2_dependent_care import fixture,do,offer,semantic

class DependentBodilySupport(unittest.TestCase):
    def test_delegated_material_care_changes_child_body_not_assent(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'w');r=ConstitutiveRuntime(db,semantic=semantic({}))
            try:
                w,p=fixture();s=w['sites']['workshop'];s['recovery_stock']=2.
                s['bodily_support']={'id':'warm-recovery','source_ref':'authored-material-support','policy':REPLENISH_POLICY,'controller':'workshop_steward','opening_stock':2.,'unit_price':.25,'illness_relief_per_use':0.,'replenishment':{'rest':.4,'comfort':.4},'dependent_support':True}
                w['accounts']['neighbor']=1.;w['accounts']['father']=1.;w['accounts']['mother']=1.
                child=next(x for x in p if x['id']=='nadia');child['body'].update(rest=.1,comfort=.1)
                r.ledger.initialize(w,p);cash=sum(w['accounts'].values())
                self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor','USE_BODILY_SUPPORT','nadia','warm-recovery')['status'],'BLOCKED')
                _,o=offer(r);self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'PERFORMED')
                before=r.ledger.actor('nadia')[1]['body'];giver=r.ledger.actor('neighbor')[1]['body']
                self.assertEqual(do(r,'neighbor','USE_BODILY_SUPPORT','nadia','warm-recovery')['status'],'PERFORMED')
                w=r.ledger.world()[1];q=w['bodily_material_history'][-1];after=r.ledger.actor('nadia')[1]['body'];other=r.ledger.actor('neighbor')[1]['body']
                self.assertEqual(q['recipient'],'nadia');self.assertEqual(q['mode'],'ACTUAL_DEPENDENT_SUPPORT');self.assertTrue(q['delegation_ref']);self.assertAlmostEqual(after['rest'],min(1.,before['rest']+.4)-.006);self.assertLess(other['rest'],giver['rest']);self.assertEqual(w['accounts']['neighbor'],.75);self.assertEqual(sum(w['accounts'].values()),cash)
                self.assertFalse(any(x['actor']=='nadia' and x['action']=='USE_BODILY_SUPPORT' for x in w['public_history']))
                bad=deepcopy(w);row=bad['bodily_material_history'][-1];row['delegation_ref']=None;row['id']=_record_id({k:v for k,v in row.items() if k!='id'})
                with self.assertRaisesRegex(ValueError,'BODILY_SUPPORT_DEPENDENT_AUTHORITY_DIVERGENCE'):history(bad)
                self.assertEqual(do(r,'neighbor','END_DEPENDENT_CARE',obj=q['delegation_ref'])['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor','USE_BODILY_SUPPORT','nadia','warm-recovery')['status'],'BLOCKED')
                self.assertEqual(do(r,'mother','USE_BODILY_SUPPORT','nadia','warm-recovery')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['recovery_stock'],0.);self.assertIsNone(w['bodily_material_history'][-1]['delegation_ref']);history(w);self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=semantic({}));self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);r.close()
