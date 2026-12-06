"""Institutional material circulation is actual, not a relocation of meaning."""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,newborn,blank_world,Attempt
from um_sorok_organism.material_objects import settle_artifact_custody,material_objects_present
from um_sorok_organism.material_conjunction import admit_authored_structural_history,evaluate_material_conjunction
from um_sorok_organism.constitution import actor_access
import test_h05_m2_institutional_practice as hall

class ArtifactCirculation(unittest.TestCase):
    def init(self,rt,duration=60,station=False):
        w=blank_world();w['sites']['hall'].update(stock=8,material_use_grants=['teacher'])
        w['institutions']['hall_board']['artifact_loan_charter']={
            'id':'hall-loan','source_ref':'fictional:hall-loan','duration_ticks':duration,
            'lenders':['teacher'],'destinations':['hall','home']}
        w['institutions']['hall_board']['members']=['teacher']
        actors=[adult('teacher','Teacher'),adult('boarder','Boarder'),adult('other','Other'),newborn('nadia','Nadia')]
        actors[-1]['body'].update(motor=.45,rest=.9)
        seals=[('loan_charter','FICTIONAL_WORLD_CONDITIONING',w['institutions']['hall_board']['artifact_loan_charter'])]
        if station:
            w['institutions']['hall_board']['practice_opening_procedure']={'id':'hall:practice','source_ref':'fictional:station','duration_ticks':500,'material_minimum_condition':.55}
            actors[0]['projects']=[{'id':'hall_culture','object':'cultural activity','means':['MAKE_SPACE'],'status':'active'}]
            actors[-1]['projects']=[{'id':'practice','object':'movement practice','means':['PRACTICE'],'status':'active'}]
            spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'fictional:station','positions':[],
                  'rules':[{'id':'station-practice','operation':'PRACTICE','location':'hall','source_ref':'fictional:station','effective_from':0,'effective_until':None,
                            'all_of':[{'kind':'INSTITUTIONAL_PRACTICE_OPENING','procedure_ref':'hall:practice'},{'kind':'HAS_SITE_PERMISSION'}]}]}
            admit_authored_structural_history(w,{a['id'] for a in actors},spec);seals.append(('station_charter','FICTIONAL_WORLD_CONDITIONING',spec))
        rt.ledger.initialize(w,actors,source_seals=seals)
        hall.InstitutionalPractice().open_hall(rt)
        self.step(rt,'teacher','MAKE_OBJECT')
        return next(iter(rt.ledger.world()[1]['material_objects']))
    def step(self,rt,aid,op,**kw):
        return rt.step(aid,requested_action=op,**kw)['status']
    def obj(self,rt,obj):return rt.ledger.world()[1]['material_objects'][obj]
    def move(self,rt,aid,site):return self.step(rt,aid,'MOVE',object_ref=site)
    def test_actual_circulation_separate_title_and_cultural_receipt(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'life.db';rt=hall.InstitutionalPractice().runtime(db)
            try:
                obj=self.init(rt);original=deepcopy(self.obj(rt,obj));self.assertEqual(original['owner'],'hall_board')
                self.assertEqual(self.step(rt,'other','OFFER_ARTIFACT_LOAN',object_ref=obj,target='boarder'),'BLOCKED')
                self.assertEqual(self.step(rt,'teacher','OFFER_ARTIFACT_LOAN',object_ref=obj,target='boarder'),'PERFORMED')
                self.assertEqual(self.obj(rt,obj)['possessor'],'hall_board')
                self.assertEqual(self.step(rt,'other','ACCEPT_ARTIFACT_LOAN',object_ref=obj,target='teacher'),'BLOCKED')
                self.assertEqual(self.step(rt,'boarder','ACCEPT_ARTIFACT_LOAN',object_ref=obj,target='teacher'),'PERFORMED')
                self.assertEqual(self.obj(rt,obj)['possessor'],'boarder')
                self.assertEqual(self.obj(rt,obj)['owner'],'hall_board')
                self.assertEqual(self.move(rt,'boarder','home'),'PERFORMED')
                self.assertEqual(self.obj(rt,obj)['location'],'hall') # ordinary departure is not carriage
                self.assertEqual(self.step(rt,'boarder','CARRY_ARTIFACT',object_ref=obj,target='hall'),'BLOCKED')
                self.assertEqual(self.move(rt,'boarder','hall'),'PERFORMED')
                self.step(rt,'boarder','REST')
                self.assertEqual(self.step(rt,'boarder','CARRY_ARTIFACT',object_ref=obj,target='workshop'),'BLOCKED')
                self.assertEqual(self.step(rt,'boarder','CARRY_ARTIFACT',object_ref=obj,target='home'),'PERFORMED')
                self.assertEqual(self.obj(rt,obj)['location'],'home')
                self.assertEqual(rt.ledger.world()[1]['positions']['boarder'],'home')
                self.assertFalse(any(c.get('material_object_ref')==obj and c.get('kind')=='material_object_present' for c in actor_access(rt.ledger.actor('teacher')[1],rt.ledger.world()[1]).cues))
                self.assertEqual(self.move(rt,'nadia','home'),'PERFORMED')
                self.assertEqual(self.step(rt,'boarder','SPEAK',object_ref=obj),'PERFORMED')
                self.assertEqual(self.step(rt,'nadia','INSPECT',object_ref=obj),'PERFORMED')
                # Actual new local encounter, not semantic acquisition by transport.
                self.assertTrue(any(x.get('material_object_ref')==obj for x in rt.ledger.actor('nadia')[1]['object_encounters']))
                self.assertFalse(rt.ledger.actor('nadia')[1]['cultural_reference_practices'])
                self.assertEqual(self.step(rt,'boarder','RETURN_ARTIFACT_LOAN',object_ref=obj,target='teacher'),'BLOCKED')
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
            rt=hall.InstitutionalPractice().runtime(db)
            try:
                self.step(rt,'boarder','REST');self.assertEqual(self.step(rt,'boarder','CARRY_ARTIFACT',object_ref=obj,target='hall'),'PERFORMED')
                self.assertEqual(self.step(rt,'boarder','RETURN_ARTIFACT_LOAN',object_ref=obj,target='teacher'),'PERFORMED')
                o=self.obj(rt,obj);self.assertEqual(o['possessor'],o['owner']);self.assertEqual(o['location'],'hall')
                self.assertEqual(o['objective_labor_history'],original['objective_labor_history']);self.assertEqual(len(o['custody_history']),5)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
    def test_expiry_no_teleport_and_exact_history(self):
        with tempfile.TemporaryDirectory() as d:
            rt=hall.InstitutionalPractice().runtime(Path(d)/'life.db')
            try:
                obj=self.init(rt,duration=4)
                self.assertEqual(self.step(rt,'teacher','OFFER_ARTIFACT_LOAN',object_ref=obj,target='boarder'),'PERFORMED')
                self.assertEqual(self.step(rt,'boarder','ACCEPT_ARTIFACT_LOAN',object_ref=obj,target='teacher'),'PERFORMED')
                self.assertEqual(self.step(rt,'boarder','CARRY_ARTIFACT',object_ref=obj,target='home'),'PERFORMED')
                rt.background(6,[]);self.assertEqual(self.obj(rt,obj)['location'],'home');self.assertEqual(self.obj(rt,obj)['possessor'],'boarder')
                w=rt.ledger.world()[1];a=rt.ledger.actors();attempt=Attempt('boarder','CARRY_ARTIFACT',target='hall',object_ref=obj)
                for k in ('material_claims','public_history'):
                    bad=deepcopy(w);bad[k]=[x for x in bad[k] if not (x.get('kind')=='ARTIFACT_CUSTODY' or x.get('action')=='CARRY_ARTIFACT')]
                    before=deepcopy(bad)
                    with self.assertRaisesRegex(ValueError,'ARTIFACT_LOAN_NO_EXACT_OCCURRENCE'):settle_artifact_custody(bad,deepcopy(a),attempt,'home')
                    self.assertEqual(bad,before)
                    with self.assertRaisesRegex(ValueError,'ARTIFACT_LOAN_NO_EXACT_OCCURRENCE'):material_objects_present(bad,'home')
                self.step(rt,'boarder','REST');self.assertEqual(self.step(rt,'boarder','CARRY_ARTIFACT',object_ref=obj,target='hall'),'PERFORMED')
                self.assertEqual(self.step(rt,'boarder','RETURN_ARTIFACT_LOAN',object_ref=obj,target='teacher'),'PERFORMED')
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
    def test_expired_offer_requires_new_actual_offer_and_no_malformed_authority(self):
        with tempfile.TemporaryDirectory() as d:
            rt=hall.InstitutionalPractice().runtime(Path(d)/'life.db')
            try:
                obj=self.init(rt,duration=2)
                self.assertEqual(self.step(rt,'teacher','OFFER_ARTIFACT_LOAN',object_ref=obj,target='boarder'),'PERFORMED')
                rt.background(3,[])
                self.assertEqual(self.step(rt,'boarder','ACCEPT_ARTIFACT_LOAN',object_ref=obj,target='teacher'),'BLOCKED')
                self.assertEqual(self.obj(rt,obj)['possessor'],'hall_board')
                self.step(rt,'teacher','REST');self.step(rt,'boarder','REST')
                self.assertEqual(self.step(rt,'teacher','OFFER_ARTIFACT_LOAN',object_ref=obj,target='boarder'),'PERFORMED')
                w=rt.ledger.world()[1];a=rt.ledger.actors();bad=deepcopy(w);bad['institutions']['hall_board']['artifact_loan_charter']['lenders']='teacher'
                prior=deepcopy(bad)
                attempt=Attempt('boarder','ACCEPT_ARTIFACT_LOAN',target='teacher',object_ref=obj)
                with self.assertRaisesRegex(ValueError,'ARTIFACT_LOAN_INVALID_LENDERS'):settle_artifact_custody(bad,deepcopy(a),attempt,'hall')
                self.assertEqual(bad,prior)
                bad=deepcopy(w);bad['institutions']['hall_board']['artifact_loan_charter']['duration_ticks']=3
                self.assertEqual(settle_artifact_custody(bad,deepcopy(a),attempt,'hall')['status'],'BLOCKED')
                self.assertEqual(self.step(rt,'boarder','ACCEPT_ARTIFACT_LOAN',object_ref=obj,target='teacher'),'PERFORMED')
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
    def test_station_access_changes_with_actual_artifact_circulation(self):
        with tempfile.TemporaryDirectory() as d:
            rt=hall.InstitutionalPractice().runtime(Path(d)/'life.db')
            try:
                obj=self.init(rt,station=True)
                def gate():return evaluate_material_conjunction(rt.ledger.world()[1],'nadia','hall','PRACTICE')['decision']
                self.assertEqual(self.step(rt,'nadia','INSPECT',object_ref=obj),'PERFORMED')
                self.step(rt,'teacher','REST');self.step(rt,'nadia','REST')
                self.assertEqual(self.step(rt,'nadia','SING',target='teacher',object_ref=obj),'PERFORMED')
                self.assertEqual(gate(),'PERMITTED_BY_ALL_RULES')
                self.assertEqual(self.step(rt,'teacher','OFFER_ARTIFACT_LOAN',target='boarder',object_ref=obj),'PERFORMED')
                self.assertEqual(self.step(rt,'boarder','ACCEPT_ARTIFACT_LOAN',target='teacher',object_ref=obj),'PERFORMED')
                self.step(rt,'boarder','REST');self.step(rt,'nadia','REST')
                self.assertEqual(self.step(rt,'boarder','CARRY_ARTIFACT',target='home',object_ref=obj),'PERFORMED')
                self.assertEqual(gate(),'BLOCKED');before=rt.ledger.actor('nadia')[1]['body']['motor']
                self.assertEqual(self.step(rt,'nadia','PRACTICE'),'BLOCKED')
                self.assertEqual(rt.ledger.actor('nadia')[1]['body']['motor'],before)
                self.assertEqual(self.step(rt,'boarder','CARRY_ARTIFACT',target='hall',object_ref=obj),'PERFORMED')
                self.assertEqual(self.step(rt,'boarder','RETURN_ARTIFACT_LOAN',target='teacher',object_ref=obj),'PERFORMED')
                self.assertEqual(gate(),'PERMITTED_BY_ALL_RULES')
                self.assertEqual(self.step(rt,'nadia','PRACTICE'),'PERFORMED');self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
if __name__=='__main__':unittest.main()
