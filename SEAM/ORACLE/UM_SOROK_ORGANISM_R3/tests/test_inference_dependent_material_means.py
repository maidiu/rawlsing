"""Actual dependent support is particular care history, not a shared psyche."""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.bodily_vulnerability import REPLENISH_POLICY,support_access
from um_sorok_organism.constitution import actor_access
from test_h42_m2_dependent_care import fixture,do,offer
from modern_generation_port_r28 import current_bodily_support_options,ConditionalPolicy,policy_check
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection,expand_live_principal_selection

class DependentSupportContinuation(unittest.TestCase):
    def test_receipted_care_current_material_means(self):
        seen=[];policies={}
        def cb(task,p):
            if task=='actor_attempt':
                aid=p['actor']['id'];rows=[q for q in p['practical_options'] if q.get('operation')=='USE_BODILY_SUPPORT']
                good=current_bodily_support_options(p,aid,rows)
                for q in good:
                    if q['world_request']['addressed_party_ref']!='nadia':continue
                    seen.append((aid,q['own_care_source_ref']))
                    selection={'roster':'practical_options','index':p['practical_options'].index(q)}
                    want={'task':task,'practical_option_id':q['option_id']}
                    self.assertEqual(expand_actor_attempt_selection(p,{'task':task,'selection':selection}),want)
                    response={'principal_selection':{'selection':selection},'principal_policy':{'formation':{'base':'NONE','rules':[]}}}
                    compiled=expand_live_principal_selection({'principal':aid,'principal_packet':p,'peer_tips':{}},response)['policies']
                    self.assertEqual(compiled[aid]['actions'][0]['option_match']['own_care_source_ref'],q['own_care_source_ref'])
                    self.assertEqual(ConditionalPolicy(compiled).propose(task,p),want)
                    policies[aid]=compiled
                    bad=deepcopy(q);bad['own_care_source_ref']='invented';self.assertEqual(current_bodily_support_options(p,aid,[bad]),[])
                    bad=deepcopy(q);bad['world_request']['addressed_party_ref']='other';self.assertEqual(current_bodily_support_options(p,aid,[bad]),[])
                    bad=deepcopy(compiled[aid]);bad['actions'][0]['option_match']['own_care_source_ref']='invented'
                    self.assertNotEqual(ConditionalPolicy({aid:bad}).propose(task,p).get('practical_option_id'),q['option_id'])
                    return want
                if aid in policies:
                    old=ConditionalPolicy(policies[aid]).propose(task,p)
                    self.assertNotIn(old.get('practical_option_id'),[q['option_id'] for q in rows if q['world_request']['addressed_party_ref']=='nadia'])
                return {'task':task,'action':'WAIT'}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':return {'task':task,'candidates':[]}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'w')
            def open_rt():return ConstitutiveRuntime(db,semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
            r=open_rt()
            try:
                w,p=fixture();s=w['sites']['workshop'];s['recovery_stock']=2.
                s['bodily_support']={'id':'warm-recovery','source_ref':'authored-material-support','policy':REPLENISH_POLICY,'controller':'workshop_steward','opening_stock':2.,'unit_price':.25,'illness_relief_per_use':0.,'replenishment':{'rest':.4,'comfort':.4},'dependent_support':True,'publicly_present':True}
                w['accounts']['neighbor']=1.;w['accounts']['mother']=1.;child=next(x for x in p if x['id']=='nadia');child['body'].update(rest=.1,comfort=.1)
                for a in p:a['projects']=[]
                r.ledger.initialize(w,p);self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED')
                def rows(actor):
                    w=r.ledger.world()[1];a=r.ledger.actor(actor)[1];return [q for q in actor_access(a,w).cues if q.get('kind')=='bodily_dependent_support_present']
                self.assertEqual(rows('neighbor'),[]);self.assertEqual(len(rows('mother')),1)
                _,o=offer(r);self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'PERFORMED')
                w=r.ledger.world()[1];n=r.ledger.actor('neighbor')[1];q=rows('neighbor')[0]
                self.assertEqual(q['support_recipient_ref'],'nadia');self.assertNotIn('body',q);self.assertNotIn('delegation_ref',q);self.assertNotIn('care_authority_digest',q)
                bad=deepcopy(n);bad['participation_history']=[];self.assertFalse(any(q['kind']=='bodily_dependent_support_present' for q in support_access(w,bad,'workshop',actor_access(n,w).cues)))
                snap=(w,r.ledger.actors());prefix=r.ledger.events()
            finally:r.close()
            r=open_rt()
            try:
                self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                before=r.ledger.actor('nadia')[1]['body']['rest'];x=r.step('neighbor');self.assertEqual((x['attempt'],x['status']),('USE_BODILY_SUPPORT','PERFORMED'))
                w=r.ledger.world()[1];receipt=w['bodily_material_history'][-1];self.assertEqual(receipt['recipient'],'nadia');self.assertGreater(r.ledger.actor('nadia')[1]['body']['rest'],before)
                self.assertEqual(do(r,'neighbor','END_DEPENDENT_CARE',obj=receipt['delegation_ref'])['status'],'PERFORMED');self.assertEqual(rows('neighbor'),[])
                self.assertEqual(r.step('neighbor')['attempt'],'WAIT');self.assertEqual(r.step('mother')['attempt'],'USE_BODILY_SUPPORT')
                w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['recovery_stock'],0.);self.assertFalse(any(x['actor']=='nadia' and x['action']=='USE_BODILY_SUPPORT' for x in w['public_history']));self.assertTrue(all(not a['projects'] for a in r.ledger.actors().values()));self.assertTrue(r.verify()['valid'])
                self.assertEqual(r.ledger.events()[:len(prefix)],prefix);self.assertEqual([a for a,_ in seen],['neighbor','mother'])
                print('DEPENDENT_SUPPORT',{'present_before_grant':False,'after_grant':True,'actual_caregivers':[a for a,_ in seen],'after_ending':False,'finite_stock_remaining':0,'child_purchase':False},flush=True)
            finally:r.close()
if __name__=='__main__':unittest.main(verbosity=2)
