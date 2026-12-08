"""Own compensation inquiry after actual detailed and compressed care."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.care_compensation import POLICY,statement_notice_ref
from test_h42_m2_dependent_care import fixture,do,offer,semantic,registered

class OwnCareStatement(unittest.TestCase):
    def test_own_inspection_and_aggregate_statement(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,p=fixture();program=w['dependent_care_programs']['nursery'];ref=statement_notice_ref(program)
                program.update(duration=20,care_compensation={'policy':POLICY,'payer':'workshop_steward','per_act':.5,'per_supported_hour':.25,'statement_notice_ref':ref});w['accounts']['workshop_steward']=.625
                w['public_notices']=[{'id':ref,'location':'workshop','public':True,'effective_from':0,'origin_rule_ref':program['id'],'public_text':'Own care compensation statements.','public_terms':['care_compensation_inquiry']}]
                r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)
                self.assertEqual(do(r,'neighbor','INSPECT',obj=ref)['status'],'BLOCKED');self.assertEqual(do(r,'neighbor','CARE','nadia')['status'],'PERFORMED')
                row=registered(r,'QUALIFIED_REPRODUCTIVE_CARE','neighbor','workshop','nadia');r.background(2,[row]);w=r.ledger.world()[1]
                self.assertFalse(any('own_care_compensation_statement' in c for c in w['cues']))
                self.assertEqual(do(r,'father','INSPECT',obj=ref)['status'],'BLOCKED');self.assertEqual(do(r,'neighbor','INSPECT',obj=ref)['status'],'PERFORMED');w=r.ledger.world()[1]
                n=r.ledger.actor('neighbor')[1];cues=actor_access(n,w).cues;rows=[c for c in cues if 'own_care_compensation_statement' in c];self.assertEqual(len(rows),1);q=rows[0]['own_care_compensation_statement'];self.assertEqual((q['due'],q['paid'],q['unfunded']),('1.00000','0.62500','0.37500'));self.assertNotIn('payer_opening',str(q))
                self.assertFalse(any('own_care_compensation_statement' in c for c in actor_access(r.ledger.actor('father')[1],w).cues));self.assertNotIn('0.62500',str(w['public_history']))
                bad=deepcopy(w);next(c for c in bad['cues'] if c['id']==rows[0]['id'])['own_care_compensation_statement']['paid']='99.00000';self.assertFalse(any('own_care_compensation_statement' in c for c in actor_access(n,bad).cues))
                bad=deepcopy(w);bad['public_history']=[e for e in bad['public_history'] if e.get('primary_occurrence_cue_ref')!=rows[0]['id']];self.assertFalse(any('own_care_compensation_statement' in c for c in actor_access(n,bad).cues))
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
