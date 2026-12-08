"""C26: source-qualified disposal as an independent actor's particular choice."""
import tempfile,unittest
from copy import deepcopy
from pathlib import Path
from test_h50_m2_material_afterlife import lifecycle_fixture
from test_h43_m2_produced_cultural_life import produced,FORM
from test_h37_m2_food_production_household import semantic
from test_h42_m2_dependent_care import do
from modern_generation_port_r28 import ConditionalPolicy,policy_check
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_afterlife import RECYCLE,terminal_state,next_boundary,settle_boundary
from um_sorok_organism.material_succession import OFFER,ACCEPT
from um_sorok_organism.semantics import ValidatingSemanticService,HeuristicSemanticProvider
from um_sorok_organism.inference_handoffs import expand_live_principal_selection
from um_sorok_organism.types import copy,canonical

def policy(ref):
    return {'actions':[{'action':RECYCLE,'option_match':{
        'grounds_status':'ACTOR_ACCESSIBLE_OBJECT_RECOVERY_COURSE',
        'world_request':{'material_object_ref':ref}}},{'action':'WAIT'}]}

class RecoveryChoiceCourt(unittest.TestCase):
    def test_actual_title_recovery_choice_and_new_product(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=semantic({}))
            try:
                w,people=lifecycle_fixture();r.ledger.initialize(w,people)
                self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED')
                ref=produced(r);p=policy(ref);policy_check(p)
                def select(actor):
                    r.semantic=ValidatingSemanticService(ConditionalPolicy({actor:p}))
                    return r.plan(actor)
                plan=select('father')
                self.assertEqual((plan.action,plan.object_ref,plan.target),(RECYCLE,ref,None))
                self.assertEqual(plan.practical_selection['status'],'ACTOR_POLICY_PRACTICAL_ATTEMPT')
                self.assertTrue(plan.practical_selection['selected_recovery_course']['opportunity_ref'])
                self.assertEqual(select('neighbor').action,'WAIT')
                r.semantic=semantic({})
                self.assertEqual(do(r,'father',OFFER,'neighbor',ref)['status'],'PERFORMED')
                self.assertEqual(select('father').action,'WAIT')
                r.semantic=semantic({})
                self.assertEqual(do(r,'neighbor',ACCEPT,'father',ref)['status'],'PERFORMED')
                self.assertEqual(select('father').action,'WAIT')
                self.assertEqual(select('neighbor').action,RECYCLE)
                before=(deepcopy(r.ledger.world()),deepcopy(r.ledger.actors()),r.verify()['events'])
                with self.assertRaisesRegex(ValueError,'RECOVERY_COURSE_CANNOT_BE_EXTERNALLY_REBOUND'):
                    r.step('neighbor',object_ref=ref)
                self.assertEqual(before,(r.ledger.world(),r.ledger.actors(),r.verify()['events']))
                # Exact current choice via existing indexed ABI, not a
                # research-injected recovery. Capture only the actual packet.
                class Indexed:
                    grade='SOURCEFREE_CONTROLLED_INDEXED_RECOVERY'
                    def __init__(self):self.delegate=HeuristicSemanticProvider()
                    def propose(self,task,packet):
                        if task!='actor_attempt':return self.delegate.propose(task,packet)
                        choices=[i for i,q in enumerate(packet['practical_options'])
                            if q.get('operation')==RECYCLE and q['world_request']['material_object_ref']==ref]
                        if not choices:return {'task':task,'action':'WAIT'}
                        if len(choices)!=1:raise AssertionError('ambiguous recovery')
                        self_packet=copy(packet)
                        if 'private-material-lifecycle' in canonical(self_packet['accessible']):
                            raise AssertionError('private recovery charter leak')
                        result=expand_live_principal_selection(
                            {'principal':'neighbor','principal_packet':packet,'peer_tips':{}},
                            {'principal_selection':{'selection':{'roster':'practical_options','index':choices[0]}},
                             'principal_policy':{'formation':{'base':'NONE','rules':[]}}})
                        return ConditionalPolicy(result['policies']).propose(task,packet)
                r.semantic=ValidatingSemanticService(Indexed())
                self.assertEqual(r.step('neighbor')['status'],'PERFORMED')
                w=r.ledger.world()[1];old=w['material_objects'][ref]
                self.assertEqual(terminal_state(w,old)['operation'],RECYCLE)
                self.assertEqual(terminal_state(w,old)['owner'],'neighbor')
                self.assertEqual(w['sites']['workshop']['stock'],before[0][1]['sites']['workshop']['stock']+1)
                self.assertFalse(old['visible'])
                self.assertEqual(select('neighbor').action,'WAIT')
                r.semantic=semantic({})
                self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED')
                self.assertNotEqual(produced(r),ref)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_legacy_object_namespace_and_lifecycle_claims_remain_distinct(self):
        # NAHAG cross-region: finite product settlement must not break an
        # independently valid NEIGHBOR public-notice collision refusal.
        # Preserve the inherited actual visitor court unchanged.
        w,_=lifecycle_fixture()
        w['material_objects']['collides']={'location':'workshop',
                                         'public_glance':'Object fixture'}
        before=deepcopy(w)
        self.assertIsNone(next_boundary(w,100))
        self.assertEqual(settle_boundary(w),[])
        self.assertEqual(w,before)
        for defect in ('terminal','digest','claim','event'):
            q=deepcopy(w);o=q['material_objects']['collides']
            if defect=='terminal':o['ordinary_terminal_record']={'id':'forged'}
            elif defect=='digest':o['ordinary_lifecycle_digest']='forged'
            elif defect=='claim':q.setdefault('material_claims',[]).append(
                {'kind':'ORDINARY_PRODUCT_RECOVERY','object_ref':'collides'})
            else:q.setdefault('public_history',[]).append(
                {'action':RECYCLE,'object_ref':'collides','status':'PERFORMED'})
            with self.subTest(defect=defect),self.assertRaisesRegex(
                    ValueError,'PRODUCT_LIFECYCLE_SOURCE_MISSING'):
                next_boundary(q,100)
        # A produced lifecycle participant cannot exploit the legacy allowance.
        q=deepcopy(w);q['material_objects']['collides']['ordinary_product_origin']={'form_ref':FORM}
        with self.assertRaisesRegex(ValueError,'PRODUCT_LIFECYCLE_OBJECT_ID_DIVERGENCE'):
            next_boundary(q,100)

    def test_current_option_qualification_and_no_default_disposal(self):
        cue={'id':'opportunity','kind':'actor_object_recovery_opportunity','clock':7,
             'location':'workshop','operation':RECYCLE,'material_object_ref':'object',
             'binding_status':'PRESENT_QUALIFIED_RECOVERY_NOT_ASSENT'}
        row={'actor':'a','as_of_clock':7,'operation':RECYCLE,'option_id':'issued',
             'project_id':None,'grounds_status':'ACTOR_ACCESSIBLE_OBJECT_RECOVERY_COURSE',
             'not_world_outcome':True,'world_request':{'operation':RECYCLE,
             'addressed_party_ref':None,'material_object_ref':'object'},
             'binding_status':cue['binding_status'],'opportunity_ref':cue['id']}
        packet={'actor':{'id':'a'},'requesting_actor':None,
                'accessible':{'world_clock':7,'location':'workshop','cues':[cue]},
                'options':[{'action':RECYCLE,'practical_alternatives':[row]},{'action':'WAIT'}],
                'practical_options':[row]}
        p=policy('object');policy_check(p)
        def lower(q):return ConditionalPolicy({'a':p}).propose('actor_attempt',q)
        self.assertEqual(lower(packet),{'task':'actor_attempt','practical_option_id':'issued'})
        self.assertEqual(HeuristicSemanticProvider().propose('actor_attempt',packet)['action'],'WAIT')
        for defect in ('foreign','stale','missing_cue','wrong_object','duplicate','requesting','target','missing_option'):
            q=copy(packet);r=q['practical_options'][0]
            if defect=='foreign':r['actor']='other'
            if defect=='stale':r['as_of_clock']=6
            if defect=='missing_cue':q['accessible']['cues']=[]
            if defect=='wrong_object':q['accessible']['cues'][0]['material_object_ref']='other'
            if defect=='duplicate':q['practical_options']*=2
            if defect=='requesting':q['requesting_actor']='other'
            if defect=='target':r['world_request']['addressed_party_ref']='other'
            if defect=='missing_option':q['practical_options']=[]
            self.assertEqual(lower(q)['action'],'WAIT',defect)
        with self.assertRaises(ValueError):policy_check({'actions':[{'action':RECYCLE}]})
