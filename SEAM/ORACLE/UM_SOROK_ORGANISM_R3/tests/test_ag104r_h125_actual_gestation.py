"""H125 receiving: actual detailed and aggregate maternal history, birth, and independent care.
Sourcefree fictional numeric premise, not physiology or empirical child law.
"""
import copy, math, tempfile, unittest
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult, newborn, blank_world
from um_sorok_organism.storage import Conflict
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService, HeuristicSemanticProvider
from um_sorok_organism.historical_parent_bridge import BIRTH_BODY_MODEL_POLICY, BIRTH_CARE_MODEL_POLICY, birth_from_gestational_course
from um_sorok_organism.ordinary_life import gestational_course, GESTATIONAL_BEAT_GRADE
from um_sorok_organism.ordinary_mobility import _authority
from test_existing_family_continuity_r62 import pathway

class ActualGestation(unittest.TestCase):
    def arm(self, mode):
        fb=HeuristicSemanticProvider()
        def policy(task,p):
            if task=='family_pathway_selection':return {'task':task,'pathway_id':'retained'}
            if task=='actor_attempt':return {'task':task,'action':'WAIT'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            return fb.propose(task,p)
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc)
            try:
                w=blank_world(); m=adult('mother','Mother');m['body']['nutrition']=.4 if mode!='high' else .95
                r.ledger.initialize(w,[m,adult('father','Father'),adult('aunt','Aunt')]);p=pathway();p['birth_clock']=7
                p['postnatal_care_authority']={'policy':BIRTH_CARE_MODEL_POLICY,'source_ref':'fictional independent care','caregivers':['aunt'],'duration_clock_units':30,'max_age_days':300}
                if mode!='no_model':p['gestational_birth_model']={'policy':BIRTH_BODY_MODEL_POLICY,'source_ref':'fictional bounded reserve premise','reference_maternal_nutrition':.8,'sensitivity':.5,'maximum_reduction':.2}
                sid=r.register_family_pathways('mother',[p])['source_seal_id'];r.step('father',requested_action='CARE',target='mother');r.step('mother');r.select_family_intersection(sid);r.step('father',requested_action='CARE',target='mother');r.admit_family_conception()
                self.assertNotIn('nadia',r.ledger.actors())
                # Detailed actual maternal beat, a second independent adult beat,
                # then compressed period. Mother does not act in second beat.
                self.assertEqual(r.step('mother',requested_action='REST')['status'],'PERFORMED')
                if mode=='gap':self.assertEqual(r.step('aunt',requested_action='WAIT')['status'],'PERFORMED')
                else:self.assertEqual(r.step('father',requested_action='CARE',target='mother')['status'],'PERFORMED')
                r.background(2);v,w=r.ledger.world();actors=r.ledger.actors();events=r.ledger.events();course=gestational_course(w,events)
                print('course',mode,course['covered_period_clock_units'],course.get('covered_detailed_clock_units'),course['unmodeled_clock_units'],[(q.get('actual_source_actor'),q['body_before']['nutrition'],q['body_after']['nutrition']) for q in course['maternal_conditions']])
                self.assertEqual(course['covered_period_clock_units'],2)
                self.assertEqual(course['covered_detailed_clock_units'],1 if mode=='gap' else 2)
                self.assertEqual(course['unmodeled_clock_units'],1 if mode=='gap' else 0)
                self.assertEqual(course['maternal_conditions'][0]['actual_source_actor'],'mother')
                if mode!='gap':self.assertFalse(course['maternal_conditions'][1]['maternal_primary_activity'])
                s,sha=r._family_source(sid);child,family=birth_from_gestational_course(w,s,sha,events,actors=actors); ctx=family['birth']['gestational_context'];original=newborn('nadia','Nadia');expected=copy.deepcopy(original)
                if mode not in ('gap','no_model'):
                    mean=math.fsum((q['end_clock']-q['start_clock'])*(q['body_before']['nutrition']+q['body_after']['nutrition'])/2 for q in course['maternal_conditions'])/4
                    expected['body']['nutrition']=round(original['body']['nutrition']-min(.2,max(0,.8-mean)*.5),5)
                    self.assertEqual(ctx['model_status'],'APPLIED_DECLARED_SOURCEFREE_ENDPOINT_APPROXIMATION')
                elif mode=='gap':self.assertEqual(ctx['model_status'],'WITHHELD_INCOMPLETE_MODELED_COVERAGE')
                else:self.assertEqual(ctx['model_status'],'NO_DECLARED_BODY_MODEL')
                self.assertEqual(child,expected)
                for field in ('body','forms','memories','projects'):
                    if field!='body':self.assertEqual(child[field],original[field])
                # An independently reconstructed altered infant is refused by the storage boundary.
                forged=copy.deepcopy(child);forged['body']['nutrition']=.99
                with self.assertRaises(Conflict):r._admit_family_actor(v,copy.deepcopy(w),forged,family,'FAMILY_CHILD_BORN',sid,sha)
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),((v,w),actors,events))
                bad=copy.deepcopy(events);row=next(e['envelope']['payload']['gestational_body_beat'] for e in bad if 'gestational_body_beat' in e['envelope']['payload']);row['body_after']['nutrition']=.99
                with self.assertRaises(ValueError):gestational_course(w,bad)
                r.close();r=ConstitutiveRuntime(db,semantic=svc);r.realize_family_birth();self.assertEqual(r.ledger.actor('nadia')[1],expected);self.assertEqual({k:v for k,v in r.ledger.actors().items() if k!='nadia'},actors)
                self.assertEqual(_authority(r.ledger.world()[1],'nadia')['caregivers'],['aunt']);self.assertTrue(r.verify()['valid'])
                print('birth',mode,ctx['model_status'],child['body']['nutrition'])
                # Child obtains real later bodily care only through a performed action.
                result=r.step('aunt',requested_action='CARE',target='nadia');self.assertEqual(result['status'],'PERFORMED');self.assertTrue(r.ledger.actor('nadia')[1]['experienced_care_events'])
                self.assertTrue(r.verify()['valid']);return child['body']['nutrition']
            finally:r.close()
    def test_actual_bodily_transfer_optional_and_unknown_gap(self):
        x={mode:self.arm(mode) for mode in ('low','high','gap','no_model')};self.assertLess(x['low'],x['high']);self.assertEqual(x['gap'],x['no_model'])
