"""Acquired organization, independent change to finite shared material,
actual object-and-destination exercise, then further optional acquisition.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_objects import ordinary_object_state
from um_sorok_organism.historical_formation import historical_form_standing,world_qualified_formation_view,project_free_formation_source_rows,qualified_exercised_occurrence
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection
from modern_generation_port_r28 import exercised_power_candidate
from tests.test_convergence_c64_child_material_exercise import tile


class ArrangementExercise(unittest.TestCase):
    def arm(self,db,mode):
        s={'phase':'acquire'}
        def policy(task,p):
            aid=p.get('actor',{}).get('id');phase=s['phase']
            if task=='expression':return {'task':task,'surface':None}
            if task=='actor_attempt':
                if aid=='other':
                    op,obj,target={'occupy':('PLACE_OBJECT','blocker','shelf'),'release':('PLACE_OBJECT','blocker','bench')}.get(phase,('WAIT',None,None))
                else:
                    op,obj,target={'acquire':('PLACE_OBJECT','toy','tray'),'blocked':('PLACE_OBJECT','toy','shelf'),
                        'exercise':('PLACE_OBJECT','toy','shelf'),'receive':('ORIENT',None,None),'later':('ORIENT',None,None)}.get(phase,('WAIT',None,None))
                if op=='WAIT':return {'task':task,'action':'WAIT'}
                rows=[(i,q) for i,q in enumerate(p['practical_options']) if q['operation']==op and q.get('project_id') is None
                      and q['world_request']=={'operation':op,'addressed_party_ref':target,'material_object_ref':obj}]
                if aid=='child' and phase in ('blocked','exercise'):
                    self.assertEqual(len(rows),int(phase=='exercise' and mode!='no_release'))
                    self.assertTrue(any('arrange' in o.get('basis',[]) for o in p['options'] if o['action']=='PLACE_OBJECT'))
                    if not rows:return {'task':task,'action':'WAIT'}
                    i,o=rows[0];j,q=next((j,q) for j,q in enumerate(o['historical_form_exercise_choices']) if q['source_form_ref']=='arrange')
                    self.assertEqual(q['ordinary_object_binding']['selected_material_target'],'shelf')
                    if mode=='omit':return {'task':task,'practical_option_id':o['option_id']}
                    out={'task':task,'selection':{'roster':'practical_options','index':i,'exercise_index':j}}
                    bad=deepcopy(p);bad['practical_options'][i]['world_request']['addressed_party_ref']='bench'
                    with self.assertRaises(ValueError):expand_actor_attempt_selection(bad,out)
                    return expand_actor_attempt_selection(p,out)
                if aid=='child' and phase=='later' and not any('arrangement-attention' in q.get('basis',[]) for q in p['options'] if q['action']=='ORIENT'):
                    return {'task':task,'action':'WAIT'}
                self.assertEqual(len(rows),1,(phase,aid,rows));return {'task':task,'practical_option_id':rows[0][1]['option_id']}
            self.assertEqual(task,'development');e=p['experience']
            if aid=='child' and phase=='acquire':
                sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_place_object' and c.get('source_actor')==aid)
                return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':'arrange','kind':'PRACTICE','content':'Changing where this familiar thing rests.','access':'tacit','cues':['material_surface:hue:red'],'enables':['PLACE_OBJECT'],'scope':{'locations':['home']}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]}
            if aid=='child' and phase=='receive':
                rows=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='arrange' and q.get('actual_use_occurrence_ref')]
                self.assertEqual(len(rows),int(mode not in ('omit','no_release')))
                if rows and mode!='decline':
                    q=rows[0];m=q['historical_ingredient']['ordinary_object_exercise_as_received'];self.assertEqual(m['selected_material_target'],'shelf');self.assertEqual(m['material_object_ref'],'toy')
                    sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_orient' and c.get('source_actor')==aid)
                    v={'form':{'id':'arrangement-attention','kind':'PRACTICE','content':'After placing this thing, look toward what is here.','access':'tacit','cues':['orient'],'enables':['ORIENT'],'scope':{'locations':['home']}},'receiving_signs':[{'id':sign['id']}],'additional_ingredient_matches':[]}
                    c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c);return {'task':task,'candidates':[c]}
            return {'task':task,'candidates':[]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            w=blank_world();w['sites']['home'].update(ordinary_surfaces=['bench','tray','shelf'],ordinary_surface_limits={'shelf':1})
            w['material_objects']={'toy':tile('toy','red'),'blocker':tile('blocker','yellow')}
            a=newborn('child','Synthetic older infant');a['age_days']=180;a['body']['motor']=.32 # authored start, not demonstrated ontogenesis
            r.ledger.initialize(w,[a,adult('other','Independent Other')]);self.assertEqual(r.step('child')['status'],'PERFORMED')
            s['phase']='occupy';self.assertEqual(r.step('other')['status'],'PERFORMED');w=r.ledger.world()[1];self.assertEqual(ordinary_object_state(w,w['material_objects']['blocker'])['surface'],'shelf')
            s['phase']='blocked';z=r.step('child');self.assertEqual((z['attempt'],z['status']),('WAIT','PERFORMED'))
            if mode!='no_release':s['phase']='release';self.assertEqual(r.step('other')['status'],'PERFORMED')
            r.close();r=ConstitutiveRuntime(str(db),semantic=svc);s['phase']='exercise';z=r.step('child');self.assertEqual((z['attempt'],z['status']),('WAIT' if mode=='no_release' else 'PLACE_OBJECT','PERFORMED'))
            w=r.ledger.world()[1];self.assertEqual(ordinary_object_state(w,w['material_objects']['toy'])['surface'],'tray' if mode=='no_release' else 'shelf');self.assertEqual(w['material_objects']['toy']['owner'],'community')
            a=r.ledger.actor('child')[1];uses=project_free_formation_source_rows(a,a['forms']['arrange'],'home',w['clock']+1)
            self.assertEqual(len(uses),int(mode not in ('omit','no_release')))
            if uses:
                occ=qualified_exercised_occurrence(w,a,uses[0]);self.assertIsNotNone(occ);self.assertEqual(occ['ordinary_object_occurrence']['personal_receipt']['binding']['selected_material_target'],'shelf')
            s['phase']='receive';self.assertEqual(r.step('child')['status'],'PERFORMED');a=r.ledger.actor('child')[1];w=r.ledger.world()[1];self.assertEqual('arrangement-attention' in a['forms'],mode=='accept')
            if mode=='accept':
                f=a['forms']['arrangement-attention'];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f));u=f['historical_formation']['exercised_formation_uses'][0]
                cut=deepcopy(a);cut['object_encounters']=[q for q in cut['object_encounters'] if q['id']!=u['ordinary_object_receipt']['encounter_ref']]
                self.assertFalse(historical_form_standing(cut,f));self.assertTrue(historical_form_standing(cut,cut['forms']['arrange']))
                cut=deepcopy(w);ref=f['historical_formation']['exact_composition_world_receipts']['sources']['arrange']['own_sign_ref'];cut['public_history']=[q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')!=ref]
                self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),f))
            r.close();r=ConstitutiveRuntime(str(db),semantic=svc);s['phase']='later';z=r.step('child');self.assertEqual(z['attempt'],'ORIENT' if mode=='accept' else 'WAIT');self.assertTrue(r.verify()['valid']);self.assertFalse(r.ledger.actor('child')[1]['projects'])
        finally:r.close()

    def test_independent_shared_material_feasibility_and_exercised_arrangement(self):
        for mode in ('accept','decline','omit','no_release'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
