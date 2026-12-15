"""Sourcewise M2 SHARED-MATERIAL-2 intake with a continuing immature course.
Shared movement changes two settings; the child acquires no adult project.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult,newborn,blank_world,GRADE
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_objects import OPEN_EXPLORATION_POLICY,OPEN_SHARED_USE_POLICY,ordinary_object_state,ordinary_product_forms
from um_sorok_organism.material_conjunction import admit_authored_structural_history
from um_sorok_organism.originary_world import POLICY,prepare_originary_world
from um_sorok_organism.historical_formation import historical_form_standing,world_qualified_formation_view
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection
from modern_generation_port_r28 import exercised_power_candidate
from tests.test_convergence_c58_shared_material import product
from tests.test_convergence_c64_child_material_exercise import tile

class SharedCirculation(unittest.TestCase):
    def arm(self,db,mode):
        s={'phase':'quiet'}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':None}
            aid=p['actor']['id'];phase=s['phase']
            if task=='actor_attempt':
                if aid=='maker' and phase=='carry':
                    rows=[(i,q) for i,q in enumerate(p['practical_options']) if q['operation']=='CARRY_OBJECT' and q['world_request'].get('material_object_ref')=='workpiece' and q['world_request'].get('addressed_party_ref')=='home']
                    self.assertEqual(len(rows),int(mode!='occupied'))
                    if mode!='carried':return {'task':task,'action':'WAIT'}
                    return {'task':task,'practical_option_id':rows[0][1]['option_id']}
                if aid=='other' and phase=='make':
                    q,=[q for q in p['practical_options'] if q['operation']=='MAKE_OBJECT' and q.get('project_id')=='make_other'];return {'task':task,'practical_option_id':q['option_id']}
                if aid=='child' and phase in ('practice','acquire','exercise','receive','later'):
                    op={'practice':'PRACTICE','acquire':'TURN_OBJECT','exercise':'TURN_OBJECT','receive':'ORIENT','later':'ORIENT'}[phase];obj='workpiece' if op=='TURN_OBJECT' else None
                    if phase=='later' and not any('circulation-attention' in q.get('basis',[]) for q in p['options'] if q['action']=='ORIENT'):return {'task':task,'action':'WAIT'}
                    rows=[(i,q) for i,q in enumerate(p['practical_options']) if q['operation']==op and q.get('project_id') is None and q['world_request'].get('material_object_ref')==obj]
                    self.assertEqual(len(rows),1,(phase,rows));i,q=rows[0]
                    if phase=='exercise':
                        j,c=next((j,c) for j,c in enumerate(q['historical_form_exercise_choices']) if c['source_form_ref']=='circulation-exploration')
                        return expand_actor_attempt_selection(p,{'task':task,'selection':{'roster':'practical_options','index':i,'exercise_index':j}})
                    return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            self.assertEqual(task,'development');e=p['experience'];cs=[]
            if aid=='child' and phase=='acquire':
                sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_turn_object' and q.get('source_actor')==aid)
                cs=[{'kind':'ADD_FORM','form':{'id':'circulation-exploration','kind':'PRACTICE','content':'This object here can be turned again.','access':'tacit','cues':['material_surface:hue:blue'],'enables':['TURN_OBJECT'],'scope':{'locations':['home']}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]
            if aid=='child' and phase=='receive':
                q,=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='circulation-exploration' and q.get('actual_use_occurrence_ref')]
                self.assertEqual(q['historical_ingredient']['ordinary_object_exercise_as_received']['material_object_ref'],'workpiece')
                sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_orient' and q.get('source_actor')==aid)
                c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,{'form':{'id':'circulation-attention','kind':'PRACTICE','content':'Turn toward the surroundings after handling.','access':'tacit','cues':['orient'],'enables':['ORIENT'],'scope':{'locations':['home']}},'receiving_signs':[{'id':sign['id']}],'additional_ingredient_matches':[]},p);self.assertIsNotNone(c);cs=[c]
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            w=blank_world();w['sites']['workshop'].update(stock=10,material_use_grants=['other'],ordinary_surfaces=['bench'],ordinary_surface_limits={'bench':1},ordinary_product_forms={'other_form':product('other_form','workshop',False)})
            w['sites']['home'].update(ordinary_surfaces=['table'],ordinary_surface_limits={'table':1})
            obj=tile('workpiece','red');obj['location']='workshop';obj['ordinary_handling'].update(initial={'location':'workshop','surface':'bench','face':0},destinations=['workshop','home'],handling_policy=OPEN_SHARED_USE_POLICY);w['material_objects']={'workpiece':obj}
            if mode=='occupied':
                blocker=tile('blocker','yellow');blocker['ordinary_handling']['initial']['surface']='table';w['material_objects']['blocker']=blocker
            child=newborn('child','Synthetic older child','home');child['age_days']=180;child['body'].update(motor=.45,sensor=.85,rest=.95,nutrition=.95)
            maker=adult('maker','Maker','home');other=adult('other','Other','workshop');other['projects']=[{'id':'make_other','object':'make another object','means':['MAKE_OBJECT'],'material_product_form_ref':'other_form','status':'active','priority':.6}]
            spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'fiction:shared-practice','positions':[], 'rules':[{'id':'home-practice','operation':'PRACTICE','location':'home','source_ref':'fiction:shared-practice','effective_from':0,'effective_until':None,'all_of':[{'kind':'ORDINARY_OBJECT_STATE','object_ref':'workpiece','location':'home'}]}]}
            admit_authored_structural_history(w,{'maker','other','child'},spec);r.ledger.initialize(w,[maker,other,child],source_seals=[('state-law','FICTIONAL_WORLD_CONDITIONING',spec)])
            self.assertEqual(r.step('maker',requested_action='REST')['status'],'PERFORMED');self.assertEqual(r.step('maker',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
            self.assertEqual(r.step('child',requested_action='PRACTICE')['status'],'BLOCKED');s['phase']='make';self.assertEqual(r.step('other')['status'],'BLOCKED')
            s['phase']='carry';x=r.step('maker');self.assertEqual((x['attempt'],x['status']),('CARRY_OBJECT' if mode=='carried' else 'WAIT','PERFORMED'))
            w=r.ledger.world()[1];self.assertEqual(w['material_objects']['workpiece']['location'],'home' if mode=='carried' else 'workshop');self.assertEqual(w['positions']['maker'],'home' if mode=='carried' else 'workshop');self.assertEqual(w['material_objects']['workpiece']['owner'],'community')
            if mode=='carried':
                s['phase']='practice';self.assertEqual(r.step('child')['status'],'PERFORMED');r.step('other',requested_action='REST');s['phase']='make';self.assertEqual(r.step('other')['status'],'PERFORMED');self.assertEqual(r.ledger.world()[1]['sites']['workshop']['stock'],8)
                for phase in ('acquire','exercise','receive'):
                    s['phase']=phase;self.assertEqual(r.step('child')['status'],'PERFORMED',phase)
                a=r.ledger.actor('child')[1];world=r.ledger.world()[1];f=a['forms']['circulation-attention'];self.assertTrue(historical_form_standing(world_qualified_formation_view(world,a),f))
                # The carry is an actual material precondition and the later
                # receipt is actor-local; severing replay invalidates material state.
                bad=deepcopy(world);act=world['material_objects']['workpiece']['ordinary_handling_history'][0]['id'];bad['public_history']=[q for q in bad['public_history'] if q.get('ordinary_object_act_ref')!=act]
                with self.assertRaises(ValueError):ordinary_object_state(bad,bad['material_objects']['workpiece'])
            else:
                self.assertEqual(r.step('child',requested_action='PRACTICE')['status'],'BLOCKED');s['phase']='make';self.assertEqual(r.step('other')['status'],'BLOCKED');self.assertEqual(r.ledger.world()[1]['sites']['workshop']['stock'],10)
            self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
            s['phase']='later';self.assertEqual(r.step('child')['attempt'],'ORIENT' if mode=='carried' else 'WAIT');self.assertFalse(r.ledger.actor('child')[1]['projects']);self.assertTrue(r.verify()['valid'])
        finally:r.close()
    def test_two_setting_consequences_and_immature_continuation(self):
        for mode in ('carried','withheld','occupied'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
    def test_originary_cross_site_validation(self):
        f=product('shared','garden',True);f.update(handling_policy=OPEN_SHARED_USE_POLICY,destinations=['garden','yard']);sites={'garden':{'source_ref':'fiction:garden','historical_premise':'Garden bench.','opening':{'food':1,'stock':4,'access':'public','ordinary_surfaces':['bench'],'ordinary_product_forms':{'shared':f}}},'yard':{'source_ref':'fiction:yard','historical_premise':'Yard bench.','opening':{'food':1,'stock':4,'access':'public','ordinary_surfaces':['bench']}}};spec={'policy':POLICY,'source_ref':'fiction:circulation','sites':sites,'adult_locations':{'maker':'garden'}}
        for order in (sites,dict(reversed(list(sites.items())))):
            ss={**spec,'sites':order};w=prepare_originary_world('w1',ss,['maker']);self.assertEqual(ordinary_product_forms(w,'garden')['shared'],f)
        for field,value in [('destinations',[]),('destinations',['garden','unknown']),('participants',['maker']),('handling_policy',OPEN_EXPLORATION_POLICY)]:
            bad=deepcopy(spec);bad['sites']['garden']['opening']['ordinary_product_forms']['shared'][field]=value
            with self.assertRaises(ValueError):prepare_originary_world('w1',bad,['maker'])

    def test_produced_shared_object_circulates_without_title_or_labor_transfer(self):
        with TemporaryDirectory() as d:
            state={'phase':'make','ref':None}
            def policy(task,p):
                if task=='expression':return {'task':task,'surface':None}
                if task=='development':return {'task':task,'candidates':[]}
                if p['actor']['id']=='maker' and state['phase']=='make':
                    q,=[q for q in p['practical_options'] if q['operation']=='MAKE_OBJECT' and q.get('project_id')=='make'];return {'task':task,'practical_option_id':q['option_id']}
                if p['actor']['id']=='carrier' and state['phase']=='carry':
                    q,=[q for q in p['practical_options'] if q['operation']=='CARRY_OBJECT' and q['world_request'].get('material_object_ref')==state['ref'] and q['world_request'].get('addressed_party_ref')=='home'];return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            svc=ValidatingSemanticService(CallbackLLMProvider(policy));db=Path(d)/'life';r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                w=blank_world();f=product('shared','workshop',True);f.update(handling_policy=OPEN_SHARED_USE_POLICY,destinations=['workshop','home']);w['sites']['workshop'].update(stock=10,material_use_grants=['maker'],ordinary_surfaces=['bench'],ordinary_product_forms={'shared':f});w['sites']['home']['ordinary_surfaces']=['table']
                maker=adult('maker','Maker','workshop');maker['projects']=[{'id':'make','object':'shared useful material','means':['MAKE_OBJECT'],'material_product_form_ref':'shared','status':'active'}];carrier=adult('carrier','Carrier','home');r.ledger.initialize(w,[maker,carrier]);before=r.ledger.world()[1]
                self.assertEqual(r.step('maker')['status'],'PERFORMED');world=r.ledger.world()[1];ref,=set(world['material_objects'])-set(before['material_objects']);state['ref']=ref;old=world['material_objects'][ref]
                self.assertEqual(r.step('carrier',requested_action='REST')['status'],'PERFORMED');self.assertEqual(r.step('carrier',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED');state['phase']='carry';self.assertEqual(r.step('carrier')['status'],'PERFORMED');world=r.ledger.world()[1];obj=world['material_objects'][ref]
                self.assertEqual(ordinary_object_state(world,obj)['location'],'home');self.assertEqual(obj['maker'],'maker');self.assertEqual(obj['owner'],'workshop_steward');self.assertEqual(obj['ordinary_product_origin'],old['ordinary_product_origin']);self.assertEqual(obj['objective_labor_history'],old['objective_labor_history']);self.assertEqual(world['sites']['workshop']['stock'],8);self.assertTrue(r.verify()['valid'])
                snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()
