"""C54: M1 JOB22 correspondence on the later CONVERGENCE native grammar."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing,world_qualified_formation_view
from um_sorok_organism.constitution import materialize
from modern_generation_port_r28 import exercised_power_meaning_check,exercised_power_candidate


class CompoundProduction(unittest.TestCase):
    def arm(self,db,mode):
        s={'phase':'care_origin'}
        def policy(task,p):
            phase=s['phase'];aid=p.get('actor',{}).get('id')
            if task=='expression':return {'task':task,'surface':None}
            if task=='actor_attempt':
                if aid=='other' and phase=='inspect':
                    rows=[q for q in p['practical_options'] if q['operation']=='INSPECT' and q['world_request'].get('material_object_ref')==s['product'] and q.get('project_id') is None]
                elif aid=='worker':
                    op,pid={'care_origin':('CARE','care'),'care_use':('CARE','care'),'work_origin':('MAKE_OBJECT','work'),'work_use':('MAKE_OBJECT','work'),'receive':('MAKE_OBJECT','work'),'produce':('MAKE_OBJECT','new-work')}.get(phase,('WAIT',None))
                    if phase=='produce' and not any('FORM_LINK:compound' in q.get('recruitment_basis',[]) for o in p['options'] for q in o.get('project_courses',[]) if q['project_id']==pid):return {'task':task,'action':'WAIT'}
                    rows=[q for q in p['practical_options'] if q['operation']==op and q.get('project_id')==pid]
                else:return {'task':task,'action':'WAIT'}
                self.assertEqual(len(rows),1,(phase,rows));return {'task':task,'practical_option_id':rows[0]['option_id']}
            self.assertEqual(task,'development');e=p['experience'];cs=[]
            if aid=='worker' and phase in ('care_origin','work_origin'):
                op,pid,fid=('CARE','care','care-power') if phase=='care_origin' else ('MAKE_OBJECT','work','work-power')
                signs=[q for q in e['perceived_cues'] if q['kind']=='performed_'+op.lower() or (op=='CARE' and q.get('source_actor')=='child')]
                cs=[{'kind':'ADD_FORM','form':{'id':fid,'kind':'PRACTICE','content':'An acquired way of making room for another.' if op=='CARE' else 'Returning to what has been made.','cues':['child'] if op=='CARE' else [next(q for q in signs if q['kind']=='performed_make_object')['kind']],'enables':[op],'scope':{'locations':[e['location']],**({'counterpart':'child'} if op=='CARE' else {})}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['id'] for q in signs],'prior_episode_refs':[],'source_form_refs':[]},'activity_refs':[pid]}]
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
            if aid=='other' and phase=='inspect':
                sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_inspect' and q.get('source_actor')==aid)
                cs=[{'kind':'ADD_FORM','form':{'id':'other-received','kind':'TENSION','content':'A made thing may be worth attending to.','cues':['performed_inspect'],'enables':[],'scope':{'locations':['workshop']},'tendencies':[{'action':'INSPECT','polarity':'APPROACH'},{'action':'INSPECT','polarity':'WITHHOLD'}]},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        def reopen():return ConstitutiveRuntime(str(db),semantic=svc)
        r=reopen()
        try:
            w=blank_world();w['sites']['workshop']['stock']=20;w['sites']['workshop']['material_use_grants']=['worker']
            a=adult('worker','Worker');a['body']['rest']=.99;a['projects']=[{'id':'care','object':'care','means':['CARE'],'addressed_party_ref':'child','status':'active'},{'id':'work','object':'make things','means':['MAKE_OBJECT'],'status':'active'}]
            child=newborn('child','Child');child['body']['comfort']=.2
            r.ledger.initialize(w,[a,child,adult('other','Other','workshop')])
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
            a=r.ledger.actor('worker')[1];w=r.ledger.world()[1];formed=mode=='accept'
            self.assertEqual('compound' in a['forms'],formed);self.assertEqual(w['sites']['workshop']['stock'],snap[0][1]['sites']['workshop']['stock']-2)
            if formed:
                f=a['forms']['compound'];b=f['historical_formation']['exact_composition_world_receipts'];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f))
                for receipt in [*b['sources'].values(),b['receiving']]:
                    cut=deepcopy(w);cut['public_history']=[q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')!=receipt['own_sign_ref']]
                    self.assertTrue(historical_form_standing(a,f));self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),f));self.assertTrue(all(historical_form_standing(world_qualified_formation_view(cut,a),a['forms'][fid]) for fid in ('care-power','work-power')))
                    self.assertNotIn('compound',materialize(a,cut).qualified_exact_composition_world_refs)
                r.close();r=reopen();s['phase']='produce';before=r.ledger.world()[1];z=r.step('worker');self.assertEqual((z['attempt'],z['status']),('MAKE_OBJECT','PERFORMED'))
                w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['stock'],before['sites']['workshop']['stock']-2)
                s['product']=next(iter(set(w['material_objects'])-set(before['material_objects'])))
                s['phase']='inspect';self.assertEqual(r.step('other')['status'],'PERFORMED');other=r.ledger.actor('other')[1];self.assertIn('other-received',other['forms']);self.assertNotIn('compound',other['forms'])
            self.assertTrue(r.verify()['valid'])
        finally:r.close()

    def test_world_qualified_project_bound_compound(self):
        for mode in ('accept','decline','no_care','no_work','forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
