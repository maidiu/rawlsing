"""Particular repair transforms the worked object AND its independently borrowed means.

No ownership, permission or personally received meaning follows from inquiry.
"""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world,newborn
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_conjunction import admit_authored_structural_history,evaluate_material_conjunction
from um_sorok_organism.material_objects import resolve_productive_means_application,repair_artifact
from um_sorok_organism.constitution import actor_access


def issue_tool_rule(rt,target,tool,*,wear=.25,minimum=.65,until=None):
    v,w=rt.ledger.world();source='fiction:repair-tool:'+target
    clause={'kind':'BORROWED_ARTIFACT_MEANS','object_ref':tool,'minimum_condition':minimum}
    if wear is not None:clause['wear_per_repair']=wear
    spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':source,'positions':[],
          'rules':[{'id':source,'source_ref':source,'operation':'REPAIR','location':'home',
                   'target_object_ref':target,'effective_from':w['clock'],'effective_until':until,'all_of':[clause]}]}
    rt.ledger.seal_source(source,'FICTIONAL_WORLD_CONDITIONING',spec,expected_world=v)
    v,w=rt.ledger.world();admit_authored_structural_history(w,set(rt.ledger.actors()),spec)
    rt.ledger.commit(w['id'],v,w,{}, {},'SOURCEFREE_AUTHORED_REPAIR_TOOL_CONDITION',None,{'source_ref':source,'not_actor_experience':True})
    return spec

class BorrowedRepair(unittest.TestCase):
    def w(self,r):return r.ledger.world()[1]
    def act(self,r,aid,op,status='PERFORMED',**kw):
        out=r.step(aid,requested_action=op,**kw);self.assertEqual(out['status'],status,out);return out
    def setup(self,db,duration=90):
        ctl={'select':None}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='actor_attempt':
                if ctl['select'] and p['actor']['id']==ctl['select'][0]:
                    _,op,ref=ctl['select'];rows=[q for q in p.get('practical_options',[]) if q['operation']==op and q.get('project_id') is None and q['world_request'].get('material_object_ref')==ref]
                    self.assertEqual(len(rows),1,rows);return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
        w=blank_world();w['sites']['home']['stock']=30;w['sites']['workshop'].update(stock=15,material_use_grants=['teacher'])
        charter={'id':'repair-loan','source_ref':'fiction:repair-loan','duration_ticks':duration,'lenders':['teacher'],'destinations':['workshop','home']}
        w['institutions']['workshop_steward']['artifact_loan_charter']=charter
        people=[adult('teacher','Teacher','workshop'),adult('mother','Mother','workshop'),adult('father','Father','home'),adult('other','Other','workshop'),newborn('nadia','Nadia')]
        for a in people:
            a['body']['rest']=.99
            if a['id'] in ('mother','other'):
                a['projects']=[{'id':'maintenance','object':'maintain available artifacts','means':['REPAIR'],'status':'active'}]
        people[-1]['body'].update(motor=.55,sensor=.9,language=.4)
        r.ledger.initialize(w,people,source_seals=[('repair_loan','FICTIONAL_WORLD_CONDITIONING',charter)])
        def produce(a):
            before=set(self.w(r)['material_objects']);self.act(r,a,'MAKE_OBJECT');return (set(self.w(r)['material_objects'])-before).pop()
        tool=produce('teacher');self.act(r,'teacher','REPAIR',object_ref=tool);target=produce('father');other=produce('father');self.act(r,'father','REST')
        return r,svc,ctl,tool,target,other
    def borrow(self,r,aid,tool):
        self.act(r,'teacher','REST');self.act(r,'teacher','OFFER_ARTIFACT_LOAN',object_ref=tool,target=aid)
        self.act(r,aid,'ACCEPT_ARTIFACT_LOAN',object_ref=tool,target='teacher');self.act(r,aid,'CARRY_ARTIFACT',object_ref=tool,target='home')
    def selected(self,r,ctl,aid,op,ref,status='PERFORMED'):
        ctl['select']=(aid,op,ref)
        try:
            out=r.step(aid);self.assertEqual((out['attempt'],out['status']),(op,status),out);return out
        finally:ctl['select']=None
    def test_borrowed_tool_transforms_target_and_later_other_opportunity(self):
        for wear in (.25,None):
            with self.subTest(wear=wear),tempfile.TemporaryDirectory() as d:
                db=Path(d)/'life';r,svc,ctl,tool,target,other=self.setup(db)
                try:
                    issue_tool_rule(r,target,tool,wear=wear);issue_tool_rule(r,other,tool,wear=wear)
                    self.selected(r,ctl,'nadia','INSPECT',target)
                    before=self.w(r)['sites']['home']['stock'];self.act(r,'father','REPAIR','BLOCKED',object_ref=target)
                    self.assertEqual(self.w(r)['sites']['home']['stock'],before)
                    self.borrow(r,'mother',tool);self.act(r,'mother','REST')
                    self.selected(r,ctl,'mother','REPAIR',target)
                    w=self.w(r);self.assertEqual(w['sites']['home']['stock'],before-1);self.assertEqual(w['material_objects'][target]['condition'],.8)
                    self.assertEqual(w['material_objects'][tool]['condition'],.55 if wear else .8)
                    self.assertEqual(w['material_objects'][target]['owner'],'father');self.assertEqual(w['material_objects'][tool]['owner'],'workshop_steward')
                    refs=w['material_objects'][target]['objective_labor_history'][-1].get('productive_means_application_refs',[]);self.assertEqual(len(refs),int(wear is not None))
                    if refs:
                        app=resolve_productive_means_application(w,refs[0]);self.assertEqual((app['operation'],app['object_ref'],app['product_ref']),('REPAIR',tool,target))
                    self.selected(r,ctl,'nadia','INSPECT',target)
                    visible=[c for c in actor_access(r.ledger.actor('nadia')[1],self.w(r)).cues if c.get('material_object_ref')==target]
                    self.assertTrue(any('apparently_repaired' in c.get('tags',[]) for c in visible));self.assertNotIn('productive_means_application_refs',str(visible))
                    self.act(r,'mother','REST');self.act(r,'mother','CARRY_ARTIFACT',object_ref=tool,target='workshop');self.act(r,'mother','RETURN_ARTIFACT_LOAN',object_ref=tool,target='teacher')
                    self.borrow(r,'other',tool);self.act(r,'other','REST');stock=self.w(r)['sites']['home']['stock']
                    self.selected(r,ctl,'other','REPAIR',other,'BLOCKED' if wear else 'PERFORMED')
                    self.assertEqual(self.w(r)['sites']['home']['stock'],stock-int(wear is None))
                    if wear:
                        self.act(r,'other','REPAIR',object_ref=tool);self.act(r,'other','REST');self.selected(r,ctl,'other','REPAIR',other)
                        self.assertEqual(self.w(r)['material_objects'][other]['condition'],.8)
                        self.assertEqual(self.w(r)['material_objects'][tool]['condition'],.54)
                        self.assertEqual(resolve_productive_means_application(self.w(r),refs[0]),app)
                    snap=(self.w(r),r.ledger.actors());self.assertTrue(r.verify()['valid'])
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((self.w(r),r.ledger.actors()),snap)
                    if refs:self.assertEqual(resolve_productive_means_application(self.w(r),refs[0]),app)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
    def test_wrong_target_and_missing_stock_cannot_spend_borrowed_means(self):
        with tempfile.TemporaryDirectory() as d:
            r,_,_,tool,target,other=self.setup(Path(d)/'life')
            try:
                spec=issue_tool_rule(r,target,tool);self.borrow(r,'mother',tool)
                w=self.w(r);bad=deepcopy(w);bad['sites']['home']['stock']=0;snap=deepcopy(bad)
                self.assertEqual(repair_artifact(bad,'mother','home',target)['status'],'BLOCKED');self.assertEqual(bad,snap)
                self.act(r,'mother','REPAIR',object_ref=other);self.assertEqual(self.w(r)['material_objects'][tool]['condition'],.8)
                for mode in ('same','generic','product','foreign'):
                    bad=deepcopy(self.w(r));s=deepcopy(spec);row=s['rules'][0];row['id']+='-bad';row['effective_from']=bad['clock']
                    if mode=='same':row['all_of'][0]['object_ref']=target
                    elif mode=='generic':row.pop('target_object_ref')
                    elif mode=='product':row['all_of'][0]['wear_per_product']=row['all_of'][0].pop('wear_per_repair')
                    else:row['operation']='PRACTICE'
                    snap=deepcopy(bad)
                    with self.assertRaisesRegex(ValueError,'STRUCTURAL_HISTORY_INVALID_CLAUSE|PARTICULAR_OBJECT_RULE_UNQUALIFIED'):
                        admit_authored_structural_history(bad,set(r.ledger.actors()),s)
                    self.assertEqual(bad,snap)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_receipt_anchors(self):
        with tempfile.TemporaryDirectory() as d:
            r,_,ctl,tool,target,other=self.setup(Path(d)/'life')
            try:
                issue_tool_rule(r,target,tool);self.borrow(r,'mother',tool);self.act(r,'mother','REST');self.selected(r,ctl,'mother','REPAIR',target)
                w=self.w(r);ref=w['material_objects'][target]['objective_labor_history'][-1]['productive_means_application_refs'][0]
                for mode in ('claim','labor','event','audit','rule','duplicate'):
                    bad=deepcopy(w)
                    if mode=='claim':bad['material_claims']=[q for q in bad['material_claims'] if ref not in q.get('productive_means_application_refs',[])]
                    elif mode=='labor':bad['material_objects'][target]['objective_labor_history'][-1].pop('productive_means_application_refs')
                    elif mode=='event':bad['public_history']=[q for q in bad['public_history'] if not(q.get('action')=='REPAIR' and q.get('worked_material_object_ref')==target)]
                    elif mode=='audit':bad['material_gate_audit']=[]
                    elif mode=='rule':bad['institutional_access_rules'][0]['target_object_ref']=other
                    else:bad['material_objects'][tool]['objective_condition_history'].append(deepcopy(bad['material_objects'][tool]['objective_condition_history'][-1]))
                    snap=deepcopy(bad)
                    with self.assertRaisesRegex(ValueError,'PRODUCTIVE_MEANS_APPLICATION_'):resolve_productive_means_application(bad,ref)
                    self.assertEqual(bad,snap)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_expiry_is_not_return_or_permission_to_spend(self):
        with tempfile.TemporaryDirectory() as d:
            r,_,ctl,tool,target,other=self.setup(Path(d)/'life',duration=5)
            try:
                issue_tool_rule(r,target,tool);self.borrow(r,'mother',tool);self.act(r,'mother','REST')
                old=self.w(r)['material_objects'][tool];accepted=next(q for q in old['custody_history'] if q['kind']=='ACCEPT_ARTIFACT_LOAN')
                while self.w(r)['clock']<=accepted['deadline']:self.act(r,'father','WAIT')
                stock=self.w(r)['sites']['home']['stock'];obj=self.w(r)['material_objects'][target]
                self.selected(r,ctl,'mother','REPAIR',target,'BLOCKED');w=self.w(r)
                self.assertEqual(w['sites']['home']['stock'],stock);self.assertEqual(w['material_objects'][target],obj)
                self.assertEqual(w['material_objects'][tool],old);self.assertEqual(old['possessor'],'mother')
                self.act(r,'mother','CARRY_ARTIFACT',object_ref=tool,target='workshop')
                self.act(r,'mother','RETURN_ARTIFACT_LOAN',object_ref=tool,target='teacher')
                self.assertEqual(self.w(r)['material_objects'][tool]['possessor'],'workshop_steward');self.assertTrue(r.verify()['valid'])
            finally:r.close()
if __name__=='__main__':unittest.main()
