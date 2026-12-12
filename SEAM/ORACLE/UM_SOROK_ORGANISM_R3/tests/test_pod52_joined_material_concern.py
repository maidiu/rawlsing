"""POD52: actual opposed material meanings, optional exact exercise and revision."""
import copy
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.constitution import compose, materialize, actor_access
from um_sorok_organism.material_investments import material_investment_standing
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.types import adult, blank_world


class JoinedMaterialConcern(unittest.TestCase):
    def arm(self, db, mode):
        stage={'act':'WAIT','obj':None,'formation':None};offered=[]
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if stage['act']=='OPEN':
                    rows=[t for t in p['possible_end_trials'] if t.get('open_situated_correspondence_basis',{}).get('current_material_object_ref')==stage['obj']]
                    self.assertEqual(len(rows),1);return {'task':task,'possible_end_trial_id':rows[0]['trial_id']}
                if stage['act'] in ('INSPECT','REPAIR'):
                    rows=[a for a in p['practical_options'] if a['operation']==stage['act'] and a['world_request'].get('material_object_ref')==stage['obj'] and a.get('grounds_status')=='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE']
                    self.assertEqual(len(rows),1);row=rows[0];out={'task':task,'practical_option_id':row['option_id']}
                    if stage['act']=='REPAIR':
                        self.assertEqual(row['acquired_object_orientations'],['SUSTAIN','WITHHOLD'])
                        choices=row['material_exercise_choices'];self.assertEqual(len(choices),1)
                        if mode!='unattributed':out['material_exercise_investment_ref']=choices[0]['investment_ref'] if mode!='forge' else 'unissued'
                    return out
                return {'task':task,'action':'WAIT'}
            if task!='development':raise AssertionError(task)
            if stage['formation']=='end':
                sign=next(c for c in p['experience']['perceived_cues'] if c['kind']=='performed_inspect')
                return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','perceived_cue_ref':sign['id'],'possible_object':'explore an interesting material arrangement','possible_means':['INSPECT'],'cue_terms':['performed_inspect']}]}
            if stage['formation']=='meanings':
                rows=p['historically_possible_open_material_meanings'];self.assertEqual(len(rows),1);b=rows[0]
                return {'task':task,'candidates':[{'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':b['material_object_ref'],'open_material_basis_ref':b['basis_ref'],'orientation':o,'personal_meaning':m} for o,m in [('SUSTAIN','Keep it in use.'),('WITHHOLD','Leave it alone for now.')]]}
            if stage['formation']=='revision':
                rows=p.get('historically_possible_open_material_revisions',[]);offered.extend(copy.deepcopy(rows))
                if rows and mode=='revise':
                    b=rows[0];return {'task':task,'candidates':[{'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':b['material_object_ref'],'material_revision_basis_ref':b['basis_ref'],'orientation':'UNRESOLVED','personal_meaning':'Not sure whether to continue caring for it.'}]}
            return {'task':task,'candidates':[]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));rt=ConstitutiveRuntime(db,semantic=svc)
        try:
            w=blank_world();w['sites']['home']['stock']=40;rt.ledger.initialize(w,[adult('a','A')]);objects=[]
            for _ in range(2):
                before=set(rt.ledger.world()[1]['material_objects']);self.assertEqual(rt.step('a',requested_action='MAKE_OBJECT')['status'],'PERFORMED');objects.append((set(rt.ledger.world()[1]['material_objects'])-before).pop());rt.step('a',requested_action='REST')
            stage.update(act='INSPECT',obj=objects[0],formation='end');rt.step('a');stage.update(act='WAIT',formation=None);rt.step('a')
            stage.update(act='OPEN',obj=objects[1]);self.assertEqual(rt.step('a')['attempt'],'INSPECT')
            stage.update(act='INSPECT',formation='meanings');self.assertEqual(rt.step('a')['status'],'PERFORMED')
            old=rt.ledger.actor('a')[1];w=rt.ledger.world()[1];self.assertEqual(len(old['material_investments']),2)
        finally:rt.close()
        stage.update(act='REPAIR',formation=None);rt=ConstitutiveRuntime(db,semantic=svc)
        try:
            if mode=='forge':
                with self.assertRaisesRegex(ValueError,'UNISSUED_MATERIAL_EXERCISE_INVESTMENT'):rt.step('a')
                self.assertEqual(rt.ledger.actor('a')[1],old);self.assertEqual(rt.ledger.world()[1],w);return
            self.assertEqual(rt.step('a')['status'],'PERFORMED');self.assertGreater(rt.ledger.world()[1]['material_objects'][objects[1]]['condition'],w['material_objects'][objects[1]]['condition'])
            stage.update(act='INSPECT',formation='revision');self.assertEqual(rt.step('a')['status'],'PERFORMED');a=rt.ledger.actor('a')[1];w=rt.ledger.world()[1]
            self.assertEqual(len(offered),0 if mode=='unattributed' else 1)
            self.assertEqual(a['material_investments'][:2],old['material_investments'])
            self.assertEqual(len(a['material_investments']),3 if mode=='revise' else 2)
            def orientations(actor):
                return {tuple(q['acquired_object_orientations']) for o in compose(materialize(actor,w),actor_access(actor,w)).candidate_actions for q in o.get('practical_alternatives',[]) if q['world_request'].get('material_object_ref')==objects[1] and q.get('acquired_object_orientations')}
            self.assertEqual(orientations(a),{('UNRESOLVED','WITHHOLD')} if mode=='revise' else {('SUSTAIN','WITHHOLD')})
            if mode=='revise':
                r=a['material_investments'][-1];self.assertTrue(material_investment_standing(a,r));b=r['material_revision_basis'];self.assertEqual(b['prior_investment_ref'],old['material_investments'][0]['id'])
                cut=copy.deepcopy(a);cut['object_encounters']=[x for x in cut['object_encounters'] if x['id']!=b['actual_repair']['encounter_ref']]
                self.assertFalse(material_investment_standing(cut,r));self.assertEqual(orientations(cut),{('SUSTAIN','WITHHOLD')})
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_selected_concern_can_revise_without_eliminating_other_concern(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('revise','abstain','unattributed','forge'):
                with self.subTest(mode=mode):self.arm(str(Path(d)/(mode+'.db')),mode)
