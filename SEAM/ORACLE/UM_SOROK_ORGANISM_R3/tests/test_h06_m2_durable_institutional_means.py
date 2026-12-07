"""Material/cultural conditions remain independent of current supporter and knowledge."""
import tempfile,unittest
from copy import deepcopy
from pathlib import Path
import test_h04_m2_wage_reproduction as wages
import test_h05_m2_institutional_practice as hall
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.material_conjunction import admit_authored_structural_history,evaluate_material_conjunction,next_material_gate_discontinuity
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.institutional_reproduction import PRACTICE_OPENING_KIND

class DurableInstitutionalMeans(unittest.TestCase):
    def test_wage_notice_own_receipt_separate_from_objective_money(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'wages.db'; fixture=wages.WageReproduction();rt=fixture.runtime(path)
            try:
                reg=fixture.establish(rt,True);desk=reg['wage_inquiry_notice_ref'];fixture.make_debt(rt)
                self.assertEqual(rt.step('mother',requested_action='INSPECT',object_ref=desk)['status'],'PERFORMED')
                w=rt.ledger.world()[1];cue=w['cues'][-1]
                self.assertIn('repaid_arrears:0.00000',cue['tags']);self.assertIn('outstanding_arrears:0.25000',cue['tags'])
                self.assertEqual(cue['private_to'],'mother');self.assertNotIn(cue['id'],actor_access(rt.ledger.actors()['father'],w).access_receipts)
                self.assertNotIn('own_wage_statement_analyst_only',w['public_history'][-1]);self.assertNotIn('repaid_arrears',str(w['public_history'][-1]))
                self.assertEqual(rt.step('buyer',requested_action='INSPECT',object_ref=desk)['status'],'BLOCKED')
                rt.step('mother',requested_action='WITHDRAW_FROM_WAGE_WORK');rt.step('mother',requested_action='MOVE',object_ref='home')
                prior=rt.ledger.actor('mother')[1]
                rt.step('buyer',requested_action='BUY_FOOD');rt.step('buyer',requested_action='BUY_FOOD')
                self.assertEqual(rt.ledger.world()[1]['accounts']['mother'],.25)
                self.assertEqual(rt.ledger.actor('mother')[1],prior)
                self.assertEqual(rt.step('mother',requested_action='INSPECT',object_ref=desk)['status'],'PARTIAL')
                rt.step('mother',requested_action='MOVE',object_ref='workshop')
                self.assertEqual(rt.step('mother',requested_action='INSPECT',object_ref=desk)['status'],'PERFORMED')
                w=rt.ledger.world()[1];cue=w['cues'][-1]
                self.assertIn('repaid_arrears:0.25000',cue['tags']);self.assertIn('outstanding_arrears:0.00000',cue['tags'])
                rows=rt.ledger.actor('mother')[1]['notice_exposures'];self.assertTrue(any('repaid_arrears:0.25000' in r.get('own_statement_words_available',[]) for r in rows))
                self.assertNotIn('repaid_arrears',str(w['public_history'][-1]));self.assertTrue(rt.verify()['valid'])
                self.assertFalse(any('repaid_arrears:' in x for r in rows for x in r['public_words_available']))
            finally:rt.close()
            rt=fixture.runtime(path)
            try:
                self.assertEqual(rt.step('mother',requested_action='BUY_FOOD')['status'],'PERFORMED')
                self.assertEqual(rt.ledger.world()[1]['accounts']['mother'],0.)
                # A statement of historic payment is not a current cash balance.
                self.assertEqual(rt.step('mother',requested_action='INSPECT',object_ref=desk)['status'],'PERFORMED')
                self.assertIn('repaid_arrears:0.25000',rt.ledger.world()[1]['cues'][-1]['tags']);self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_private_receipt_cannot_enter_another_actor_history(self):
        from um_sorok_organism.practical_inquiry import retain_personal_notice_exposure
        a=adult('other','Other');prior=deepcopy(a)
        exp={'actor':'other','own_action':'INSPECT','status':'PERFORMED','clock':2,'ref':'experience',
             'perceived_cues':[{'id':'foreign','kind':'performed_inspect','source_actor':'mother',
             'private_to':'mother','public_notice_ref':'desk','tags':['own_wage_statement','repaid_arrears:1.00000']}]}
        with self.assertRaisesRegex(ValueError,'INQUIRY_FOREIGN_PRIVATE_STATEMENT'):
            retain_personal_notice_exposure(a,exp,'event')
        self.assertEqual(a,prior)

    def initialize_station(self,rt):
        w=blank_world();board=w['institutions']['hall_board'];board['members']=['teacher']
        board['practice_opening_procedure']={'id':'hall:practice','source_ref':'fictional:station','duration_ticks':1000,'material_minimum_condition':.55}
        w['sites']['hall'].update(stock=8,material_use_grants=['teacher','boarder'])
        n=newborn('nadia','Nadia');n['body'].update(motor=.45,rest=.9)
        n['projects']=[{'id':'practice','object':'ordinary movement practice','means':['PRACTICE'],'status':'active'}]
        teacher=adult('teacher','Teacher');teacher['projects']=[{'id':'hall_culture','object':'cultural activity','means':['MAKE_SPACE'],'status':'active'}]
        actors=[n,teacher,adult('other','Other'),adult('boarder','Boarder')]
        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'fictional:station','positions':[],'rules':[
            {'id':'station-practice','operation':'PRACTICE','location':'hall','source_ref':'fictional:station','effective_from':0,'effective_until':None,
            'all_of':[{'kind':'INSTITUTIONAL_PRACTICE_OPENING','procedure_ref':'hall:practice'},{'kind':'HAS_SITE_PERMISSION'}]}]}
        admit_authored_structural_history(w,{a['id'] for a in actors},spec)
        rt.ledger.initialize(w,actors,source_seals=[('hall_charter','FICTIONAL_WORLD_CONDITIONING',{'structural':spec,'charter':board['practice_opening_procedure']})])

    def test_actual_artifact_binding_outlives_supporter_and_wear_blocks(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'station.db';fixture=hall.InstitutionalPractice();rt=fixture.runtime(path)
            try:
                self.initialize_station(rt);fixture.open_hall(rt)
                def w():return rt.ledger.world()[1]
                def gate():return evaluate_material_conjunction(w(),'nadia','hall','PRACTICE')['decision']
                self.assertEqual(rt.step('teacher',requested_action='MAKE_OBJECT')['status'],'PERFORMED');obj=next(iter(w()['material_objects']))
                self.assertEqual(w()['material_objects'][obj]['owner'],'hall_board')
                rt.step('other',requested_action='INSPECT',object_ref=obj)
                self.assertEqual(rt.step('nadia',requested_action='SING',target='teacher',object_ref=obj)['status'],'PERFORMED')
                self.assertEqual(gate(),'BLOCKED') # other person's inspection does not transfer
                self.assertEqual(rt.step('nadia',requested_action='INSPECT',object_ref=obj)['status'],'PERFORMED')
                rt.step('teacher',requested_action='REST');rt.step('nadia',requested_action='REST')
                self.assertEqual(rt.step('nadia',requested_action='SING',target='teacher',object_ref=obj)['status'],'PERFORMED')
                rows=[r for r in w()['positioned_material_records'] if r.get('kind')==PRACTICE_OPENING_KIND];self.assertEqual(len(rows),1);self.assertEqual(rows[0]['station_object_ref'],obj)
                self.assertEqual(gate(),'PERMITTED_BY_ALL_RULES')
                for key in ('material_claims','public_history','cues'):
                    bad=deepcopy(w());bad[key]=[]
                    with self.assertRaisesRegex(ValueError,'NO_EXACT_STATION_BASIS'):evaluate_material_conjunction(bad,'nadia','hall','PRACTICE')
                rt.step('teacher',requested_action='MOVE',object_ref='home')
                self.assertEqual(rt.step('nadia',requested_action='PRACTICE')['status'],'PERFORMED')
                clock=w()['clock'];boundary=next_material_gate_discontinuity(w(),rt.ledger.actors(),100)
                self.assertEqual(boundary['at'],clock+21)
                source=rt.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'hall','start_clock':clock,'end_clock':clock+23,'max_hours_per_active_day':1,'description':'station practice'})['source_ref']
                p={'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'hall','source_ref':source,'operation':'PRACTICE','mode':'SOLO_COMPONENT_PRACTICE','hours_per_active_day':1,'provisional_exposure_fraction':1.}
                before=w()
                with self.assertRaisesRegex(ValueError,'HISTORICAL_TIME_SPLIT_AT_STRUCTURAL_GATE'):rt.background(22,[p])
                self.assertEqual(w(),before);rt.background(21,[p]);self.assertEqual(gate(),'BLOCKED')
                # A different actual worker repairs the institution's artifact.
                self.assertEqual(rt.step('boarder',requested_action='REPAIR',object_ref=obj)['status'],'PERFORMED')
                self.assertEqual(gate(),'PERMITTED_BY_ALL_RULES');self.assertEqual(w()['positioned_material_records'],rows)
                self.assertEqual(w()['material_objects'][obj]['owner'],'hall_board');self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
            rt=fixture.runtime(path)
            try:self.assertEqual(rt.step('nadia',requested_action='PRACTICE')['status'],'PERFORMED');self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

if __name__=='__main__':unittest.main()
