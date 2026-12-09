"""An independently moved material condition blocks institutional action,
not an already grounded own undertaking. Source-free controlled policies.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h157_material_cultural_availability import world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref,history,drop_in_material_context,personally_lived_drop_in_participation
from um_sorok_organism.constitution import materialize,actor_access
from um_sorok_organism.ordinary_course_formation import ordinary_course_project_available

class MaterialCulturalProject(unittest.TestCase):
    def test_other_changes_access_not_own_acquired_history(self):
        stage={'action':'WAIT','notice':False,'trial':False,'takeup':False,'recruit':False}
        selected=[]
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
            if task=='actor_attempt':
                if stage['recruit']:
                    opts=[q for q in p.get('practical_options',[]) if q.get('project_id') and q['operation']=='SING' and q.get('world_request',{}).get('addressed_party_ref') is None and q.get('world_request',{}).get('material_object_ref') is None]
                    if opts:
                        selected.append(opts[0]);return {'task':task,'action':'SING','practical_option_id':opts[0]['option_id']}
                    return {'task':task,'action':'WAIT'}
                if stage['trial']:
                    opts=[q for q in p.get('possible_end_trials',[]) if q.get('ordinary_course_basis_ref')]
                    if opts:return {'task':task,'possible_end_trial_id':opts[0]['trial_id']}
                    return {'task':task,'action':'WAIT'}
                return {'task':task,'action':stage['action']}
            if task=='development':
                if p.get('actor',{}).get('id')!='a':return {'task':task,'candidates':[]}
                if stage['notice']:
                    opts=p.get('historically_possible_ordinary_course_ends',[])
                    if opts:
                        q=opts[0];return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','possible_object':'Explore singing again','possible_means':['SING'],'cue_terms':['sing'],'perceived_cue_ref':q['perceived_cue_ref'],'ordinary_course_end_basis':q}]}
                if stage['takeup']:return {'task':task,'candidates':p.get('historically_possible_ordinary_course_takeups',[])[:1]}
                return {'task':task,'candidates':[]}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        with TemporaryDirectory() as d:
            db=Path(d)/'life';r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                w=world();w['material_objects']['tile']['ordinary_handling']['participants']=['b']
                r.ledger.initialize(w,[adult(a,a.upper()) for a in ('a','b','c')]);r.background(4)
                first,second,third=[drop_in_ref('evening',t) for t in (4,11,18)]
                self.assertEqual(r.step('a',requested_action='SING',object_ref=first)['status'],'PERFORMED')
                row=deepcopy(history(r.ledger.world()[1])[4][first]['a'])
                stage.update(action='SING',notice=True);r.step('a');stage['notice']=False
                stage['trial']=True;self.assertEqual(r.step('a')['attempt'],'SING');stage['trial']=False
                stage['takeup']=True;r.step('a');stage['takeup']=False
                a=r.ledger.actor('a')[1];p=deepcopy(a['projects'][0]);self.assertTrue(p['takeup_evidence']['ordinary_course_takeup_basis']['prior_trial_ref'])
                self.assertEqual(r.ledger.world()[1]['clock'],8)
                self.assertEqual(r.step('b',requested_action='CARRY_OBJECT',target='workshop',object_ref='tile')['status'],'PERFORMED')
                r.background(2);w=r.ledger.world()[1];self.assertEqual(w['clock'],11)
                self.assertIsNone(drop_in_material_context(w,w['ordinary_occasion_charters']['evening']))
                self.assertEqual(history(w)[4][first]['a'],row)
                self.assertEqual(r.step('a',requested_action='SING',object_ref=second)['status'],'BLOCKED')
                snap=(r.ledger.world(),r.ledger.actors());self.assertTrue(r.verify()['valid'])
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                w=r.ledger.world()[1];a=r.ledger.actor('a')[1]
                self.assertTrue(ordinary_course_project_available(materialize(a,w),a['projects'][0],actor_access(a,w)))
                stage['recruit']=True;result=r.step('a');stage['recruit']=False
                self.assertEqual(result['attempt'],'SING');self.assertEqual(result['status'],'PERFORMED');self.assertEqual(selected[-1]['project_id'],p['id'])
                self.assertEqual(r.step('b',requested_action='CARRY_OBJECT',target='home',object_ref='tile')['status'],'PERFORMED')
                self.assertEqual(r.ledger.world()[1]['clock'],14)
                r.background(4);self.assertEqual(r.step('a',requested_action='SING',object_ref=third)['status'],'PERFORMED')
                w=r.ledger.world()[1];a=r.ledger.actor('a')[1];acts=history(w)[4]
                self.assertEqual(acts[first]['a'],row);self.assertNotIn(second,acts);self.assertIn('a',acts[third]);self.assertEqual(len(personally_lived_drop_in_participation(w,a,'evening')),2)
                self.assertEqual(a['projects'][0]['id'],p['id']);self.assertTrue(r.verify()['valid'])
                bad=deepcopy(w);bad['ordinary_occasion_history'][0].pop('material_context_receipt')
                with self.assertRaises(ValueError):history(bad)
                self.assertFalse(ordinary_course_project_available(materialize(a,bad),a['projects'][0],actor_access(a,w)))
            finally:r.close()
