"""Released guardian effort has an actual, private, inspectable institutional carrier."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY,care_time_notice_ref,guardian_care_release_history
from test_h42_m2_dependent_care import fixture,do,offer,semantic,registered

class CareTimeStatement(unittest.TestCase):
    def test_release_history_and_private_inquiry(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'w');r=ConstitutiveRuntime(db,semantic=semantic({}))
            try:
                w,p=fixture();program=w['dependent_care_programs']['nursery'];ref=care_time_notice_ref(program);program.update(duration=20,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}],'statement_notice_ref':ref})
                w['public_notices']=[{'id':ref,'location':'workshop','public':True,'origin_rule_ref':program['id'],'public_text':'Own care time statements.','public_terms':['care_time_inquiry']}]
                for a in p:
                    if a['id']=='neighbor':a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
                r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o);self.assertEqual(do(r,'mother','INSPECT',obj=ref)['status'],'BLOCKED')
                m=registered(r,'QUALIFIED_REPRODUCTIVE_CARE','mother','workshop','nadia');n=registered(r,'QUALIFIED_REPRODUCTIVE_CARE','neighbor','workshop','nadia');r.background(4,[m,n]);w=r.ledger.world()[1];self.assertEqual(len(guardian_care_release_history(w)),1);self.assertFalse(any('own_care_time_statement' in c for c in w['cues']))
                for field in ('modeled_labor_hours','simultaneous_reserve_claim_ref'):
                    bad=deepcopy(w);next(c for c in bad['reproductive_labor_periods'] if c['giver']=='neighbor')[field]=0
                    with self.assertRaisesRegex(ValueError,'ACTUAL_LABOR_DIVERGENCE'):guardian_care_release_history(bad)
                bad=deepcopy(w);bad['historical_time_allocations'][-1]['supplemental_guardian_care_releases']=[]
                with self.assertRaisesRegex(ValueError,'RELEASE_HISTORY_DIVERGENCE'):guardian_care_release_history(bad)
                self.assertEqual(do(r,'neighbor','INSPECT',obj=ref)['status'],'BLOCKED');self.assertEqual(do(r,'mother','INSPECT',obj=ref)['status'],'PERFORMED');w=r.ledger.world()[1];a=r.ledger.actor('mother')[1]
                rows=[c for c in actor_access(a,w).cues if 'own_care_time_statement' in c];self.assertEqual(len(rows),1);q=rows[0]['own_care_time_statement'];self.assertEqual((q['reserved_guardian_hours'],q['released_guardian_hours_not_reallocated'],q['remaining_guardian_hours']),('4.00000','4.00000','0.00000'));self.assertNotIn('neighbor',str(q));self.assertNotIn('4.00000',str(w['public_history']));self.assertFalse(any('own_care_time_statement' in c for c in actor_access(r.ledger.actor('neighbor')[1],w).cues));self.assertTrue(r.verify()['valid']);snap=r.ledger.world()
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=semantic({}))
            try:self.assertEqual(r.ledger.world(),snap);self.assertEqual(len(guardian_care_release_history(r.ledger.world()[1])),1)
            finally:r.close()
