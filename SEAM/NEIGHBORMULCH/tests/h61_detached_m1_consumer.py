"""Actual actor-selected material contribution, with no read of the child's psyche."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.bodily_vulnerability import REPLENISH_POLICY,support_access
from um_sorok_organism.constitution import actor_access
from test_h42_m2_dependent_care import fixture,do,offer

class SituatedDependentSupport(unittest.TestCase):
    def test_actual_delegation_and_personally_selected_material_care(self):
        def cb(task,p):
            if task=='actor_attempt':
                for q in p['practical_options']:
                    if q.get('grounds_status')=='ACTOR_LOCAL_PRESENT_BODILY_SUPPORT' and q['world_request']['addressed_party_ref']=='nadia':return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':return {'task':task,'candidates':[]}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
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
                before=r.ledger.actor('nadia')[1]['body']['rest'];x=r.step('neighbor');self.assertEqual((x['attempt'],x['status']),('USE_BODILY_SUPPORT','PERFORMED'))
                w=r.ledger.world()[1];receipt=w['bodily_material_history'][-1];self.assertEqual(receipt['recipient'],'nadia');self.assertGreater(r.ledger.actor('nadia')[1]['body']['rest'],before)
                self.assertEqual(do(r,'neighbor','END_DEPENDENT_CARE',obj=receipt['delegation_ref'])['status'],'PERFORMED');self.assertEqual(rows('neighbor'),[])
                self.assertEqual(r.step('neighbor')['attempt'],'WAIT');self.assertEqual(r.step('mother')['attempt'],'USE_BODILY_SUPPORT')
                w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['recovery_stock'],0.);self.assertFalse(any(x['actor']=='nadia' and x['action']=='USE_BODILY_SUPPORT' for x in w['public_history']));self.assertTrue(all(not a['projects'] for a in r.ledger.actors().values()));self.assertTrue(r.verify()['valid'])
            finally:r.close()
