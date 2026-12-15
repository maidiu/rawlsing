"""Actual received care, immature embodied practice, independent material act,
then object-bound elected formation exercise. No childhood project or destiny.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult,newborn,blank_world,GRADE
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.historical_formation import historical_form_standing,world_qualified_formation_view,project_free_formation_source_rows,qualified_exercised_occurrence
from um_sorok_organism.material_objects import OPEN_EXPLORATION_POLICY,ordinary_object_state
from um_sorok_organism.organism import eligible
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection
from modern_generation_port_r28 import exercised_power_candidate,exercised_power_meaning_check


def tile(ref,hue):
    return {'id':ref,'kind':'ORDINARY_MATERIAL_OBJECT','location':'home','visible':True,'grade':GRADE,
            'condition':.9,'owner':'community','ordinary_handling':{'source_ref':'fiction:'+ref,
            'initial':{'location':'home','surface':'bench','face':0},
            'faces':[{'hue':hue,'contour':'round','pattern':'plain'},{'hue':'blue','contour':'round','pattern':'striped'}],
            'participants':[],'destinations':['home'],'handling_policy':OPEN_EXPLORATION_POLICY}}


class ChildMaterialExercise(unittest.TestCase):
    def arm(self,db,mode):
        s={'phase':'quiet','offers':[]}
        def policy(task,p):
            phase=s['phase'];aid=p.get('actor',{}).get('id')
            if task=='expression':return {'task':task,'surface':None}
            if task=='actor_attempt':
                if aid=='mother' and phase=='other':op,obj='TURN_OBJECT','first'
                elif aid=='nadia':
                    op,obj={'explore':('PRACTICE',None),'practice':('PRACTICE',None),'exercise':('PRACTICE',None),
                            'turn':('TURN_OBJECT','first'),'further_turn':('TURN_OBJECT','second'),
                            'receive':('ORIENT',None),'later':('ORIENT',None)}.get(phase,('WAIT',None))
                else:return {'task':task,'action':'WAIT'}
                rows=[(i,q) for i,q in enumerate(p['practical_options']) if q['operation']==op and q.get('project_id') is None and q['world_request'].get('material_object_ref')==obj]
                if phase=='later' and not any('material-attention' in q.get('basis',[]) for q in p['options'] if q['action']=='ORIENT'):
                    return {'task':task,'action':'WAIT'}
                self.assertEqual(len(rows),1,(phase,rows));i,o=rows[0]
                f={'exercise':'care-exploration','further_turn':'material-exploration'}.get(phase)
                if f:
                    choices=[(j,x) for j,x in enumerate(o.get('historical_form_exercise_choices',[])) if x['source_form_ref']==f]
                    expected=phase=='exercise' or mode not in ('decline','no_other')
                    self.assertEqual(bool(choices),expected,(phase,o))
                    if choices and not(phase=='further_turn' and mode=='omit'):
                        j,q=choices[0];out={'task':task,'selection':{'roster':'practical_options','index':i,'exercise_index':j}}
                        lowered=expand_actor_attempt_selection(p,out)
                        bad=deepcopy(p);f0=next(x for x in bad['situated']['recruited'] if x['id']==f);f0['historical_formation']['qualified_operations'].append('UNISSUED')
                        with self.assertRaises(ValueError):expand_actor_attempt_selection(bad,out)
                        self.assertEqual(lowered['historical_form_exercise_ref'],q['id'])
                        if phase=='further_turn':
                            self.assertEqual(q['ordinary_object_binding']['material_object_ref'],'second')
                            # Native carrier will not bind an old or differently particular object.
                            bad=deepcopy(p);bad['practical_options'][i]['world_request']['material_object_ref']='first'
                            with self.assertRaises(ValueError):expand_actor_attempt_selection(bad,out)
                        return lowered
                return {'task':task,'practical_option_id':o['option_id']}
            self.assertEqual(task,'development')
            if aid!='nadia':return {'task':task,'candidates':[]}
            e=p['experience']
            if phase=='care2':
                q,=[q for q in p.get('historically_possible_lived_affects',[]) if q['source_kind']=='RECEIVED_PARTICULAR_CARE']
                return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':q,'affect_name':'particular warmth','personal_sense':'A bodily relief in this presence.','course_orientation':'APPROACH'}]}
            if phase=='explore':
                q,=p.get('historically_possible_care_explorations',[])
                return {'task':task,'candidates':[{'kind':'ADD_FORM','care_exploration_basis_ref':q['id'],
                    'form':{'id':'care-exploration','kind':'TENSION','content':'Movement in this familiar presence.','access':'tacit','cues':['practice'],'enables':['PRACTICE'],'scope':{'locations':['home'],'counterpart':'mother'},'tendencies':[{'action':'PRACTICE','polarity':'APPROACH','cue_terms':[]}]},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref'],q['presence_ref']],'prior_episode_refs':q['prior_episode_refs'],'source_form_refs':[q['affect_form_ref']],'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True}}]}
            if phase=='turn':
                q,=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='care-exploration' and q.get('actual_use_occurrence_ref')]
                other=[o for o in q.get('available_intervening_other_activities',[]) if o['personal_receipt'].get('received_ordinary_act',{}).get('act_ref')==s.get('other_act') and o['personal_receipt'].get('received_ordinary_act')]
                self.assertEqual(len(other),int(mode!='no_other'));s['offers']=deepcopy(other)
                if not other or mode=='decline':return {'task':task,'candidates':[]}
                sign=next(c for c in e['perceived_cues'] if c.get('kind')=='performed_turn_object' and c.get('source_actor')==aid)
                # Same native R28 formation grammar, no new means or adult project.
                v={'form':{'id':'material-exploration','kind':'TENSION','content':'This changing surface may be worth turning again.','access':'tacit','cues':['material_surface:hue:red'],'enables':['TURN_OBJECT'],'scope':{'locations':['home']},'tendencies':[{'action':'TURN_OBJECT','polarity':'APPROACH'}]},'receiving_signs':[{'id':sign['id']}],'additional_ingredient_matches':[],'intervening_other_activity_ref':other[0]['id']}
                exercised_power_meaning_check('EXERCISED_FORM_CONTINUATION',v);c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c)
                return {'task':task,'candidates':[c]}
            if phase=='receive':
                rows=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='material-exploration' and q.get('actual_use_occurrence_ref')]
                self.assertEqual(len(rows),int(mode=='accept'))
                if rows:
                    q=rows[0];self.assertEqual(q['historical_ingredient']['ordinary_object_exercise_as_received']['material_object_ref'],'second');sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_orient' and c.get('source_actor')==aid)
                    v={'form':{'id':'material-attention','kind':'PRACTICE','content':'Turning toward the surroundings after a particular variation.','access':'tacit','cues':['orient'],'enables':['ORIENT'],'scope':{'locations':['home']}},'receiving_signs':[{'id':sign['id']}],'additional_ingredient_matches':[]}
                    c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c);return {'task':task,'candidates':[c]}
            return {'task':task,'candidates':[]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            w=blank_world();w['sites']['home']['ordinary_surfaces']=['bench'];w['material_objects']={'first':tile('first','red'),'second':tile('second','red')};w['holdings']={'mother':{'food':20}}
            n=newborn('nadia','Nadia');n['body']['comfort']=.1
            r.ledger.initialize(w,[n,adult('mother','Mother')]);self.assertFalse(eligible(r.ledger.actor('nadia')[1]['body'],'TURN_OBJECT')[0])
            s['phase']='quiet';self.assertEqual(r.step('mother',requested_action='CARE',target='nadia')['status'],'PERFORMED')
            s['phase']='care2';self.assertEqual(r.step('mother',requested_action='CARE',target='nadia')['status'],'PERFORMED')
            s['phase']='explore';self.assertEqual(r.step('nadia')['status'],'PERFORMED')
            s['phase']='practice'
            for _ in range(2):self.assertEqual(r.step('nadia')['status'],'PERFORMED')
            s['phase']='exercise';self.assertEqual(r.step('nadia')['status'],'PERFORMED')
            self.assertTrue(eligible(r.ledger.actor('nadia')[1]['body'],'TURN_OBJECT')[0])
            if mode!='no_other':
                s['phase']='other';self.assertEqual(r.step('mother')['status'],'PERFORMED');s['other_act']=r.ledger.world()[1]['material_objects']['first']['ordinary_handling_history'][-1]['id']
                # Independent turn to blue; own turn returns red. Form the meaning from the actual own red variation, not the prior blue.
            s['phase']='turn';self.assertEqual(r.step('nadia')['status'],'PERFORMED')
            a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1];formed=mode not in ('decline','no_other')
            self.assertEqual('material-exploration' in a['forms'],formed)
            if formed:
                f=a['forms']['material-exploration'];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f))
                b=f['historical_formation']['exact_composition_world_receipts'];self.assertEqual(b['intervening_other_activity']['personal_receipt']['received_ordinary_act']['act_ref'],s['other_act'])
                self.assertEqual(b['receiving']['ordinary_object_occurrence']['personal_receipt']['binding']['material_object_ref'],'first')
            r.close();r=ConstitutiveRuntime(str(db),semantic=svc);s['phase']='further_turn';before=r.ledger.world()[1];self.assertEqual(r.step('nadia')['status'],'PERFORMED')
            w=r.ledger.world()[1];self.assertEqual(ordinary_object_state(w,w['material_objects']['second'])['face'],1)
            self.assertEqual(w['material_objects']['second']['owner'],'community')
            a=r.ledger.actor('nadia')[1]
            if formed:
                uses=project_free_formation_source_rows(a,a['forms']['material-exploration'],'home',w['clock']+1)
                self.assertEqual(len(uses),int(mode=='accept'))
                if uses:
                    u=uses[0];occ=qualified_exercised_occurrence(w,a,u);self.assertIsNotNone(occ);self.assertEqual(occ['ordinary_object_occurrence']['personal_receipt']['binding']['material_object_ref'],'second')
            s['phase']='receive';self.assertEqual(r.step('nadia')['status'],'PERFORMED');a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
            self.assertEqual('material-attention' in a['forms'],mode=='accept')
            if mode=='accept':
                f=a['forms']['material-attention'];b=f['historical_formation']['exact_composition_world_receipts'];u=f['historical_formation']['exercised_formation_uses'][0]
                self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f))
                cut=deepcopy(a);ref=u['ordinary_object_receipt']['encounter_ref'];cut['object_encounters']=[x for x in cut['object_encounters'] if x['id']!=ref]
                self.assertFalse(historical_form_standing(cut,f));self.assertTrue(historical_form_standing(cut,cut['forms']['material-exploration']))
                cut=deepcopy(w);ref=b['sources']['material-exploration']['ordinary_object_occurrence']['act_ref'];cut['material_objects']['second']['ordinary_handling_history']=[x for x in cut['material_objects']['second']['ordinary_handling_history'] if x['id']!=ref]
                self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),f))
            r.close();r=ConstitutiveRuntime(str(db),semantic=svc);s['phase']='later';z=r.step('nadia');self.assertEqual(z['attempt'],'ORIENT' if mode=='accept' else 'WAIT');self.assertEqual(z['status'],'PERFORMED')
            a=r.ledger.actor('nadia')[1];self.assertFalse(a['projects']);self.assertFalse(a['self_model']);self.assertEqual(a['body']['language'],0.)
            self.assertTrue(r.verify()['valid'])
        finally:r.close()

    def test_care_to_material_to_further_attention(self):
        for mode in ('accept','decline','omit','no_other'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
