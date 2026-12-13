"""Existing conditional/indexed inference machinery consumes actual recursive life.
Mock transports are not live models; native admission remains the only owner.
"""
from copy import deepcopy
from dataclasses import replace
from unittest.mock import patch
import os, unittest
from tests import test_ag104r_recursive_aggregate_lineage as lineage
from um_sorok_organism import runtime as runtime_module
from um_sorok_organism.inference_handoffs import expand_development_decisions, development_offer_contract
from um_sorok_organism.live_psychological_llm import ExplicitJSONLLMProvider,expand_actor_wire_request
from um_sorok_organism.inference_lab import WorkloadCapture, ExactTapeProvider
from um_sorok_organism.inference_lab_admission import AdmissionCapture,verify_admissions
from um_sorok_organism.semantics import CallbackLLMProvider
from um_sorok_organism.types import digest
from modern_generation_port_r28 import ConditionalPolicy,policy_check,RecursionRefusal
from test_inference_handoffs_r1 import SONNET,DEEP,opts,body,system,reply

class OrdinaryHistoricalWire(unittest.TestCase):
    def test_actual_owner_conditional_indexed_and_capture_replay(self):
        # Lab metadata binds the declared exact base; detached projection and
        # changed source blobs are independently manifested in the bank.
        head='1888385fc1ef204ff3c0bc0800bcb75f23526b7b'
        baseline=lineage.RecursiveAggregateLineage().run_lineage()
        states=[]
        for profile in (SONNET,DEEP):
            cap=WorkloadCapture(source_head=head,fixture='AG104R_C75_RECURSIVE_SELECTED_DEVELOPMENT',sourcefree_fixture_attested=True)
            observer=AdmissionCapture(cap);admit=runtime_module.admit;pending=[False];count={};selected=[]
            def observe(*args,**kw):
                if pending[0]:
                    pending[0]=False
                    return observer.invoke(admit,*args,**kw)
                return admit(*args,**kw)
            def dispatch(task,p,expected):
                if task!='development' or len(expected.get('candidates',[]))!=1:return expected
                c=expected['candidates'][0];op=c.get('kind')
                if op=='NOTICE_POSSIBLE_END' and c.get('ordinary_course_end_basis'):
                    field='historically_possible_ordinary_course_ends';kind='ORDINARY_COURSE_END';row=c['ordinary_course_end_basis'];augment={'possible_object':c['possible_object']}
                elif op=='TAKE_UP_POSSIBLE_END' and c.get('ordinary_course_takeup_basis'):
                    field='historically_possible_ordinary_course_takeups';kind='ORDINARY_COURSE_TAKEUP';row=c;augment={}
                elif op=='ADD_FORM' and c.get('formation_basis',{}).get('aggregate_practice_basis_ref'):
                    field='historically_possible_aggregate_practice_formations';kind='AGGREGATE_PRACTICE_FORMATION';row=next(q for q in p[field] if q['id']==c['formation_basis']['aggregate_practice_basis_ref']);augment={'form':{k:c['form'][k] for k in ('id','kind','content','access')},'recruitment_mode':c['formation_basis']['aggregate_recruitment_mode']}
                else:return expected
                count[kind]=count.get(kind,0)+1
                match={'id':row['id']} if 'id' in row else {'ordinary_course_takeup_basis':{'id':row['ordinary_course_takeup_basis']['id']}}
                rule={'offer':field,'construct':kind,'match':match,'augment':augment}
                policy={'formation':{'base':'NONE','rules':[rule]}};policy_check(policy)
                compile=lambda q:ConditionalPolicy({p['actor']['id']:policy}).propose('development',q)
                self.assertEqual(compile(p),expected)
                # Conditional selection must withhold rather than invent
                # current source or resolve duplicate matching offers by order.
                for mode in ('missing','duplicate','foreign','wrong_sign','wrong_clock'):
                    q=deepcopy(p)
                    if mode=='missing':q[field]=[]
                    elif mode=='duplicate':q[field].append(deepcopy(row))
                    elif mode=='foreign':q['experience']['actor']='foreign'
                    elif mode=='wrong_sign':q['experience']['perceived_cues']=[]
                    else:
                        if kind!='ORDINARY_COURSE_END':continue
                        q['experience']['clock']+=1
                    self.assertEqual(compile(q)['candidates'],[],mode)
                bad=deepcopy(policy);bad['formation']['rules'][0]['augment']['source_ref']='invented'
                with self.assertRaises(RecursionRefusal):policy_check(bad)
                index=p[field].index(row);decision={'task':'development','decisions':[{'offer':field,'index':index,'construct':kind,'augment':augment}]}
                self.assertIn(kind,development_offer_contract(p)[field]);self.assertEqual(expand_development_decisions(p,decision),expected)
                def transport(w):
                    self.assertEqual(expand_actor_wire_request(body(w)),{'task':'development','actor_source_packet':p})
                    self.assertIn(kind,system(w));return reply(profile,decision)
                provider=ExplicitJSONLLMProvider(**opts(replace(profile,development_scaffold=True)),transport=transport,compact_exact_packet=True,compact_structured_packet=True)
                actual=cap.invoke(provider,task,p)
                self.assertEqual(actual,expected);self.assertEqual(provider.usage_snapshot()['total'],1)
                self.assertEqual(provider.usage_snapshot()['receipts'][-1]['transport'],'MOCK')
                pending[0]=True;selected.append(kind);return actual
            with patch.object(runtime_module,'admit',side_effect=observe):
                state=lineage.RecursiveAggregateLineage().run_lineage(dispatch)
            self.assertFalse(pending[0]);self.assertEqual(count,{'ORDINARY_COURSE_END':2,'ORDINARY_COURSE_TAKEUP':2,'AGGREGATE_PRACTICE_FORMATION':1})
            self.assertEqual(state,baseline)
            doc=cap.document(owner_state_sha256=digest(state));witness=observer.document(doc,state)
            self.assertEqual(len(verify_admissions(doc,witness)),5)
            # Replay only the five explicitly captured development decisions;
            # all other fixture choices remain exact native callback decisions.
            tape=ExactTapeProvider(doc,source_head=head,original_grade='SOURCEFREE_SELECTED_DEVELOPMENT')
            def replay(task,p,expected):
                c=(expected.get('candidates') or [{}])[0]
                if task=='development' and (c.get('ordinary_course_end_basis') or c.get('ordinary_course_takeup_basis') or c.get('formation_basis',{}).get('aggregate_practice_basis_ref')):
                    actual=tape.propose(task,p);self.assertEqual(actual,expected);return actual
                return expected
            self.assertEqual(lineage.RecursiveAggregateLineage().run_lineage(replay),state);tape.finish();states.append(state)
            # A locally resealed witness that drops the actual takeup issuer
            # must not acquire admission authority.
            bad=deepcopy(witness);target=next(q for q in bad['payload']['rows'] if q['issued_psychological_evidence']['issued_ordinary_course_takeups'])
            target['issued_psychological_evidence']['issued_ordinary_course_takeups']=[];bad['sha256']=digest(bad['payload'])
            with self.assertRaisesRegex(ValueError,'LAB_ADMISSION_ISSUER_MISMATCH'):verify_admissions(doc,bad)
        self.assertEqual(states[0],states[1])
