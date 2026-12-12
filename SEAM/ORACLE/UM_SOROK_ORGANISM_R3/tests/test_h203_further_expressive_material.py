"""H203: real production makes a new expressive support possible.

This is one joined material course; a new support is not a prewritten
personal end. Existing making, ownership, marks, body and notice owners.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h169_material_mark_course import mark_world
from tests.test_h130_ordinary_cultural_series import model
from tests.test_h155_particular_material_contexts import proposal
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref,history
from um_sorok_organism.material_objects import (PRODUCT_FORM_POLICY,ordinary_erased_mark_origin,
    ordinary_object_state,feasible_actor_marking)
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice

class FurtherExpressiveMaterial(unittest.TestCase):
    def test_independent_production_enables_different_support_without_forced_end(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(model))
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                w=mark_world();old=w['material_objects']['tile']['ordinary_handling']
                w['sites']['home']['ordinary_product_forms']={'new-support':{
                    'id':'new-support','source_ref':'actual worked expressive support',
                    'policy':PRODUCT_FORM_POLICY,'controller':'b','surface':'table',
                    'faces':deepcopy(old['faces']),'participants':['a','b'],
                    'destinations':['home'],'marking':{'markers':['a'],'erasers':['b'],
                        'forms':['line'],'capacity':1,'budget':1}}}
                r.ledger.initialize(w,[adult('a','A'),adult('b','B'),adult('c','C','workshop')])
                r.background(4)
                self.assertEqual(r.step('a',requested_action='MARK_OBJECT',object_ref=drop_in_ref('evening',4))['status'],'PERFORMED')
                r.background(2)
                self.assertEqual(r.step('b',requested_action='ERASE_OBJECT_MARK',object_ref=drop_in_ref('erase'))['status'],'PERFORMED')
                w=r.ledger.world()[1];old_act=history(w)[4][drop_in_ref('erase')]['b']['ordinary_object_act_ref']
                ancestry=ordinary_erased_mark_origin(w,'tile',old_act)
                self.assertEqual(ancestry['origin_participant'],'a')
                self.assertIsNone(feasible_actor_marking(w,r.ledger.actors(),'home','a','tile','circle'))
                self.assertIsNone(feasible_actor_marking(w,r.ledger.actors(),'home','a','new-support','line'))
                stock=w['sites']['home']['stock']
                # No new support exists merely because a form can be made.
                before=deepcopy(r.ledger.actor('a')[1])
                self.assertEqual(r.step('b',requested_action='MAKE_OBJECT',object_ref='new-support')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['sites']['home']['stock'],stock-2)
                new,=[obj for obj in w['material_objects'].values() if obj.get('ordinary_product_origin',{}).get('form_ref')=='new-support']
                ref=new['id'];self.assertNotEqual(ref,'tile');self.assertEqual(new['owner'],'b')
                # A may actually use this support, but B's ownership is not A's.
                q={'kind':'ACTOR_FEASIBLE_MARKING','actor_ref':'a','object_ref':ref,'form':'line'}
                earlier={'kind':'RECENT_INDEPENDENT_MARK_ERASURE','object_ref':'tile','origin_actor_ref':'a',
                    'other_actor_ref':'b','origin_act_ref':ancestry['origin_act_ref'],'erasure_act_ref':old_act,'max_age':8}
                def verdict(rows):
                    w=r.ledger.world()[1]
                    return qualify_contingent_world_notice(w,r.ledger.actors(),proposal(w,'home',rows))
                good='ELIGIBLE_SOURCEFREE_NOTICE_ONLY';bad='INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED'
                v=verdict([earlier,q]);self.assertEqual(v['status'],good)
                b=v['qualified_context_analyst_only'][1]['basis']
                self.assertEqual(b['actual_product_origin_ref'],new['ordinary_product_origin']['id'])
                self.assertEqual(b['remaining_mark_budget'],1)
                self.assertTrue(b['not_allocated_or_selected_or_performed'])
                self.assertEqual(verdict([earlier,{**q,'actor_ref':'b'}])['status'],bad)
                self.assertEqual(verdict([earlier,{**q,'object_ref':'tile'}])['status'],bad)
                self.assertEqual(verdict([earlier,{**q,'form':'circle'}])['status'],bad)
                self.assertFalse(r.ledger.actor('a')[1]['projects'])
                self.assertEqual(r.ledger.actor('a')[1]['projects'],before['projects'])
                weak=deepcopy(r.ledger.actors());weak['a']['body']['rest']=0.
                self.assertIsNone(feasible_actor_marking(w,weak,'home','a',ref,'line'))
                self.assertEqual(r.offer_contingent_world_notice(proposal(w,'home',[earlier,q]))['status'],'ADMITTED_SOURCEFREE_NOTICE_ONLY')
                self.assertEqual(ordinary_object_state(r.ledger.world()[1],r.ledger.world()[1]['material_objects'][ref])['marks'][0],[])
                # Controlled external operation, not a claim of self-generated end.
                self.assertEqual(r.step('a',requested_action='MARK_OBJECT',object_ref=ref,target='line')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(ordinary_object_state(w,w['material_objects'][ref])['marks'][0],['line'])
                self.assertEqual(w['material_objects'][ref]['owner'],'b')
                self.assertEqual(verdict([earlier,q])['status'],bad)
                self.assertEqual(ordinary_erased_mark_origin(w,'tile',old_act),ancestry)
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
