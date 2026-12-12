"""Gross released care time and separately allocated activity remain distinct."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY,care_time_notice_ref
from um_sorok_organism.released_care_time import release_time_use_history
from um_sorok_organism.constitution import actor_access
from test_h42_m2_dependent_care import fixture,do,offer,semantic

class ReleasedTimeStatement(unittest.TestCase):
    def test_actual_course_history_and_statement(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,p=fixture();program=w['dependent_care_programs']['nursery'];ref=care_time_notice_ref(program);program.update(duration=20,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}],'statement_notice_ref':ref})
                w['public_notices']=[{'id':ref,'location':'workshop','public':True,'origin_rule_ref':program['id'],'public_text':'Own care time statements.','public_terms':['care_time_inquiry']}]
                for a in p:
                    if a['id']=='neighbor':a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
                r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)
                start=r.ledger.world()[1]['clock'];rows=[]
                for a,kind,h in [('mother','QUALIFIED_REPRODUCTIVE_CARE',16),('neighbor','QUALIFIED_REPRODUCTIVE_CARE',4),('mother','QUALIFIED_ROUTINE_PRACTICE',2)]:
                    src=r.register_historical_routine_source({'kind':kind,'actor':a,'location':'workshop','start_clock':start,'end_clock':start+10,'max_hours_per_active_day':h,'description':'qualified separate course'})
                    q={'kind':kind,'actor':a,'location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':h,'provisional_exposure_fraction':1.}
                    if kind=='QUALIFIED_REPRODUCTIVE_CARE':q['recipient']='nadia'
                    else:q.update(operation='SING',mode='SOLO_COMPONENT_PRACTICE',contingent_on_guardian_release=True)
                    rows.append(q)
                r.background(2,rows);w=r.ledger.world()[1];uses=release_time_use_history(w);self.assertEqual(len(uses),1);u=next(iter(uses.values()));self.assertEqual((u['gross_released_hours'],u['explicit_course_hours'],u['unused_released_hours']),(8.,4.,4.))
                bad=deepcopy(w);bad['historical_time_allocations'][-1]['guardian_release_time_uses']=[]
                with self.assertRaisesRegex(ValueError,'TIME_USE_DIVERGENCE'):release_time_use_history(bad)
                bad=deepcopy(w);bad['historical_periods'][-1]['supported_practice_doses']=[]
                with self.assertRaisesRegex(ValueError,'ACTUAL_DOSE'):release_time_use_history(bad)
                bad=deepcopy(w);bad['routine_source_registry'].pop(u['source_ref'])
                with self.assertRaisesRegex(ValueError,'COURSE_SOURCE'):release_time_use_history(bad)
                self.assertEqual(do(r,'mother','INSPECT',obj=ref)['status'],'PERFORMED');w=r.ledger.world()[1];a=r.ledger.actor('mother')[1];q=next(c['own_care_time_statement'] for c in actor_access(a,w).cues if 'own_care_time_statement' in c)
                self.assertEqual((q['gross_released_guardian_hours'],q['explicit_course_hours'],q['unused_released_hours']),('8.00000','4.00000','4.00000'));self.assertNotIn('released_guardian_hours_not_reallocated',q);self.assertNotIn('4.00000',str(w['public_history']));self.assertTrue(r.verify()['valid'])
            finally:r.close()
