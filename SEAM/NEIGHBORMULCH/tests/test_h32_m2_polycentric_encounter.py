"""NEIGHBOR's finite present surface consumes independent ordinary activity.
Actual CO runtime, existing P6 MII, controlled sourcefree semantic decisions.
No human inference, new world, or retrospective fabrication of experience.
"""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
import sys
ROOT=Path(__file__).resolve().parents[3]
for path in (ROOT/'SEAM'/'ORACLE'/'UM_SOROK_ORGANISM_R3',
             ROOT/'WORKER_RETURNS'/'SOROK-P6-ONE-LIVING-HOUSE-R1',
             ROOT/'SEAM'/'NEIGHBORMULCH'):
    sys.path.insert(0,str(path))
import mii
from neighbor_runtime import (NeighborEncounter, EncounterRefusal,
    _exact_current_actor_occurrence, _secondary_ordinary_occurrences, _own_vocal_coordination)
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.types import adult, blank_world, canonical

PRIVATE='PRIVATE: not a description of why this person acts.'
AUTHORED='I saw you practicing; I thought it looked enjoyable.'

class PolycentricEncounter(unittest.TestCase):
    def build(self, *, see=True, hear=True, place='home', ensemble=False, human_song=False):
        tmp=tempfile.TemporaryDirectory(prefix='h32_neigh_');self.addCleanup(tmp.cleanup)
        db=str(Path(tmp.name)/'life.sqlite'); state={'phase':'ordinary','reply':'MAKE_SPACE', 'op':'REST', 'received':[], 'actual':[], 'remember':False}
        def cb(task,p):
            aid=p.get('actor',{}).get('id');phase=state['phase']
            if task=='expression':return {'task':task,'surface':'An unqualified generated narrative.'}
            if task=='development':
                if aid=='a':
                    state['received'].append(deepcopy(p['experience']))
                    q=p.get('historically_possible_focal_encounter_memory')
                    if phase=='receive' and state['remember'] and q:
                        return {'task':task,'candidates':[{'kind':'MEMORY','focal_encounter_ref':q['focal_encounter_ref'],
                            'content':'The visitor said my practicing looked enjoyable; that is their account, not proof of my feeling.',
                            'cue_terms':['practice']}]}
                return {'task':task,'candidates':[]}
            if task=='actor_attempt':
                if p.get('requesting_actor'):
                    action=state['reply'] if aid=='b' else 'WAIT'
                    return {'task':task,'action':action}
                if aid!='a':return {'task':task,'action':'WAIT'}
                if phase=='ensemble':
                    rows=p.get('ensemble_options',[])
                    self.assertEqual(len(rows),1,rows)
                    return {'task':task,'practical_option_id':rows[0]['option_id']}
                if phase in ('joint','human_song'):
                    target='visitor' if phase=='human_song' else 'b'
                    rows=[q for q in p['practical_options'] if q['operation']=='SING' and q['world_request'].get('addressed_party_ref')==target]
                    # Older generic route may require a target-bearing project.
                    if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                    if phase=='human_song':return {'task':task,'action':'SING','project_id':'human-song'}
                    return {'task':task,'action':'SING','project_id':'song'}
                if phase=='receive':
                    opts=[x for x in p.get('focal_encounter_options',[]) if x.get('encounter_kind')=='DIRECTED_VISITOR_SPEECH']
                    if opts:return {'task':task,'action':'ORIENT','focal_encounter_id':opts[0]['attention_id']}
                    return {'task':task,'action':'WAIT'}
                rows=[q for q in p['practical_options'] if q['operation']==state['op'] and q.get('project_id')=='ordinary']
                if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':state['op']}
            raise AssertionError(task)
        semantic=ValidatingSemanticService(CallbackLLMProvider(cb))
        rt=ConstitutiveRuntime(db,semantic=semantic);self.addCleanup(lambda: rt.close())
        a=adult('a','A',place);b=adult('b','B',place);c=adult('c','C',place)
        a['projects']=[{'id':'song','object':'ordinary musical activity','means':['SING'],'status':'active','priority':.7,
                        **({} if ensemble else {'addressed_party_ref':'b'})}]
        a['projects'].append({'id':'ordinary','object':'ordinary activity and livelihood','means':['WORK','PRACTICE','REST','EAT','MAKE_OBJECT','REPAIR'],'status':'active','priority':.5})
        b['projects']=[{'id':'other-song','object':'own musical activity','means':['SING','MAKE_SPACE','JOIN'],'status':'active','priority':.5}]
        if human_song:a['projects'].append({'id':'human-song','object':'possible shared vocal activity','means':['SING'],'status':'active','priority':.6,'addressed_party_ref':'visitor'})
        a['self_model']={'private':PRIVATE}
        for person in (a,b,c):person['body'].update(rest=1.,nutrition=.85)
        people=[a,b,c] if ensemble else [a,b]
        rt.ledger.initialize(blank_world(),people)
        n=NeighborEncounter(rt,'visitor',mii_module=mii)
        n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY',
            'user_conditions':{loc:{'light':'lit' if see else 'dark','sightline':'unobstructed' if see else 'blocked',
                'hearing':hear,'sound_path':'audible' if hear else 'blocked','legibility':'readable'} for loc in ('home','workshop')},
            'actor_conditions':{p['id']:{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for p in people}},request_id='geometry')
        return rt,n,db,state,semantic

    def signs(self,n,profile):
        before=(n.runtime.ledger.world(),n.runtime.ledger.actors(),n.runtime.verify()['events'])
        view=n.private_surface(profile)
        self.assertEqual(before,(n.runtime.ledger.world(),n.runtime.ledger.actors(),n.runtime.verify()['events']))
        self.assertNotIn(PRIVATE,canonical(view))
        signs=[s for s in view['mandatory'] if s['kind']=='CO_PUBLIC_OCCURRENCE']
        self.assertNotIn('An unqualified generated narrative.',canonical(signs))
        return signs

    def test_ordinary_life_precedes_and_outlasts_visitor(self):
        rt,n,db,state,sem=self.build(place='workshop')
        state['op']='WORK';prior=n.independent_actor_beat('a');self.assertEqual(prior['status'],'PERFORMED')
        w0=rt.ledger.world()[1];self.assertEqual(len(w0['material_claims']),1)
        arrival=n.contribute('enter','MOVE',destination='workshop');self.assertEqual(arrival['status'],'PERFORMED')
        profile=n.new_private_profile();self.assertEqual(self.signs(n,profile),[])
        # Continue without a visitor choosing whose action or what action.
        target=rt.ledger.world()[1]['clock']+1
        view=n.continue_present_life_until(arrival['event_ref'],target,profile=profile)
        self.assertEqual(view['beats_committed_this_call'],1)
        self.assertEqual(len(rt.ledger.world()[1]['material_claims']),2)
        signs=[x for x in view['new_present_surfaces'][0]['visitor_surface']['mandatory'] if x['kind']=='CO_PUBLIC_OCCURRENCE']
        self.assertEqual([x['text'] for x in signs],['Someone is working nearby.'])
        self.assertNotIn(prior['receipt'],canonical(view))
        self.assertNotIn('wage',canonical(signs).lower())
        before=deepcopy(rt.ledger.actors());count=rt.verify()['events']
        self.assertEqual(n.continue_present_life_until(arrival['event_ref'],target,profile=profile)['beats_committed_this_call'],0)
        self.assertEqual(rt.ledger.actors(),before);self.assertEqual(rt.verify()['events'],count)
        leave=n.contribute('leave','LEAVE');self.assertEqual(leave['status'],'PERFORMED')
        with self.assertRaisesRegex(EncounterRefusal,'USER_NOT_PRESENT'):n.private_surface(profile)
        state['op']='REST';end=rt.ledger.world()[1]['clock']+1
        absent=n.continue_absent_life_until(leave['event_ref'],end)
        self.assertTrue(absent['new_world_events']);self.assertNotIn('visitor_surface',absent)
        path=Path(db).with_suffix('.mii.json');n.save_private_profile(path,profile)
        cold=ConstitutiveRuntime(db,semantic=sem);self.addCleanup(cold.close);nn=NeighborEncounter(cold,'visitor',mii_module=mii)
        p=nn.load_private_profile(path);self.assertEqual(p,profile)
        self.assertEqual(nn.contribute('return','MOVE',destination='workshop')['status'],'PERFORMED')
        ret=nn.private_surface(p);self.assertTrue(ret['return_context']['intervening_life_not_disclosed'])
        self.assertEqual([x for x in ret['mandatory'] if x['kind']=='CO_PUBLIC_OCCURRENCE'],[])
        self.assertEqual(nn.independent_actor_beat('a')['status'],'PERFORMED')
        self.assertEqual([s['text'] for s in self.signs(nn,p)],['Someone is resting nearby.'])
        self.assertTrue(cold.verify()['valid'])

    def test_ensemble_independent_modalities_and_nonparticipation(self):
        for see,hear,reply in ((True,True,'MAKE_SPACE'),(False,True,'MAKE_SPACE'),(True,False,'MAKE_SPACE'),
                               (True,True,'SING'),(True,True,'WAIT'),(True,True,'REFUSE')):
            with self.subTest(see=see,hear=hear,reply=reply):
                rt,n,db,state,sem=self.build(see=see,hear=hear,ensemble=True)
                n.contribute('enter','MOVE',destination='home');p=n.new_private_profile()
                state.update(phase='ensemble',reply=reply)
                out=n.independent_actor_beat('a');self.assertEqual(out['status'],'PERFORMED')
                w=rt.ledger.world()[1];history=rt.ledger.events();ev,pub,cue=_exact_current_actor_occurrence(w,history,rt.world_id)
                self.assertTrue(ev);self.assertEqual(len(w['ensemble_occurrences']),1)
                signs=self.signs(n,p);secondary=[x for x in signs if x['source']=='EXISTING_CO_ENSEMBLE_CONTRIBUTION_SIGN']
                wanted=hear if reply=='SING' else see if reply in ('MAKE_SPACE','REFUSE') else False
                self.assertEqual(len(secondary),int(wanted),signs)
                self.assertEqual(len(signs),int(hear)+int(wanted))
                self.assertEqual(len({x['source_cue_ref'] for x in signs}),len(signs))
                if secondary:
                    self.assertEqual(secondary[0]['source_event_ref'],out['receipt'])
                    self.assertNotIn('actor_ref',secondary[0]);self.assertEqual(secondary[0]['interpretation'],'NONE')
                    # Detached read-side adversarial source cuts; never mutate the ledger.
                    ref=secondary[0]['source_cue_ref'];bad=deepcopy(w)
                    bad['cues']=[x for x in bad['cues'] if x['id']!=ref]
                    self.assertEqual(_secondary_ordinary_occurrences(bad,ev,pub,cue,location='home',audible=hear,visible=see),[])
                    bad=deepcopy(w);bad['ensemble_occurrences']=[]
                    self.assertEqual(_secondary_ordinary_occurrences(bad,ev,pub,cue,location='home',audible=hear,visible=see),[])
                self.assertTrue(rt.verify()['valid'])
                print('H32 ensemble',see,hear,reply,[s['text'] for s in signs],flush=True)

    def test_dyadic_contribution_is_not_principal_activity(self):
        for reply in ('MAKE_SPACE','SING','WAIT','REFUSE'):
            with self.subTest(reply=reply):
                rt,n,db,state,sem=self.build();n.contribute('enter','MOVE',destination='home');p=n.new_private_profile()
                state.update(phase='joint',reply=reply)
                out=n.independent_actor_beat('a')
                signs=self.signs(n,p);secondary=[s for s in signs if s['source']=='EXISTING_CO_INDEPENDENT_COACTOR_SIGN']
                performed=reply in ('MAKE_SPACE','SING')
                self.assertEqual(out['status'],'PERFORMED' if performed else 'PARTIAL')
                self.assertEqual(len(secondary),int(performed),signs)
                if performed:
                    self.assertEqual(secondary[0]['source_event_ref'],out['receipt'])
                    w=rt.ledger.world()[1];ev,pub,cue=_exact_current_actor_occurrence(w,rt.ledger.events(),rt.world_id)
                    broken=deepcopy(pub);broken['coactor_contribution_cue_refs']=[]
                    self.assertEqual(_secondary_ordinary_occurrences(w,ev,broken,cue,location='home',audible=True,visible=True),[])
                self.assertTrue(rt.verify()['valid'])
                print('H32 dyad',reply,out['status'],[s['text'] for s in signs],flush=True)

    def test_authored_vocal_contribution_and_independent_response(self):
        for see,hear,join in ((True,True,True),(False,True,True),(True,False,True),(True,True,False)):
            with self.subTest(see=see,hear=hear,join=join):
                rt,n,db,state,sem=self.build(see=see,hear=hear,human_song=True)
                n.contribute('enter','MOVE',destination='home');p=n.new_private_profile()
                before=rt.ledger.actors();own=n.contribute('sing','SING',target_actor_ref='a');self.assertEqual(own['status'],'PERFORMED' if see else 'BLOCKED')
                self.assertEqual(rt.ledger.actors(),before)
                actual_join=see and join
                state.update(phase='human_song' if actual_join else 'ordinary',op='REST')
                out=n.independent_actor_beat('a');self.assertEqual(out['status'],'PERFORMED')
                w=rt.ledger.world()[1];history=rt.ledger.events();ev,pub,cue=_exact_current_actor_occurrence(w,history,rt.world_id)
                signs=self.signs(n,p);joint=[s for s in signs if s.get('coordination_route')]
                self.assertEqual(len(joint),int(see and hear and join),signs)
                if actual_join:
                    self.assertEqual(ev['envelope']['payload']['actual']['human_vocal_event_ref'],own['event_ref'])
                    self.assertEqual(len(w['relations']['rel:a:visitor']['history']),1)
                    self.assertIn(own['event_ref'],canonical(state['received'][-1]))
                else:
                    self.assertIsNone(ev['envelope']['payload']['actual'].get('human_vocal_event_ref'))
                    self.assertNotIn('rel:a:visitor',w['relations'])
                if joint:
                    self.assertEqual(joint[0]['own_contribution_ref'],own['event_ref'])
                    self.assertTrue(joint[0]['coordination_not_shared_meaning_or_future_assent'])
                    broken=deepcopy(w);broken['relations'].pop('rel:a:visitor')
                    self.assertEqual(_own_vocal_coordination(broken,history,ev,pub,cue,'visitor','home'),{})
                    self.assertEqual(_own_vocal_coordination(w,[e for e in history if e['id']!=own['receipt']],ev,pub,cue,'visitor','home'),{})
                    path=Path(db).with_suffix('.mii.json');n.save_private_profile(path,p)
                    cold=ConstitutiveRuntime(db,semantic=sem);self.addCleanup(cold.close);nn=NeighborEncounter(cold,'visitor',mii_module=mii)
                    cold_signs=self.signs(nn,nn.load_private_profile(path));self.assertEqual(cold_signs,signs)
                self.assertTrue(rt.verify()['valid'])
                print('H32 human vocal',see,hear,join,[s.get('coordination_route') for s in signs],flush=True)

    def test_reciprocal_user_authorship_after_visible_activity(self):
        for remember in (True,False):
            with self.subTest(remember=remember):
                rt,n,db,state,sem=self.build();n.contribute('enter','MOVE',destination='home');p=n.new_private_profile()
                state['op']='PRACTICE';out=n.independent_actor_beat('a');self.assertEqual(out['status'],'PERFORMED')
                self.assertEqual([s['text'] for s in self.signs(n,p)],['Someone is practicing nearby.'])
                before=rt.ledger.actors();own=n.contribute('remark','SAY',text=AUTHORED,target_actor_ref='a')
                self.assertEqual(own['status'],'PERFORMED');self.assertEqual(rt.ledger.actors(),before)
                self.assertEqual(n.contribute('remark','SAY',text=AUTHORED,target_actor_ref='a')['receipt'],own['receipt'])
                with self.assertRaisesRegex(EncounterRefusal,'REQUEST_REPLAY_CHANGED_PAYLOAD'):
                    n.contribute('remark','SAY',text='I never said that.',target_actor_ref='a')
                state.update(phase='receive',remember=remember);after=n.independent_actor_beat('a');self.assertEqual(after['attempt'],'ORIENT')
                ex=state['received'][-1];self.assertIn(AUTHORED,canonical(ex));self.assertNotIn('visitor_psyche',canonical(rt.ledger.world()[1]))
                memories=rt.snapshot('a')['memories'];self.assertEqual(len(memories),int(remember));self.assertEqual(rt.snapshot('b')['memories'],[])
                if remember:self.assertIn('not proof of my feeling',canonical(memories))
                self.assertNotIn('not proof of my feeling',canonical(n.private_surface(p)))
                cold=ConstitutiveRuntime(db,semantic=sem);self.addCleanup(cold.close);self.assertEqual(cold.snapshot('a')['memories'],memories)
                self.assertTrue(rt.verify()['valid'])
                print('H32 personal receipt and optional memory',remember,len(memories),flush=True)

if __name__=='__main__':unittest.main()
