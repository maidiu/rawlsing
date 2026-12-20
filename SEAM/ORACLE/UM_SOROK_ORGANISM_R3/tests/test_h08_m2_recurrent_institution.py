"""Collective reproduction of access, not a permanent one-shot institutional change."""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import blank_world,adult,newborn
from um_sorok_organism.institutional_reproduction import finite_hall_state,hall_petition_available
from um_sorok_organism.material_conjunction import admit_authored_structural_history,evaluate_material_conjunction
from um_sorok_organism.continuity_clock import next_discontinuity
import test_h05_m2_institutional_practice as hall

class RecurrentInstitution(unittest.TestCase):
    def setup_life(self,rt,duration=15,loan=False):
        w=blank_world();board=w['institutions']['hall_board'];board['members']=['teacher']
        board['petition_procedure'].update(public_window_ticks=duration,source_ref='fictional:renewed-hall',posted_at=['home','hall'])
        if loan:
            w['sites']['hall'].update(stock=8,material_use_grants=['teacher'])
            board['artifact_loan_charter']={'id':'hall-loan','source_ref':'fictional:hall-loan','duration_ticks':100,'lenders':['teacher'],'destinations':['hall','home']}
        n=newborn('nadia','Nadia');n['body'].update(motor=.45,rest=.9)
        n['projects']=[{'id':'practice','object':'movement practice','means':['PRACTICE'],'status':'active'}]
        actors=[n,adult('teacher','Teacher'),adult('boarder','Boarder'),adult('other','Other')]
        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'fictional:renewed-hall','positions':[],
              'rules':[{'id':'hall-practice-permission','operation':'PRACTICE','location':'hall','source_ref':'fictional:renewed-hall','effective_from':0,'effective_until':None,'all_of':[{'kind':'HAS_SITE_PERMISSION'}]}]}
        admit_authored_structural_history(w,{a['id'] for a in actors},spec)
        rt.ledger.initialize(w,actors,source_seals=[('renewal_charter','FICTIONAL_WORLD_CONDITIONING',board['petition_procedure']),('structural','FICTIONAL_WORLD_CONDITIONING',spec)])
    def w(self,rt):return rt.ledger.world()[1]
    def act(self,rt,a,op,**kw):return rt.step(a,requested_action=op,**kw)['status']
    def sign(self,rt,a):return self.act(rt,a,'SIGN_HALL_PETITION')
    def gate(self,rt):return evaluate_material_conjunction(self.w(rt),'nadia','hall','PRACTICE')['decision']
    def test_actual_renewal_and_absent_people(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'life.db';rt=hall.InstitutionalPractice().runtime(db)
            try:
                self.setup_life(rt)
                self.assertEqual(self.act(rt,'teacher','OPEN_HALL'),'BLOCKED')
                self.assertEqual(self.sign(rt,'teacher'),'PERFORMED');self.assertEqual(self.sign(rt,'teacher'),'BLOCKED')
                self.assertEqual(self.w(rt)['sites']['hall']['access'],'controlled')
                self.assertEqual(self.sign(rt,'boarder'),'PERFORMED');first=finite_hall_state(self.w(rt))['active'];self.assertIsNotNone(first)
                self.assertEqual(self.act(rt,'nadia','MOVE',object_ref='hall'),'PERFORMED');self.assertEqual(self.act(rt,'nadia','PRACTICE'),'PERFORMED')
                self.assertEqual(self.act(rt,'teacher','DENY_HALL'),'BLOCKED')
                self.assertEqual(self.sign(rt,'other'),'BLOCKED')
                w=self.w(rt);now=w['clock'];remaining=first['effective_until']+1-now
                self.assertGreater(remaining,0)
                src=rt.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'hall','start_clock':now,'end_clock':now+remaining+10,'max_hours_per_active_day':1,'description':'institutionally enabled practice'})['source_ref']
                process={'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'hall','source_ref':src,'operation':'PRACTICE','mode':'SOLO_COMPONENT_PRACTICE','hours_per_active_day':1,'provisional_exposure_fraction':1.}
                w=self.w(rt) # registration is a real committed source event
                with self.assertRaisesRegex(ValueError,'HISTORICAL_TIME_SPLIT_AT_STRUCTURAL_GATE'):rt.background(remaining+1,[process])
                self.assertEqual(self.w(rt),w)
                rt.background(remaining,[process]);self.assertEqual(self.gate(rt),'BLOCKED')
                self.assertEqual(self.w(rt)['positions']['nadia'],'hall') # no fictitious expulsion
                self.assertEqual(self.act(rt,'other','MOVE',object_ref='hall'),'BLOCKED')
                count=len(rt.snapshot('nadia')['practice_exposures']);held=rt.background(1,[process])['period'];self.assertTrue(held['structurally_withheld_processes']);self.assertEqual(len(rt.snapshot('nadia')['practice_exposures']),count)
                self.assertEqual(self.sign(rt,'teacher'),'PERFORMED');self.assertEqual(self.w(rt)['sites']['hall']['access'],'controlled')
                rt.close();rt=hall.InstitutionalPractice().runtime(db)
                self.assertEqual(self.sign(rt,'teacher'),'BLOCKED');self.assertEqual(self.sign(rt,'other'),'PERFORMED')
                state=finite_hall_state(self.w(rt));self.assertEqual(len(state['openings']),2);self.assertNotEqual(state['active']['id'],first['id']);self.assertEqual(state['openings'][0],first)
                self.assertEqual(state['active']['objective_signer_refs'],['other','teacher']);self.assertIn(state['active']['id'],evaluate_material_conjunction(self.w(rt),'nadia','hall','PRACTICE')['readset']);self.assertEqual(self.gate(rt),'PERMITTED_BY_ALL_RULES');self.assertEqual(self.act(rt,'nadia','PRACTICE'),'PERFORMED');self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
    def test_exact_contribution_and_expiry_without_actor_action(self):
        with tempfile.TemporaryDirectory() as d:
            rt=hall.InstitutionalPractice().runtime(Path(d)/'life.db')
            try:
                self.setup_life(rt,5);self.sign(rt,'teacher');self.sign(rt,'boarder');w=self.w(rt);state=finite_hall_state(w);at=state['active']['effective_until']+1
                for mode in ('missing','duplicate','changed_charter','removed_charter','missing_policy','duplicated_occurrence'):
                    bad=deepcopy(w);board=bad['institutions']['hall_board']
                    if mode=='missing':bad['public_history']=[x for x in bad['public_history'] if x.get('hall_petition_signature_ref')!=state['active']['signature_refs'][0]]
                    elif mode=='duplicate':board['hall_petition_signatures'].append(deepcopy(board['hall_petition_signatures'][0]))
                    elif mode=='changed_charter':board['petition_procedure']['public_window_ticks']=6
                    elif mode=='removed_charter':del board['petition_procedure']['public_window_ticks']
                    elif mode=='duplicated_occurrence':bad['public_history'].append(deepcopy(bad['public_history'][0]))
                    else:board['rule_history']=[]
                    before=deepcopy(bad)
                    with self.assertRaisesRegex(ValueError,'FINITE_HALL_'):finite_hall_state(bad)
                    self.assertEqual(bad,before)
                while self.w(rt)['clock']<at:
                    result=rt.advance_to_discontinuity(horizon=at-self.w(rt)['clock'],processes=[])
                    self.assertIsNone(result['high_resolution_actor_event'])
                self.assertEqual(self.w(rt)['clock'],at);self.assertEqual(self.w(rt)['sites']['hall']['access'],'controlled');self.assertTrue(hall_petition_available(self.w(rt),'teacher','home'));self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
    def test_closure_changes_actual_custody_return_conditions(self):
        with tempfile.TemporaryDirectory() as d:
            rt=hall.InstitutionalPractice().runtime(Path(d)/'life.db')
            try:
                self.setup_life(rt,18,loan=True)
                self.sign(rt,'teacher');self.sign(rt,'boarder')
                first=finite_hall_state(self.w(rt))['active']
                for aid in ('teacher','boarder'):
                    self.assertEqual(self.act(rt,aid,'MOVE',object_ref='hall'),'PERFORMED')
                self.assertEqual(self.act(rt,'teacher','MAKE_OBJECT'),'PERFORMED')
                ref=next(iter(self.w(rt)['material_objects']))
                self.assertEqual(self.act(rt,'teacher','OFFER_ARTIFACT_LOAN',target='boarder',object_ref=ref),'PERFORMED')
                self.assertEqual(self.act(rt,'boarder','ACCEPT_ARTIFACT_LOAN',target='teacher',object_ref=ref),'PERFORMED')
                self.assertEqual(self.act(rt,'boarder','CARRY_ARTIFACT',target='home',object_ref=ref),'PERFORMED')
                rt.background(first['effective_until']+1-self.w(rt)['clock'],[])
                self.assertEqual(self.w(rt)['sites']['hall']['access'],'controlled')
                before=deepcopy(self.w(rt)['material_objects'][ref])
                self.assertEqual(self.act(rt,'boarder','CARRY_ARTIFACT',target='hall',object_ref=ref),'BLOCKED')
                self.assertEqual(self.w(rt)['material_objects'][ref],before)
                self.assertEqual(self.sign(rt,'teacher'),'PERFORMED');self.assertEqual(self.sign(rt,'other'),'PERFORMED')
                self.assertEqual(self.act(rt,'boarder','CARRY_ARTIFACT',target='hall',object_ref=ref),'PERFORMED')
                self.assertEqual(self.act(rt,'boarder','RETURN_ARTIFACT_LOAN',target='teacher',object_ref=ref),'PERFORMED')
                obj=self.w(rt)['material_objects'][ref]
                self.assertEqual((obj['owner'],obj['possessor'],obj['location']),('hall_board','hall_board','hall'))
                self.assertEqual(len(obj['custody_history']),5);self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
    def test_actual_neighbor_contribution_counts_once_and_human_clock_closes(self):
        import sys
        sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'NEIGHBORMULCH'))
        from neighbor_runtime import NeighborEncounter
        with tempfile.TemporaryDirectory() as d:
            rt=hall.InstitutionalPractice().runtime(Path(d)/'life.db')
            try:
                self.setup_life(rt,3)
                n=NeighborEncounter(rt,'visitor')
                n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY',
                    'user_conditions':{'home':{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'}},
                    'actor_conditions':{aid:{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for aid in rt.ledger.actors()}},request_id='geom')
                n.contribute('arrive','MOVE',destination='home')
                self.assertEqual(n.contribute('sign','SIGN_HALL_PETITION')['status'],'PERFORMED')
                self.assertTrue(n.contribute('sign','SIGN_HALL_PETITION')['idempotent_replay'])
                self.assertEqual(n.contribute('again','SIGN_HALL_PETITION')['status'],'BLOCKED')
                self.assertEqual(self.w(rt)['sites']['hall']['access'],'controlled')
                self.assertEqual(self.sign(rt,'teacher'),'PERFORMED')
                state=finite_hall_state(self.w(rt));self.assertEqual(state['active']['objective_signer_refs'],['teacher','visitor'])
                bad=deepcopy(self.w(rt));bad['neighbor_user_events']=[x for x in bad['neighbor_user_events'] if x.get('operation')!='SIGN_HALL_PETITION']
                with self.assertRaisesRegex(ValueError,'FINITE_HALL_NO_EXACT_SIGNATURE_OCCURRENCE'):finite_hall_state(bad)
                for i in range(3):n.contribute('wait'+str(i),'WAIT')
                self.assertEqual(self.w(rt)['sites']['hall']['access'],'controlled');self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
if __name__=='__main__':unittest.main()
