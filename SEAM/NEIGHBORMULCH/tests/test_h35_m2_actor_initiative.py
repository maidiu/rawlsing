"""Actor-initiated actual words, independently authored human answer, separate rest."""
from pathlib import Path
from copy import deepcopy
import tempfile, unittest
import test_h34_m2_quiet_company as inherited
import mii
from neighbor_runtime import NeighborEncounter, EncounterRefusal, _current_addressed_reply_basis
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import Attempt, canonical, adult, blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.world import qualified_human_vocal_receipt, IndependentWorldAuthority

WORDS='Would you sit here with me for a little while?'
PRIVATE='I might want company without having to explain myself.'

class ActorInitiative(unittest.TestCase):
    def course(self,db,mode):
        r=ConstitutiveRuntime(str(db));a=adult('a','A');b=adult('b','B')
        # Explicit provisional adult speech organization, not a generated past life.
        a['forms']['speech-habit']={'id':'speech-habit','kind':'MEDIATOR','content':'ordinary address','cues':['visitor'],'enables':['SPEAK'],'scope':{'locations':['home']},'access':'tacit','strength':.8}
        a['body']['rest']=.45;r.ledger.initialize(blank_world(),[a,b]);n=NeighborEncounter(r,'visitor',mii_module=mii)
        n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY','user_conditions':{'home':{'light':'dark' if mode=='dark' else 'lit','sightline':'blocked' if mode=='dark' else 'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'}},'actor_conditions':{who:{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for who in ('a','b')}},request_id='geometry');n.contribute('enter','MOVE',destination='home')
        ctl={'phase':'invite'}
        def cb(task,p):
            if task=='actor_attempt':
                if p['actor']['id']=='a' and ctl['phase']=='invite':
                    choices=[q for q in p.get('addressed_lexical_options',[]) if q.get('grounds_status')=='POSSIBLE_ADDRESSED_LEXICAL_ACT' and q['world_request'].get('addressed_party_ref')=='visitor' and q.get('project_id') is None]
                    if not choices:return {'task':task,'action':'WAIT'}
                    return {'task':task,'practical_option_id':choices[0]['option_id'],'speech_intent':PRIVATE}
                return {'task':task,'action':'REST' if p['actor']['id']=='a' else 'WAIT'}
            if task=='expression':
                if p.get('expression_phase')=='LEXICAL_REALIZATION_BEFORE_EXPERIENCE':return {'task':task,'speech':WORDS}
                return {'task':task,'surface':'Ordinary life.'}
            if task=='development':return {'task':task,'candidates':[]}
            raise AssertionError(task)
        sem=ValidatingSemanticService(CallbackLLMProvider(cb));r.semantic=sem
        try:
            result=n.independent_actor_beat('a');ctl['phase']='later'
            w=r.ledger.world()[1]
            if mode=='dark':
                self.assertEqual(result['attempt'],'SPEAK')
                v=n.private_surface(n.new_private_profile());self.assertNotIn('VOLUNTARILY_ADDRESSED_TO_SELF',canonical(v))
                cue=w['cues'][-1]['id'];before=r.ledger.world()
                with self.assertRaisesRegex(EncounterRefusal,'NO_CURRENT_QUALIFIED_ADDRESSED_WORDS'):n.contribute('answer','WAIT',target_actor_ref='a',reply_to_cue_ref=cue)
                self.assertEqual(before,r.ledger.world());return 'unavailable'
            self.assertEqual(result['attempt'],'SPEAK');self.assertEqual(result['status'],'PERFORMED')
            self.assertEqual(r.ledger.actor('a')[1]['projects'],[])
            view=n.private_surface(n.new_private_profile());signs=[q for q in view['mandatory'] if q.get('spoken_text')==WORDS]
            self.assertEqual(len(signs),1);self.assertEqual(signs[0]['lexical_acquisition_route'],'VOLUNTARILY_ADDRESSED_TO_SELF')
            self.assertNotIn(PRIVATE,canonical(view));cue=signs[0]['source_cue_ref']
            if mode=='absent':
                leave=n.contribute('leave','LEAVE');n.continue_absent_life_until(leave['event_ref'],r.ledger.world()[1]['clock']+1)
                n.contribute('return','MOVE',destination='home')
            elif mode=='expired':r.step('b',requested_action='WAIT')
            if mode in ('absent','expired','wrong','forged'):
                before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                with self.assertRaisesRegex(EncounterRefusal,'NO_CURRENT_QUALIFIED_ADDRESSED_WORDS'):
                    n.contribute('answer','WAIT',target_actor_ref='b' if mode=='wrong' else 'a',reply_to_cue_ref='invented' if mode=='forged' else cue)
                self.assertEqual(before,(r.ledger.world(),r.ledger.actors(),r.ledger.events()))
                return 'refused'
            if mode=='decline':
                n.contribute('decline','SAY',target_actor_ref='a',text='Not now, thank you.')
                n.independent_actor_beat('a');self.assertFalse(r.ledger.world()[1]['relations'].get('rel:a:visitor',{}).get('history'))
                return 'declined'
            before=r.ledger.actors();answer=n.contribute('answer','WAIT',target_actor_ref='a',reply_to_cue_ref=cue)
            self.assertEqual(r.ledger.actors(),before);self.assertEqual(answer['status'],'PERFORMED')
            self.assertTrue(n.contribute('answer','WAIT',target_actor_ref='a',reply_to_cue_ref=cue)['idempotent_replay'])
            w=r.ledger.world()[1];e=r.ledger.events()[-1];a=r.ledger.actor('a')[1]
            attempt=Attempt('a','REST',target='visitor',intention='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE',practical_selection={'selected_human_quiet_ref':answer['event_ref'],'selected_human_quiet_cue_ref':answer['potential_actor_evidence'][0]['cue_ref']})
            q=qualified_human_vocal_receipt(w,a,attempt,e);self.assertIsNotNone(q);self.assertEqual(q['reply_to_actor_utterance']['ledger_ref'],result['receipt'])
            for field in ('cue','public','receipt'):
                ww,ee=deepcopy(w),deepcopy(e)
                if field=='cue':next(x for x in ww['cues'] if x['id']==cue)['spoken_text']='different words'
                elif field=='public':next(x for x in ww['public_history'] if x.get('primary_occurrence_cue_ref')==cue)['target']='b'
                else:ee['envelope']['payload']['reply_to_actor_utterance']['ledger_ref']='forged'
                self.assertIsNone(qualified_human_vocal_receipt(ww,a,attempt,ee),field)
            authority=IndependentWorldAuthority(lambda *args: self.fail('no synthetic human'))
            actual,_,_=authority.resolve(w,before,attempt,committed_human_event=e)
            self.assertEqual(actual.objective_description,'JOINT_ACTIVITY_PERFORMED')
            row=w['relations']['rel:a:visitor']['history'][-1];self.assertEqual(row['initiating_actor_utterance'],q['reply_to_actor_utterance'])
            self.assertTrue(r.verify()['valid']);return 'source qualified'
        finally:r.close()
    def test_actual_actor_words_and_optional_source_bound_answer(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('join','decline','expired','absent','wrong','forged','dark'):
                with self.subTest(mode=mode):print('H35',mode,self.course(Path(d)/mode,mode),flush=True)
