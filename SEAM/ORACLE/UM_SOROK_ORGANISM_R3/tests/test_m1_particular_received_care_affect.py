"""Native optional particular care affect, independent from regulation acquisition."""
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from dataclasses import replace
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.bodily_care_contact import POLICY
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.constitution import actor_access,materialize,compose
from um_sorok_organism.inference_handoffs import expand_development_decisions

class ParticularCareAffect(unittest.TestCase):
    def test_distinct_received_care_and_optional_tacit_affect(self):
        for mode in ('accept','decline','anonymous','unseen','forged'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                seen=[]
                def policy(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='actor_attempt':return {'task':task,'action':'WAIT'}
                    if task!='development':raise AssertionError(task)
                    if p['actor']['id']!='child':return {'task':task,'candidates':[]}
                    field='historically_possible_lived_affects'
                    rows=p.get(field,[])
                    for i,b in enumerate(rows):
                        if b.get('source_kind')!='RECEIVED_PARTICULAR_CARE':continue
                        seen.append(deepcopy(b))
                        if mode=='decline':continue
                        if mode=='forged':
                            b=deepcopy(b);b['received_care_affect_scope']['giver_ref']='other'
                            return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,
                               'affect_name':'warmth','personal_sense':'Particular bodily significance.',
                               'course_orientation':'WITHHOLD'}]}
                        return expand_development_decisions(p,{'task':task,'decisions':[{
                            'offer':field,'index':i,'construct':'LIVED_FORM_AFFECT',
                            'augment':{'affect_name':'warmth','personal_sense':'Particular bodily significance.',
                                       'course_orientation':'WITHHOLD'}}]})
                    return {'task':task,'candidates':[]}
                db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(policy))
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    w=blank_world()
                    w['sites']['home']['ordinary_environment']={'source_ref':'care visibility','origin_clock':0,
                        # The incumbent varying-environment contract requires
                        # two distinct phases. All tested events are in phase 0;
                        # the later phase supplies no new cue to those events.
                        'phases':[{'ticks':12,'light':'dark' if mode in ('anonymous','unseen') else 'lit','sound_path':'audible'},
                                  {'ticks':12,'light':'lit' if mode in ('anonymous','unseen') else 'dark','sound_path':'audible'}]}
                    if mode=='anonymous':
                        w['sites']['home']['direct_care_contact']={'policy':POLICY,'source_ref':'contact','quality':'warm','threshold':.05}
                    child=newborn('child','Child');child['body']['comfort']=.30
                    r.ledger.initialize(w,[adult('giver','Giver'),adult('other','Other'),child])
                    if mode=='forged':
                        snap=(r.ledger.world(),r.ledger.actors())
                        with self.assertRaises(ValueError):
                            r.step('giver',requested_action='CARE',target='child')
                        self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                        self.assertEqual(len(seen),1)
                        continue
                    self.assertEqual(r.step('giver',requested_action='CARE',target='child')['status'],'PERFORMED')
                    a=r.ledger.actor('child')[1];w=r.ledger.world()[1]
                    self.assertEqual(len(seen),int(mode in ('accept','decline')))
                    self.assertEqual(a['memories'],[]);self.assertEqual(a['self_model'],{})
                    self.assertFalse(a['co_regulation_orientations']);self.assertFalse(a['projects'])
                    roots=[f for f in a['forms'].values() if f.get('lived_affect')]
                    self.assertEqual(len(roots),int(mode=='accept'))
                    for f in roots:
                        self.assertEqual(f['scope'],{'locations':['home'],'counterpart':'giver'})
                        self.assertEqual(f['enables'],[]);self.assertEqual(f['access'],'tacit')
                        c=materialize(a,w);access=actor_access(a,w)
                        self.assertTrue(lived_affect_standing(c,f))
                        self.assertIn(f['id'],[q['id'] for q in compose(c,access).recruited])
                        other=replace(access,cues=[q for q in access.cues if q.get('source_actor')!='giver'])
                        self.assertNotIn(f['id'],[q['id'] for q in compose(c,other).recruited])
                        for key in ('experienced_care_events','participation_history','lived_genesis_episodes','evidence_paths'):
                            cut=deepcopy(a);cut[key]=[]
                            self.assertFalse(lived_affect_standing(materialize(cut,w),f),key)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()

if __name__=='__main__':unittest.main()
