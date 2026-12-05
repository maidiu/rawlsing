"""H15 source-specific production and H17 independent material use meet H16 M1.
Neither the maker nor the borrower acquires the other's psyche or audit.
"""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,blank_world,stable_id
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_conjunction import admit_authored_structural_history
from um_sorok_organism.material_objects import resolve_productive_means_application
from um_sorok_organism.material_investments import recruit_material_investments
from um_sorok_organism.constitution import materialize,actor_access
from um_sorok_organism.development import InvalidDevelopment

class ReciprocalProduct(unittest.TestCase):
    def arm(self,db,mode):
        state={'stage':'make','offers':[],'product':None,'seen_meanings':[]}
        wear=mode!='improved';dose=.05 if mode=='unchanged' else .25
        w=blank_world();w['sites']['workshop']['material_use_grants']=['teacher'];w['sites']['home']['stock']=30
        w['institutions']['workshop_steward']['artifact_loan_charter']={'id':'tool-loan','source_ref':'fiction:loan','duration_ticks':100,'lenders':['teacher'],'destinations':['workshop','home']}
        ref=stable_id('material_artifact',{'actor':'teacher','world':w['id'],'clock':1,'count':0})
        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'fiction:productive-use','positions':[],
            'rules':[{'id':'use-rule','operation':'MAKE_OBJECT','location':'home','source_ref':'fiction:use','effective_from':0,'effective_until':None,
                'all_of':[{'kind':'BORROWED_ARTIFACT_MEANS','object_ref':ref,'minimum_condition':.65,**({'wear_per_product':dose} if wear else {})}]}]}
        actors=[adult('teacher','Teacher','workshop'),adult('mother','Mother','workshop'),adult('other','Other','workshop')]
        for a in actors:a['body']['rest']=.99
        actors[0]['projects']=[{'id':'make','object':'useful workshop things','means':['MAKE_OBJECT'],'status':'active'}]
        admit_authored_structural_history(w,{a['id'] for a in actors},spec)
        def model(task,p):
            aid=p.get('actor',{}).get('id');stage=state['stage']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                rows=p.get('practical_options',[])
                if aid=='teacher':
                    op={'make':'MAKE_OBJECT','prior':'INSPECT','offer':'OFFER_ARTIFACT_LOAN','receive':'INSPECT','future':'REPAIR'}.get(stage)
                    if op:
                        rows=[o for o in rows if o['operation']==op and o.get('project_id')==('make' if op=='MAKE_OBJECT' else None)]
                        if op!='MAKE_OBJECT':rows=[o for o in rows if o['world_request'].get('material_object_ref')==ref]
                        if op=='OFFER_ARTIFACT_LOAN':rows=[o for o in rows if o['world_request'].get('addressed_party_ref')=='mother']
                        if stage=='future':
                            rows=[o for o in rows if o.get('acquired_reciprocal_material_meanings')]
                            for o in rows:state['seen_meanings'].extend(o['acquired_reciprocal_material_meanings'])
                            rows=[o for o in rows if o.get('acquired_object_orientations')==['SUSTAIN']]
                        if rows:
                            self.assertEqual(len(rows),1,(stage,rows));return {'task':task,'practical_option_id':rows[0]['option_id']}
                if aid=='mother' and stage=='trial':
                    rows=[x for x in p.get('possible_end_trials',[]) if x['operation']=='MAKE_OBJECT'];self.assertEqual(len(rows),1)
                    return {'task':task,'action':'MAKE_OBJECT','possible_end_trial_id':rows[0]['trial_id']}
                if aid=='mother' and stage=='project':
                    rows=[o for o in rows if o['operation']=='MAKE_OBJECT' and o.get('project_id')]
                    self.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
                if aid=='mother' and stage=='takeup':
                    rows=[o for o in rows if o['operation']=='INSPECT' and o['world_request'].get('material_object_ref')==state['product'] and o.get('project_id') is None]
                    self.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if aid=='mother' and stage=='notice':
                    cues=[q for q in p['experience']['perceived_cues'] if q.get('kind')=='performed_inspect' and q.get('material_object_ref')==ref]
                    if cues:return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','perceived_cue_ref':cues[0]['id'],'possible_object':'make a small object for my own household','possible_means':['MAKE_OBJECT'],'cue_terms':['material_object'],'origin_material_object_ref':ref}]}
                if aid=='mother' and stage=='takeup':return {'task':task,'candidates':p.get('historically_possible_source_product_takeups',[])}
                if aid=='teacher' and stage=='receive':
                    offers=p.get('historically_possible_reciprocal_material_meanings',[]);state['offers'].extend(deepcopy(offers))
                    for o in offers:
                        self.assertNotIn('condition_prior',str(o));self.assertNotIn('productive_means_application',str(o));self.assertNotIn('mother',str(o))
                    if offers and mode!='abstain':
                        o=offers[0];return {'task':task,'candidates':[{'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':ref,
                            'reciprocal_material_basis_ref':o['basis_ref'] if mode!='forged' else 'wrong',
                            'orientation':{'withhold':'WITHHOLD','improved':'UNRESOLVED'}.get(mode,'SUSTAIN'),
                            'personal_meaning':('A changed object can matter without my deciding what to do with it.' if mode=='improved' else
                                'I want the things I make to remain usable beyond my own workshop.' if mode!='withhold' else 'I would rather leave this object alone for now.')}]}
                return {'task':task,'candidates':[]}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(model));rt=ConstitutiveRuntime(str(db),semantic=svc)
        rt.ledger.initialize(w,actors,source_seals=[('use_rule','FICTIONAL_WORLD_CONDITIONING',spec)])
        def act(a,op,status='PERFORMED',**kw):
            r=rt.step(a,requested_action=op,**kw);self.assertEqual((r['attempt'],r['status']),(op,status),r);return r
        def chosen(a,op,status='PERFORMED'):
            r=rt.step(a);self.assertEqual((r['attempt'],r['status']),(op,status),r);return r
        def world():return rt.ledger.world()[1]
        def loan(a):
            act('teacher','OFFER_ARTIFACT_LOAN',object_ref=ref,target=a);act(a,'ACCEPT_ARTIFACT_LOAN',object_ref=ref,target='teacher');act(a,'CARRY_ARTIFACT',object_ref=ref,target='home')
        try:
            if mode=='injected_make':act('teacher','MAKE_OBJECT')
            else:chosen('teacher','MAKE_OBJECT')
            self.assertIn(ref,world()['material_objects'])
            act('teacher','REST');act('teacher','REPAIR',object_ref=ref);act('teacher','REST')
            state['stage']='prior';chosen('teacher','INSPECT');state['stage']='offer';chosen('teacher','OFFER_ARTIFACT_LOAN')
            act('mother','ACCEPT_ARTIFACT_LOAN',object_ref=ref,target='teacher');act('mother','CARRY_ARTIFACT',object_ref=ref,target='home')
            # An actual prior repair makes the inherited trial option available.
            act('mother','REPAIR',object_ref=ref);act('mother','REST')
            # .80 prior and 1.0 after borrower repair. Two actual products
            # bring it to .50 under the high-wear rule, .90 under low wear,
            # or leave it at 1.0 with the gate-only rule.
            state['stage']='notice';act('mother','INSPECT',object_ref=ref);self.assertEqual(len(rt.snapshot('mother')['possible_ends']),1)
            state['stage']='trial';old=set(world()['material_objects']);chosen('mother','MAKE_OBJECT');product=(set(world()['material_objects'])-old).pop();state['product']=product
            apprefs=world()['material_objects'][product]['objective_labor_history'][0].get('productive_means_application_refs',[])
            if wear:self.assertEqual(resolve_productive_means_application(world(),apprefs[0])['product_ref'],product)
            state['stage']='takeup';chosen('mother','INSPECT');self.assertEqual(len(rt.snapshot('mother')['projects']),1)
            # The recipient's own product is now a source of a real acquired project.
            state['stage']='quiet';act('mother','REST')
            # One further actual production, through the newly constituted project,
            # is deliberately selected only by the later 'project' stage.
            if wear: self.assertGreater(world()['material_objects'][ref]['condition'],.65)
            state['stage']='project';old=set(world()['material_objects']);chosen('mother','MAKE_OBJECT');self.assertEqual(len(set(world()['material_objects'])-old),1)
            state['stage']='quiet';act('mother','REST');act('mother','CARRY_ARTIFACT',object_ref=ref,target='workshop')
            if mode=='missed_return':act('teacher','MOVE',object_ref='home')
            act('mother','RETURN_ARTIFACT_LOAN',object_ref=ref,target='teacher')
            if mode=='missed_return':act('teacher','MOVE',object_ref='workshop')
            act('teacher','REST');state['stage']='receive';before=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
            if mode=='forged':
                with self.assertRaisesRegex(InvalidDevelopment,'RECIPROCAL_MATERIAL_MEANING_UNQUALIFIED'):rt.step('teacher')
                self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']));return
            chosen('teacher','INSPECT')
            offered=mode not in ('unchanged','injected_make','missed_return');self.assertEqual(len(state['offers']),int(offered),state['offers'])
            formed=offered and mode!='abstain';a=rt.ledger.actor('teacher')[1]
            self.assertEqual(len(a['material_investments']),int(formed))
            self.assertFalse(rt.ledger.actor('mother')[1]['material_investments'])
            if formed:
                def recruited(a,w):return recruit_material_investments(materialize(a,w),actor_access(a,w))['readset']
                self.assertTrue(recruited(a,world()))
                for field in ('evidence_paths','participation_history','lived_genesis_episodes','object_encounters'):
                    bad=deepcopy(a);bad[field]=[];self.assertFalse(recruited(bad,world()),field)
                bad=deepcopy(a);b=bad['material_investments'][0]['reciprocal_material_basis'];b['received_return']['source_actor']='other';self.assertFalse(recruited(bad,world()))
                absent=deepcopy(world());absent['positions']['teacher']='home';self.assertFalse(recruited(a,absent))
            state['stage']='quiet';act('teacher','REST');rt.close();rt=ConstitutiveRuntime(str(db),semantic=svc)
            state['stage']='future';condition=world()['material_objects'][ref]['condition'];stock=world()['sites']['workshop']['stock'];sustain=formed and mode not in ('withhold','improved')
            chosen('teacher','REPAIR' if sustain else 'WAIT')
            self.assertEqual(world()['sites']['workshop']['stock'],stock-int(sustain));self.assertEqual(world()['material_objects'][ref]['condition']>condition,sustain)
            self.assertEqual(bool(state['seen_meanings']),formed)
            state['stage']='quiet';act('teacher','REST');loan('other');stock=world()['sites']['home']['stock'];act('other','MAKE_OBJECT','PERFORMED' if sustain or mode in ('unchanged','improved') else 'BLOCKED')
            self.assertEqual(world()['sites']['home']['stock'],stock-2*int(sustain or mode in ('unchanged','improved')));self.assertEqual(world()['material_objects'][ref]['owner'],'workshop_steward');self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
    def test_reciprocal_product_course(self):
        for mode in ('sustain','withhold','abstain','unchanged','improved','injected_make','missed_return','forged'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
