"""Actual adult expression can originate an optional new cultural encounter."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import actor_access,materialize,compose
from um_sorok_organism.world import register_recursive_encounter_paths
from um_sorok_organism.material_objects import adult_object_speech_alternatives,actual_adult_object_speech_standing


class AdultObjectSpeech(unittest.TestCase):
    def test_actual_object_reference_is_elected_and_other_may_or_may_not_acquire(self):
        for arm in ('speak_acquire','speak_decline','silent','hidden_speaker','inaudible','redirected','unestablished'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                state={'stage':'ordinary','obj':None};packets=[]
                def choose(task,p):
                    if task=='actor_attempt':
                        aid=p['actor']['id']
                        if aid=='maker' and state['stage']=='speak':
                            self.assertFalse(any(q.get('adult_material_reference_basis') for q in p.get('practical_options',[])))
                            rows=[q for q in p.get('addressed_lexical_options',[]) if q.get('grounds_status')=='OWN_LIVED_OBJECT_MEETS_PRESENT_OTHER'
                                and q['world_request']['addressed_party_ref']=='listener']
                            packets.append(deepcopy(rows))
                            if arm!='silent' and rows:
                                return {'task':task,'practical_option_id':rows[0]['option_id'],'speech_intent':'Share a remark about the particular thing.'}
                        if aid=='listener' and state['stage']=='inspect':
                            rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status')=='UNTESTED_PERSONALLY_HEARD_PUBLIC_OBJECT_REFERENCE']
                            if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                            rows=[q for q in p.get('practical_options',[]) if q.get('operation')=='INSPECT' and q.get('world_request',{}).get('material_object_ref')==state['obj']]
                            if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task=='expression':
                        if p.get('expression_phase')=='LEXICAL_REALIZATION_BEFORE_EXPERIENCE':
                            material=p['actor_accessible']['selected_present_material_object']
                            self.assertEqual(material['material_object_ref'],state['obj'])
                            self.assertNotIn('source',material)
                            self.assertEqual(material['visible_surface']['kind'],'material_object_present')
                            return {'task':task,'speech':'The weather is pleasant.' if arm in ('redirected','unestablished') else 'Look at the shape of this piece.',
                                    **({} if arm=='unestablished' else {'material_reference_realized':arm!='redirected'})}
                        return {'task':task,'surface':'Ordinary life.'}
                    if task=='development':
                        rows=p.get('historically_possible_cultural_references',[])
                        if arm=='speak_acquire' and rows:
                            return {'task':task,'candidates':rows[:1]}
                        return {'task':task,'candidates':[]}
                    raise AssertionError(task)
                svc=ValidatingSemanticService(CallbackLLMProvider(choose));db=str(Path(d)/'life')
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    w=blank_world();maker=adult('maker','Maker');listener=newborn('listener','Listener')
                    listener['body'].update(sensor=.8,motor=.4)
                    # An actual lexical cue requires an explicitly qualified directional sensory path.
                    # Child may sense speech without words; adult's own visual address remains intact.
                    register_recursive_encounter_paths(w,{'maker':maker,'listener':listener},{
                        'grade':'SOURCEFREE_TEST_ONLY','source_ref':'fictional-directed-sensory-conditions',
                        'paths':[{'observer':'listener','source_actor':'maker','location':'home',
                            'from_clock':0,'through_clock':20,'hearing':arm!='inaudible',
                            'sound_path':'blocked' if arm=='inaudible' else 'audible',
                            'visual':arm!='hidden_speaker','light':'lit','sightline':'blocked' if arm=='hidden_speaker' else 'unobstructed',
                            'facing':'source'}]})
                    r.ledger.initialize(w,[maker,listener])
                    self.assertEqual(r.step('maker',requested_action='MAKE_OBJECT')['status'],'PERFORMED')
                    w=r.ledger.world()[1];obj=state['obj']=next(iter(w['material_objects']))
                    self.assertEqual(r.step('maker',requested_action='INSPECT',object_ref=obj)['status'],'PERFORMED')
                    w=r.ledger.world()[1];a=r.ledger.actor('maker')[1]
                    rows=adult_object_speech_alternatives(materialize(a,w),actor_access(a,w))
                    self.assertEqual(len(rows),1);row=rows[0]
                    self.assertTrue(actual_adult_object_speech_standing(w,a,row['adult_material_reference_basis'],row['option_id']))
                    for key in ('object_encounters','evidence_paths','participation_history'):
                        bad=deepcopy(a);bad[key]=[]
                        self.assertFalse(adult_object_speech_alternatives(materialize(bad,w),actor_access(bad,w)))
                    bad=deepcopy(w);bad['public_history']=[]
                    self.assertFalse(actual_adult_object_speech_standing(bad,a,row['adult_material_reference_basis'],row['option_id']))
                    state['stage']='speak'
                    if arm!='silent':
                        before=(r.ledger.world(),r.ledger.actors())
                        with self.assertRaisesRegex(ValueError,'LEXICAL_ACT_CANNOT_BE_EXTERNALLY_REBOUND'):
                            r.step('maker',object_ref=obj)
                        self.assertEqual((r.ledger.world(),r.ledger.actors()),before)
                    x=r.step('maker')
                    self.assertEqual((x['attempt'],x['status']),('WAIT' if arm=='silent' else 'SPEAK','PERFORMED'))
                    self.assertTrue(packets[-1]);b=r.ledger.actor('listener')[1]
                    heard_reference=arm in ('speak_acquire','speak_decline')
                    self.assertEqual(len(b['cultural_demonstrations']),int(heard_reference))
                    # Child never receives rendered lexical words merely because actual speech occurred.
                    self.assertFalse(any(q.get('received_lexical_articulations_analytic_only') for q in b['evidence_paths']))
                    self.assertFalse(b['cultural_reference_practices'])
                    state['stage']='inspect';x=r.step('listener')
                    self.assertEqual((x['attempt'],x['status']),('INSPECT','PERFORMED'))
                    b=r.ledger.actor('listener')[1];self.assertEqual(len(b['cultural_reference_practices']),int(arm=='speak_acquire'))
                    self.assertEqual(b['body']['language'],0.)
                    self.assertEqual(r.ledger.world()[1]['material_objects'][obj]['owner'],'maker')
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world()[1],r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()

if __name__=='__main__':unittest.main()
