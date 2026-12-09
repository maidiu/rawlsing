"""Combined actual actor-owned cultural series and independently settled contextual notice."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,digest
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.ordinary_occasions import drop_in_ref,history,personally_lived_drop_in_participation
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from test_h130_ordinary_cultural_series import repeated

class CulturalContext(unittest.TestCase):
    def test_actual_selected_series_notice_and_unrepresented_window(self):
        choice={};packets={}
        def cb(task,p):
            if task=='actor_attempt':
                aid=p['actor']['id'];packets[aid]=deepcopy(p)
                rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION' and q['operation']==choice.get(aid)]
                if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(cb))
        with TemporaryDirectory() as d:
            db=Path(d)/'life';r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                r.ledger.initialize(repeated(),[adult(a,a.upper()) for a in ('a','b','c')])
                for aid in ('a','b'):
                    choice[aid]='INSPECT';self.assertEqual(r.step(aid)['attempt'],'INSPECT')
                r.background(2);self.assertEqual(r.ledger.world()[1]['clock'],4)
                first,second,third=[drop_in_ref('evening',t) for t in (4,11,18)]
                choice['a']='SING';self.assertEqual(r.step('a')['status'],'PERFORMED')
                choice['b']='WAIT';self.assertEqual(r.step('b')['attempt'],'WAIT')
                r.background(1);r.background(4);self.assertEqual(r.ledger.world()[1]['clock'],11)
                # A real public cultural window can occasion a notice, but
                # qualification is analyst-only and does not make a person attend.
                p={'offer_id':'window-notice','at_world_clock':11,'location':'home','kind':'ordinary_contact','tags':['song'],'description':'A call from the room.', 'required_actor_locations':{}, 'required_context':[{'kind':'ACTIVE_PUBLIC_DROP_IN','program_ref':'evening','activity':'SING'}]}
                before=r.ledger.actors();v=r.offer_contingent_world_notice(p)
                self.assertEqual(v['status'],'ADMITTED_SOURCEFREE_NOTICE_ONLY');self.assertEqual(before,r.ledger.actors())
                event=r.ledger.events()[-1]['envelope']['payload'];receipt=event['contingent_context_receipt_analyst_only']
                self.assertEqual(receipt['proposal_hash'],digest(p));self.assertEqual(receipt['qualified_context_analyst_only'][0]['basis']['active_window_ref'],second)
                self.assertNotIn('contingent_context_receipt_analyst_only',str(r.see('a')))
                self.assertNotIn('qualified_context_analyst_only',str(r.see('a')))
                self.assertEqual(r.offer_contingent_world_notice(p)['status'],'ALREADY_ADMITTED_IN_THIS_WORLD')
                choice['a']='SING';self.assertEqual(r.step('a')['status'],'PERFORMED')
                rows=[q for q in packets['a']['practical_options'] if q.get('world_request',{}).get('material_object_ref')==second]
                self.assertEqual(len(rows),1);self.assertEqual(len(rows[0]['prior_own_lived_occasion_refs']),1)
                self.assertNotIn('contingent_context_receipt_analyst_only',str(packets['a']))
                self.assertNotIn('qualified_context_analyst_only',str(packets['a']))
                r.background(1);r.background(4);self.assertEqual(r.ledger.world()[1]['clock'],18)
                r.background(3)
                w=r.ledger.world()[1];people=r.ledger.actors();acts=history(w)[-1]
                self.assertEqual(set(acts),{first,second});self.assertNotIn(third,acts)
                self.assertEqual([q['window_ref'] for q in personally_lived_drop_in_participation(w,people['a'],'evening')],[first,second]);self.assertEqual(personally_lived_drop_in_participation(w,people['b'],'evening'),[])
                self.assertEqual(personally_lived_drop_in_participation(w,people['c'],'evening'),[])
                self.assertTrue(r.verify()['valid']);snap=(w,people)
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()
