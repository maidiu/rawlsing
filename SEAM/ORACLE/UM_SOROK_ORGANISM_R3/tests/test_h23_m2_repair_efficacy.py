"""Actual unequal outcomes under the same effort; no inferred technical knowledge."""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
import test_h22_m2_borrowed_repair as fixture
from um_sorok_organism.material_conjunction import admit_authored_structural_history,evaluate_material_conjunction
from um_sorok_organism.material_objects import resolve_productive_means_application,apparent_material_condition
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.runtime import ConstitutiveRuntime


def issue_scaled(r,target,tool,*,minimum=.25,wear=.05,law='CONDITION_SCALED_R1'):
    v,w=r.ledger.world();source='fiction:scaled-repair:'+target
    spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':source,'positions':[],
          'rules':[{'id':source,'source_ref':source,'operation':'REPAIR','location':'home','target_object_ref':target,
                    'effective_from':w['clock'],'effective_until':None,'all_of':[{'kind':'BORROWED_ARTIFACT_MEANS','object_ref':tool,'minimum_condition':minimum,'wear_per_repair':wear,'repair_effectiveness':law}]}]}
    r.ledger.seal_source(source,'FICTIONAL_WORLD_CONDITIONING',spec,expected_world=v)
    v,w=r.ledger.world();admit_authored_structural_history(w,set(r.ledger.actors()),spec)
    r.ledger.commit(w['id'],v,w,{}, {},'SOURCEFREE_AUTHORED_REPAIR_EFFICACY',None,{'source_ref':source,'not_actor_experience':True})
    return spec

class RepairEfficacy(unittest.TestCase):
    def test_actual_same_effort_different_tool_history_and_visible_result(self):
        q=fixture.BorrowedRepair()
        results=[]
        for worn in (False,True):
            with self.subTest(worn=worn),tempfile.TemporaryDirectory() as d:
                db=Path(d)/'life';r,svc,ctl,tool,target,other=q.setup(db)
                try:
                    fixture.issue_tool_rule(r,other,tool,wear=.5 if worn else None)
                    issue_scaled(r,target,tool);q.borrow(r,'mother',tool)
                    q.act(r,'mother','REST');q.selected(r,ctl,'mother','REPAIR',other)
                    q.selected(r,ctl,'nadia','INSPECT',target)
                    w=q.w(r);self.assertEqual(w['material_objects'][tool]['condition'],.3 if worn else .8)
                    before=w['sites']['home']['stock'];q.act(r,'mother','REST')
                    q.selected(r,ctl,'mother','REPAIR',target)
                    w=q.w(r);self.assertEqual(w['sites']['home']['stock'],before-1)
                    o=w['material_objects'][target];self.assertEqual(o['condition'],.632 if worn else .752)
                    self.assertEqual(w['material_objects'][tool]['condition'],.25 if worn else .75)
                    ref=o['objective_labor_history'][-1]['productive_means_application_refs'][0]
                    app=resolve_productive_means_application(w,ref);e=app['repair_effectiveness']
                    self.assertEqual(e['effective_increment'],.072 if worn else .192)
                    self.assertEqual(e['base_increment'],.24);self.assertEqual(o['owner'],'father')
                    q.selected(r,ctl,'nadia','INSPECT',target)
                    cues=actor_access(r.ledger.actor('nadia')[1],q.w(r)).cues
                    visible=[x for x in cues if x.get('material_object_ref')==target]
                    appearance='visibly_worn' if worn else 'apparently_repaired'
                    self.assertTrue(any(appearance in x.get('tags',[]) for x in visible));self.assertNotIn('repair_effectiveness',str(visible))
                    results.append((e['effective_increment'],appearance))
                    # Altered historical labor or claim cannot turn a weak repair into a strong one.
                    for arm in ('labor','claim','rule'):
                        bad=deepcopy(q.w(r))
                        if arm=='labor':bad['material_objects'][target]['objective_labor_history'][-1]['repair_effectiveness']['effective_increment']=.24
                        elif arm=='claim':next(c for c in bad['material_claims'] if ref in c.get('productive_means_application_refs',[]))['repair_effectiveness']['effective_increment']=.24
                        else:next(x for x in bad['institutional_access_rules'] if x.get('target_object_ref')==target)['all_of'][0].pop('repair_effectiveness')
                        snap=deepcopy(bad)
                        with self.assertRaisesRegex(ValueError,'PRODUCTIVE_MEANS_APPLICATION_'):resolve_productive_means_application(bad,ref)
                        self.assertEqual(bad,snap)
                    snap=(q.w(r),r.ledger.actors());self.assertTrue(r.verify()['valid'])
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((q.w(r),r.ledger.actors()),snap);self.assertEqual(resolve_productive_means_application(q.w(r),ref),app)
                    # Repairing the means is separate actual work. The original receipt persists.
                    if worn:
                        q.act(r,'mother','REST');q.act(r,'mother','REPAIR',object_ref=tool);q.act(r,'mother','REST');q.selected(r,ctl,'mother','REPAIR',target)
                        self.assertGreaterEqual(q.w(r)['material_objects'][target]['condition'],.65)
                        self.assertEqual(resolve_productive_means_application(q.w(r),ref),app)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
        self.assertEqual(results,[(.192,'apparently_repaired'),(.072,'visibly_worn')])

    def test_invalid_laws_and_ambiguous_scaling_refuse(self):
        q=fixture.BorrowedRepair()
        with tempfile.TemporaryDirectory() as d:
            r,_,_,tool,target,other=q.setup(Path(d)/'life')
            try:
                spec=issue_scaled(r,target,tool);w=q.w(r)
                for arm in ('unknown','no-wear','make','other-tool'):
                    bad=deepcopy(w);s=deepcopy(spec);row=s['rules'][0];row['id']+='-extra';row['effective_from']=bad['clock'];p=row['all_of'][0]
                    if arm=='unknown':p['repair_effectiveness']='MAGIC'
                    elif arm=='no-wear':p.pop('wear_per_repair')
                    elif arm=='make':row['operation']='MAKE_OBJECT';row.pop('target_object_ref');p['wear_per_product']=p.pop('wear_per_repair')
                    else:p['object_ref']=other
                    if arm=='other-tool':
                        admit_authored_structural_history(bad,set(r.ledger.actors()),s);snap=deepcopy(bad)
                        with self.assertRaisesRegex(ValueError,'PRODUCTIVE_MEANS_AMBIGUOUS_REPAIR_EFFECTIVENESS'):evaluate_material_conjunction(bad,'mother','home','REPAIR',object_ref=target)
                    else:
                        snap=deepcopy(bad)
                        with self.assertRaisesRegex(ValueError,'STRUCTURAL_HISTORY_INVALID_CLAUSE|PARTICULAR_OBJECT_RULE_UNQUALIFIED'):admit_authored_structural_history(bad,set(r.ledger.actors()),s)
                    self.assertEqual(bad,snap)
            finally:r.close()

if __name__=='__main__':unittest.main()
