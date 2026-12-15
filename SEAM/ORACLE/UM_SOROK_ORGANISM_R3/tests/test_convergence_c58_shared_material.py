"""Sourcewise M2 shared-material receiving on C57, not owner-wide qualification."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_objects import OPEN_EXPLORATION_POLICY,PRODUCT_FORM_POLICY,ordinary_object_state
from um_sorok_organism.material_conjunction import admit_authored_structural_history,evaluate_material_conjunction
from um_sorok_organism.originary_world import POLICY,prepare_originary_world


def product(fid,site,shared):
    return {'id':fid,'source_ref':'fiction:'+fid,'policy':PRODUCT_FORM_POLICY,'controller':'workshop_steward',
            'surface':'bench','faces':[{'hue':'green','contour':'round','pattern':'plain'},
                        {'hue':'yellow','contour':'round','pattern':'striped'}],
            'participants':[] if shared else ['other'],'destinations':[site],
            **({'handling_policy':OPEN_EXPLORATION_POLICY} if shared else {})}


class SharedMaterialReceiving(unittest.TestCase):
    def test_open_actual_product_and_independent_surface_release(self):
        for clear in (True,False):
            with self.subTest(clear=clear),TemporaryDirectory() as d:
                stage={'kind':'make','ref':None}
                def policy(task,p):
                    if task=='expression':return {'task':task,'surface':None}
                    if task=='development':return {'task':task,'candidates':[]}
                    aid=p['actor']['id'];op='MAKE_OBJECT' if stage['kind']=='make' else 'PLACE_OBJECT'
                    rows=[q for q in p['practical_options'] if q['operation']==op and (q.get('project_id')==aid if op=='MAKE_OBJECT' else q['world_request'].get('material_object_ref')==stage['ref'] and q['world_request'].get('addressed_party_ref')=='shelf')]
                    self.assertEqual(len(rows),1,(stage,rows));return {'task':task,'practical_option_id':rows[0]['option_id']}
                svc=ValidatingSemanticService(CallbackLLMProvider(policy));db=Path(d)/'life';r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    w=blank_world();w['sites']['workshop'].update(stock=10,material_use_grants=['maker','other'],ordinary_surfaces=['bench','shelf'],ordinary_surface_limits={'bench':1},ordinary_product_forms={'shared':product('shared','workshop',True),'reserved':product('reserved','workshop',False)})
                    people=[adult(a,a,'workshop') for a in ('maker','other')]
                    for a,f in zip(people,('shared','reserved')):a['projects']=[{'id':a['id'],'object':'own making','means':['MAKE_OBJECT'],'material_product_form_ref':f,'status':'active','priority':.6}]
                    r.ledger.initialize(w,people)
                    before=r.ledger.world()[1];self.assertEqual(r.step('maker')['status'],'PERFORMED');w=r.ledger.world()[1]
                    ref=next(iter(set(w['material_objects'])-set(before['material_objects'])));stage['ref']=ref;obj=w['material_objects'][ref]
                    self.assertEqual((obj['maker'],obj['owner'],w['sites']['workshop']['stock']),('maker','workshop_steward',8))
                    self.assertEqual(obj['ordinary_handling']['handling_policy'],OPEN_EXPLORATION_POLICY)
                    self.assertEqual(r.step('other')['status'],'BLOCKED');w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['stock'],8)
                    if clear:
                        stage['kind']='place';self.assertEqual(r.step('other')['status'],'PERFORMED');w=r.ledger.world()[1]
                        self.assertEqual(ordinary_object_state(w,w['material_objects'][ref])['surface'],'shelf');self.assertEqual(w['material_objects'][ref]['owner'],'workshop_steward')
                        bad=deepcopy(w);bad['public_history']=[q for q in bad['public_history'] if q.get('ordinary_object_act_ref')!=w['material_objects'][ref]['ordinary_handling_history'][-1]['id']]
                        with self.assertRaises(ValueError):ordinary_object_state(bad,bad['material_objects'][ref])
                    else:r.step('other',requested_action='REST')
                    r.step('other',requested_action='REST');stage['kind']='make';self.assertEqual(r.step('other')['status'],'PERFORMED' if clear else 'BLOCKED')
                    w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['stock'],6 if clear else 8)
                    self.assertTrue(r.verify()['valid']);snap=r.ledger.world(),r.ledger.actors()
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_originary_open_form_and_invalid_state_clause(self):
        f=product('shared','garden',True)
        spec={'policy':POLICY,'source_ref':'fiction:originary-shared','sites':{'garden':{'source_ref':'fiction:garden','historical_premise':'Public bench with possible ordinary product.','opening':{'food':1,'stock':4,'access':'public','ordinary_surfaces':['bench'],'ordinary_product_forms':{'shared':f}}}},'adult_locations':{'maker':'garden'}}
        w=prepare_originary_world('w1',spec,['maker']);self.assertEqual(w['sites']['garden']['ordinary_product_forms']['shared'],f)
        bad=deepcopy(spec);bad['sites']['garden']['opening']['ordinary_product_forms']['shared']['participants']=['maker']
        with self.assertRaises(ValueError):prepare_originary_world('w1',bad,['maker'])
        rule={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'fiction:state','positions':[],'rules':[{'id':'wrong','operation':'PRACTICE','location':'garden','source_ref':'fiction:state','effective_from':0,'effective_until':None,'all_of':[{'kind':'ORDINARY_OBJECT_STATE','object_ref':'missing','face':0}]}]}
        before=deepcopy(w)
        with self.assertRaisesRegex(ValueError,'STRUCTURAL_HISTORY_INVALID_CLAUSE'):admit_authored_structural_history(w,{'maker'},rule)
        self.assertEqual(w,before)

    def test_state_gate_lifecycle_projection_not_phantom_actual_expiry(self):
        from um_sorok_organism.material_afterlife import POLICY as LIFECYCLE_POLICY
        from um_sorok_organism.material_conjunction import temporal_material_gate_boundaries,qualify_aggregate_material_gate
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':None}
            if task=='development':return {'task':task,'candidates':[]}
            q,=[q for q in p['practical_options'] if q['operation']=='MAKE_OBJECT' and q.get('project_id')=='maker']
            return {'task':task,'practical_option_id':q['option_id']}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=svc)
            try:
                w=blank_world();w['sites']['workshop'].update(stock=10,material_use_grants=['maker'],ordinary_surfaces=['bench'],ordinary_product_forms={'shared':product('shared','workshop',True)})
                w['ordinary_product_lifecycle_charters']={'shared':{'id':'finite-shared','source_ref':'fiction:finite-service','policy':LIFECYCLE_POLICY,'service_ticks':3,'recovery_sites':{},'recovered_units':0}}
                a=adult('maker','Maker','workshop');a['projects']=[{'id':'maker','object':'make','means':['MAKE_OBJECT'],'material_product_form_ref':'shared','status':'active'}]
                r.ledger.initialize(w,[a]);before=r.ledger.world()[1];self.assertEqual(r.step('maker')['status'],'PERFORMED');w=r.ledger.world()[1]
                ref=next(iter(set(w['material_objects'])-set(before['material_objects'])));obj=w['material_objects'][ref];due=obj['created_clock']+3
                rule={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'fiction:state','positions':[],'rules':[{'id':'state','operation':'PRACTICE','location':'workshop','source_ref':'fiction:state','effective_from':w['clock'],'effective_until':None,'all_of':[{'kind':'ORDINARY_OBJECT_STATE','object_ref':ref,'surface':'bench'}]}]}
                # Component-level prospective rule on a copy of actual produced state; not a claimed live rule mutation.
                trial=deepcopy(w);admit_authored_structural_history(trial,{'maker'},rule);snap=deepcopy(trial)
                self.assertEqual(evaluate_material_conjunction(trial,'maker','workshop','PRACTICE')['decision'],'PERMITTED_BY_ALL_RULES')
                rows=temporal_material_gate_boundaries(trial,'maker','workshop','PRACTICE',trial['clock'],due+1)
                self.assertEqual([q['at'] for q in rows],[due]);self.assertEqual(trial,snap)
                with self.assertRaisesRegex(ValueError,'HISTORICAL_TIME_SPLIT_AT_STRUCTURAL_GATE'):
                    qualify_aggregate_material_gate(trial,'maker','workshop','PRACTICE',trial['clock'],5)
                self.assertNotIn('ordinary_terminal_record',trial['material_objects'][ref]);r.background(3);w=r.ledger.world()[1]
                self.assertEqual(w['clock'],due);self.assertIn('ordinary_terminal_record',w['material_objects'][ref])
                actual=deepcopy(w);admit_authored_structural_history(actual,{'maker'},rule)
                gate=evaluate_material_conjunction(actual,'maker','workshop','PRACTICE');self.assertEqual(gate['decision'],'BLOCKED');self.assertIn(actual['material_objects'][ref]['ordinary_terminal_record']['id'],gate['readset'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
