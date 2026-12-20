"""Renewal requires separately actual offer and acceptance, not persistent consent."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.dependent_care import active_grant,history,received_care_offer_alternatives
from um_sorok_organism.care_compensation import POLICY
from um_sorok_organism.constitution import actor_access
from test_h42_m2_dependent_care import fixture,offer,do,semantic

class RenewedDependentCare(unittest.TestCase):
    def test_actual_renewal_or_decline_preserves_past(self):
        with tempfile.TemporaryDirectory() as d:
            for decision in ('ACCEPT_DEPENDENT_CARE','DECLINE_DEPENDENT_CARE','END_FIRST'):
                r=ConstitutiveRuntime(str(Path(d)/decision),semantic=semantic({}))
                try:
                    w,p=fixture();w['dependent_care_programs']['nursery'].update(duration=8,renewal_window=4,care_compensation={'policy':POLICY,'payer':'workshop_steward','per_act':.25});r.ledger.initialize(w,p)
                    do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o);g=active_grant(r.ledger.world()[1],'neighbor','nadia');old=deepcopy(g);do(r,'neighbor','CARE','nadia');r.background(g['end_clock']-3-r.ledger.world()[1]['clock'],[])
                    _,o=offer(r);w=r.ledger.world()[1];self.assertEqual(w['dependent_care_history'][-1]['renews_grant_ref'],g['id']);self.assertEqual(active_grant(w,'neighbor','nadia'),g)
                    n=r.ledger.actor('neighbor')[1];rows=received_care_offer_alternatives(w,n,actor_access(n,w),'ACCEPT_DEPENDENT_CARE');self.assertEqual(rows[0]['care_offer_terms']['renews_grant_ref'],g['id']);self.assertEqual(rows[0]['care_offer_terms']['renewal_previous_end'],g['end_clock'])
                    if decision=='END_FIRST':
                        self.assertEqual(do(r,'neighbor','END_DEPENDENT_CARE',obj=g['id'])['status'],'PERFORMED');self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'BLOCKED')
                    else:self.assertEqual(do(r,'neighbor',decision,'mother',o)['status'],'PERFORMED')
                    w=r.ledger.world()[1];ps,os,gs,closed,ends=history(w);self.assertEqual(gs[g['id']],old);self.assertEqual(active_grant(w,'neighbor','nadia',g['clock']),old)
                    if decision=='ACCEPT_DEPENDENT_CARE':
                        successor=active_grant(w,'neighbor','nadia');self.assertNotEqual(successor['id'],g['id']);self.assertEqual(ends[g['id']],successor['clock']);self.assertGreater(successor['end_clock'],g['end_clock']);self.assertEqual(active_grant(w,'neighbor','nadia',successor['clock']-1),old)
                        self.assertEqual(do(r,'neighbor','CARE','nadia')['status'],'PERFORMED');w=r.ledger.world()[1];self.assertEqual([x['care_compensation']['grant_ref'] for x in w['social_reproductive_labor']],[g['id'],successor['id']]);bad=deepcopy(w);next(e for e in bad['public_history'] if e.get('clock')==successor['clock']).pop('dependent_care_renewal_ref')
                        with self.assertRaisesRegex(ValueError,'RENEWAL_OCCURRENCE_DIVERGENCE'):history(bad)
                    elif decision=='DECLINE_DEPENDENT_CARE':self.assertEqual(active_grant(w,'neighbor','nadia'),old);self.assertNotIn(g['id'],ends)
                    else:self.assertIsNone(active_grant(w,'neighbor','nadia'))
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
