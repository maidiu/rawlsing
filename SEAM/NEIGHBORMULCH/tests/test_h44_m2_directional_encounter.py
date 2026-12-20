"""Actual finite and asymmetric encounter paths across independently continuing life."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
import test_h34_m2_quiet_company as bootstrap
import mii
from neighbor_runtime import NeighborEncounter,EncounterRefusal
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world,canonical
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.world import participant_encounter_channels,next_participant_path_boundary
from test_h43_m2_produced_cultural_life import world_with_forms,geometry,do,produced,FORM
from test_h37_m2_food_production_household import semantic


def path(observer,source,start,end,*,heard=True,seen=True,site='home'):
    return dict(observer=observer,source_actor=source,location=site,from_clock=start,through_clock=end,
        hearing=heard,sound_path='audible' if heard else 'blocked',visual=seen,light='lit',
        sightline='unobstructed' if seen else 'blocked',facing='source' if seen else 'away')

def register(r,rows,ref='actual-directed-physical-paths'):
    return r.register_sourcefree_recursive_encounter_paths({'grade':'SOURCEFREE_TEST_ONLY','source_ref':ref,'paths':rows})

class DirectionalEncounter(unittest.TestCase):
    def test_plural_independent_channels_and_source_bound_reply(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'))
            a,b=adult('a','A'),adult('b','B')
            for x in (a,b):x['forms']['speech-habit']={'id':'speech-habit','kind':'MEDIATOR','content':'ordinary address','cues':['visitor'],'enables':['SPEAK'],'scope':{'locations':['home']},'access':'tacit','strength':.8}
            r.ledger.initialize(blank_world(),[a,b]);n=NeighborEncounter(r,'visitor',mii_module=mii)
            geometry(n,[a,b]);n.contribute('enter','MOVE',destination='home');start=r.ledger.world()[1]['clock']
            try:
                # Direction differs independently for each of the three participants.
                before=r.ledger.actors();register(r,[path('a','visitor',start,start+3,heard=True,seen=False),path('a','visitor',start+4,start+50),path('b','visitor',start,start+50,heard=False,seen=True),path('visitor','a',start,start+3,heard=True,seen=False),path('visitor','a',start+4,start+50),path('visitor','b',start,start+50,heard=False,seen=True)])
                self.assertEqual(before,r.ledger.actors());self.assertEqual(next_participant_path_boundary(r.ledger.world()[1],100)['at'],start+4)
                words='Only an actual acoustic contribution.'
                v=n.contribute('say','SAY',text=words,target_actor_ref='a');w=r.ledger.world()[1];refs={x['cue_ref'] for x in v['potential_actor_evidence']};c=[x for x in w['cues'] if x['id'] in refs]
                a_signs=[x for x in c if x['private_to']=='a'];b_signs=[x for x in c if x['private_to']=='b'];self.assertTrue(a_signs);self.assertFalse(any(x.get('visitor_ref')=='visitor' for x in a_signs));self.assertFalse(any(x['modality']=='auditory' for x in b_signs));self.assertEqual(before,r.ledger.actors())
                surface=n.private_surface(n.new_private_profile());self.assertNotIn('"actor_ref":"a"',canonical(surface));self.assertIn('"actor_ref":"b"',canonical(surface))
                def cb(task,p):
                    if task=='actor_attempt':
                        opts=[q for q in p.get('addressed_lexical_options',[]) if q.get('grounds_status')=='POSSIBLE_ADDRESSED_LEXICAL_ACT' and q['world_request'].get('addressed_party_ref')=='visitor' and q.get('project_id') is None]
                        return {'task':task,'practical_option_id':opts[0]['option_id'],'speech_intent':'private intention not words'} if opts else {'task':task,'action':'WAIT'}
                    if task=='expression':return {'task':task,'speech':'Shall we sit?'} if p.get('expression_phase')=='LEXICAL_REALIZATION_BEFORE_EXPERIENCE' else {'task':task,'surface':'Ordinary life.'}
                    if task=='development':return {'task':task,'candidates':[]}
                    raise AssertionError(task)
                r.semantic=ValidatingSemanticService(CallbackLLMProvider(cb))
                # b sees visitor, visitor sees b but cannot hear b's actual words.
                result=n.independent_actor_beat('b');self.assertEqual(result['attempt'],'SPEAK');w=r.ledger.world()[1];cue=w['cues'][-1]['id'];surf=canonical(n.private_surface(n.new_private_profile()));self.assertNotIn('Shall we sit?',surf);self.assertNotIn('private intention',surf)
                with self.assertRaisesRegex(EncounterRefusal,'NO_CURRENT_QUALIFIED_ADDRESSED_WORDS'):n.contribute('bad-reply','WAIT',target_actor_ref='b',reply_to_cue_ref=cue)
                # Time changes independent physical reachability, without generating an experience.
                r.step('a',requested_action='WAIT');r.step('a',requested_action='WAIT');self.assertGreaterEqual(r.ledger.world()[1]['clock'],start+4)
                result=n.independent_actor_beat('a');self.assertEqual(result['attempt'],'SPEAK');surf=n.private_surface(n.new_private_profile());s=[x for x in surf['mandatory'] if x.get('spoken_text')=='Shall we sit?'];self.assertEqual(len(s),1);self.assertEqual(s[0]['lexical_acquisition_route'],'VOLUNTARILY_ADDRESSED_TO_SELF');self.assertNotIn('private intention',canonical(surf));n.contribute('actual-reply','WAIT',target_actor_ref='a',reply_to_cue_ref=s[0]['source_cue_ref'])
                bad=deepcopy(r.ledger.world()[1]);bad['recursive_encounter_paths'][0]['visual']=True
                with self.assertRaisesRegex(ValueError,'ENCOUNTER_PATH_SOURCE_SEVERED'):participant_encounter_channels(bad,'a','visitor','home',audible=True,visible=True)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_cultural_world_absence_path_expiry_and_actual_return(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'w');r=ConstitutiveRuntime(db,semantic=semantic({}));w,people=world_with_forms();w['sites']['workshop']['stock']=4;r.ledger.initialize(w,people);n=NeighborEncounter(r,'visitor',mii_module=mii);geometry(n,people)
            try:
                self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED');obj=produced(r)
                n.contribute('enter','MOVE',destination='home');n.contribute('visit','MOVE',destination='workshop');clock=r.ledger.world()[1]['clock']
                register(r,[path('father','visitor',clock,clock+2,site='workshop'),path('visitor','father',clock,clock+2,site='workshop')]);
                self.assertEqual(n.contribute('mark','MARK_OBJECT',target_object_ref=obj,destination='wave')['status'],'PERFORMED');n.contribute('leave','LEAVE');dep=r.ledger.world()[1]['neighbor_user_events'][-1];start=r.ledger.world()[1]['clock'];hist=deepcopy(r.ledger.world()[1]['public_history'])
                out=n.continue_absent_life_until(dep['event_ref'],start+10,max_segments=100);self.assertEqual(out['status'],'AT_OR_PAST_ABSENCE_TARGET');w=r.ledger.world()[1];self.assertEqual(w['public_history'][:len(hist)],hist);self.assertTrue(all(e['actor']!='visitor' for e in w['public_history'][len(hist):]));self.assertEqual(w['neighbor_user_events'][-1]['event_ref'],dep['event_ref']);self.assertEqual(participant_encounter_channels(w,'visitor','father','workshop',audible=True,visible=True),(False,False));self.assertTrue(r.verify()['valid'])
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=semantic({}));n=NeighborEncounter(r,'visitor',mii_module=mii)
            try:
                n.contribute('return','MOVE',destination='home');n.contribute('back','MOVE',destination='workshop');view=n.private_surface(n.new_private_profile());self.assertNotIn('"actor_ref":"father"',canonical(view));n.contribute('look','LOOK',target_object_ref=obj);view=n.private_surface(n.new_private_profile(),command='look',target=obj);self.assertIn('wave',canonical(view));self.assertTrue(r.verify()['valid'])
            finally:r.close()
if __name__=='__main__':unittest.main()
