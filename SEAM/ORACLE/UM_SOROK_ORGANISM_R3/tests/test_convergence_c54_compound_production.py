"""C54: M1 JOB22 correspondence on the later CONVERGENCE native grammar."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing,world_qualified_formation_view
from um_sorok_organism.constitution import materialize,actor_access
from um_sorok_organism.activity import eligible_activities
from modern_generation_port_r28 import exercised_power_meaning_check,exercised_power_candidate


class CompoundProduction(unittest.TestCase):
    def arm(self,db,mode):
        s={'phase':'care_origin'};reciprocal=mode.startswith('reciprocal_');material=mode.startswith('reciprocal_reorient_material');further=mode.startswith('reciprocal_reorient_material_further');refunction=mode.startswith('reciprocal_reorient_refunction');renew=mode.startswith('reciprocal_reorient_refunction_renew')
        def policy(task,p):
            phase=s['phase'];aid=p.get('actor',{}).get('id')
            if task=='expression':return {'task':task,'surface':None}
            if task=='actor_attempt':
                if aid=='other' and phase=='inspect':
                    rows=[q for q in p['practical_options'] if q['operation']=='INSPECT' and q['world_request'].get('material_object_ref')==s['product'] and q.get('project_id') is None]
                elif aid=='other' and phase=='replenish':
                    rows=[q for q in p['practical_options'] if q['operation']=='WORK' and q.get('project_id')=='stock-work']
                elif aid=='other' and phase=='other_produces':
                    rows=[q for q in p['practical_options'] if q['operation']=='MAKE_OBJECT' and q.get('project_id')=='other-work']
                elif aid=='other' and phase in ('material_remove','material_restore'):
                    target='storage' if phase=='material_remove' else 'care-area'
                    rows=[q for q in p['practical_options'] if q['operation']=='PLACE_OBJECT' and q['world_request'].get('material_object_ref')=='care-mat' and q['world_request'].get('addressed_party_ref')==target]
                elif aid=='worker' and phase=='reorient_exercise':
                    rows=[(o,q) for o in p['practical_options'] for q in o.get('historical_form_exercise_choices',[]) if q['source_form_ref']=='return-after-making' and o['operation']=='REST']
                    self.assertEqual(len(rows),1);o,q=rows[0];out={'task':task,'practical_option_id':o['option_id']}
                    if mode not in ('reciprocal_reorient_omit','reciprocal_reorient_refunction_omit'):out['historical_form_exercise_ref']=q['id']
                    return out
                elif aid=='worker':
                    op,pid={'care_origin':('CARE','care'),'care_use':('CARE','care'),'work_origin':('MAKE_OBJECT','work'),'work_use':('MAKE_OBJECT','work'),'receive':('MAKE_OBJECT','work'),'produce':('MAKE_OBJECT','new-work'),'blocked_produce':('MAKE_OBJECT','new-work'),'return':('REST',None),'refunction_later':('REST','new-work'),'renew_receive':('MAKE_OBJECT','work'),'renew_later':('MAKE_OBJECT','new-work'),'refunction_descendant':('ORIENT',None),'reorient_care':('CARE','care'),'reorient_later':('CARE','care'),'material_reconstitute':('CARE','care'),'material_further_exercise':('CARE','care')}.get(phase,('WAIT',None))
                    if phase=='renew_later' and not any('FORM_LINK:work-power' in q.get('recruitment_basis',[]) for o in p['options'] for q in o.get('project_courses',[]) if q['project_id']==pid):return {'task':task,'action':'WAIT'}
                    if phase=='refunction_later' and not any('FORM_LINK:return-after-making' in q.get('recruitment_basis',[]) for o in p['options'] for q in o.get('project_courses',[]) if q['project_id']==pid):return {'task':task,'action':'WAIT'}
                    if phase=='material_further_exercise' and not any('FORM_LINK:care-in-altered-world' in q.get('recruitment_basis',[]) for o in p['options'] for q in o.get('project_courses',[]) if q['project_id']==pid):return {'task':task,'action':'WAIT'}
                    if phase in ('reorient_later','material_reconstitute') and not any('FORM_LINK:care-after-obstruction' in q.get('recruitment_basis',[]) for o in p['options'] for q in o.get('project_courses',[]) if q['project_id']==pid):return {'task':task,'action':'WAIT'}
                    if phase=='produce' and not any('FORM_LINK:compound' in q.get('recruitment_basis',[]) for o in p['options'] for q in o.get('project_courses',[]) if q['project_id']==pid):return {'task':task,'action':'WAIT'}
                    rows=[q for q in p['practical_options'] if q['operation']==op and q.get('project_id')==pid]
                else:return {'task':task,'action':'WAIT'}
                self.assertEqual(len(rows),1,(phase,rows));return {'task':task,'practical_option_id':rows[0]['option_id']}
            self.assertEqual(task,'development');e=p['experience'];cs=[]
            if aid=='worker' and phase in ('care_origin','work_origin'):
                op,pid,fid=('CARE','care','care-power') if phase=='care_origin' else ('MAKE_OBJECT','work','work-power')
                signs=[q for q in e['perceived_cues'] if q['kind']=='performed_'+op.lower() or (op=='CARE' and q.get('source_actor')=='child')]
                if renew and op=='MAKE_OBJECT':signs += [q for q in e['perceived_cues'] if q['kind']=='coactor_present' and q.get('source_actor')=='other']
                cs=[{'kind':'ADD_FORM','form':{'id':fid,'kind':'PRACTICE','content':'An acquired way of making room for another.' if op=='CARE' else 'Returning to what has been made.','cues':['child'] if op=='CARE' else (['other'] if renew else [next(q for q in signs if q['kind']=='performed_make_object')['kind']]),'enables':[op],'scope':{'locations':[e['location']],**({'counterpart':'child'} if op=='CARE' else {})}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['id'] for q in signs],'prior_episode_refs':[],'source_form_refs':[]},'activity_refs':[pid]}]
            if aid=='worker' and phase=='receive':
                roster=p.get('historically_exercised_formation_sources',[])
                rows=[[q for q in roster if q['source_form_ref']==fid and q.get('actual_use_occurrence_ref')] for fid in ('care-power','work-power')]
                self.assertEqual([bool(q) for q in rows],[mode!='no_care',mode!='no_work'])
                if all(rows) and mode!='decline':
                    a,b=[q[0] for q in rows];self.assertEqual(a['actual_receiving_occurrence_ref'],b['actual_receiving_occurrence_ref'])
                    signs=[q['id'] for q in e['perceived_cues'] if q['kind']=='performed_make_object' and q.get('source_actor')==aid]
                    v={'form':{'id':'compound','kind':'TENSION','content':'Make something usable for another, yet retain the possibility of withholding effort.','cues':['performed_make_object'],'enables':['MAKE_OBJECT'],'scope':{'locations':['workshop']},'tendencies':[{'action':'MAKE_OBJECT','polarity':'APPROACH'},{'action':'MAKE_OBJECT','polarity':'WITHHOLD'}]},'receiving_signs':[{'id':q} for q in signs],'additional_ingredient_matches':[{'source_form_ref':b['source_form_ref'],'actual_use_ref':b['actual_use_ref']}],'new_undertaking':{'id':'new-work','object':'further usable things','motive':'Make room for another through material production','means':['MAKE_OBJECT'],'priority':.9}}
                    exercised_power_meaning_check('EXERCISED_FORM_CONTINUATION',v)
                    c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',a,v,p);self.assertIsNotNone(c)
                    if mode=='forge':c['formation_basis']['exact_exercised_world_occurrence_refs']['care-power']='invented'
                    cs=[c]
            if aid=='worker' and phase=='return':
                rows=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='compound' and q.get('actual_use_occurrence_ref')]
                self.assertEqual(len(rows),1);q=rows[0]
                offers=[x for x in q.get('available_intervening_other_activities',[]) if x['personal_receipt']['receipt']['sign_kind']=='performed_make_object' and x['personal_receipt']['receipt']['source_actor']=='other']
                self.assertEqual(len(offers),int(mode!='reciprocal_no_other'))
                blocks=q.get('available_intervening_blocks',[])
                self.assertEqual(len(blocks),int(mode!='reciprocal_no_other'))
                if blocks:
                    self.assertEqual(blocks[0]['personal_receipt']['own_status'],'BLOCKED')
                    self.assertEqual(blocks[0]['personal_receipt']['operation'],'MAKE_OBJECT')
                    self.assertNotIn('world_occurrence_digest',blocks[0])
                    self.assertNotIn('objective_outcome',blocks[0]['personal_receipt'])
                if offers and mode!='reciprocal_decline':
                    row=offers[0];self.assertEqual(row['personal_receipt']['received_object_ref'],s['other_product'])
                    sign=next(x for x in e['perceived_cues'] if x['kind']=='performed_rest' and x.get('source_actor')==aid)
                    v={'form':{'id':'return-after-making','kind':'PRACTICE','content':'Rest with the particular knowledge that making continues around me.','cues':['performed_rest'],'enables':['REST'],'scope':{'locations':['workshop']}},'receiving_signs':[{'id':sign['id']}],'additional_ingredient_matches':[],'intervening_other_activity_ref':row['id']}
                    if refunction or mode in ('reciprocal_block','reciprocal_block_only','reciprocal_block_forge','reciprocal_reorient','reciprocal_reorient_omit','reciprocal_reorient_material','reciprocal_reorient_material_further','reciprocal_reorient_material_further_decline'):
                        v['intervening_block_ref']=blocks[0]['id']
                        v['form']['content']='An unfinished making can become a moment of rest without being completed.'
                    if mode=='reciprocal_block_only':v.pop('intervening_other_activity_ref')
                    exercised_power_meaning_check('EXERCISED_FORM_CONTINUATION',v)
                    c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c)
                    if mode=='reciprocal_forge':c['formation_basis']['exact_intervening_other_activity_ref']='invented'
                    if mode=='reciprocal_block_forge':c['formation_basis']['exact_intervening_block_ref']='invented'
                    cs=[c]
            if aid=='worker' and phase=='reorient_exercise' and refunction:
                rows=[q for q in p.get('historically_possible_project_refunctionings',[]) if q['project_id']=='new-work']
                self.assertEqual(len(rows),int(mode!='reciprocal_reorient_refunction_omit'))
                if rows and mode!='reciprocal_reorient_refunction_decline':
                    q=rows[0];self.assertEqual(q['performed_local_new_operation'],'REST');self.assertEqual(q['previous_operation'],'MAKE_OBJECT')
                    cs=[{'kind':'REORGANIZE_PROJECT','project_id':q['project_id'],
                         'historical_refunctioning_basis_ref':q['historical_refunctioning_basis_ref'] if mode!='reciprocal_reorient_refunction_forge' else 'invented',
                         'object':'Preserve a place for returning when making cannot be completed.',
                         'motive':'Rest can sustain a relation to making without continuing it now.'}]
                    if mode=='reciprocal_reorient_refunction_carrier':
                        from modern_generation_port_r28 import ConditionalPolicy,policy_check
                        from um_sorok_organism.inference_handoffs import development_offer_contract
                        self.assertIn('PROJECT_REFUNCTIONING',development_offer_contract(p)['historically_possible_project_refunctionings'])
                        meaning={k:cs[0][k] for k in ('object','motive')}
                        rule={'offer':'historically_possible_project_refunctionings','construct':'PROJECT_REFUNCTIONING',
                              'match':{'project_id':'new-work'},'augment':meaning}
                        choice={'formation':{'base':'NONE','rules':[rule]}}
                        policy_check(choice);compiled=ConditionalPolicy({'worker':choice})
                        self.assertEqual(compiled.propose('development',p)['candidates'],cs)
                        self.assertEqual(compiled.routes['typed_project_refunctioning'],1)
                        stale=deepcopy(p);stale['experience']['ref']='stale';self.assertEqual(compiled.propose('development',stale)['candidates'],[])
                        ambiguous=deepcopy(p);ambiguous['historically_possible_project_refunctionings']*=2;self.assertEqual(compiled.propose('development',ambiguous)['candidates'],[])
                        bad=deepcopy(choice);bad['formation']['rules'][0]['augment']['means']=['MAKE_OBJECT']
                        with self.assertRaises(ValueError):policy_check(bad)
                        cs=compiled.propose('development',p)['candidates']
            if aid=='worker' and phase=='renew_receive':
                rows=[q for q in p.get('historically_possible_project_refunctionings',[]) if q['project_id']=='new-work']
                self.assertEqual(len(rows),int(mode!='reciprocal_reorient_refunction_renew_absent'))
                if rows:
                    q=rows[0];self.assertEqual((q['revision_mode'],q['previous_operation'],q['performed_local_new_operation']),('RENEW','REST','MAKE_OBJECT'))
                    self.assertEqual(q['received_replenishing_sign']['source_actor'],'other')
                    self.assertNotIn('minimum_group_output_used',str(q))
                    if mode!='reciprocal_reorient_refunction_renew_decline':
                        cs=[{'kind':'REORGANIZE_PROJECT','project_id':q['project_id'],'historical_refunctioning_basis_ref':q['historical_refunctioning_basis_ref'],'object':q['renewed_object'],'motive':'Return to the original making through a newly received possibility.'}]
                        from modern_generation_port_r28 import rich_candidate
                        self.assertEqual(rich_candidate('PROJECT_REFUNCTIONING',q,{k:cs[0][k] for k in ('object','motive')},p),cs[0])
                        self.assertIsNone(rich_candidate('PROJECT_REFUNCTIONING',q,{'object':'invented renewal','motive':'x'},p))
            if aid=='worker' and phase=='refunction_descendant':
                rows=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='return-after-making' and q.get('historical_ingredient',{}).get('refunctioned_undertaking_at_exercise')]
                self.assertEqual(len(rows),1);q=rows[0];revision=q['historical_ingredient']['refunctioned_undertaking_at_exercise']
                self.assertEqual(revision['project_ref'],'new-work');self.assertEqual(revision['previous_operation'],'MAKE_OBJECT');self.assertEqual(revision['operation'],'REST')
                self.assertEqual(revision['previous_object'],'further usable things');self.assertNotEqual(revision['object'],revision['previous_object'])
                self.assertNotIn('occurrence_digest',str(revision));s['revision_at_exercise']=revision
                sign=next(x for x in e['perceived_cues'] if x['kind']=='performed_orient' and x.get('source_actor')==aid)
                v={'form':{'id':'refunctioned-attention','kind':'PRACTICE','content':'A changed undertaking can organize attention to what is still possible.','cues':['performed_orient'],'enables':['ORIENT'],'scope':{'locations':['workshop']}},'receiving_signs':[{'id':sign['id']}],'additional_ingredient_matches':[]}
                exercised_power_meaning_check('EXERCISED_FORM_CONTINUATION',v);c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c);cs=[c]
            if aid=='worker' and phase=='reorient_care':
                rows=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='return-after-making']
                self.assertEqual(len(rows),int(mode!='reciprocal_reorient_omit'))
                if rows:
                    q=rows[0];self.assertEqual((q['source_location'],q['receiving_location']),('workshop','home'))
                    ancestry=q['historical_ingredient']['acquisition_apprehension_ancestry']['sources']
                    x=next(x for x in ancestry if x['source_kind']=='EXERCISED_COMPOSITION_WITH_INTERVENING_HISTORY')
                    self.assertEqual(x['own_unfinished_activity']['own_status'],'BLOCKED');self.assertEqual(x['other_activity_as_received']['received_object_ref'],s['other_product'])
                    self.assertNotIn('world_occurrence_digest',str(x));self.assertNotIn('retained_witness',str(x))
                    sign=next(x for x in e['perceived_cues'] if x['kind']=='performed_care' and x.get('source_actor')==aid)
                    v={'form':{'id':'care-after-obstruction','kind':'PRACTICE','content':'Return to the person who needs care when a material undertaking cannot be finished.','cues':['performed_care'],'enables':['CARE'],'scope':{'locations':['home']}},'receiving_signs':[{'id':sign['id']}],'additional_ingredient_matches':[]}
                    if material:
                        received_child=next(x for x in e['perceived_cues'] if x.get('source_actor')=='child' and 'child' in x.get('tags',[]))
                        v['form']['cues']=['child'];v['receiving_signs'].append({'id':received_child['id']})
                    exercised_power_meaning_check('EXERCISED_FORM_CONTINUATION',v)
                    c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c);c['activity_refs']=['care'];cs=[c]
            if aid=='worker' and phase=='material_reconstitute':
                rows=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='care-after-obstruction' and q.get('actual_use_occurrence_ref')]
                self.assertEqual(len(rows),1);q=rows[0]
                other=[x for x in q.get('available_intervening_other_activities',[]) if x['personal_receipt']['receipt']['sign_kind']=='performed_place_object' and x['personal_receipt'].get('received_ordinary_act',{}).get('act_ref')==s['restore_act']]
                blocks=[x for x in q.get('available_intervening_blocks',[]) if x['personal_receipt']['operation']=='CARE']
                self.assertEqual(len(other),1);self.assertEqual(len(blocks),1);other=other[0];block=blocks[0]
                self.assertEqual(other['personal_receipt']['received_object_ref'],'care-mat')
                self.assertEqual(other['personal_receipt']['received_ordinary_act']['surface'],{'hue':'blue','contour':'angular'})
                self.assertNotIn('after',other['personal_receipt']['received_ordinary_act'])
                if mode!='reciprocal_reorient_material_further_decline':
                    sign=next(x for x in e['perceived_cues'] if x['kind']=='performed_care' and x.get('source_actor')==aid)
                    received_child=next(x for x in e['perceived_cues'] if x.get('source_actor')=='child' and 'child' in x.get('tags',[]))
                    v={'form':{'id':'care-in-altered-world','kind':'TENSION','content':'Returning to care is not the same as assuming it can always be realized. Others change what is here.','cues':['child'],'enables':['CARE'],'scope':{'locations':['home']},'tendencies':[{'action':'CARE','polarity':'APPROACH'},{'action':'CARE','polarity':'WITHHOLD'}]},'receiving_signs':[{'id':sign['id']},{'id':received_child['id']}],'additional_ingredient_matches':[],'intervening_other_activity_ref':other['id'],'intervening_block_ref':block['id']}
                    exercised_power_meaning_check('EXERCISED_FORM_CONTINUATION',v)
                    c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c);c['activity_refs']=['care'];cs=[c]
            if aid=='other' and phase=='inspect':
                sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_inspect' and q.get('source_actor')==aid)
                cs=[{'kind':'ADD_FORM','form':{'id':'other-received','kind':'TENSION','content':'A made thing may be worth attending to.','cues':['performed_inspect'],'enables':[],'scope':{'locations':['workshop']},'tendencies':[{'action':'INSPECT','polarity':'APPROACH'},{'action':'INSPECT','polarity':'WITHHOLD'}]},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        def reopen():return ConstitutiveRuntime(str(db),semantic=svc)
        r=reopen()
        try:
            w=blank_world();w['sites']['workshop']['stock']=10 if reciprocal else 20;w['sites']['workshop']['material_use_grants']=['worker','other'] if reciprocal else ['worker']
            a=adult('worker','Worker');a['body']['rest']=.99;a['projects']=[{'id':'care','object':'care','means':['CARE'],'addressed_party_ref':'child','status':'active'},{'id':'work','object':'make things','means':['MAKE_OBJECT'],'status':'active'}]
            child=newborn('child','Child');child['body']['comfort']=.2
            other=adult('other','Other','workshop')
            if reciprocal:other['projects']=[{'id':'other-work','object':'own making','means':['MAKE_OBJECT'],'status':'active'}]
            if renew:
                other['projects'].append({'id':'stock-work','object':'replenish materials','means':['WORK'],'status':'active'})
                from um_sorok_organism.material_provisioning import STOCK_POLICY
                site=w['sites']['workshop'];site.pop('controller',None);w['institutions']={k:v for k,v in w['institutions'].items() if v.get('controls')!='workshop'}
                site.update(access='public',stock_production_input=4.,controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'fiction:renewed material opportunity','stock_units_per_hour':.5,'stock_units_per_detailed_act':4.})
            seals=[]
            if material:
                from um_sorok_organism.material_objects import OPEN_EXPLORATION_POLICY
                from um_sorok_organism.material_conjunction import admit_authored_structural_history
                from um_sorok_organism.types import GRADE
                w['sites']['home']['ordinary_surfaces']=['care-area','storage']
                w['material_objects']['care-mat']={'id':'care-mat','kind':'ORDINARY_MATERIAL_OBJECT','location':'home','visible':True,'grade':GRADE,'condition':.96,'owner':'community',
                    'ordinary_handling':{'source_ref':'fiction:care-mat','initial':{'location':'home','surface':'care-area','face':0},
                        'faces':[{'hue':'blue','contour':'angular','pattern':'plain'},{'hue':'white','contour':'angular','pattern':'striped'}],
                        'participants':[],'destinations':['home'],'handling_policy':OPEN_EXPLORATION_POLICY}}
                spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'fiction:particular-care-arrangement','positions':[],
                      'rules':[{'id':'care-mat-in-area','operation':'CARE','location':'home','source_ref':'fiction:particular-care-arrangement','effective_from':0,'effective_until':None,
                                'all_of':[{'kind':'ORDINARY_OBJECT_STATE','object_ref':'care-mat','location':'home','surface':'care-area'}]}]}
                admit_authored_structural_history(w,{'worker','child','other'},spec)
                seals=[('care-arrangement','FICTIONAL_WORLD_CONDITIONING',spec)]
            r.ledger.initialize(w,[a,child,other],source_seals=seals)
            self.assertEqual(r.step('worker')['status'],'PERFORMED')
            s['phase']='care_use';z=r.step('worker',requested_action='CARE',target='child') if mode=='no_care' else r.step('worker');self.assertEqual(z['status'],'PERFORMED')
            s['phase']='quiet';r.step('worker',requested_action='MOVE',object_ref='workshop');r.step('worker',requested_action='REST');r.step('worker',requested_action='REST')
            s['phase']='work_origin';self.assertEqual(r.step('worker')['status'],'PERFORMED')
            s['phase']='work_use';z=r.step('worker',requested_action='MAKE_OBJECT') if mode=='no_work' else r.step('worker');self.assertEqual(z['status'],'PERFORMED')
            s['phase']='receive';snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
            if mode=='forge':
                with self.assertRaisesRegex(ValueError,'EXACT_COMPOSITION_WORLD_OCCURRENCES'):r.step('worker')
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap);return
            self.assertEqual(r.step('worker')['status'],'PERFORMED')
            a=r.ledger.actor('worker')[1];w=r.ledger.world()[1];formed=mode=='accept' or reciprocal
            self.assertEqual('compound' in a['forms'],formed);self.assertEqual(w['sites']['workshop']['stock'],snap[0][1]['sites']['workshop']['stock']-2)
            if formed:
                f=a['forms']['compound'];b=f['historical_formation']['exact_composition_world_receipts'];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f))
                for receipt in [*b['sources'].values(),b['receiving']]:
                    cut=deepcopy(w);cut['public_history']=[q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')!=receipt['own_sign_ref']]
                    self.assertTrue(historical_form_standing(a,f));self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),f));self.assertTrue(all(historical_form_standing(world_qualified_formation_view(cut,a),a['forms'][fid]) for fid in ('care-power','work-power')))
                    c=materialize(a,cut);self.assertNotIn('compound',c.qualified_exact_composition_world_refs)
                    self.assertNotIn('new-work',[p['id'] for p in eligible_activities(c,['compound'],actor_access(a,cut))])
                r.close();r=reopen();s['phase']='produce';before=r.ledger.world()[1];z=r.step('worker');self.assertEqual((z['attempt'],z['status']),('MAKE_OBJECT','PERFORMED'))
                w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['stock'],before['sites']['workshop']['stock']-2)
                s['product']=next(iter(set(w['material_objects'])-set(before['material_objects'])))
                s['phase']='inspect';self.assertEqual(r.step('other')['status'],'PERFORMED');other=r.ledger.actor('other')[1];self.assertIn('other-received',other['forms']);self.assertNotIn('compound',other['forms'])
                if reciprocal:
                    if mode!='reciprocal_no_other':
                        s['phase']='other_produces';before=r.ledger.world()[1];z=r.step('other');self.assertEqual((z['attempt'],z['status']),('MAKE_OBJECT','PERFORMED'))
                        w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['stock'],before['sites']['workshop']['stock']-2);s['other_product']=next(iter(set(w['material_objects'])-set(before['material_objects'])))
                    a=r.ledger.actor('worker')[1];w=r.ledger.world()[1]
                    self.assertEqual(w['sites']['workshop']['stock'],2 if mode=='reciprocal_no_other' else 0)
                    self.assertEqual('MAKE_OBJECT' in actor_access(a,w).affordances,mode=='reciprocal_no_other')
                    if mode!='reciprocal_no_other':
                        s['phase']='blocked_produce';before=deepcopy(w['material_objects']);z=r.step('worker')
                        self.assertEqual((z['attempt'],z['status']),('MAKE_OBJECT','BLOCKED'));self.assertEqual(r.ledger.world()[1]['material_objects'],before)
                    r.close();r=reopen();s['phase']='return';snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    if mode in ('reciprocal_forge','reciprocal_block_forge'):
                        with self.assertRaisesRegex(ValueError,'EXACT_COMPOSITION_WORLD_OCCURRENCES'):r.step('worker')
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap);return
                    z=r.step('worker');self.assertEqual((z['attempt'],z['status']),('REST','PERFORMED'))
                    a=r.ledger.actor('worker')[1];w=r.ledger.world()[1];self.assertEqual('return-after-making' in a['forms'],refunction or mode in ('reciprocal_accept','reciprocal_block','reciprocal_block_only','reciprocal_reorient','reciprocal_reorient_omit','reciprocal_reorient_material','reciprocal_reorient_material_further','reciprocal_reorient_material_further_decline'))
                    if mode in ('reciprocal_block','reciprocal_block_only'):
                        form=a['forms']['return-after-making'];b=form['historical_formation']['exact_composition_world_receipts'];block=b['intervening_block'];local=block['personal_receipt']
                        self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),form))
                        self.assertEqual(local['own_status'],'BLOCKED')
                        self.assertIn(local['episode_ref'],[q['ref'] for q in form['historical_formation']['prior_episodes']])
                        self.assertEqual(len(form['historical_formation']['exercised_formation_uses']),1)
                        self.assertEqual(form['historical_formation']['qualified_operations'],['REST'])
                        for field,ref_key in [('evidence_paths','event'),('participation_history','event_ref')]:
                            cut=deepcopy(a);cut[field]=[q for q in cut[field] if q.get(ref_key)!=local['event_ref']]
                            self.assertFalse(historical_form_standing(cut,form));self.assertTrue(historical_form_standing(cut,cut['forms']['compound']))
                        cut=deepcopy(w);row=next(q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')==local['own_sign_ref']);row['status']='PERFORMED'
                        self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),form));self.assertTrue(historical_form_standing(world_qualified_formation_view(cut,a),a['forms']['compound']))
                        cut=deepcopy(a);cut['forms']['return-after-making']['historical_formation']['exact_composition_world_receipts'].pop('intervening_block')
                        self.assertFalse(historical_form_standing(cut,cut['forms']['return-after-making']))
                        self.assertEqual('intervening_other_activity' in b,mode=='reciprocal_block')
                    if mode=='reciprocal_accept':
                        form=a['forms']['return-after-making'];b=form['historical_formation']['exact_composition_world_receipts'];o=b['intervening_other_activity']['personal_receipt']['receipt']
                        self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),form))
                        cut=deepcopy(a);cut['evidence_paths']=[q for q in cut['evidence_paths'] if q['event']!=o['event_ref']]
                        self.assertFalse(historical_form_standing(cut,form));self.assertTrue(historical_form_standing(cut,cut['forms']['compound']))
                        cut=deepcopy(w);cut['material_claims']=[q for q in cut['material_claims'] if q.get('object_ref')!=s['other_product']]
                        self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),form));self.assertTrue(historical_form_standing(world_qualified_formation_view(cut,a),a['forms']['compound']))
                        cut=deepcopy(w);ref=b['sources']['compound']['own_sign_ref'];cut['public_history']=[q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')!=ref]
                        self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),form));self.assertTrue(historical_form_standing(world_qualified_formation_view(cut,a),a['forms']['compound']))
                        cut=deepcopy(a);cut['forms']['return-after-making']['historical_formation'].pop('exact_composition_world_receipts')
                        self.assertFalse(historical_form_standing(cut,cut['forms']['return-after-making']))
            if mode.startswith('reciprocal_reorient'):
                r.close();r=reopen();s['phase']='reorient_exercise'
                if mode=='reciprocal_reorient_refunction_forge':
                    snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    with self.assertRaisesRegex(ValueError,'HISTORICAL_PROJECT_REFUNCTIONING_UNQUALIFIED'):r.step('worker')
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap);return
                z=r.step('worker');self.assertEqual((z['attempt'],z['status']),('REST','PERFORMED'))
                if refunction:
                    a=r.ledger.actor('worker')[1];w=r.ledger.world()[1];p=next(q for q in a['projects'] if q['id']=='new-work')
                    selected=renew or mode in ('reciprocal_reorient_refunction','reciprocal_reorient_refunction_carrier','reciprocal_reorient_refunction_recursive');self.assertEqual('historical_refunctioning' in p,selected)
                    self.assertEqual(p['means'],['REST'] if selected else ['MAKE_OBJECT'])
                    self.assertTrue(any(q['operation']=='MAKE_OBJECT' and q['performed_status']=='BLOCKED' for q in p['operational_history']))
                    if selected:
                        b=p['historical_refunctioning']['basis'];self.assertEqual(p['historical_refunctioning']['previous']['object'],'further usable things')
                        self.assertIn(b['id'],materialize(a,w).qualified_project_refunctioning_refs)
                        self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),a['forms']['compound']))
                        for cut in ('block','receiving'):
                            x=deepcopy(w);ref=b['receiving_occurrence']['own_sign_ref'] if cut=='receiving' else a['forms']['return-after-making']['historical_formation']['exact_composition_world_receipts']['intervening_block']['personal_receipt']['own_sign_ref']
                            x['public_history']=[q for q in x['public_history'] if q.get('primary_occurrence_cue_ref')!=ref]
                            self.assertNotIn(b['id'],materialize(a,x).qualified_project_refunctioning_refs)
                        cut=deepcopy(a);cut['activity_links']=[l for l in cut['activity_links'] if not (l.get('source')=='return-after-making' and l.get('target')=='new-work')]
                        self.assertNotIn(b['id'],materialize(cut,w).qualified_project_refunctioning_refs)
                        cut=deepcopy(a);q=next(q for q in cut['projects'] if q['id']=='new-work');q['history']=[h for h in q['history'] if 'historical_refunctioning' not in h]
                        self.assertNotIn(b['id'],materialize(cut,w).qualified_project_refunctioning_refs)
                        cut=deepcopy(a);q=next(q for q in cut['projects'] if q['id']=='new-work');q.pop('historical_refunctioning');self.assertNotIn('new-work',[q['id'] for q in eligible_activities(materialize(cut,w),['compound','return-after-making'],actor_access(cut,w))])
                    r.close();r=reopen();s['phase']='refunction_later';z=r.step('worker');self.assertEqual((z['attempt'],z['status']),('REST' if selected else 'WAIT','PERFORMED'))
                    a=r.ledger.actor('worker')[1];p=next(q for q in a['projects'] if q['id']=='new-work')
                    self.assertEqual(sum(q['operation']=='REST' for q in p['operational_history']),int(selected));self.assertTrue(r.verify()['valid'])
                    if renew:
                        prior=deepcopy(p['historical_refunctioning']);s['phase']='replenish'
                        if mode!='reciprocal_reorient_refunction_renew_absent':
                            z=r.step('other');self.assertEqual((z['attempt'],z['status']),('WORK','PERFORMED'))
                            self.assertEqual(r.ledger.world()[1]['sites']['workshop']['stock'],4.)
                        s['phase']='renew_receive';z=r.step('worker');self.assertEqual((z['attempt'],z['status']),('MAKE_OBJECT','BLOCKED' if mode.endswith('_absent') else 'PERFORMED'))
                        a=r.ledger.actor('worker')[1];w=r.ledger.world()[1];p=next(q for q in a['projects'] if q['id']=='new-work')
                        elected=mode=='reciprocal_reorient_refunction_renew'
                        self.assertEqual(p['means'],['MAKE_OBJECT'] if elected else ['REST'])
                        if elected:
                            b=p['historical_refunctioning']['basis'];self.assertEqual(b['previous_receipt_ref'],prior['id']);self.assertEqual(b['material_use_analytic_only']['minimum_group_output_used'],2.)
                            self.assertIn(b['id'],materialize(a,w).qualified_project_refunctioning_refs)
                            self.assertIn(prior['basis']['id'],materialize(a,w).qualified_project_refunctioning_refs)
                            from um_sorok_organism.activity import project_refunctioning_at_choice
                            self.assertEqual(project_refunctioning_at_choice(p,'return-after-making','REST',b['earlier_revised_occurrence']['occurrence_clock']-1)['receipt_ref'],prior['id'])
                            stale=deepcopy(a);q=next(q for q in stale['projects'] if q['id']=='new-work');q.update(prior['revised']);q['historical_refunctioning']=prior
                            self.assertNotIn('new-work',[q['id'] for q in eligible_activities(materialize(stale,w),['return-after-making','work-power'],actor_access(stale,w))])
                            x=deepcopy(w);x['controllerless_stock_history']=[];self.assertNotIn(b['id'],materialize(a,x).qualified_project_refunctioning_refs);self.assertIn(prior['basis']['id'],materialize(a,x).qualified_project_refunctioning_refs)
                            x=deepcopy(a);x['evidence_paths']=[q for q in x['evidence_paths'] if q.get('event')!=b['received_replenishing_activity']['personal_receipt']['receipt']['event_ref']];self.assertNotIn(b['id'],materialize(x,w).qualified_project_refunctioning_refs)
                        r.close();r=reopen();s['phase']='renew_later';z=r.step('worker');self.assertEqual((z['attempt'],z['status']),('MAKE_OBJECT' if elected else 'WAIT','PERFORMED'))
                        self.assertEqual(r.ledger.world()[1]['sites']['workshop']['stock'],0. if elected or mode.endswith('_absent') else 2.)
                        self.assertTrue(r.verify()['valid'])
                    if mode=='reciprocal_reorient_refunction_recursive':
                        r.close();r=reopen();s['phase']='refunction_descendant';z=r.step('worker');self.assertEqual((z['attempt'],z['status']),('ORIENT','PERFORMED'))
                        a=r.ledger.actor('worker')[1];w=r.ledger.world()[1];f=a['forms']['refunctioned-attention'];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f))
                        u=f['historical_formation']['exercised_formation_uses'][0];self.assertEqual(u['project_refunctioning_at_choice'],s['revision_at_exercise'])
                        from um_sorok_organism.historical_formation import _exercised_apprehension_ancestry_offer
                        rows=_exercised_apprehension_ancestry_offer(a,f)['sources'];self.assertEqual(next(q for q in rows if q['source_kind']=='ACTUALLY_EXERCISED_REFUNCTIONED_UNDERTAKING')['refunctioned_undertaking_at_exercise'],s['revision_at_exercise'])
                        cut=deepcopy(a);p=next(q for q in cut['projects'] if q['id']=='new-work');p['history']=[h for h in p['history'] if 'historical_refunctioning' not in h]
                        self.assertFalse(historical_form_standing(cut,f));self.assertTrue(historical_form_standing(cut,cut['forms']['return-after-making']))
                        cut=deepcopy(w);p=next(q for q in a['projects'] if q['id']=='new-work');ref=p['historical_refunctioning']['basis']['receiving_occurrence']['own_sign_ref']
                        cut['public_history']=[q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')!=ref]
                        self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),f));self.assertTrue(historical_form_standing(world_qualified_formation_view(cut,a),a['forms']['return-after-making']))
                        self.assertTrue(r.verify()['valid'])
                    return
                # The worker's original workshop project remains; movement is not inferred from the new form.
                s['phase']='quiet';self.assertEqual(r.step('worker',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                s['phase']='reorient_care';z=r.step('worker');self.assertEqual((z['attempt'],z['status']),('CARE','PERFORMED'))
                a=r.ledger.actor('worker')[1];w=r.ledger.world()[1];formed=mode!='reciprocal_reorient_omit'
                self.assertEqual('care-after-obstruction' in a['forms'],formed)
                if formed:
                    f=a['forms']['care-after-obstruction'];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f))
                    b=a['forms']['return-after-making']['historical_formation']['exact_composition_world_receipts'];local=b['intervening_block']['personal_receipt']
                    cut=deepcopy(w);row=next(q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')==local['own_sign_ref']);row['status']='PERFORMED'
                    self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),f))
                if material:
                    if further:
                        s['phase']='reorient_later';z=r.step('worker');self.assertEqual((z['attempt'],z['status']),('CARE','PERFORMED'))
                    from um_sorok_organism.material_objects import ordinary_object_state
                    from um_sorok_organism.material_conjunction import evaluate_material_conjunction
                    s['phase']='quiet';self.assertEqual(r.step('other',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                    s['phase']='material_remove';z=r.step('other');self.assertEqual((z['attempt'],z['status']),('PLACE_OBJECT','PERFORMED'))
                    w=r.ledger.world()[1];obj=w['material_objects']['care-mat'];self.assertEqual(ordinary_object_state(w,obj)['surface'],'storage')
                    self.assertEqual(obj['ordinary_handling_history'][-1]['participant'],'other')
                    gate=evaluate_material_conjunction(w,'worker','home','CARE',recipient_ref='child');self.assertEqual(gate['decision'],'BLOCKED');self.assertIn(obj['ordinary_handling_history'][-1]['id'],gate['readset'])
                    s['phase']='reorient_later';before=w;z=r.step('worker');self.assertEqual((z['attempt'],z['status']),('CARE','BLOCKED'))
                    w=r.ledger.world()[1];self.assertEqual(w['social_reproductive_labor'],before['social_reproductive_labor'])
                    a=r.ledger.actor('worker')[1];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),a['forms']['care-after-obstruction']))
                    bad=deepcopy(w);bad['material_objects']['care-mat']['ordinary_state']['surface']='care-area'
                    with self.assertRaises(ValueError):evaluate_material_conjunction(bad,'worker','home','CARE',recipient_ref='child')
                    s['phase']='material_restore';z=r.step('other');self.assertEqual((z['attempt'],z['status']),('PLACE_OBJECT','PERFORMED'))
                    w=r.ledger.world()[1];self.assertEqual(ordinary_object_state(w,w['material_objects']['care-mat'])['surface'],'care-area');s['restore_act']=w['material_objects']['care-mat']['ordinary_handling_history'][-1]['id']
                    self.assertEqual(evaluate_material_conjunction(w,'worker','home','CARE',recipient_ref='child')['decision'],'PERMITTED_BY_ALL_RULES')
                r.close();r=reopen();s['phase']='material_reconstitute' if further else 'reorient_later';before=r.ledger.world()[1];z=r.step('worker');self.assertEqual((z['attempt'],z['status']),('CARE' if formed else 'WAIT','PERFORMED'))
                after=r.ledger.world()[1];labor=after['social_reproductive_labor'][len(before['social_reproductive_labor']):]
                self.assertEqual(len(labor),int(formed))
                if formed:
                    self.assertEqual((labor[0]['giver'],labor[0]['recipient'],labor[0]['site']),('worker','child','home'))
                    self.assertGreater(labor[0]['recipient_comfort_after'],labor[0]['recipient_comfort_before'])
                    self.assertEqual(labor[0]['recipient_benefit'],'ACTUAL_BODY_MODIFICATION_IN_WORLD_RESOLVER')
                if further:
                    a=r.ledger.actor('worker')[1];w=r.ledger.world()[1];selected=mode!='reciprocal_reorient_material_further_decline'
                    self.assertEqual('care-in-altered-world' in a['forms'],selected)
                    if selected:
                        f=a['forms']['care-in-altered-world'];b=f['historical_formation']['exact_composition_world_receipts'];o=b['intervening_other_activity'];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f))
                        self.assertEqual(o['personal_receipt']['received_ordinary_act']['act_ref'],s['restore_act']);self.assertIn('ordinary_object_act_digest',o['objective_witness_analytic_only'])
                        # A genuine older generic occurrence has its old receipt ID, not a retroactively enriched one.
                        from um_sorok_organism.ordinary_course_formation import _other_activity_receipt,_other_activity_world_witness
                        from um_sorok_organism.historical_formation import _exact_world_composition,_exact_intervening_other_ref
                        old=deepcopy(f['historical_formation']);r0=o['personal_receipt']['receipt'];path=next(x for x in a['evidence_paths'] if x['event']==r0['event_ref']);sign=next(x for x in path['lived_affect_signs_analytic_only'] if x['ref']==r0['sign_ref'])
                        personal=_other_activity_receipt(a,path,sign);self.assertNotIn('received_ordinary_act',personal)
                        old_other={'personal_receipt':personal,'objective_witness_analytic_only':_other_activity_world_witness(w,personal)}
                        old['exact_intervening_other_activity_ref']=_exact_intervening_other_ref(old_other);old['exact_composition_world_receipts']['intervening_other_activity']=old_other
                        self.assertEqual(_exact_world_composition(w,a,old),old['exact_composition_world_receipts'])
                        # A selected new material receipt cannot silently downgrade to that legacy row.
                        forged=deepcopy(f['historical_formation']);forged['exact_composition_world_receipts']['intervening_other_activity']=old_other
                        self.assertIsNone(_exact_world_composition(w,a,forged))
                        cut=deepcopy(a);cut['object_encounters']=[q for q in cut['object_encounters'] if q.get('received_material_variation',{}).get('act_ref')!=s['restore_act']]
                        self.assertFalse(historical_form_standing(cut,f));self.assertTrue(historical_form_standing(cut,cut['forms']['care-after-obstruction']))
                        cut=deepcopy(w);cut['material_objects']['care-mat']['ordinary_handling_history']=[q for q in cut['material_objects']['care-mat']['ordinary_handling_history'] if q['id']!=s['restore_act']]
                        self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),f));self.assertTrue(historical_form_standing(world_qualified_formation_view(cut,a),a['forms']['care-after-obstruction']))
                        cut=deepcopy(a);ref=b['intervening_block']['personal_receipt']['event_ref'];cut['participation_history']=[q for q in cut['participation_history'] if q['event_ref']!=ref]
                        self.assertFalse(historical_form_standing(cut,f))
                    s['phase']='quiet';r.step('worker',requested_action='REST');r.close();r=reopen();s['phase']='material_further_exercise';before=r.ledger.world()[1];z=r.step('worker')
                    self.assertEqual((z['attempt'],z['status']),('CARE' if selected else 'WAIT','PERFORMED'))
                    self.assertEqual(len(r.ledger.world()[1]['social_reproductive_labor'])-len(before['social_reproductive_labor']),int(selected))
            self.assertTrue(r.verify()['valid'])
        finally:r.close()

    def test_world_qualified_project_bound_compound(self):
        for mode in ('accept','decline','no_care','no_work','forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)

    def test_reciprocal_other_production_is_constitutive_of_further_formation(self):
        for mode in ('reciprocal_accept','reciprocal_decline','reciprocal_no_other','reciprocal_forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)

    def test_actual_block_is_optional_constitutive_ingredient_not_exercised_power(self):
        for mode in ('reciprocal_block','reciprocal_block_only','reciprocal_block_forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)

    def test_obstruction_reconstitution_becomes_cross_setting_care(self):
        for mode in ('reciprocal_reorient','reciprocal_reorient_omit'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)

    def test_independent_material_change_obstructs_then_releases_acquired_care(self):
        with TemporaryDirectory() as d:self.arm(Path(d)/'life','reciprocal_reorient_material')

    def test_material_change_and_block_become_new_care_organization(self):
        for mode in ('reciprocal_reorient_material_further','reciprocal_reorient_material_further_decline'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)

    def test_obstruction_formed_exercise_refunctions_same_historical_project(self):
        for mode in ('reciprocal_reorient_refunction','reciprocal_reorient_refunction_decline','reciprocal_reorient_refunction_omit','reciprocal_reorient_refunction_forge','reciprocal_reorient_refunction_carrier'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)

    def test_refunctioned_project_exercise_becomes_further_formation(self):
        with TemporaryDirectory() as d:self.arm(Path(d)/'life','reciprocal_reorient_refunction_recursive')

    def test_renewal_after_independently_replenished_material_opportunity(self):
        for mode in ('reciprocal_reorient_refunction_renew','reciprocal_reorient_refunction_renew_decline','reciprocal_reorient_refunction_renew_absent'):
            with self.subTest(mode=mode), TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
