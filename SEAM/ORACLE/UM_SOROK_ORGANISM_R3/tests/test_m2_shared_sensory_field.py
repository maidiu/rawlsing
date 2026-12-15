"""Ordinary shared rooms need not enumerate every future interpersonal pair."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.world import (SHARED_ENCOUNTER_POLICY,post_sourcefree_shared_encounter_field,
    shared_encounter_fields,recursive_encounter_channels,next_participant_path_boundary,
    register_recursive_encounter_paths)


def spec(now=2,start=2,end=6,source='authored-shared-room'):
    return {'policy':SHARED_ENCOUNTER_POLICY,'source_ref':source,'site':'home',
            'at_world_clock':now,'from_clock':start,'through_clock':end,
            'hearing':True,'visual':True,'sound_path':'audible','light':'lit','sightline':'unobstructed'}


def directional(world,actors,observer='listener',*,visual=False):
    return register_recursive_encounter_paths(world,actors,{
        'grade':'SOURCEFREE_TEST_ONLY','source_ref':'authored-local-obstruction',
        'paths':[{'observer':observer,'source_actor':'maker','location':'home',
            'from_clock':world['clock'],'through_clock':6,'hearing':True,'sound_path':'audible',
            'visual':visual,'light':'lit','sightline':'unobstructed' if visual else 'blocked','facing':'source'}]})


class SharedEncounterField(unittest.TestCase):
    def test_independent_shared_room_makes_actual_received_reference_possible_not_compulsory(self):
        for arm in ('missing','shared','directed_obstruction'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                state={'speak':False,'object':None}
                def model(task,p):
                    if task=='actor_attempt':
                        if state['speak'] and p['actor']['id']=='maker':
                            rows=[q for q in p.get('addressed_lexical_options',[]) if q.get('grounds_status')=='OWN_LIVED_OBJECT_MEETS_PRESENT_OTHER'
                                and q['world_request']['addressed_party_ref']=='listener']
                            if rows:return {'task':task,'practical_option_id':rows[0]['option_id'],'speech_intent':'Share an ordinary remark about this piece.'}
                        return {'task':task,'action':'WAIT'}
                    if task=='expression':
                        if p.get('expression_phase')=='LEXICAL_REALIZATION_BEFORE_EXPERIENCE':
                            return {'task':task,'speech':'I like this shape.','material_reference_realized':True}
                        return {'task':task,'surface':'Ordinary life.'}
                    if task=='development':return {'task':task,'candidates':[]}
                    raise AssertionError(task)
                svc=ValidatingSemanticService(CallbackLLMProvider(model));db=str(Path(d)/'life')
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    w=blank_world();people=[adult('maker','Maker'),adult('listener','Listener'),newborn('child','Child')]
                    people[-1]['body'].update(sensor=.8,motor=.4)
                    if arm=='directed_obstruction':directional(w,{p['id']:p for p in people})
                    r.ledger.initialize(w,people)
                    self.assertEqual(r.step('maker',requested_action='MAKE_OBJECT')['status'],'PERFORMED')
                    w=r.ledger.world()[1];obj=state['object']=next(iter(w['material_objects']))
                    self.assertEqual(r.step('maker',requested_action='INSPECT',object_ref=obj)['status'],'PERFORMED')
                    before=deepcopy(r.ledger.world()[1]);actors=deepcopy(r.ledger.actors());self.assertEqual(before['clock'],2)
                    if arm!='missing':
                        q=spec();x=r.post_sourcefree_shared_encounter_field(q)
                        self.assertEqual(x['status'],'POSTED_SOURCEFREE')
                        w=r.ledger.world()[1]
                        self.assertEqual({k:v for k,v in w.items() if k!='shared_actor_encounter_fields'},before)
                        self.assertEqual(r.ledger.actors(),actors)
                        self.assertEqual(r.post_sourcefree_shared_encounter_field(q)['status'],'ALREADY_POSTED')
                        self.assertEqual(next_participant_path_boundary(w,10)['at'],7)
                        self.assertEqual(recursive_encounter_channels(w,'listener','maker','home')['visible'],arm=='shared')
                        self.assertTrue(recursive_encounter_channels(w,'child','maker','home')['visible'])
                    state['speak']=True
                    x=r.step('maker');self.assertEqual((x['attempt'],x['status']),('SPEAK','PERFORMED'))
                    listener=r.ledger.actor('listener')[1];child=r.ledger.actor('child')[1]
                    self.assertEqual(len(listener['cultural_demonstrations']),int(arm=='shared'))
                    self.assertEqual(len(child['cultural_demonstrations']),int(arm!='missing'))
                    self.assertEqual(sum(len(p.get('received_lexical_articulations_analytic_only',[])) for p in listener['evidence_paths']),int(arm=='shared'))
                    self.assertFalse(any(p.get('received_lexical_articulations_analytic_only') for p in child['evidence_paths']))
                    self.assertFalse(listener['cultural_reference_practices']);self.assertFalse(child['cultural_reference_practices'])
                    self.assertEqual(child['body']['language'],0.)
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world()[1],r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_prospective_room_boundary_and_directed_precedence(self):
        w=blank_world();w['positions']={'maker':'home','listener':'home','other':'workshop'};w['clock']=2
        self.assertIsNone(recursive_encounter_channels(w,'listener','maker','home'))
        post_sourcefree_shared_encounter_field(w,spec(start=4,end=6))
        self.assertIsNone(recursive_encounter_channels(w,'listener','maker','home'))
        self.assertEqual(next_participant_path_boundary(w,10)['at'],4)
        saved=deepcopy(w)
        for q in (spec(start=3,end=5,source='overlap'),spec(start=1,end=3,source='past'),{**spec(start=7,end=8,source='bad'),'visual':1}):
            with self.assertRaises(ValueError):post_sourcefree_shared_encounter_field(w,q)
            self.assertEqual(w,saved)
        w['clock']=4;self.assertTrue(recursive_encounter_channels(w,'listener','maker','home')['audible'])
        self.assertIsNone(recursive_encounter_channels(w,'other','maker','home'))
        directional(w,{'listener':{},'maker':{}})
        self.assertFalse(recursive_encounter_channels(w,'listener','maker','home')['visible'])
        self.assertTrue(recursive_encounter_channels(w,'maker','listener','home')['visible'])
        bad=deepcopy(w);bad['shared_actor_encounter_fields'][0]['spec']['visual']=False
        with self.assertRaises(ValueError):shared_encounter_fields(bad)
        w['clock']=7;self.assertIsNone(recursive_encounter_channels(w,'maker','listener','home'))

if __name__=='__main__':unittest.main()
