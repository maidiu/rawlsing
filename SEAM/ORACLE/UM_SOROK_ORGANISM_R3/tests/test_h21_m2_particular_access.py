"""A particular material object can afford inquiry without giving an inspection right.

Authored, sourcefree dated conditions; no new psychological store or access
inferred from a person's aims, mere presence, or another person's permission.
"""
import tempfile, unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult, blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.material_conjunction import (admit_authored_structural_history,
    evaluate_material_conjunction,temporal_material_gate_boundaries,next_material_gate_discontinuity)
from um_sorok_organism.material_objects import material_objects_present


def issue_access(rt,ref,actor,opening,closing,operation='INSPECT'):
    """Explicit fictional independent structural premise over an actual object."""
    v,w=rt.ledger.world();now=w['clock'];field='deliberate_access:'+ref+':'+operation
    source='fiction:particular-access:'+ref+':'+operation
    spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':source,
        'positions':[{'id':source+':'+label,'actor':actor,'field':field,'value':value,'source_ref':source,
            'effective_from':a,'effective_until':b} for label,value,a,b in
            [('prior','closed',now,opening-1),('access','open',opening,closing-1),('after','closed',closing,None)] if b is None or a<=b],
        'rules':[{'id':source+':rule','operation':operation,'location':'home','source_ref':source,
            'target_object_ref':ref,'effective_from':now,'effective_until':None,
            'all_of':[{'kind':'RECORDED_POSITION','field':field,'equals':'open'}]}]}
    rt.ledger.seal_source(source,'FICTIONAL_WORLD_CONDITIONING',spec,expected_world=v)
    v,w=rt.ledger.world();admit_authored_structural_history(w,set(rt.ledger.actors()),spec)
    rt.ledger.commit(w['id'],v,w,{}, {},'SOURCEFREE_AUTHORED_PARTICULAR_CONDITION',None,
                     {'source_ref':source,'not_actor_experience':True})
    return spec

class ParticularAccess(unittest.TestCase):
    def setup(self,db):
        def model(task,p):
            if task=='actor_attempt':return {'task':task,'action':'WAIT'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        service=ValidatingSemanticService(CallbackLLMProvider(model));rt=ConstitutiveRuntime(str(db),semantic=service)
        rt.ledger.initialize(blank_world(),[adult('maker','Maker'),adult('learner','Learner'),adult('other','Other')])
        refs=[]
        for _ in range(2):
            before=set(rt.ledger.world()[1]['material_objects']);self.assertEqual(rt.step('maker',requested_action='MAKE_OBJECT')['status'],'PERFORMED')
            refs.append((set(rt.ledger.world()[1]['material_objects'])-before).pop())
        return rt,service,refs

    def test_particular_access_changes_actual_inspection_not_presence(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'life';rt,service,(a,b)=self.setup(db)
            try:
                start=rt.ledger.world()[1]['clock'];issue_access(rt,a,'learner',start+3,start+5)
                w=rt.ledger.world()[1];self.assertEqual({o['id'] for o in material_objects_present(w,'home')},{a,b})
                self.assertEqual(evaluate_material_conjunction(w,'learner','home','INSPECT',object_ref=a)['decision'],'BLOCKED')
                self.assertEqual(evaluate_material_conjunction(w,'learner','home','INSPECT',object_ref=b)['decision'],'NO_ADDITIONAL_RULE')
                self.assertEqual(evaluate_material_conjunction(w,'other','home','INSPECT',object_ref=a)['decision'],'UNRESOLVED')
                bounds=temporal_material_gate_boundaries(w,'learner','home','INSPECT',start,start+6,object_ref=a)
                self.assertEqual([x['at'] for x in bounds],[start+3,start+5])
                self.assertEqual(temporal_material_gate_boundaries(w,'learner','home','INSPECT',start,start+6,object_ref=b),[])
                boundary=next_material_gate_discontinuity(w,rt.ledger.actors(),6)
                self.assertEqual((boundary['at'],boundary['target_object_ref']),(start+3,a))
                self.assertEqual(rt.step('learner',requested_action='INSPECT',object_ref=a)['status'],'BLOCKED')
                self.assertEqual(rt.step('learner',requested_action='INSPECT',object_ref=b)['status'],'PERFORMED')
                self.assertEqual(rt.step('other',requested_action='INSPECT',object_ref=a)['status'],'PARTIAL')
                self.assertEqual(rt.step('learner',requested_action='INSPECT',object_ref=a)['status'],'PERFORMED')
                self.assertEqual(rt.step('learner',requested_action='INSPECT',object_ref=a)['status'],'PERFORMED')
                snap=(rt.ledger.world()[1],rt.ledger.actors());self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
            rt=ConstitutiveRuntime(str(db),semantic=service)
            try:
                self.assertEqual((rt.ledger.world()[1],rt.ledger.actors()),snap)
                self.assertEqual(rt.step('learner',requested_action='INSPECT',object_ref=a)['status'],'BLOCKED')
                self.assertEqual(rt.step('learner',requested_action='INSPECT',object_ref=b)['status'],'PERFORMED')
                self.assertEqual({o['id'] for o in material_objects_present(rt.ledger.world()[1],'home')},{a,b})
                self.assertEqual(rt.ledger.world()[1]['material_objects'][a]['owner'],'maker')
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_distinct_operation_and_independently_authored_later_rules(self):
        with tempfile.TemporaryDirectory() as d:
            rt,_,(a,b)=self.setup(Path(d)/'life')
            try:
                start=rt.ledger.world()[1]['clock'];issue_access(rt,a,'learner',start+3,start+6)
                # Inspection restriction is not a repair permission or refusal.
                self.assertEqual(rt.step('learner',requested_action='REPAIR',object_ref=a)['status'],'PERFORMED')
                now=rt.ledger.world()[1]['clock'];issue_access(rt,b,'learner',now+3,now+6,'REPAIR')
                w=rt.ledger.world()[1];self.assertEqual(len(w['structural_history_origin']['particular_object_rules']),2)
                self.assertEqual(evaluate_material_conjunction(w,'learner','home','INSPECT',object_ref=a)['decision'],'BLOCKED')
                self.assertEqual(evaluate_material_conjunction(w,'learner','home','INSPECT',object_ref=b)['decision'],'NO_ADDITIONAL_RULE')
                condition=w['material_objects'][b]['condition'];stock=w['sites']['home']['stock']
                self.assertEqual(rt.step('learner',requested_action='REPAIR',object_ref=b)['status'],'BLOCKED')
                w=rt.ledger.world()[1];self.assertEqual((w['material_objects'][b]['condition'],w['sites']['home']['stock']),(condition,stock))
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_scope_source_forgery_refused(self):
        with tempfile.TemporaryDirectory() as d:
            rt,_,(a,b)=self.setup(Path(d)/'life')
            try:
                start=rt.ledger.world()[1]['clock'];spec=issue_access(rt,a,'learner',start+3,start+6);w=rt.ledger.world()[1]
                for kind in ('removed','duplicate','retarget','widen','alter','unscoped_duplicate'):
                    bad=deepcopy(w);rows=bad['institutional_access_rules'];r=next(r for r in rows if r.get('target_object_ref')==a)
                    if kind=='removed':rows.remove(r)
                    elif kind=='duplicate':rows.append(deepcopy(r))
                    elif kind=='retarget':r['target_object_ref']=b
                    elif kind=='widen':del r['target_object_ref']
                    elif kind=='unscoped_duplicate':
                        foreign=deepcopy(r);del foreign['target_object_ref'];rows.append(foreign)
                    else:r['effective_from']+=1
                    snapshot=deepcopy(bad)
                    with self.assertRaisesRegex(ValueError,'PARTICULAR_OBJECT_RULE_SOURCE_DIVERGENCE'):
                        evaluate_material_conjunction(bad,'learner','home','INSPECT',object_ref=b)
                    self.assertEqual(bad,snapshot)
                for kind in ('unknown','retroactive','operation','duplicate'):
                    new=deepcopy(spec);r=new['rules'][0];r['id']+='-other'
                    if kind=='unknown':r['target_object_ref']='not-produced'
                    elif kind=='retroactive':r['effective_from']=start-1
                    elif kind=='operation':r['operation']='SING'
                    else:r['id']=spec['rules'][0]['id']
                    before=deepcopy(w)
                    with self.assertRaisesRegex(ValueError,'PARTICULAR_OBJECT_RULE_(UNQUALIFIED|ID_REUSE)'):
                        admit_authored_structural_history(w,set(rt.ledger.actors()),new)
                    self.assertEqual(w,before)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

if __name__=='__main__':unittest.main()
