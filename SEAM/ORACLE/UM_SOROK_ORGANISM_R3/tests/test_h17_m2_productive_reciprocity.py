"""A product enters another's actual life and returns materially transformed."""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,blank_world,stable_id
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_conjunction import admit_authored_structural_history,evaluate_material_conjunction
from um_sorok_organism.material_objects import resolve_productive_means_application,produce_artifact
from um_sorok_organism.constitution import actor_access

class ProductiveReciprocity(unittest.TestCase):
    def setup_life(self,db,wear=True):
        state={'stage':'quiet','end':None}
        w=blank_world();w['sites']['workshop']['material_use_grants']=['teacher'];w['sites']['home']['stock']=30
        w['institutions']['workshop_steward']['artifact_loan_charter']={'id':'tool-loan','source_ref':'fiction:loan','duration_ticks':100,'lenders':['teacher'],'destinations':['workshop','home']}
        ref=stable_id('material_artifact',{'actor':'teacher','world':w['id'],'clock':1,'count':0})
        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'fiction:productive-use','positions':[],
              'rules':[{'id':'use-rule','operation':'MAKE_OBJECT','location':'home','source_ref':'fiction:use','effective_from':0,'effective_until':None,
                'all_of':[{'kind':'BORROWED_ARTIFACT_MEANS','object_ref':ref,'minimum_condition':.65,**({'wear_per_product':.25} if wear else {})}]}]}
        actors=[adult('teacher','Teacher','workshop'),adult('mother','Mother','workshop'),adult('other','Other','workshop')]
        for a in actors:a['body']['rest']=.99
        admit_authored_structural_history(w,{a['id'] for a in actors},spec)
        def model(task,p):
            aid=p.get('actor',{}).get('id')
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if aid=='mother' and state['stage']=='trial':
                    rows=[x for x in p.get('possible_end_trials',[]) if x['operation']=='MAKE_OBJECT']
                    if rows:return {'task':task,'action':'MAKE_OBJECT','possible_end_trial_id':rows[0]['trial_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if aid=='mother' and state['stage']=='notice':
                    cues=[q for q in p['experience']['perceived_cues'] if q.get('material_object_ref')==ref]
                    if cues:return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','perceived_cue_ref':cues[0]['id'],'possible_object':'make things for everyday life','possible_means':['MAKE_OBJECT'],'cue_terms':['material_object']}]}
                return {'task':task,'candidates':[]}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(model));rt=ConstitutiveRuntime(str(db),semantic=svc)
        rt.ledger.initialize(w,actors,source_seals=[('use_rule','FICTIONAL_WORLD_CONDITIONING',spec)])
        self.act(rt,'teacher','MAKE_OBJECT');self.assertIn(ref,self.w(rt)['material_objects'])
        return rt,state,ref,svc
    def w(self,rt):return rt.ledger.world()[1]
    def obj(self,rt,ref):return self.w(rt)['material_objects'][ref]
    def act(self,rt,aid,op,status='PERFORMED',**kw):
        r=rt.step(aid,requested_action=op,**kw);self.assertEqual(r['status'],status,r);return r
    def borrow(self,rt,aid,ref):
        self.act(rt,'teacher','OFFER_ARTIFACT_LOAN',object_ref=ref,target=aid)
        self.act(rt,aid,'ACCEPT_ARTIFACT_LOAN',object_ref=ref,target='teacher')
        self.act(rt,aid,'CARRY_ARTIFACT',object_ref=ref,target='home')
    def prepare(self,rt,state,ref):
        self.borrow(rt,'mother',ref);self.act(rt,'mother','REPAIR',object_ref=ref)
        self.assertEqual(self.obj(rt,ref)['condition'],.8)
        self.act(rt,'mother','REST');state['stage']='notice';self.act(rt,'mother','INSPECT',object_ref=ref)
        self.assertEqual(len(rt.snapshot('mother')['possible_ends']),1);state['stage']='trial'
    def selected_make(self,rt,state):
        before=set(self.w(rt)['material_objects']);r=rt.step('mother');self.assertEqual((r['attempt'],r['status']),('MAKE_OBJECT','PERFORMED'))
        state['stage']='quiet';return (set(self.w(rt)['material_objects'])-before).pop()
    def test_actual_independent_use_changes_later_other_opportunities(self):
        for wear in (True,False):
            with self.subTest(wear=wear),tempfile.TemporaryDirectory() as d:
                db=Path(d)/'life';rt,state,ref,svc=self.setup_life(db,wear)
                try:
                    self.prepare(rt,state,ref);stock=self.w(rt)['sites']['home']['stock'];product=self.selected_make(rt,state)
                    tool=self.obj(rt,ref);self.assertEqual(tool['condition'],.55 if wear else .8);self.assertEqual(self.w(rt)['sites']['home']['stock'],stock-2)
                    self.assertEqual((tool['maker'],tool['owner'],tool['possessor']),('teacher','workshop_steward','mother'))
                    refs=self.obj(rt,product)['objective_labor_history'][0].get('productive_means_application_refs',[]);self.assertEqual(len(refs),int(wear))
                    if wear:
                        app=resolve_productive_means_application(self.w(rt),refs[0]);self.assertEqual((app['object_ref'],app['product_ref'],app['actor']),(ref,product,'mother'))
                        self.assertEqual((app['condition_prior'],app['condition_after']),(.8,.55))
                        old=deepcopy(self.obj(rt,ref));self.act(rt,'mother','REST');self.act(rt,'mother','MAKE_OBJECT','BLOCKED');self.assertEqual(self.obj(rt,ref),old)
                    self.act(rt,'mother','REST');self.act(rt,'mother','CARRY_ARTIFACT',object_ref=ref,target='workshop');self.act(rt,'mother','RETURN_ARTIFACT_LOAN',object_ref=ref,target='teacher')
                    self.act(rt,'teacher','INSPECT',object_ref=ref)
                    cues=[q for q in actor_access(rt.ledger.actor('teacher')[1],self.w(rt)).cues if q.get('material_object_ref')==ref]
                    self.assertTrue(cues);self.assertNotIn('productive_means_application_refs',str(cues));self.assertNotIn('ACTUAL_QUALIFIED_PRODUCTIVE_USE',str(cues))
                    snap=(self.w(rt),rt.ledger.actors());self.assertTrue(rt.verify()['valid'])
                finally:rt.close()
                rt=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((self.w(rt),rt.ledger.actors()),snap)
                    if wear:self.assertEqual(resolve_productive_means_application(self.w(rt),refs[0]),app)
                    self.act(rt,'teacher','REST');self.borrow(rt,'other',ref);stock=self.w(rt)['sites']['home']['stock']
                    self.act(rt,'other','MAKE_OBJECT','BLOCKED' if wear else 'PERFORMED')
                    self.assertEqual(self.w(rt)['sites']['home']['stock'],stock-2*int(not wear))
                    if wear:
                        self.act(rt,'other','REST');self.act(rt,'other','REPAIR',object_ref=ref);self.assertEqual(self.obj(rt,ref)['condition'],.79)
                        self.act(rt,'other','REST');self.act(rt,'other','MAKE_OBJECT');self.assertEqual(self.obj(rt,ref)['condition'],.54)
                        self.assertEqual(resolve_productive_means_application(self.w(rt),refs[0]),app)
                    self.assertTrue(rt.verify()['valid'])
                finally:rt.close()
    def test_material_failure_and_conflicting_wear_do_not_spend(self):
        with tempfile.TemporaryDirectory() as d:
            rt,state,ref,svc=self.setup_life(Path(d)/'life')
            try:
                self.prepare(rt,state,ref);w=self.w(rt);bad=deepcopy(w);bad['sites']['home']['stock']=1;before=deepcopy(bad)
                self.assertEqual(produce_artifact(bad,'mother','home')['status'],'BLOCKED');self.assertEqual(bad,before)
                bad=deepcopy(w);rule=deepcopy(bad['institutional_access_rules'][0]);rule['id']='conflict';rule['source_ref']='fiction:conflict';rule['all_of'][0]['wear_per_product']=.1;bad['institutional_access_rules'].append(rule);before=deepcopy(bad)
                with self.assertRaisesRegex(ValueError,'PRODUCTIVE_MEANS_CONFLICTING_WEAR'):produce_artifact(bad,'mother','home')
                self.assertEqual(bad,before)
                # Same physical use under two compatible rules incurs one dose.
                bad['institutional_access_rules'][-1]['all_of'][0]['wear_per_product']=.25
                r=produce_artifact(bad,'mother','home');self.assertEqual(r['status'],'PERFORMED');self.assertEqual(bad['material_objects'][ref]['condition'],.55);self.assertEqual(len(r['productive_means_application_refs']),1)
                self.assertEqual(self.w(rt),w)
            finally:rt.close()
    def test_exact_material_application_not_unbound_attribution(self):
        with tempfile.TemporaryDirectory() as d:
            rt,state,ref,svc=self.setup_life(Path(d)/'life')
            try:
                self.prepare(rt,state,ref);product=self.selected_make(rt,state);w=self.w(rt);app=self.obj(rt,product)['objective_labor_history'][0]['productive_means_application_refs'][0]
                for mode in ('occurrence','claim','labor','condition','rule','changed_rule','gate','duplicate'):
                    bad=deepcopy(w)
                    if mode=='occurrence':bad['public_history']=[r for r in bad['public_history'] if r.get('worked_material_object_ref')!=product]
                    elif mode=='claim':bad['material_claims']=[r for r in bad['material_claims'] if r.get('object_ref')!=product]
                    elif mode=='labor':bad['material_objects'][product]['objective_labor_history'][0].pop('productive_means_application_refs')
                    elif mode=='condition':bad['material_objects'][ref]['objective_condition_history'][0]['condition_after']=.7
                    elif mode=='rule':bad['institutional_access_rules']=[]
                    elif mode=='changed_rule':bad['institutional_access_rules'][0]['all_of'][0]['minimum_condition']=.7
                    elif mode=='gate':bad['material_gate_audit']=[]
                    else:bad['material_objects'][ref]['objective_condition_history'].append(deepcopy(bad['material_objects'][ref]['objective_condition_history'][0]))
                    before=deepcopy(bad)
                    with self.assertRaisesRegex(ValueError,'PRODUCTIVE_MEANS_APPLICATION_'):resolve_productive_means_application(bad,app)
                    self.assertEqual(bad,before)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

if __name__=='__main__':unittest.main()
