"""HA LXXVI: actual cross-practice origin, not a co-presence exemption."""
from copy import deepcopy
import unittest
from um_sorok_organism.relational_metabolism import cross_practice_motif_witness
from test_ha_lxxii_shared_practice_affect import fixture


class CrossPracticeOrigin(unittest.TestCase):
    def test_independent_target_use_and_original_scope(self):
        for op in ('REST','WORK','PLAY','PRACTICE'):
            a,_,_=fixture(op)
            a['forms']['source_practice']={'id':'source_practice','actor':'a','enables':['SING']}
            a['forms']['aff']['actor']='a'
            a['forms']['aff']['lived_affect']['basis']={'clock':5,'particular_practice_scope':{
                'project_ref':'choir','operation':'SING','location':'hall','practice_form_ref':'source_practice'}}
            a['evidence_paths'][-1]['pre_event_affective_recruitment_analytic_only']+=['source_practice','aff']
            def read(z,sign='s8'):
                return cross_practice_motif_witness(z,z['evidence_paths'][-1],z['lived_genesis_episodes'][-1],
                    'aff','practice',op,sign)
            before=deepcopy(a);row=read(a)
            self.assertIsNotNone(row);self.assertEqual(row['prior_scope']['project_ref'],'choir')
            self.assertEqual(row['receiving_course']['scope']['project_ref'],'ordinary')
            self.assertEqual(a,before)
            for cut in (
                lambda z:z['evidence_paths'][-1]['pre_event_affective_recruitment_analytic_only'].remove('source_practice'),
                lambda z:z['evidence_paths'][-1]['pre_event_affective_recruitment_analytic_only'].remove('aff'),
                lambda z:z['evidence_paths'][0].update(pre_event_formed_course_sources_analytic_only=[]),
                lambda z:z['evidence_paths'][-1].update(pre_event_formed_course_sources_analytic_only=[]),
                lambda z:z['participation_history'][-1].update(own_status='BLOCKED'),
                lambda z:z['forms']['aff']['lived_affect']['basis']['particular_practice_scope'].update(project_ref='ordinary'),
                lambda z:z['forms']['aff']['lived_affect']['basis']['particular_practice_scope'].update(location='elsewhere'),
                lambda z:z['forms']['aff']['lived_affect']['basis'].update(clock=8)):
                z=deepcopy(a);cut(z);self.assertIsNone(read(z));self.assertEqual(read(a),row)
            self.assertIsNone(read(a,'unrelated'))
