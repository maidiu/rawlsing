"""POD38: new material particular, earlier own occurrence, optional open trial."""
import copy
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from um_sorok_organism.constitution import compose,materialize,actor_access
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.prospective_horizon import select_bounded_exploratory_trial
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.types import adult,blank_world


class OpenCorrespondence(unittest.TestCase):
    def arm(self,db,mode):
        stage={'act':'WAIT','object':None,'end':False};offered=[]
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'An ordinary thing.'}
            if task=='actor_attempt':
                if stage['act']=='INSPECT':
                    rows=[a for a in p['practical_options'] if a['operation']=='INSPECT' and a['world_request'].get('material_object_ref')==stage['object'] and a.get('grounds_status')=='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE']
                    self.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
                if stage['act']=='OPEN':
                    rows=[t for t in p['possible_end_trials'] if t.get('open_situated_correspondence_basis',{}).get('current_material_object_ref')==stage['object']]
                    offered.extend(copy.deepcopy(rows));self.assertEqual(bool(rows),mode!='particular')
                    if rows and mode=='admit':return {'task':task,'possible_end_trial_id':rows[0]['trial_id']}
                    if rows and mode=='forge':return {'task':task,'possible_end_trial_id':'invented'}
                return {'task':task,'action':'WAIT'}
            if task!='development':raise AssertionError(task)
            if stage['end']:
                stage['end']=False;e=p['experience'];sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_inspect')
                return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','perceived_cue_ref':sign['id'],
                    'possible_object':'explore an interesting material arrangement','possible_means':['INSPECT'],
                    'cue_terms':['performed_inspect'],**({'origin_material_object_ref':stage['object']} if mode=='particular' else {})}]}
            return {'task':task,'candidates':[]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));rt=ConstitutiveRuntime(db,semantic=svc)
        try:
            w=blank_world();w['sites']['home']['stock']=40;a=adult('a','A');rt.ledger.initialize(w,[a])
            objects=[]
            for _ in range(2):
                before=set(rt.ledger.world()[1]['material_objects']);self.assertEqual(rt.step('a',requested_action='MAKE_OBJECT')['status'],'PERFORMED')
                objects.append((set(rt.ledger.world()[1]['material_objects'])-before).pop());rt.step('a',requested_action='REST')
            stage.update(act='INSPECT',object=objects[0],end=True);self.assertEqual(rt.step('a')['status'],'PERFORMED')
            stage.update(act='WAIT');rt.step('a');a=rt.ledger.actor('a')[1];w=rt.ledger.world()[1];self.assertEqual(len(a['possible_ends']),1)
            def trials(actor):
                s=compose(materialize(actor,w),actor_access(actor,w));return [t for o in s.candidate_actions for t in o.get('possible_end_trials',[]) if t.get('open_situated_correspondence_basis')]
            if mode!='particular':
                ts=trials(a);self.assertEqual(len(ts),1);self.assertEqual(ts[0]['open_situated_correspondence_basis']['current_material_object_ref'],objects[1]);self.assertEqual(ts[0]['matching_present_terms'],[])
                c=materialize(a,w);access=actor_access(a,w)
                self.assertIsNone(select_bounded_exploratory_trial(compose(c,access).candidate_actions))
                hidden=replace(access,cues=[q for q in access.cues if q.get('material_object_ref')!=objects[1]])
                self.assertFalse(any(t.get('open_situated_correspondence_basis') for o in compose(c,hidden).candidate_actions for t in o.get('possible_end_trials',[])))
                for field in ('evidence_paths','lived_genesis_episodes','object_encounters','participation_history'):
                    cut=copy.deepcopy(a);cut[field]=[];self.assertFalse(trials(cut))
            else:self.assertFalse(trials(a))
        finally:rt.close()
        stage.update(act='OPEN',object=objects[1]);cold=ConstitutiveRuntime(db,semantic=svc)
        try:
            if mode=='forge':
                with self.assertRaisesRegex(ValueError,'UNISSUED_OR_AMBIGUOUS_POSSIBLE_END_TRIAL'):cold.step('a')
                self.assertEqual(cold.ledger.actor('a')[1],a);self.assertEqual(cold.ledger.world()[1],w);return
            r=cold.step('a');self.assertEqual(r['status'],'PERFORMED');self.assertEqual(r['attempt'],'INSPECT' if mode=='admit' else 'WAIT')
            now=cold.ledger.actor('a')[1];end=now['possible_ends'][0];self.assertEqual(end['status'],'POSSIBLE_NOT_ACQUIRED_MOTIVE');self.assertEqual(now['projects'],[])
            if mode=='admit':
                t=end['trial_history'][0];self.assertEqual(t['open_situated_correspondence_basis'],offered[0]['open_situated_correspondence_basis'])
                self.assertTrue(any(o['material_object_ref']==objects[1] and o['event_ref']==t['event_ref'] for o in now['object_encounters']))
            else:self.assertEqual(end.get('trial_history',[]),[])
            self.assertTrue(cold.verify()['valid'])
        finally:cold.close()

    def test_open_binding_actual_trial_or_abstention(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('admit','abstain','particular','forge'):
                with self.subTest(mode=mode):self.arm(str(Path(d)/(mode+'.db')),mode)
