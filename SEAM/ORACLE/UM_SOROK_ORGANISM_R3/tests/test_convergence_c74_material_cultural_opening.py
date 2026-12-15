"""M2 SHARED-MATERIAL-3/4 sourcewise intake on joined C73, with actual elected
material acts and cultural participation, not an inferred shared intention."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult,blank_world,GRADE,digest,stable_id
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_objects import OPEN_SHARED_USE_POLICY,ordinary_object_state_at
from um_sorok_organism.ordinary_occasions import (DROP_IN_POLICY,drop_in_ref,occasion_terms,history,
    drop_in_material_context,personally_lived_drop_in_participation,charters)
from um_sorok_organism.material_conjunction import admit_authored_structural_history,evaluate_material_conjunction
from um_sorok_organism.ordinary_course_formation import supported_own_cultural_sources,ordinary_course_world_standing,ordinary_course_end_standing


def fixture(kind):
    w=blank_world();w['sites']['home']['ordinary_surfaces']=['table'];w['sites']['workshop']['ordinary_surfaces']=['shelf']
    w['material_objects']['tile']={'id':'tile','kind':'ORDINARY_MATERIAL_OBJECT','location':'home','visible':True,'grade':GRADE,'condition':.96,'owner':'community',
        'ordinary_handling':{'source_ref':'fiction:table-object','initial':{'location':'home','surface':'table','face':0},
            'faces':[{'hue':'red','contour':'round','pattern':'plain'},{'hue':'blue','contour':'round','pattern':'striped'}],
            'participants':[],'destinations':['home','workshop'],'handling_policy':OPEN_SHARED_USE_POLICY}}
    q={'kind':kind,'object_ref':'tile'}
    if kind=='ORDINARY_OBJECT_STATE':q.update(location='home',surface='table',face=1)
    p={'id':'evening','policy':DROP_IN_POLICY,'source_ref':'fiction:material-occasion','site':'home','activity':'SING','participants':['a','b','c'],'places':2,'start':4,'end':15,'public_notice_ref':'poster','required_material_context':q}
    w['ordinary_occasion_charters']={'evening':p}
    w['public_notices']=[{'id':'poster','location':'home','public':True,'effective_from':0,'effective_until':3,'public_text':'Singing, when the required table arrangement is available.','public_terms':['singing','open participation'],'ordinary_occasion_terms':occasion_terms(p)}]
    law={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'fiction:arrangement-rule','positions':[],
        'rules':[{'id':'practice-arrangement','operation':'PRACTICE','location':'home','source_ref':'fiction:arrangement-rule','effective_from':0,'effective_until':None,'all_of':[deepcopy(q)]}]}
    return w,law


class MaterialCulturalOpening(unittest.TestCase):
    def arm(self,db,kind,changed):
        phase={'name':'notice'};ref=drop_in_ref('evening')
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            aid=p['actor']['id'];name=phase['name']
            if task=='development':
                if aid=='b' and name=='focal':
                    rows=[q for q in p.get('historically_possible_ordinary_course_ends',[]) if q['source'].get('source_kind')=='PERSONALLY_LIVED_DROP_IN' and q['source']['program_ref']=='evening' and 'intervening_other_activity' not in q]
                    self.assertEqual(len(rows),int(changed))
                    if rows:
                        q=rows[0];self.assertNotIn('opening_state',q)
                        return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','possible_object':'Return to singing outside the particular evening.',
                            'possible_means':['SING'],'cue_terms':[],'perceived_cue_ref':q['perceived_cue_ref'],'ordinary_course_end_basis':q}]}
                return {'task':task,'candidates':[]}
            if aid=='b' and name=='focal':
                rows=[q for q in p['practical_options'] if q['operation']=='SING' and q.get('project_id') is None and q['world_request'].get('material_object_ref') is None]
                self.assertTrue(rows);return {'task':task,'practical_option_id':rows[0]['option_id']}
            if aid=='a' and name in ('change','restore'):
                if not changed:return {'task':task,'action':'WAIT'}
                op='TURN_OBJECT' if kind=='ORDINARY_OBJECT_STATE' else 'CARRY_OBJECT'
                target=None if op=='TURN_OBJECT' else ('workshop' if name=='change' else 'home')
                rows=[q for q in p['practical_options'] if q['operation']==op and q['world_request'].get('material_object_ref')=='tile' and q['world_request'].get('addressed_party_ref')==target]
                self.assertEqual(len(rows),1,(name,rows));return {'task':task,'practical_option_id':rows[0]['option_id']}
            if aid=='b' and name in ('before','participate'):
                rows=[q for q in p['practical_options'] if q['operation']=='SING' and q['world_request'].get('material_object_ref')==ref]
                self.assertTrue(rows)
                return {'task':task,'practical_option_id':rows[0]['option_id']}
            return {'task':task,'action':'WAIT'}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            w,law=fixture(kind);admit_authored_structural_history(w,{'a','b','c'},law)
            r.ledger.initialize(w,[adult(a,a.upper()) for a in ('a','b','c')],source_seals=[('arrangement','FICTIONAL_WORLD_CONDITIONING',law)])
            self.assertEqual(r.step('b',requested_action='INSPECT',object_ref='poster')['status'],'PERFORMED')
            if kind=='ORDINARY_OBJECT_ABSENCE':
                self.assertEqual(r.step('a',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                self.assertEqual(r.step('a',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
            r.background(4-r.ledger.world()[1]['clock']);w=r.ledger.world()[1];p=w['ordinary_occasion_charters']['evening'];self.assertIsNone(drop_in_material_context(w,p))
            phase['name']='before';z=r.step('b');self.assertEqual((z['attempt'],z['status']),('SING','BLOCKED'))
            phase['name']='change';self.assertEqual(r.step('a')['status'],'PERFORMED');w=r.ledger.world()[1];p=w['ordinary_occasion_charters']['evening']
            gate=evaluate_material_conjunction(w,'b','home','PRACTICE');self.assertEqual(gate['decision'],'PERMITTED_BY_ALL_RULES' if changed else 'BLOCKED')
            self.assertEqual(bool(drop_in_material_context(w,p)),changed)
            if changed:
                act=w['material_objects']['tile']['ordinary_handling_history'][-1];self.assertIn(act['id'],gate['readset'])
            phase['name']='participate';z=r.step('b');self.assertEqual((z['attempt'],z['status']),('SING','PERFORMED' if changed else 'BLOCKED'))
            w=r.ledger.world()[1];a=r.ledger.actor('b')[1]
            self.assertEqual(len(personally_lived_drop_in_participation(w,a,'evening')),int(changed))
            self.assertEqual(len(supported_own_cultural_sources(w,a,'SING')),int(changed))
            if changed:
                row=deepcopy(history(w)[4][ref]['b']);receipt=row['material_context_receipt'];at=receipt['opening_clock']
                self.assertEqual(receipt['opening_state'],ordinary_object_state_at(w,w['material_objects']['tile'],at))
                self.assertTrue(receipt['not_actual_use_or_personal_perception'])
                # The actor-local source does not disclose the analytic opening state.
                lived=personally_lived_drop_in_participation(w,a,'evening')[0]
                self.assertNotIn('opening_state',lived);self.assertNotIn('material_context_receipt',lived)
                forged=deepcopy(w);rr=forged['ordinary_occasion_history'][0]['material_context_receipt'];rr['opening_state']['location']='hall' if kind=='ORDINARY_OBJECT_ABSENCE' else 'home';rr['opening_state']['face']=0 if kind=='ORDINARY_OBJECT_STATE' else 1
                rr['opening_state_digest']=digest(rr['opening_state']);rr.pop('id');rr['id']=stable_id('ordinary_occasion_material_context',rr)
                with self.assertRaises(ValueError):history(forged)
                phase['name']='restore';self.assertEqual(r.step('a')['status'],'PERFORMED');w=r.ledger.world()[1]
                self.assertIsNone(drop_in_material_context(w,w['ordinary_occasion_charters']['evening']))
                self.assertEqual(evaluate_material_conjunction(w,'b','home','PRACTICE')['decision'],'BLOCKED')
                self.assertEqual(history(w)[4][ref]['b'],row)
                self.assertEqual(len(supported_own_cultural_sources(w,r.ledger.actor('b')[1],'SING')),1)
                cut=deepcopy(w);cut['public_history']=[q for q in cut['public_history'] if q.get('ordinary_object_act_ref')!=act['id']]
                with self.assertRaises(ValueError):history(cut)
            phase['name']='focal';z=r.step('b');self.assertEqual((z['attempt'],z['status']),('SING','PERFORMED'))
            a=r.ledger.actor('b')[1];w=r.ledger.world()[1];ends=[e for e in a['possible_ends'] if e.get('ordinary_course_end_basis')]
            self.assertEqual(len(ends),int(changed))
            if changed:
                basis=ends[0]['ordinary_course_end_basis'];self.assertTrue(ordinary_course_world_standing(w,a,basis))
                self.assertTrue(ordinary_course_end_standing(a,basis));self.assertFalse(a['projects'])
                cut=deepcopy(w);cut['public_history']=[q for q in cut['public_history'] if q.get('ordinary_object_act_ref')!=act['id']]
                self.assertFalse(ordinary_course_world_standing(cut,a,basis));self.assertTrue(ordinary_course_end_standing(a,basis))
            self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
        finally:r.close()
        r=ConstitutiveRuntime(str(db),semantic=svc)
        try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
        finally:r.close()

    def test_actual_state_and_absence_open_then_close_cultural_life(self):
        for kind in ('ORDINARY_OBJECT_STATE','ORDINARY_OBJECT_ABSENCE'):
            for changed in (True,False):
                with self.subTest(kind=kind,changed=changed),TemporaryDirectory() as d:self.arm(Path(d)/'life',kind,changed)

    def test_absence_is_not_an_unknown_or_unqualified_object(self):
        for bad in ({'kind':'ORDINARY_OBJECT_ABSENCE','object_ref':'missing'},{'kind':'ORDINARY_OBJECT_ABSENCE','object_ref':'tile','location':'home'},{'kind':'ORDINARY_OBJECT_ABSENCE','object_ref':''}):
            w,law=fixture('ORDINARY_OBJECT_ABSENCE');w['positions']={a:'home' for a in ('a','b','c')};law['rules'][0]['all_of']=[bad]
            with self.assertRaises(ValueError):admit_authored_structural_history(deepcopy(w),{'a','b','c'},law)
            w['ordinary_occasion_charters']['evening']['required_material_context']=bad
            with self.assertRaises(ValueError):charters(w)
