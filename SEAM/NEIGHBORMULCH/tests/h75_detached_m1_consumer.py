"""Positive ordinary public inquiry without private information or preset inquiry ends."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.care_compensation import POLICY,statement_notice_ref
from um_sorok_organism.world import visible_notice_alternatives
from test_h42_m2_dependent_care import fixture,do,offer

class PublicInquiryEntrance(unittest.TestCase):
    def test_optional_public_inspection_and_private_actual_statement(self):
        choice={};seen=[]
        def cb(task,p):
            if task=='actor_attempt':
                rows=[q for q in p['practical_options'] if q.get('grounds_status')=='ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE'];seen.extend(deepcopy(rows))
                if choice.get(p['actor']['id'])=='INSPECT' and rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':return {'task':task,'candidates':[]}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
            try:
                w,p=fixture();program=w['dependent_care_programs']['nursery'];ref=statement_notice_ref(program);program.update(duration=20,care_compensation={'policy':POLICY,'payer':'workshop_steward','per_act':.5,'statement_notice_ref':ref});w['accounts']['workshop_steward']=.31234
                w['public_notices']=[{'id':ref,'location':'workshop','public':True,'origin_rule_ref':program['id'],'public_text':'Own care compensation statements.','public_terms':['care_compensation_inquiry']}]
                for a in p:a['projects']=[]
                r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o);do(r,'neighbor','CARE','nadia');w=r.ledger.world()[1];n=r.ledger.actor('neighbor')[1];e=actor_access(n,w);rows=visible_notice_alternatives(w,n,e)
                self.assertEqual(len(rows),1);self.assertNotIn('compensation statements',str(rows));self.assertNotIn('.31234',str(rows));self.assertIsNone(rows[0]['project_id'])
                bad=deepcopy(w);bad['public_notices']=[];self.assertFalse(visible_notice_alternatives(bad,n,e))
                bad=deepcopy(e);next(c for c in bad.cues if c.get('public_notice_ref')==ref)['id']='fabricated';self.assertFalse(visible_notice_alternatives(w,n,bad))
                self.assertEqual(r.step('neighbor')['attempt'],'WAIT');self.assertFalse(any('own_care_compensation_statement' in c for c in r.ledger.world()[1]['cues']))
                choice['father']='INSPECT';self.assertEqual(r.step('father')['status'],'BLOCKED')
                choice['neighbor']='INSPECT';snap=r.ledger.world()
                with self.assertRaisesRegex(ValueError,'PUBLIC_NOTICE_CANNOT_BE_EXTERNALLY_REBOUND'):r.step('neighbor',object_ref=ref)
                self.assertEqual(r.ledger.world(),snap);self.assertEqual(r.step('neighbor')['status'],'PERFORMED');w=r.ledger.world()[1]
                q=next(c['own_care_compensation_statement'] for c in actor_access(r.ledger.actor('neighbor')[1],w).cues if 'own_care_compensation_statement' in c)
                self.assertEqual((q['due'],q['paid'],q['unfunded']),('0.50000','0.31234','0.18766'));self.assertFalse(any('own_care_compensation_statement' in c for c in actor_access(r.ledger.actor('father')[1],w).cues))
                self.assertTrue(seen);self.assertTrue(all(not a['projects'] for a in r.ledger.actors().values()));self.assertTrue(r.verify()['valid'])
            finally:r.close()
