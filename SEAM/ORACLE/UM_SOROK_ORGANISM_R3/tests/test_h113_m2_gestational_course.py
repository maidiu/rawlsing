"""H113: prenatal material course, no manufactured fetal person."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.storage import Conflict
from um_sorok_organism.ordinary_life import gestational_course
from um_sorok_organism.types import newborn
from um_sorok_organism.semantics import (
    CallbackLLMProvider,ValidatingSemanticService,HeuristicSemanticProvider)
from tests.test_existing_family_continuity_r62 import packet,pathway

class GestationalCourse(unittest.TestCase):
    def test_unadopted_model_cannot_silently_enter_legacy_birth(self):
        from um_sorok_organism.historical_parent_bridge import BIRTH_BODY_MODEL_POLICY
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'))
            try:
                r.initialize_antecedent_adult('mother','Mother',packet('mother'),
                    other_adults=[('father','Father',packet('father'))])
                p=pathway();p['gestational_birth_model']={'policy':BIRTH_BODY_MODEL_POLICY,
                    'source_ref':'fictional-body','reference_maternal_nutrition':.9,
                    'sensitivity':.5,'maximum_reduction':.2}
                snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                with self.assertRaisesRegex(ValueError,'FAMILY_BIRTH_BODY_CONSUMER_NOT_ADOPTED'):
                    r.register_family_pathways('mother',[p])
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
            finally:r.close()

    def test_actual_family_periods_gaps_and_cold_birth(self):
        fallback=HeuristicSemanticProvider()
        def model(task,p):
            if task=='family_pathway_selection':return {'task':task,'pathway_id':'retained'}
            if task=='actor_attempt':return {'task':task,'action':'WAIT'}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':return {'task':task,'candidates':[]}
            return fallback.propose(task,p)
        service=ValidatingSemanticService(CallbackLLMProvider(model))
        with TemporaryDirectory() as d:
            db=Path(d)/'family'
            r=ConstitutiveRuntime(str(db),semantic=service)
            try:
                r.initialize_antecedent_adult('mother','Mother',packet('mother'),
                    other_adults=[('father','Father',packet('father'))])
                p=pathway();p['birth_clock']=9
                sid=r.register_family_pathways('mother',[p])['source_seal_id']
                r.step('father',requested_action='CARE',target='mother')
                r.step('mother')
                r.select_family_intersection(sid)
                r.step('father',requested_action='CARE',target='mother')
                r.admit_family_conception()
                before=r.ledger.actor('mother')[1]['body']
                first=r.background(2)['period']['gestational_body_interval']
                after=r.ledger.actor('mother')[1]['body']
                self.assertEqual(first['body_before']['nutrition'],before['nutrition'])
                self.assertEqual(first['body_after']['nutrition'],after['nutrition'])
                self.assertNotEqual(before['nutrition'],after['nutrition'])
                self.assertNotIn('nadia',r.ledger.actors())
                r.step('mother',requested_action='REST')
                second=r.background(3)['period']['gestational_body_interval']
                self.assertGreater(second['body_before']['rest'],first['body_after']['rest'])
                w=r.ledger.world()[1];course=gestational_course(w)
                self.assertEqual(course['interval_refs'],[first['id'],second['id']])
                self.assertEqual(course['covered_period_clock_units'],5)
                self.assertEqual(course['unknown_intervals'],[[5,6]])
                self.assertEqual(course['unmodeled_clock_units'],1)
                self.assertEqual(course['fetal_bodily_effect'],'NOT_MODELED')
                for mode in ('missing_alloc','wrong_mother','wrong_source','duplicate'):
                    bad=deepcopy(w);row=bad['historical_periods'][-1]['gestational_body_interval']
                    if mode=='missing_alloc':bad['historical_time_allocations'].pop()
                    if mode=='wrong_mother':row['mother']='father'
                    if mode=='wrong_source':row['family_source_digest']='forged'
                    if mode=='duplicate':bad['historical_periods'].append(deepcopy(bad['historical_periods'][-1]))
                    with self.assertRaises(ValueError):gestational_course(bad)
                legacy=deepcopy(w);del legacy['historical_periods'][-1]['gestational_body_interval']
                self.assertEqual(gestational_course(legacy)['unmodeled_clock_units'],4)
                snapshot=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                with self.assertRaisesRegex(Conflict,'FAMILY_BIRTH_BOUNDARY'):
                    r.background(1)
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snapshot)
                r.close();r=ConstitutiveRuntime(str(db),semantic=service)
                self.assertEqual(gestational_course(r.ledger.world()[1]),course)
                r.realize_family_birth()
                self.assertEqual(r.ledger.actor('nadia')[1],newborn('nadia','Nadia'))
                self.assertEqual(gestational_course(r.ledger.world()[1]),course)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
