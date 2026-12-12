"""HA XIV corrected overlay: requires joined C lived-affect + M2 H227–229.
Not a native M2-only test. Execute only after owner-compatible composition.

Actual independently performed feeding; controlled semantic choices. The
tactile quality may become a non-propositional lived affect without named
caregiver recognition. No new material or psychic owner.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h40_m2_household_reproduction import household_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.bodily_care_contact import FEED_POLICY
from um_sorok_organism.household_reproduction import read_household_nourishment_experience
from um_sorok_organism.plural_care_paths import choose_one_grounded_plural_acquisition
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.constitution import materialize

class HouseholdAnonymousAffect(unittest.TestCase):
    def test_same_nourishment_distinct_lived_source_and_optional_formation(self):
        material=[]
        for mode in ('lit','dark','contact_decline','contact_form'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                state={'later':False,'affects':[],'plural':[],'feed_cues':[]}
                def policy(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='actor_attempt':
                        return {'task':task,'action':'ORIENT' if state['later'] and p['actor']['id']=='nadia' else 'WAIT'}
                    if task=='development':
                        if p['actor']['id']!='nadia':return {'task':task,'candidates':[]}
                        ex=p['experience']
                        if ex.get('own_action')=='RECEIVED_FEEDING':
                            signs=[c for c in ex.get('perceived_cues',[]) if c.get('kind') in ('performed_feed','feeding_bodily_contact')]
                            state['feed_cues'].extend(deepcopy(signs))
                            refs={c['id'] for c in signs}
                            offers=[b for b in p.get('historically_possible_lived_affects',[]) if
                                    b.get('source_kind')=='RECEIVED_SIGN' and b.get('current_cue_ref') in refs
                                    and b.get('object_affect_ref') is None]
                            state['affects'].extend(deepcopy(offers))
                            if mode=='contact_form' and len(offers)==1:
                                return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT',
                                    'basis':offers[0],'affect_name':'warmth','personal_sense':'Warm bodily relief.',
                                    'course_orientation':'NO_DIRECT_TENDENCY'}]}
                        if state['later'] and ex.get('own_action')=='ORIENT':
                            rows=p.get('historically_possible_plural_care',[])
                            state['plural'].extend(deepcopy(rows))
                            return {'task':task,'candidates':choose_one_grounded_plural_acquisition(rows)}
                        return {'task':task,'candidates':[]}
                    raise AssertionError(task)
                db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(policy))
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    w,people=household_world();w['sites']['home']['food']=0
                    site=w['sites']['home']
                    # Preserve exact H227 feeding cut (clock 8), but
                    # return light at clock 10 for a distinct lived encounter.
                    site['ordinary_environment']={'source_ref':'ordinary illumination',
                        'origin_clock':0,'phases':[
                        {'ticks':20 if mode=='lit' else 8,'light':'lit','sound_path':'audible'},
                        {'ticks':2,'light':'dark','sound_path':'audible'},
                        {'ticks':20,'light':'lit','sound_path':'audible'}]}
                    if mode.startswith('contact'):
                        site['direct_feeding_contact']={'policy':FEED_POLICY,'source_ref':'ordinary food contact',
                            'quality':'warm','threshold':.05}
                    r.ledger.initialize(w,people)
                    for who,op,obj in [('father','WORK',None),('father','MOVE','home'),
                                       ('father','CONTRIBUTE_HOUSEHOLD_CASH','household'),
                                       ('mother','MOVE','workshop'),('mother','BUY_HOUSEHOLD_FOOD','household'),
                                       ('mother','MOVE','home'),('mother','DELIVER_HOUSEHOLD_FOOD','household')]:
                        self.assertEqual(r.step(who,requested_action=op,object_ref=obj)['status'],'PERFORMED')
                    w=r.ledger.world()[1];self.assertEqual(w['clock'],7)
                    delivery=w['household_support_history'][-1]
                    self.assertEqual(r.step('mother',requested_action='FEED',target='nadia')['status'],'PERFORMED')
                    w=r.ledger.world()[1];feed=w['material_feeding_events'][-1]
                    self.assertEqual(w['clock'],8)
                    result=read_household_nourishment_experience(r.ledger,'household',delivery['id'],feed['id'])
                    signs=result['qualified_received_feeding_signs']
                    self.assertEqual(len(signs),0 if mode=='dark' else 1)
                    self.assertEqual(len(state['affects']),len(signs))
                    if mode.startswith('contact'):
                        self.assertIsNone(signs[0]['source_actor_as_received'])
                        self.assertIsNone(state['feed_cues'][0].get('source_actor'))
                        self.assertEqual(state['affects'][0]['current_cue_ref'],signs[0]['cue_ref'])
                    child=r.ledger.actor('nadia')[1]
                    own=[f for f in child['forms'].values() if f.get('lived_affect')]
                    self.assertEqual(len(own),int(mode=='contact_form'))
                    self.assertFalse(child['co_regulation_orientations'])
                    self.assertEqual(bool(child['experienced_care_events']),mode=='lit')
                    if own:
                        self.assertTrue(lived_affect_standing(materialize(child,w),own[0]))
                        self.assertEqual(own[0]['enables'],[])
                        self.assertEqual(own[0]['lived_affect']['basis']['current_cue_ref'],signs[0]['cue_ref'])
                    # Clock 9 ordinary wait, then clock 10 independent
                    # orientation in light. Later co-presence alone does not
                    # retrospectively reveal the tactile benefactor.
                    self.assertEqual(r.step('nadia')['attempt'],'WAIT')
                    state['later']=True
                    self.assertEqual(r.step('nadia')['attempt'],'ORIENT')
                    child=r.ledger.actor('nadia')[1]
                    self.assertEqual([q['caregiver_ref'] for q in state['plural']],['mother'] if mode=='lit' else [])
                    self.assertEqual([q['caregiver_ref'] for q in child['co_regulation_orientations']],['mother'] if mode=='lit' else [])
                    self.assertFalse(child['projects'])
                    self.assertEqual([f for f in child['forms'].values() if f.get('lived_affect')],own)
                    material.append((feed['nutrition_before'],feed['nutrition_after'],feed['food_consumed']))
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    self.assertEqual(read_household_nourishment_experience(r.ledger,'household',delivery['id'],feed['id']),result)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
        self.assertEqual(len(material),4)
        self.assertEqual(material,[material[0]]*4)

if __name__=='__main__':unittest.main()
