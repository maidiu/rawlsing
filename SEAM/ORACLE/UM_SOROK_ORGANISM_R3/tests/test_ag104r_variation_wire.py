"""Actual personal variation, opposed investment and derived source cuts."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h162_material_play import play_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref,preproject_occasion_alternatives
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.material_investments import material_investment_standing

class VariationStanding(unittest.TestCase):
    def run_arm(self,dispatch=None,accept=True):
        for accept in (accept,):
            with self.subTest(accept=accept), TemporaryDirectory() as d:
                stage={'read':True,'invest':False,'play':False};selected=[]
                def cb(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='actor_attempt':
                        op='INSPECT' if stage['read'] else 'TURN_OBJECT'
                        rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION' and q['operation']==op]
                        if p['actor']['id']=='a' and rows and (stage['read'] or stage['play']):
                            selected.append(rows[0]);return {'task':task,'practical_option_id':rows[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task=='development':
                        if p['actor']['id']!='a' or not stage['invest'] or not accept:return {'task':task,'candidates':[]}
                        rows=[q for q in p['historically_possible_material_meanings'] if q['material_object_ref']=='tile']
                        course=rows[0]['own_received_material_variation_course'] if rows else []
                        result={'task':task,'candidates':[{'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':'tile','orientation':v,'material_variation_basis':[q['encounter_ref'] for q in course]} for v in ('SUSTAIN','WITHHOLD')] if len(course)>=2 else []}
                        return dispatch(task,p,result) if result['candidates'] and dispatch else result
                    raise AssertionError(task)
                db=str(Path(d)/'life');svc=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(play_world(),[adult('a','A'),adult('b','B'),adult('c','C','workshop')]);r.step('a');stage['read']=False
                    r.background(3);ref=drop_in_ref('evening',4)
                    r.step('a',requested_action='TURN_OBJECT',object_ref=ref)
                    stage['invest']=True;r.step('b',requested_action='TURN_OBJECT',object_ref=ref);stage['invest']=False
                    while r.ledger.world()[1]['clock']<12:r.background(min(4,12-r.ledger.world()[1]['clock']))
                    w=r.ledger.world()[1];a=r.ledger.actor('a')[1]
                    def options(x):return preproject_occasion_alternatives(w,x,actor_access(x,w),'TURN_OBJECT')
                    def invested(x):return [q for q in options(x) if q.get('source_investment_refs')]
                    self.assertTrue(options(a));self.assertEqual(bool(invested(a)),accept)
                    if accept:
                        earlier=a['material_investments'][0]['material_variation_basis'][0]
                        for cut in ('encounter','path','cue','modality','surface','source_actor','duplicate'):
                            with self.subTest(cut=cut):
                                x=deepcopy(a);q=next(v for v in x['object_encounters'] if v['id']==earlier['encounter_ref']);path=next(v for v in x['evidence_paths'] if v['event']==earlier['event_ref'])
                                if cut=='encounter':x['object_encounters'].remove(q)
                                if cut=='path':x['evidence_paths'].remove(path)
                                if cut=='cue':path['received_cue_refs'].remove(q['perceived_cue_ref'])
                                if cut=='modality':path.pop('received_sensory_modalities_analytic_only')
                                if cut=='surface':q['received_material_variation']['surface']['hue']='green'
                                if cut=='source_actor':q['received_material_variation']['source_actor_as_received']='c'
                                if cut=='duplicate':x['object_encounters'].append(deepcopy(q))
                                snap=deepcopy(x);self.assertTrue(options(x));self.assertFalse(invested(x));self.assertEqual(x,snap)
                                self.assertFalse(any(material_investment_standing(x,v) for v in x['material_investments']))
                    snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                    stage['play']=True;self.assertEqual(r.step('a')['status'],'PERFORMED')
                    self.assertEqual(bool(selected[-1].get('source_investment_refs')),accept)
                    self.assertTrue(r.verify()['valid'])
                    return {'world':r.ledger.world()[1],'actors':r.ledger.actors(),'events':r.ledger.events()}
                finally:r.close()

    def test_native_and_profiled_variation_history(self):
        from dataclasses import replace
        from unittest.mock import patch
        from um_sorok_organism import runtime as runtime_module
        from um_sorok_organism.inference_handoffs import expand_development_decisions,development_offer_contract
        from um_sorok_organism.live_psychological_llm import ExplicitJSONLLMProvider,expand_actor_wire_request
        from um_sorok_organism.inference_lab import WorkloadCapture,ExactTapeProvider
        from um_sorok_organism.inference_lab_admission import AdmissionCapture,verify_admissions
        from um_sorok_organism.types import digest
        from modern_generation_port_r28 import ConditionalPolicy,policy_check,RecursionRefusal
        from test_inference_handoffs_r1 import SONNET,DEEP,opts,body,system,reply
        head='1bc9d1fec0a72a7ee789edd8bc123d54c75a358c'
        field='historically_possible_material_meanings';kind='ORDINARY_OBJECT_INVESTMENT'
        baseline=self.run_arm();self.assertEqual(len(baseline['actors']['a']['material_investments']),2)
        self.assertFalse(self.run_arm(accept=False)['actors']['a']['material_investments'])
        for profile in (SONNET,DEEP):
            cap=WorkloadCapture(source_head=head,fixture='AG104R_C81_VARIATION_WIRE',sourcefree_fixture_attested=True)
            observer=AdmissionCapture(cap);admit=runtime_module.admit;pending=[False]
            def observe(*args,**kw):
                if pending[0]:pending[0]=False;return observer.invoke(admit,*args,**kw)
                return admit(*args,**kw)
            def dispatch(task,p,expected):
                index=next(i for i,q in enumerate(p[field]) if q['material_object_ref']=='tile')
                aug=[{'orientation':v,'received_variation':True} for v in ('SUSTAIN','WITHHOLD')]
                policy={'formation':{'base':'NONE','rules':[{'offer':field,'construct':kind,'match':{'material_object_ref':'tile'},'augment':a} for a in aug]}}
                policy_check(policy);compile=lambda x:ConditionalPolicy({p['actor']['id']:policy}).propose(task,x)
                self.assertEqual(compile(p),expected)
                for cut in ('missing','duplicate','foreign','cue','same_surface','duplicate_ref','wrong_event','wrong_source'):
                    q=deepcopy(p);r=q[field][index];course=r['own_received_material_variation_course']
                    if cut=='missing':q[field]=[]
                    elif cut=='duplicate':q[field].append(deepcopy(r))
                    elif cut=='foreign':q['experience']['actor']='foreign'
                    elif cut=='cue':q['experience']['perceived_cues']=[]
                    elif cut=='same_surface':course[0]['received_material_variation']['surface']=deepcopy(course[-1]['received_material_variation']['surface'])
                    elif cut=='duplicate_ref':course[0]['encounter_ref']=course[-1]['encounter_ref']
                    elif cut=='wrong_event':course[-1]['event_ref']='wrong'
                    else:course[-1]['received_material_variation']['source_actor_as_received']='foreign'
                    self.assertEqual(compile(q)['candidates'],[],cut)
                decision={'task':'development','decisions':[{'offer':field,'index':index,'construct':kind,'augment':a} for a in aug]}
                self.assertIn(kind,development_offer_contract(p)[field]);self.assertEqual(expand_development_decisions(p,decision),expected)
                bad=deepcopy(decision);bad['decisions'][0]['augment']['material_variation_basis']=['invented']
                with self.assertRaises((ValueError,RecursionRefusal)):expand_development_decisions(p,bad)
                def transport(w):
                    self.assertEqual(expand_actor_wire_request(body(w)),{'task':task,'actor_source_packet':p});self.assertIn('received_variation',system(w));return reply(profile,decision)
                provider=ExplicitJSONLLMProvider(**opts(replace(profile,development_scaffold=True)),transport=transport,compact_exact_packet=True,compact_structured_packet=True)
                actual=cap.invoke(provider,task,p);self.assertEqual(actual,expected);pending[0]=True;return actual
            with patch.object(runtime_module,'admit',side_effect=observe):state=self.run_arm(dispatch)
            self.assertFalse(pending[0]);self.assertEqual(state,baseline)
            doc=cap.document(owner_state_sha256=digest(state));wit=observer.document(doc,state)
            self.assertEqual(len(verify_admissions(doc,wit)),1)
            tape=ExactTapeProvider(doc,source_head=head,original_grade='SOURCEFREE_SELECTED_DEVELOPMENT')
            self.assertEqual(self.run_arm(lambda t,p,x:tape.propose(t,p)),state);tape.finish()
