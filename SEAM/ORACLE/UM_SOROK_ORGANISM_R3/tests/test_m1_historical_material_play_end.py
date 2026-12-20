"""Actual same-object play / witnessed independent change / possible end.

Run on the joined owner runtime, not the extracted binding fixture.
H168 fixture and incumbent H170 exact option entrance retained.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tests.test_h162_material_play import play_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref,history
from um_sorok_organism.prospective_horizon import received_end_source_standing
from um_sorok_organism.development import InvalidDevelopment


class HistoricalMaterialPlayEnd(unittest.TestCase):
    def arm(self,db,mode):
        state={'read':False,'play':False,'form':False,'trial':False,'offers':[],'bases':[]}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if state['trial']:
                    rows=[q for q in p.get('possible_end_trials',[])
                          if q.get('selected_occasion_terms',{}).get('activity_object_ref')=='tile'
                          and q['operation']=='TURN_OBJECT']
                    state['offers'].extend(rows)
                    if rows and mode!='decline_trial':
                        self.assertEqual(len(rows),1)
                        return {'task':task,'possible_end_trial_id':rows[0]['trial_id']}
                op='INSPECT' if state['read'] else 'TURN_OBJECT'
                rows=[q for q in p.get('practical_options',[])
                      if q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION'
                      and q['operation']==op]
                if rows and (state['read'] or state['play']):
                    return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if state['form'] and p['actor']['id']=='a':
                    bases=p.get('historically_possible_material_play_ends',[])
                    state['bases'].extend(bases)
                    if bases and mode!='decline_end':
                        b=deepcopy(bases[-1])
                        if mode=='forge':b['earlier_participation_ref']='invented'
                        return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END',
                            'possible_object':'Explore the changing coloured surface for its own sake.',
                            'possible_means':['TURN_OBJECT'],'cue_terms':[],
                            'perceived_cue_ref':b['perceived_cue_ref'],
                            'origin_material_object_ref':'tile','material_play_end_basis':b}]}
                return {'task':task,'candidates':[]}
            raise AssertionError(task)
        def reopen():return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        rt=reopen()
        try:
            rt.ledger.initialize(play_world(),[adult('a','A'),adult('b','B'),adult('c','C','workshop')])
            state['read']=True;self.assertEqual(rt.step('a')['status'],'PERFORMED');state['read']=False
            rt.background(3)
            if mode!='no_own_course':
                state['play']=True;self.assertEqual(rt.step('a')['status'],'PERFORMED');state['play']=False
            else:rt.step('a',requested_action='WAIT')
            state['form']=True
            if mode=='forge':
                before=(rt.ledger.world(),rt.ledger.actors(),rt.ledger.events())
                with self.assertRaisesRegex(InvalidDevelopment,'MATERIAL_PLAY_END_NOT_QUALIFIED'):
                    rt.step('b',requested_action='TURN_OBJECT',object_ref=drop_in_ref('evening',4))
                self.assertEqual((rt.ledger.world(),rt.ledger.actors(),rt.ledger.events()),before)
                return
            self.assertEqual(rt.step('b',requested_action='TURN_OBJECT',object_ref=drop_in_ref('evening',4))['status'],'PERFORMED')
            state['form']=False
            actor=rt.ledger.actor('a')[1]
            ends=[q for q in actor['possible_ends'] if 'material_play_end_basis' in q]
            self.assertEqual(bool(state['bases']),mode!='no_own_course')
            self.assertEqual(len(ends),int(mode not in ('no_own_course','decline_end')))
            if ends:
                end=ends[0];b=end['material_play_end_basis']
                self.assertEqual(b['other_as_received'],'b')
                self.assertTrue(received_end_source_standing(actor,end))
                for key,ref in (
                    ('object_encounters',b['earlier_own_encounter']['encounter_ref']),
                    ('object_encounters',b['later_other_encounter']['encounter_ref']),
                    ('participation_history',b['earlier_participation_ref']),
                    ('lived_genesis_episodes',b['earlier_episode_ref'])):
                    cut=deepcopy(actor);cut[key]=[q for q in cut[key] if q['id']!=ref]
                    self.assertFalse(received_end_source_standing(cut,end))
                    self.assertIn(end['id'],[q['id'] for q in cut['possible_ends']])
            self.assertFalse(actor['projects'])
            while rt.ledger.world()[1]['clock']<12:
                rt.background(min(4,12-rt.ledger.world()[1]['clock']))
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        rt=reopen()
        try:
            state['trial']=True
            performed=mode=='accept'
            expected_offers=mode in ('accept','decline_trial')
            self.assertEqual(rt.plan('a').action,'TURN_OBJECT' if performed else 'WAIT')
            self.assertEqual(bool(state['offers']),expected_offers)
            rt.step('a')
            acts=history(rt.ledger.world()[1])[4].get(drop_in_ref('evening',12),{})
            self.assertEqual('a' in acts,performed)
            actor=rt.ledger.actor('a')[1]
            ends=[q for q in actor['possible_ends'] if 'material_play_end_basis' in q]
            self.assertEqual(sum(len(q.get('trial_history',[])) for q in ends),int(performed))
            self.assertFalse(actor['projects'])
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_actual_own_course_and_received_other_change(self):
        for mode in ('accept','decline_trial','decline_end','no_own_course','forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                self.arm(Path(d)/'life',mode)
