"""HA LXXV: local revaluation through independently exercised formed practice."""
from copy import deepcopy
import unittest
from um_sorok_organism.relational_metabolism import scoped_practice_revaluation_source
from test_ha_lxxii_shared_practice_affect import fixture
from um_sorok_organism.expectation_afterlife import _lived_affect_basis


def setup(op,key):
    a,_,_=fixture(op)
    target='target_form_ref' if key=='mediated_practice_scope' else 'practice_form_ref'
    scope={target:'practice','project_ref':'ordinary','operation':op,'location':'hall'}
    a['forms']['valuation']={'id':'valuation','actor':'a','lived_affect':{'basis':{'clock':5,key:scope}}}
    a['evidence_paths'][-1]['pre_event_affective_recruitment_analytic_only'].append('valuation')
    return a,scope


def read(a,sign='s8'):
    return scoped_practice_revaluation_source(a,a['evidence_paths'][-1],
        a['lived_genesis_episodes'][-1],'valuation',sign)


class PracticeRevaluation(unittest.TestCase):
    def test_source(self):
        for key in ('mediated_practice_scope','particular_practice_scope'):
            for op in ('REST','WORK','PLAY','PRACTICE'):
                a,scope=setup(op,key);before=deepcopy(a);row=read(a)
                self.assertIsNotNone(row)
                self.assertEqual(row['scope'],scope);self.assertEqual(row['scope_kind'],key)
                self.assertEqual(row['formed_course_receipt']['event_ref'],'e8')
                self.assertEqual(row['parent_form_ref'],'valuation');self.assertEqual(a,before)
                for cut in (
                    lambda z:z['evidence_paths'][-1].update(pre_event_affective_recruitment_analytic_only=['practice']),
                    lambda z:z['evidence_paths'][-1].update(pre_event_affective_recruitment_analytic_only=['valuation']),
                    lambda z:z['evidence_paths'][-1].update(pre_event_formed_course_sources_analytic_only=[]),
                    lambda z:z.update(activity_links=[]),
                    lambda z:z['lived_genesis_episodes'][-1].update(location='away'),
                    lambda z:z['lived_genesis_episodes'][-1].update(selected_addressed_party_ref='other'),
                    lambda z:z['lived_genesis_episodes'][-1].update(selected_material_object_ref='object'),
                    lambda z:z['forms']['valuation'].update(actor='other'),
                    lambda z:z['forms']['valuation']['lived_affect']['basis'].update(clock=8),
                    lambda z:z['forms']['practice'].update(enables=[]),
                    lambda z:z['participation_history'][-1].update(own_status='BLOCKED'),
                    lambda z:z['projects'][0]['lived_attempt_history'][-1].update(accessible_cue_refs=[]),
                    lambda z:z['evidence_paths'][-1].update(received_cue_refs=[])):
                    z=deepcopy(a);cut(z);self.assertIsNone(read(z));self.assertEqual(read(a),row)
                self.assertIsNone(read(a,'unrelated'))
                z=deepcopy(a);z['projects'][0]['means']=[];self.assertEqual(read(z),row)

    def test_existing_affect_basis_keeps_scope_and_distinct_parent(self):
        # Synthetic preexisting parent: test reconstruction, not admission or
        # historical standing of an actually formed organism.
        for key in ('mediated_practice_scope','particular_practice_scope'):
            a,scope=setup('PLAY',key)
            f=a['forms']['valuation'];f['origin']=['earlier']
            f['lived_affect']['depth']=2
            p=a['evidence_paths'][-1];e=a['lived_genesis_episodes'][-1]
            p['lived_affect_signs_analytic_only']=[{'ref':'s8','kind':'performed_play',
                'source_actor':'a','tags':['play']}]
            b=_lived_affect_basis(a,(p,e),'RECEIVED_SIGN',sign='s8',parent='valuation')
            self.assertIsNotNone(b);self.assertEqual(b[key],scope)
            self.assertEqual(b['object_affect_ref'],'valuation')
            self.assertEqual(b['own_scoped_practice_revaluation'],read(a))
            self.assertEqual(b['object_affect_constitution']['depth'],2)
            self.assertEqual(f['lived_affect']['basis'][key],scope)
            # Keep the exact own sign, but remove formed-course use.
            p['pre_event_formed_course_sources_analytic_only']=[]
            self.assertIsNone(_lived_affect_basis(a,(p,e),'RECEIVED_SIGN',sign='s8',parent='valuation'))
