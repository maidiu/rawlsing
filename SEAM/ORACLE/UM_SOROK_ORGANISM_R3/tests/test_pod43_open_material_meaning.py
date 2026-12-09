"""POD43: actual open exploration becomes optional particular material investment."""
import copy
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.constitution import compose,materialize,actor_access
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.material_investments import material_investment_standing
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.types import adult,blank_world


class OpenMaterialMeaning(unittest.TestCase):
    def arm(self,db,mode):
        stage={'act':'WAIT','object':None,'end':False,'meaning':False};offers=[]
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'An ordinary thing.'}
            if task=='actor_attempt':
                if stage['act']=='INSPECT':
                    rows=[a for a in p['practical_options'] if a['operation']=='INSPECT' and a['world_request'].get('material_object_ref')==stage['object'] and a.get('grounds_status')=='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE']
                    self.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
                if stage['act']=='OPEN':
                    rows=[t for t in p['possible_end_trials'] if t.get('open_situated_correspondence_basis',{}).get('current_material_object_ref')==stage['object']]
                    self.assertEqual(len(rows),1)
                    if mode!='unexplored':return {'task':task,'possible_end_trial_id':rows[0]['trial_id']}
                if stage['act']=='LATER':
                    rows=[a for a in p['practical_options'] if a['operation']=='REPAIR' and a.get('acquired_open_material_meanings') and a.get('acquired_object_orientations')==['SUSTAIN']]
                    if rows:
                        self.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task!='development':raise AssertionError(task)
            if stage['end']:
                stage['end']=False;e=p['experience'];sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_inspect')
                return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','perceived_cue_ref':sign['id'],
                    'possible_object':'explore an interesting material arrangement','possible_means':['INSPECT'],'cue_terms':['performed_inspect']}]}
            if stage['meaning']:
                rows=p.get('historically_possible_open_material_meanings',[]);offers.extend(copy.deepcopy(rows))
                if rows and mode!='abstain':
                    b=rows[0];return {'task':task,'candidates':[{'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':b['material_object_ref'],
                        'open_material_basis_ref':'forged' if mode=='forge' else b['basis_ref'],'orientation':o,
                        'personal_meaning':'Keep this interesting thing in ordinary use.' if o=='SUSTAIN' else 'Leave this thing alone for now.'}
                        for o in (('SUSTAIN','WITHHOLD') if mode=='opposed' else ('SUSTAIN',))]}
            return {'task':task,'candidates':[]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));rt=ConstitutiveRuntime(db,semantic=svc)
        try:
            w=blank_world();w['sites']['home']['stock']=40;a=adult('a','A');rt.ledger.initialize(w,[a]);objects=[]
            for _ in range(2):
                before=set(rt.ledger.world()[1]['material_objects']);self.assertEqual(rt.step('a',requested_action='MAKE_OBJECT')['status'],'PERFORMED')
                objects.append((set(rt.ledger.world()[1]['material_objects'])-before).pop());rt.step('a',requested_action='REST')
            stage.update(act='INSPECT',object=objects[0],end=True);rt.step('a');stage.update(act='WAIT');rt.step('a')
            stage.update(act='OPEN',object=objects[1]);r=rt.step('a');self.assertEqual(r['attempt'],'WAIT' if mode=='unexplored' else 'INSPECT')
            self.assertEqual(rt.ledger.actor('a')[1]['material_investments'],[])
            stage.update(act='INSPECT',object=objects[1],meaning=True);old=rt.ledger.actor('a')[1];w=rt.ledger.world()[1]
            if mode=='forge':
                with self.assertRaisesRegex(InvalidDevelopment,'OPEN_MATERIAL_MEANING_UNQUALIFIED'):rt.step('a')
                self.assertEqual(rt.ledger.actor('a')[1],old);self.assertEqual(rt.ledger.world()[1],w);return
            self.assertEqual(rt.step('a')['status'],'PERFORMED');a=rt.ledger.actor('a')[1];w=rt.ledger.world()[1]
            self.assertEqual(bool(offers),mode!='unexplored');formed=mode in ('admit','opposed');self.assertEqual(bool(a['material_investments']),formed)
            def alts(actor):return [a for o in compose(materialize(actor,w),actor_access(actor,w)).candidate_actions for a in o.get('practical_alternatives',[]) if a.get('acquired_open_material_meanings')]
            self.assertEqual(bool(alts(a)),formed)
            if formed:
                f=a['material_investments'][0];b=f['open_material_basis'];self.assertTrue(material_investment_standing(a,f))
                self.assertEqual(b['material_object_ref'],objects[1]);self.assertEqual(b['origin_occurrence']['material_object_ref'],objects[0]);self.assertTrue(all(x['world_request']['material_object_ref']==objects[1] for x in alts(a)))
                for source in ('origin_occurrence','explored_occurrence','later_inspection'):
                    cut=copy.deepcopy(a);cut['object_encounters']=[r for r in cut['object_encounters'] if r['id']!=b[source]['encounter_ref']];self.assertFalse(material_investment_standing(cut,f));self.assertEqual(alts(cut),[])
                cut=copy.deepcopy(a);cut['possible_ends'][0]['trial_history']=[];self.assertFalse(material_investment_standing(cut,f));self.assertEqual(alts(cut),[])
            self.assertEqual(a['possible_ends'][0]['status'],'POSSIBLE_NOT_ACQUIRED_MOTIVE');self.assertEqual(a['projects'],[]);self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        stage.update(act='LATER',meaning=False);cold=ConstitutiveRuntime(db,semantic=svc)
        try:
            r=cold.step('a');self.assertEqual(r['attempt'],'REPAIR' if mode=='admit' else 'WAIT');self.assertEqual(r['status'],'PERFORMED');now=cold.ledger.world()[1]
            self.assertEqual(now['material_objects'][objects[0]]['condition'],w['material_objects'][objects[0]]['condition'])
            if mode=='admit':self.assertGreater(now['material_objects'][objects[1]]['condition'],w['material_objects'][objects[1]]['condition'])
            else:self.assertEqual(now['material_objects'][objects[1]]['condition'],w['material_objects'][objects[1]]['condition'])
            self.assertTrue(cold.verify()['valid'])
        finally:cold.close()

    def test_open_exploration_afterlife_changes_particular_material_activity(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('admit','abstain','unexplored','opposed','forge'):
                with self.subTest(mode=mode):self.arm(str(Path(d)/(mode+'.db')),mode)
