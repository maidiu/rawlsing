"""POD44: open social exploration does not transfer an Other's response."""
import copy
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.constitution import compose,materialize,actor_access
from um_sorok_organism.social_vocal_development import qualified_ordinary_vocal_ancestry
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService


class OpenSocialCorrespondence(unittest.TestCase):
    def arm(self,db,mode):
        stage={'action':'SIGNAL','other':None,'notice':False,'reply':'SPEAK'};issued=[]
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
            if task=='development':
                if stage['notice'] and p['experience']['actor']=='nadia':
                    stage['notice']=False;e=p['experience'];sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_signal' and c.get('actual_independent_speech_response'))
                    return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','perceived_cue_ref':sign['id'],
                        'possible_object':'Another vocal exchange.','possible_means':['SIGNAL'],'cue_terms':['performed_signal']}]}
                if stage['action']=='OPEN' and p['experience']['actor']=='nadia' and mode in ('coordinate','coordinate_forge'):
                    rows=p.get('historically_possible_social_vocal_development',[]);self.assertEqual(len(rows),1)
                    if mode=='coordinate_forge':rows=[dict(rows[0],later_actual_vocal_turn_ref='invented')]
                    return {'task':task,'candidates':rows}
                return {'task':task,'candidates':[]}
            if task!='actor_attempt':raise AssertionError(task)
            if p['actor']['id']!='nadia':return {'task':task,'action':stage['reply'] if p.get('requesting_actor') else 'REST'}
            if stage['action']=='SOLO':
                rows=[o for o in p['options'] if o['action']=='SING' and 'ACQUIRED_SOCIAL_VOCAL_POWER_AVAILABLE_FOR_OWN_EXPLORATION' in o.get('historical_support_statuses',[])]
                return {'task':task,'action':'SING' if rows else 'WAIT'}
            if stage['action']=='OPEN':
                rows=[t for t in p['possible_end_trials'] if t.get('open_situated_correspondence_basis',{}).get('current_other_ref')=='mother'];self.assertEqual(len(rows),1);issued.extend(rows)
                if mode=='abstain':return {'task':task,'action':'WAIT'}
                return {'task':task,'possible_end_trial_id':rows[0]['trial_id'] if mode!='forge' else 'invented'}
            if stage['other']:
                rows=[a for a in p['practical_options'] if a.get('grounds_status')=='PREPROJECT_ORDINARY_VOCAL_EXPLORATION' and a['world_request']['addressed_party_ref']==stage['other']];self.assertEqual(len(rows),1)
                return {'task':task,'practical_option_id':rows[0]['option_id']}
            return {'task':task,'action':stage['action']}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));rt=ConstitutiveRuntime(db,semantic=svc)
        try:
            adults=[adult('father','Father'),adult('mother','Mother')]
            for person in adults:person['projects']=[{'id':'vocal:'+person['id'],'object':'vocal activity','means':['SPEAK'],'priority':.2,'cue_terms':['home'],'status':'active'}]
            rt.ledger.initialize(blank_world(),[newborn('nadia','Nadia'),*adults]);rt.step('nadia')
            a=rt.ledger.actor('nadia')[1];ref=next(r['id'] for r in a['power_exercises'] if r.get('actor_selected_preproject_exercise'));clock=rt.ledger.world()[1]['clock']
            source=rt.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home','start_clock':clock,'end_clock':clock+180,'max_hours_per_active_day':1,'description':'bounded ordinary bodily exploration','operation':'SIGNAL','preproject_exercise_ref':ref})
            rt.background(180,[{'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home','source_ref':source['source_ref'],'hours_per_active_day':1,'provisional_exposure_fraction':1.,'operation':'SIGNAL','mode':'SOLO_COMPONENT_PRACTICE','preproject_exercise_ref':ref}])
            stage.update(other='father',notice=True);self.assertEqual(rt.step('nadia')['coactor'],'SPEAK');self.assertEqual(len(rt.ledger.actor('nadia')[1]['possible_ends']),1)
            rt.background(14);a=rt.ledger.actor('nadia')[1];w=rt.ledger.world()[1]
            def trials(actor,world=w):return [t for o in compose(materialize(actor,world),actor_access(actor,world)).candidate_actions for t in o.get('possible_end_trials',[]) if 'current_other_ref' in t.get('open_situated_correspondence_basis',{})]
            self.assertEqual([t['open_situated_correspondence_basis']['current_other_ref'] for t in trials(a)],['mother'])
            for field in ('vocal_turn_experiences','practice_exposures','participation_history','lived_genesis_episodes','evidence_paths'):
                cut=copy.deepcopy(a);cut[field]=[];self.assertEqual(trials(cut),[],field)
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        stage.update(action='OPEN',other=None,reply='REFUSE' if mode=='refuse' else 'SPEAK');cold=ConstitutiveRuntime(db,semantic=svc)
        try:
            if mode in ('forge','coordinate_forge'):
                with self.assertRaises(ValueError):cold.step('nadia')
                self.assertEqual(cold.ledger.actor('nadia')[1],a);self.assertEqual(cold.ledger.world()[1],w);return
            r=cold.step('nadia');now=cold.ledger.actor('nadia')[1];self.assertEqual(r['attempt'],'WAIT' if mode=='abstain' else 'SIGNAL')
            history=now['possible_ends'][0].get('trial_history',[])
            if mode=='abstain':self.assertEqual(history,[])
            else:
                self.assertEqual(len(history),1);self.assertEqual(history[0]['open_situated_correspondence_basis'],issued[0]['open_situated_correspondence_basis'])
                self.assertEqual(r['coactor'],'REFUSE' if mode=='refuse' else 'SPEAK')
                self.assertEqual(r['status'],'PARTIAL' if mode=='refuse' else 'PERFORMED')
            self.assertEqual(now['possible_ends'][0]['status'],'POSSIBLE_NOT_ACQUIRED_MOTIVE');self.assertEqual(now['projects'],[]);self.assertTrue(cold.verify()['valid'])
            acquired=mode=='coordinate';self.assertEqual(now['body']['language'],.07 if acquired else 0)
            self.assertEqual(len(now['vocal_turn_experiences']),2 if mode in ('admit','coordinate') else 1)
            if mode in ('admit','coordinate'):
                self.assertEqual(now['vocal_turn_experiences'][-1]['open_social_trial_basis'],history[0]['open_situated_correspondence_basis'])
            self.assertEqual(bool(now['vocal_coordination_practices']),acquired)
            if acquired:
                world=cold.ledger.world()[1]
                self.assertTrue(qualified_ordinary_vocal_ancestry(now,'home',world['clock']+1))
                for field in ('possible_ends','participation_history','lived_genesis_episodes','evidence_paths','vocal_turn_experiences'):
                    cut=copy.deepcopy(now);cut[field]=[];self.assertFalse(qualified_ordinary_vocal_ancestry(cut,'home',world['clock']+1),field)
                cut=copy.deepcopy(now);cut['possible_ends'][0]['trial_history']=[]
                self.assertFalse(qualified_ordinary_vocal_ancestry(cut,'home',world['clock']+1))
                self.assertTrue(now['vocal_coordination_practices'])
            stage['action']='SOLO';cold.background(1)
            result=cold.step('nadia');self.assertEqual(result['attempt'],'SING' if acquired else 'WAIT');self.assertTrue(cold.verify()['valid'])
        finally:cold.close()

    def test_open_social_trial_preserves_independent_other(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('admit','refuse','abstain','forge'):
                with self.subTest(mode=mode):self.arm(str(Path(d)/(mode+'.db')),mode)

    def test_open_answered_trial_can_mediate_later_own_vocal_exercise(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('coordinate','coordinate_forge'):
                with self.subTest(mode=mode):self.arm(str(Path(d)/(mode+'.db')),mode)
