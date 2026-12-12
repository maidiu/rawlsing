"""C-side anonymous bodily experience, not M2-only H227 nourishment.

Controlled policies on actual independent CARE settlements. This uses C's
existing direct tactile care and existing lived affect / plural care owners.
The child can acquire a non-propositional valuation without knowing the giver.
"""
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.bodily_care_contact import POLICY
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.plural_care_paths import choose_one_grounded_plural_acquisition
from um_sorok_organism.constitution import actor_access,materialize,compose

class AnonymousCareAffect(unittest.TestCase):
    def test_equal_care_distinct_lived_sources_optional_formation(self):
        material=[]
        for mode in ('visible','unseen','touch_decline','touch_form'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                control={'stage':'care','received':[],'offers':[],'particular':[]}
                def policy(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='actor_attempt':
                        return {'task':task,'action':'ORIENT' if control['stage']=='orient' and p['actor']['id']=='child' else 'WAIT'}
                    if task!='development':raise AssertionError(task)
                    if p['actor']['id']!='child':return {'task':task,'candidates':[]}
                    ex=p['experience']
                    if control['stage']=='care' and ex.get('own_action')=='RECEIVED_CARE':
                        signs=[c for c in ex.get('perceived_cues',[]) if c.get('kind') in ('performed_care','care_bodily_contact')]
                        control['received'].extend(deepcopy(signs))
                        refs={c['id'] for c in signs}
                        offers=[b for b in p.get('historically_possible_lived_affects',[])
                                if b.get('source_kind')=='RECEIVED_SIGN' and b.get('current_cue_ref') in refs
                                and b.get('object_affect_ref') is None]
                        control['offers'].extend(deepcopy(offers))
                        if mode=='touch_form' and len(offers)==1:
                            return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':offers[0],
                                'affect_name':'bodily warmth','personal_sense':'A warm bodily significance.',
                                'course_orientation':'NO_DIRECT_TENDENCY'}]}
                    if control['stage']=='orient' and ex.get('own_action')=='ORIENT':
                        rows=p.get('historically_possible_plural_care',[])
                        control['particular'].extend(deepcopy(rows))
                        return {'task':task,'candidates':choose_one_grounded_plural_acquisition(rows)}
                    return {'task':task,'candidates':[]}
                db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(policy))
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    w=blank_world()
                    # One independent dark interval includes the first CARE.
                    # Light returns before the separate orientation.
                    w['sites']['home']['ordinary_environment']={'source_ref':'care illumination','origin_clock':0,
                         'phases':[{'ticks':12 if mode=='visible' else 2,'light':'lit' if mode=='visible' else 'dark','sound_path':'audible'},
                                   {'ticks':12,'light':'dark' if mode=='visible' else 'lit','sound_path':'audible'}]}
                    if mode.startswith('touch'):
                        w['sites']['home']['direct_care_contact']={'policy':POLICY,
                             'source_ref':'ordinary contact','quality':'warm','threshold':.05}
                    child=newborn('child','Child');child['body']['comfort']=.30
                    r.ledger.initialize(w,[adult('giver','Giver'),child])
                    before=r.ledger.actor('child')[1]['body']['comfort']
                    self.assertEqual(r.step('giver',requested_action='CARE',target='child')['status'],'PERFORMED')
                    w=r.ledger.world()[1];a=r.ledger.actor('child')[1]
                    self.assertEqual(w['clock'],1)
                    material.append((before,a['body']['comfort']))
                    self.assertGreater(a['body']['comfort'],before)
                    signs=control['received']
                    self.assertEqual(len(signs),0 if mode=='unseen' else 1)
                    self.assertEqual(len(control['offers']),len(signs))
                    if mode.startswith('touch'):
                        self.assertEqual(signs[0]['kind'],'care_bodily_contact')
                        self.assertIsNone(signs[0]['source_actor'])
                        self.assertTrue(signs[0]['source_identification_not_established'])
                    root=[f for f in a['forms'].values() if f.get('lived_affect')]
                    self.assertEqual(len(root),int(mode=='touch_form'))
                    self.assertEqual(bool(a['experienced_care_events']),mode=='visible')
                    self.assertFalse(a['co_regulation_orientations'])
                    if root:
                        self.assertTrue(lived_affect_standing(materialize(a,w),root[0]))
                        self.assertEqual(root[0]['enables'],[])
                        self.assertEqual(root[0]['lived_affect']['basis']['current_cue_ref'],signs[0]['id'])
                    control['stage']='interval';self.assertEqual(r.step('child')['attempt'],'WAIT')
                    control['stage']='orient';self.assertEqual(r.step('child')['attempt'],'ORIENT')
                    a=r.ledger.actor('child')[1]
                    self.assertEqual([q['caregiver_ref'] for q in control['particular']],['giver'] if mode=='visible' else [])
                    self.assertEqual([q['caregiver_ref'] for q in a['co_regulation_orientations']],['giver'] if mode=='visible' else [])
                    self.assertFalse(a['projects'])
                    self.assertEqual([f for f in a['forms'].values() if f.get('lived_affect')],root)
                    self.assertTrue(r.verify()['valid']);snapshot=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snapshot)
                    self.assertTrue(r.verify()['valid'])
                    a=r.ledger.actor('child')[1];w=r.ledger.world()[1]
                    for f in root:self.assertTrue(lived_affect_standing(materialize(a,w),f))
                finally:r.close()
        self.assertEqual(len(material),4)
        self.assertEqual(material,[material[0]]*4)

if __name__=='__main__':unittest.main()
