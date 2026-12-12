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
        stage={'act':'WAIT','object':None,'end':False,'meaning':False,'revision':False};offers=[];revisions=[]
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
                    rows=[a for a in p['practical_options'] if a['operation']=='REPAIR' and (a.get('acquired_open_material_meanings') or a.get('acquired_revised_material_meanings')) and a.get('acquired_object_orientations')==['SUSTAIN']]
                    if rows:
                        self.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task!='development':raise AssertionError(task)
            if stage['end']:
                stage['end']=False;e=p['experience'];sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_inspect')
                return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','perceived_cue_ref':sign['id'],
                    'possible_object':'explore an interesting material arrangement','possible_means':['INSPECT'],'cue_terms':['performed_inspect']}]}
            if stage['revision']:
                rows=p.get('historically_possible_open_material_revisions',[]);revisions.extend(copy.deepcopy(rows))
                if rows and mode in ('revise','revision_forge','reopen','reopen_abstain') and not (stage['revision']=='SECOND' and mode=='reopen_abstain'):
                    b=rows[0];return {'task':task,'candidates':[{'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':b['material_object_ref'],
                        'material_revision_basis_ref':'forged' if mode=='revision_forge' else b['basis_ref'],
                        'orientation':'SUSTAIN' if stage['revision']=='SECOND' else 'WITHHOLD','personal_meaning':'Return to caring for it.' if stage['revision']=='SECOND' else 'Enough care for now; leave it be.'}]}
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
            self.assertEqual(bool(offers),mode!='unexplored');formed=mode in ('admit','opposed','revise','revision_abstain','revision_forge','reopen','reopen_abstain');self.assertEqual(bool(a['material_investments']),formed)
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
            r=cold.step('a');self.assertEqual(r['attempt'],'REPAIR' if mode in ('admit','revise','revision_abstain','revision_forge','reopen','reopen_abstain') else 'WAIT');self.assertEqual(r['status'],'PERFORMED');now=cold.ledger.world()[1]
            self.assertEqual(now['material_objects'][objects[0]]['condition'],w['material_objects'][objects[0]]['condition'])
            if mode in ('admit','revise','revision_abstain','revision_forge','reopen','reopen_abstain'):self.assertGreater(now['material_objects'][objects[1]]['condition'],w['material_objects'][objects[1]]['condition'])
            else:self.assertEqual(now['material_objects'][objects[1]]['condition'],w['material_objects'][objects[1]]['condition'])
            self.assertTrue(cold.verify()['valid'])
            if mode in ('revise','revision_abstain','revision_forge','reopen','reopen_abstain'):
                stage.update(act='INSPECT',object=objects[1],revision=True)
                old=cold.ledger.actor('a')[1];world=cold.ledger.world()[1]
                if mode=='revision_forge':
                    with self.assertRaisesRegex(InvalidDevelopment,'OPEN_MATERIAL_REVISION_UNQUALIFIED'):cold.step('a')
                    self.assertEqual(cold.ledger.actor('a')[1],old);self.assertEqual(cold.ledger.world()[1],world);return
                self.assertEqual(cold.step('a')['status'],'PERFORMED');self.assertEqual(len(revisions),1)
                revised=cold.ledger.actor('a')[1];world=cold.ledger.world()[1]
                self.assertEqual(revised['material_investments'][0],old['material_investments'][0])
                self.assertEqual(len(revised['material_investments']),2 if mode in ('revise','reopen','reopen_abstain') else 1)
                def alternatives(actor):return [q for o in compose(materialize(actor,world),actor_access(actor,world)).candidate_actions
                    for q in o.get('practical_alternatives',[]) if q['world_request'].get('material_object_ref')==objects[1] and q.get('acquired_object_orientations')]
                if mode in ('revise','reopen','reopen_abstain'):
                    new=revised['material_investments'][-1];b=new['material_revision_basis'];self.assertTrue(material_investment_standing(revised,new))
                    self.assertTrue(alternatives(revised));self.assertTrue(all(q['acquired_object_orientations']==['WITHHOLD'] for q in alternatives(revised)))
                    for ref in (b['actual_repair']['encounter_ref'],b['later_inspection']['encounter_ref']):
                        cut=copy.deepcopy(revised);cut['object_encounters']=[q for q in cut['object_encounters'] if q['id']!=ref]
                        self.assertFalse(material_investment_standing(cut,new));self.assertTrue(all(q['acquired_object_orientations']==['SUSTAIN'] for q in alternatives(cut)))
                    cut=copy.deepcopy(revised)
                    for path in cut['evidence_paths']:path.pop('selected_open_material_exercise_analytic_only',None)
                    self.assertFalse(material_investment_standing(cut,new));self.assertTrue(all(q['acquired_object_orientations']==['SUSTAIN'] for q in alternatives(cut)))
                else:self.assertTrue(all(q['acquired_object_orientations']==['SUSTAIN'] for q in alternatives(revised)))
                stage.update(act='LATER',revision=False);self.assertEqual(cold.step('a')['attempt'],'WAIT' if mode in ('revise','reopen','reopen_abstain') else 'REPAIR');self.assertTrue(cold.verify()['valid'])
                if mode in ('reopen','reopen_abstain'):
                    stage.update(act='INSPECT',revision='SECOND');self.assertEqual(cold.step('a')['status'],'PERFORMED');self.assertEqual(len(revisions),1)
                    self.assertEqual(cold.step('a')['status'],'PERFORMED');self.assertEqual(len(revisions),2)
                    again=cold.ledger.actor('a')[1];world=cold.ledger.world()[1];admit=mode=='reopen'
                    self.assertEqual(again['material_investments'][:2],revised['material_investments'])
                    self.assertEqual(len(again['material_investments']),3 if admit else 2)
                    self.assertTrue(alternatives(again));self.assertTrue(all(q['acquired_object_orientations']==(['SUSTAIN'] if admit else ['WITHHOLD']) for q in alternatives(again)))
                    if admit:
                        newest=again['material_investments'][-1];basis=newest['material_revision_basis']
                        self.assertEqual(basis['prior_investment_ref'],revised['material_investments'][-1]['id']);self.assertTrue(material_investment_standing(again,newest))
                        cut=copy.deepcopy(again);cut['object_encounters']=[q for q in cut['object_encounters'] if q['id']!=basis['actual_inspection_exercise']['encounter_ref']]
                        self.assertFalse(material_investment_standing(cut,newest));self.assertTrue(all(q['acquired_object_orientations']==['WITHHOLD'] for q in alternatives(cut)))
                        cut=copy.deepcopy(again);cut['object_encounters']=[q for q in cut['object_encounters'] if q['id']!=b['actual_repair']['encounter_ref']]
                        self.assertFalse(material_investment_standing(cut,newest));self.assertTrue(all(q['acquired_object_orientations']==['SUSTAIN'] for q in alternatives(cut)))
                    stage.update(act='LATER',revision=False);self.assertEqual(cold.step('a')['attempt'],'REPAIR' if admit else 'WAIT');self.assertTrue(cold.verify()['valid'])
        finally:cold.close()

    def test_open_exploration_afterlife_changes_particular_material_activity(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('admit','abstain','unexplored','opposed','forge'):
                with self.subTest(mode=mode):self.arm(str(Path(d)/(mode+'.db')),mode)

    def test_open_material_meaning_reconstitutes_after_actual_repair_and_inspection(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('revise','revision_abstain','revision_forge'):
                with self.subTest(mode=mode):self.arm(str(Path(d)/(mode+'.db')),mode)

    def test_material_revision_can_itself_become_historical_source_of_reopening(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('reopen','reopen_abstain'):
                with self.subTest(mode=mode):self.arm(str(Path(d)/(mode+'.db')),mode)
