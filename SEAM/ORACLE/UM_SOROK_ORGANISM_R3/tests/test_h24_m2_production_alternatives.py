"""Actual alternative use of finite means changes the next person's opportunity."""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
import test_h22_m2_borrowed_repair as fixture
from um_sorok_organism.material_conjunction import admit_authored_structural_history,evaluate_material_conjunction
from um_sorok_organism.material_objects import resolve_productive_means_application
from um_sorok_organism.runtime import ConstitutiveRuntime


def issue(rt,source,operation,clause,*,target=None):
    v,w=rt.ledger.world()
    rule={'id':source,'source_ref':source,'operation':operation,'location':'home',
          'effective_from':w['clock'],'effective_until':None,'all_of':[clause]}
    if target is not None:rule['target_object_ref']=target
    spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':source,'positions':[],'rules':[rule]}
    rt.ledger.seal_source(source,'FICTIONAL_WORLD_CONDITIONING',spec,expected_world=v)
    v,w=rt.ledger.world();admit_authored_structural_history(w,set(rt.ledger.actors()),spec)
    rt.ledger.commit(w['id'],v,w,{}, {},'SOURCEFREE_AUTHORED_PRODUCTION_CONDITION',None,{'source_ref':source,'not_actor_experience':True})
    return spec

class ProductionAlternatives(unittest.TestCase):
    def test_prior_alternative_activity_changes_output_and_other_repair(self):
        q=fixture.BorrowedRepair();results=[]
        for prior in ('REPAIR','REST'):
            with self.subTest(prior=prior),tempfile.TemporaryDirectory() as d:
                db=Path(d)/'life';r,svc,ctl,tool,target,other=q.setup(db)
                try:
                    fixture.issue_tool_rule(r,other,tool,minimum=.25,wear=.5)
                    q.borrow(r,'mother',tool);q.act(r,'mother','REST')
                    # Same actually exercised repair prerequisite in both arms.
                    q.selected(r,ctl,'mother','REPAIR',target);q.act(r,'mother','REST')
                    if prior=='REPAIR':q.selected(r,ctl,'mother','REPAIR',other)
                    else:q.act(r,'mother','REST')
                    issue(r,'fiction:production-scale','MAKE_OBJECT',{'kind':'BORROWED_ARTIFACT_MEANS','object_ref':tool,'minimum_condition':.25,'wear_per_product':.05,'production_effectiveness':'CONDITION_SCALED_R1'})
                    q.act(r,'mother','REST');w=q.w(r);stock=w['sites']['home']['stock'];old=set(w['material_objects'])
                    previous=svc.provider.fn
                    def choose(task,packet):
                        if task=='actor_attempt' and packet['actor']['id']=='mother':
                            self.assertIn('MAKE_OBJECT',{x['action'] for x in packet['options']})
                            return {'task':task,'action':'MAKE_OBJECT'}
                        return previous(task,packet)
                    svc.provider.fn=choose
                    try:
                        made=r.step('mother');self.assertEqual((made['attempt'],made['status']),('MAKE_OBJECT','PERFORMED'))
                    finally:svc.provider.fn=previous
                    w=q.w(r);product=(set(w['material_objects'])-old).pop()
                    self.assertEqual(w['sites']['home']['stock'],stock-2)
                    expected=.168 if prior=='REPAIR' else .448
                    self.assertEqual(w['material_objects'][product]['condition'],expected)
                    self.assertEqual(w['material_objects'][product]['owner'],'mother')
                    self.assertEqual(w['material_objects'][tool]['condition'],.25 if prior=='REPAIR' else .75)
                    ref=w['material_objects'][product]['objective_labor_history'][0]['productive_means_application_refs'][0]
                    app=resolve_productive_means_application(w,ref)
                    self.assertEqual(app['production_effectiveness']['output_condition'],expected)
                    # This independently authored particular condition binds the
                    # actual product, not its producer's acquired motive.
                    issue(r,'fiction:product-enables-repair','REPAIR',{'kind':'MATERIAL_OBJECT_CONDITION','object_ref':product,'minimum_condition':.35},target=target)
                    q.act(r,'other','MOVE',object_ref='home');q.act(r,'other','REST')
                    before=q.w(r)['sites']['home']['stock'];q.selected(r,ctl,'other','REPAIR',target,'BLOCKED' if prior=='REPAIR' else 'PERFORMED')
                    self.assertEqual(q.w(r)['sites']['home']['stock'],before-int(prior=='REST'))
                    self.assertEqual(q.w(r)['material_objects'][target]['condition'],.8 if prior=='REPAIR' else 1.0)
                    results.append((expected,q.w(r)['material_objects'][target]['condition']))
                    for source in ('labor','claim','rule'):
                        bad=deepcopy(q.w(r))
                        if source=='labor':bad['material_objects'][product]['objective_labor_history'][0]['production_effectiveness']['output_condition']=.56
                        elif source=='claim':next(c for c in bad['material_claims'] if ref in c.get('productive_means_application_refs',[]))['production_effectiveness']['output_condition']=.56
                        else:next(x for x in bad['institutional_access_rules'] if x['id']=='fiction:production-scale')['all_of'][0].pop('production_effectiveness')
                        snap=deepcopy(bad)
                        with self.assertRaisesRegex(ValueError,'PRODUCTIVE_MEANS_APPLICATION_'):resolve_productive_means_application(bad,ref)
                        self.assertEqual(bad,snap)
                    self.assertTrue(r.verify()['valid']);snap=(q.w(r),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((q.w(r),r.ledger.actors()),snap)
                    if prior=='REPAIR':
                        # Independent restoration of the product, not rewriting its manufacture.
                        q.act(r,'mother','REST');q.act(r,'mother','REPAIR',object_ref=product)
                        q.act(r,'other','REST');q.selected(r,ctl,'other','REPAIR',target)
                        self.assertEqual(q.w(r)['material_objects'][target]['condition'],1.0)
                    self.assertEqual(resolve_productive_means_application(q.w(r),ref),app)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
        self.assertEqual(results,[(.168,.8),(.448,1.0)])

    def test_rule_requires_actual_discrete_productive_use(self):
        q=fixture.BorrowedRepair()
        with tempfile.TemporaryDirectory() as d:
            r,_,_,tool,target,other=q.setup(Path(d)/'life')
            try:
                spec=issue(r,'fiction:production-scale','MAKE_OBJECT',{'kind':'BORROWED_ARTIFACT_MEANS','object_ref':tool,'minimum_condition':.25,'wear_per_product':.05,'production_effectiveness':'CONDITION_SCALED_R1'})
                for case in ('unknown','no-wear','repair','practice','other-tool'):
                    w=deepcopy(q.w(r));s=deepcopy(spec);row=s['rules'][0];row['id']+='-extra';clause=row['all_of'][0]
                    if case=='unknown':clause['production_effectiveness']='MAGIC'
                    elif case=='no-wear':clause.pop('wear_per_product')
                    elif case=='repair':row.update(operation='REPAIR',target_object_ref=target);clause['wear_per_repair']=clause.pop('wear_per_product')
                    elif case=='practice':row['operation']='PRACTICE'
                    else:clause['object_ref']=other
                    snap=deepcopy(w)
                    if case=='other-tool':
                        admit_authored_structural_history(w,set(r.ledger.actors()),s);snap=deepcopy(w)
                        with self.assertRaisesRegex(ValueError,'PRODUCTIVE_MEANS_AMBIGUOUS_PRODUCTION_EFFECTIVENESS'):evaluate_material_conjunction(w,'mother','home','MAKE_OBJECT')
                    else:
                        with self.assertRaisesRegex(ValueError,'STRUCTURAL_HISTORY_INVALID_CLAUSE'):admit_authored_structural_history(w,set(r.ledger.actors()),s)
                    self.assertEqual(w,snap)
            finally:r.close()
