"""Actual departure/arrival material receipts become historical ingredients.
No transfer of title, route authority, or other person's inner history.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_objects import OPEN_SHARED_USE_POLICY,ordinary_object_state
from um_sorok_organism.historical_formation import project_free_formation_source_rows,qualified_exercised_occurrence,historical_form_standing,world_qualified_formation_view
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection
from modern_generation_port_r28 import exercised_power_candidate
from tests.test_convergence_c64_child_material_exercise import tile


def circulating_tile(ref='workpiece'):
    obj=tile(ref,'red');obj['location']='workshop';obj['ordinary_handling'].update(initial={'location':'workshop','surface':'bench','face':0},destinations=['workshop','home'],handling_policy=OPEN_SHARED_USE_POLICY);return obj

def world():
    w=blank_world();w['sites']['workshop']['ordinary_surfaces']=['bench'];w['sites']['home']['ordinary_surfaces']=['table'];w['material_objects']={'workpiece':circulating_tile()};return w

class OwnCirculationFormation(unittest.TestCase):
    def arm(self,db,mode):
        s={'phase':'quiet'}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':None}
            aid=p['actor']['id'];phase=s['phase']
            if task=='actor_attempt':
                if aid!='carrier':return {'task':task,'action':'WAIT'}
                if phase in ('first','exercise'):
                    op='CARRY_OBJECT';target='home' if phase=='first' else 'workshop';obj='workpiece'
                elif phase in ('receive','later'):op='ORIENT';target=obj=None
                else:return {'task':task,'action':'WAIT'}
                if phase=='later' and not any('arrival-attention' in q.get('basis',[]) for q in p['options'] if q['action']=='ORIENT'):return {'task':task,'action':'WAIT'}
                rows=[(i,q) for i,q in enumerate(p['practical_options']) if q['operation']==op and q.get('project_id') is None and q['world_request']=={'operation':op,'material_object_ref':obj,'addressed_party_ref':target}];self.assertEqual(len(rows),1,(phase,rows));i,q=rows[0]
                if phase=='exercise':
                    j,f=next((j,f) for j,f in enumerate(q['historical_form_exercise_choices']) if f['source_form_ref']=='carry-relation');self.assertEqual(f['location'],'home');self.assertEqual(f['ordinary_object_binding']['selected_material_target'],'workshop')
                    if mode=='omit':return {'task':task,'practical_option_id':q['option_id']}
                    out={'task':task,'selection':{'roster':'practical_options','index':i,'exercise_index':j}}
                    bad=deepcopy(p);bad['practical_options'][i]['world_request']['addressed_party_ref']='home'
                    with self.assertRaises(ValueError):expand_actor_attempt_selection(bad,out)
                    return expand_actor_attempt_selection(p,out)
                return {'task':task,'practical_option_id':q['option_id']}
            self.assertEqual(task,'development');e=p['experience'];cs=[]
            if aid=='carrier' and phase=='first':
                self.assertEqual(e['location'],'home');sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_carry_object' and q.get('source_actor')==aid)
                cs=[{'kind':'ADD_FORM','form':{'id':'carry-relation','kind':'PRACTICE','content':'Carry this thing between these settings.','access':'tacit','cues':['material_surface:hue:red'],'enables':['CARRY_OBJECT'],'scope':{'locations':['home']}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]
            if aid=='carrier' and phase=='receive':
                rows=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='carry-relation' and q.get('actual_use_occurrence_ref')];self.assertEqual(len(rows),int(mode!='omit'))
                if rows:
                    q=rows[0];self.assertTrue(q['requires_exact_circulation_binding']);m=q['historical_ingredient']['ordinary_object_exercise_as_received'];self.assertEqual((m['selected_departure_location'],m['received_arrival_location']),('home','workshop'));self.assertEqual(m['selected_material_target'],'workshop')
                    sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_orient' and q.get('source_actor')==aid);v={'form':{'id':'arrival-attention','kind':'PRACTICE','content':'Here is another situation after bringing it back.','access':'tacit','cues':['orient'],'enables':['ORIENT'],'scope':{'locations':['workshop']}},'receiving_signs':[{'id':sign['id']}]}
                    self.assertIsNone(exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p));v['additional_ingredient_matches']=[];c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c)
                    if mode=='accept':cs=[c]
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            r.ledger.initialize(world(),[adult('carrier','Carrier','home')]);self.assertEqual(r.step('carrier',requested_action='REST')['status'],'PERFORMED');self.assertEqual(r.step('carrier',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
            s['phase']='first';self.assertEqual(r.step('carrier')['status'],'PERFORMED');s['phase']='exercise';self.assertEqual(r.step('carrier')['status'],'PERFORMED')
            a=r.ledger.actor('carrier')[1];w=r.ledger.world()[1];uses=project_free_formation_source_rows(a,a['forms']['carry-relation'],'workshop',w['clock']+1);self.assertEqual(len(uses),int(mode!='omit'))
            if uses:
                u=uses[0];self.assertEqual(u['ordinary_object_receipt']['selected_departure_location'],'home');self.assertEqual(u['location'],'workshop');occ=qualified_exercised_occurrence(w,a,u);self.assertIsNotNone(occ);self.assertEqual(occ['ordinary_object_occurrence']['actual_departure_location'],'home');self.assertEqual(occ['ordinary_object_occurrence']['actual_arrival_location'],'workshop')
            s['phase']='receive';self.assertEqual(r.step('carrier')['status'],'PERFORMED');a=r.ledger.actor('carrier')[1];w=r.ledger.world()[1];self.assertEqual('arrival-attention' in a['forms'],mode=='accept')
            if mode=='accept':
                f=a['forms']['arrival-attention'];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f));b=f['historical_formation'];self.assertEqual(b['exact_composition_world_receipts']['sources']['carry-relation']['ordinary_object_occurrence']['actual_arrival_location'],'workshop')
                cut=deepcopy(a);cut['object_encounters']=[q for q in cut['object_encounters'] if q['id']!=uses[0]['ordinary_object_receipt']['encounter_ref']];self.assertFalse(historical_form_standing(cut,f));self.assertTrue(historical_form_standing(cut,cut['forms']['carry-relation']))
                cut=deepcopy(w);ref=b['exact_composition_world_receipts']['sources']['carry-relation']['own_sign_ref'];cut['public_history']=[q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')!=ref];self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),f))
                cut=deepcopy(a);cf=cut['forms']['arrival-attention'];cf['historical_formation'].pop('exact_composition_world_receipts');cf['historical_formation'].pop('exact_composition_world_receipts_required');self.assertFalse(historical_form_standing(cut,cf))
            self.assertEqual(w['material_objects']['workpiece']['owner'],'community');self.assertFalse(a['projects']);self.assertTrue(r.verify()['valid']);r.close();r=ConstitutiveRuntime(str(db),semantic=svc);s['phase']='later';self.assertEqual(r.step('carrier')['attempt'],'ORIENT' if mode=='accept' else 'WAIT');self.assertTrue(r.verify()['valid'])
        finally:r.close()
    def test_actual_elected_circulation_and_later_form(self):
        for mode in ('accept','decline','omit'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)

class ReceivedCirculationFormation(unittest.TestCase):
    def arm(self,db,mode):
        s={'phase':'quiet'}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':None}
            aid=p['actor']['id'];phase=s['phase']
            if task=='actor_attempt':
                if aid=='carrier' and phase=='carry' and mode!='no_carry':op,obj,target='CARRY_OBJECT','workpiece','home'
                elif aid=='child' and phase in ('origin','exercise','receive','later'):
                    op,obj,target={'origin':('PRACTICE',None,None),'exercise':('PRACTICE',None,None),'receive':('TURN_OBJECT','toy',None),'later':('TURN_OBJECT','toy',None)}[phase]
                    if phase=='later' and not any('received-circulation' in q.get('basis',[]) for q in p['options'] if q['action']=='TURN_OBJECT'):return {'task':task,'action':'WAIT'}
                else:return {'task':task,'action':'WAIT'}
                rows=[(i,q) for i,q in enumerate(p['practical_options']) if q['operation']==op and q.get('project_id') is None and q['world_request']=={'operation':op,'material_object_ref':obj,'addressed_party_ref':target}];self.assertEqual(len(rows),1,(phase,rows));i,q=rows[0]
                if aid=='child' and phase in ('exercise','later'):
                    fid='body-practice' if phase=='exercise' else 'received-circulation';j,f=next((j,f) for j,f in enumerate(q['historical_form_exercise_choices']) if f['source_form_ref']==fid)
                    return expand_actor_attempt_selection(p,{'task':task,'selection':{'roster':'practical_options','index':i,'exercise_index':j}})
                return {'task':task,'practical_option_id':q['option_id']}
            self.assertEqual(task,'development');e=p['experience'];cs=[]
            if aid=='child' and phase=='origin':
                sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_practice' and q.get('source_actor')==aid)
                cs=[{'kind':'ADD_FORM','form':{'id':'body-practice','kind':'PRACTICE','content':'Moving here.','access':'tacit','cues':['practice'],'enables':['PRACTICE'],'scope':{'locations':['home']}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]
            if aid=='child' and phase=='receive':
                q,=[q for q in p['historically_exercised_formation_sources'] if q['source_form_ref']=='body-practice' and q.get('actual_use_occurrence_ref')]
                rows=[o for o in q.get('available_intervening_other_activities',[]) if o['personal_receipt']['receipt']['sign_kind']=='performed_carry_object' and o['personal_receipt'].get('received_object_ref')=='workpiece'];self.assertEqual(len(rows),int(mode!='no_carry'))
                if rows:
                    other=rows[0];self.assertEqual(other['personal_receipt']['receipt']['location'],'home');self.assertEqual(other['personal_receipt']['receipt']['source_actor'],'carrier');self.assertIn('received_ordinary_act',other['personal_receipt']);s['other']=other
                    sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_turn_object' and q.get('source_actor')==aid)
                    v={'form':{'id':'received-circulation','kind':'TENSION','content':'Things are brought here and can change here.','access':'tacit','cues':['material_surface:hue:blue'],'enables':['TURN_OBJECT'],'scope':{'locations':['home']},'tendencies':[{'action':'TURN_OBJECT','polarity':'APPROACH'}]},'receiving_signs':[{'id':sign['id']}],'additional_ingredient_matches':[],'intervening_other_activity_ref':other['id']}
                    c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c)
                    if mode=='accept':cs=[c]
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            w=world();toy=tile('toy','red');toy['ordinary_handling']['initial']['surface']='table';w['material_objects']['toy']=toy
            n=newborn('child','Synthetic older child');n['age_days']=180;n['body'].update(motor=.45,sensor=.85,rest=.95,nutrition=.95)
            r.ledger.initialize(w,[n,adult('carrier','Carrier','home')]);r.step('carrier',requested_action='REST');r.step('carrier',requested_action='MOVE',object_ref='workshop')
            for phase in ('origin','exercise'):
                s['phase']=phase;self.assertEqual(r.step('child')['status'],'PERFORMED')
            s['phase']='carry';z=r.step('carrier');self.assertEqual(z['attempt'],'WAIT' if mode=='no_carry' else 'CARRY_OBJECT')
            s['phase']='receive';self.assertEqual(r.step('child')['status'],'PERFORMED');a=r.ledger.actor('child')[1];w=r.ledger.world()[1];self.assertEqual('received-circulation' in a['forms'],mode=='accept')
            if mode=='accept':
                f=a['forms']['received-circulation'];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f));other=f['historical_formation']['exact_composition_world_receipts']['intervening_other_activity']['personal_receipt'];ref=other['receipt']['event_ref'];cut=deepcopy(a);cut['evidence_paths']=[q for q in cut['evidence_paths'] if q['event']!=ref];self.assertFalse(historical_form_standing(cut,f));self.assertTrue(historical_form_standing(cut,cut['forms']['body-practice']))
                cut=deepcopy(w);act=other['received_ordinary_act']['act_ref'];cut['public_history']=[q for q in cut['public_history'] if q.get('ordinary_object_act_ref')!=act];self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),f))
            r.close();r=ConstitutiveRuntime(str(db),semantic=svc);s['phase']='later';self.assertEqual(r.step('child')['attempt'],'TURN_OBJECT' if mode=='accept' else 'WAIT');self.assertFalse(r.ledger.actor('child')[1]['projects']);self.assertTrue(r.verify()['valid'])
        finally:r.close()
    def test_actual_received_independent_carry_is_optional_ingredient(self):
        for mode in ('accept','decline','no_carry'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
