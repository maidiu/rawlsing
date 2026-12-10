"""H161: independently authored human material acts change a shared
cultural opportunity. Controlled sourcefree contribution, not a live user."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
import test_h36_m2_ordinary_material_life as owner
from tests.test_h130_ordinary_cultural_series import repeated
from tests.test_h155_particular_material_contexts import proposal
from um_sorok_organism.ordinary_occasions import occasion_terms,drop_in_ref,history
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice

BASE=owner.habitat
def habitat():
    w=BASE();other=repeated()
    w['ordinary_occasion_charters']=deepcopy(other['ordinary_occasion_charters'])
    w['public_notices']=deepcopy(other['public_notices'])
    p=w['ordinary_occasion_charters']['evening']
    p.update(start=8,end=15,series_interval=10,participants=['a','child'])
    p['required_material_context']={'kind':'MATERIAL_OBJECT_CONDITION','object_ref':'tile','minimum_condition':.2}
    w['public_notices'][0]['ordinary_occasion_terms']=occasion_terms(p)
    return w

class HumanMaterialCulturalCourse(unittest.TestCase):
    def test_actual_authored_removal_return_and_own_cultural_act(self):
        with TemporaryDirectory() as d:
            with patch.object(owner,'habitat',habitat):r,n=owner.build(Path(d)/'life')
            try:
                actors=r.ledger.actors()
                self.assertEqual(n.contribute('remove','CARRY_OBJECT',target_object_ref='tile',destination='workshop')['status'],'PERFORMED')
                self.assertEqual(r.ledger.actors(),actors)
                now=r.ledger.world()[1]['clock']
                if now<8:r.background(8-now,[])
                mat={'kind':'AVAILABLE_MATERIAL_DROP_IN','program_ref':'evening','activity':'SING','object_ref':'tile'}
                def p(pred):
                    return proposal(r.ledger.world()[1],'home',pred)
                good='ELIGIBLE_SOURCEFREE_NOTICE_ONLY';bad='INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED'
                def verdict(pred):
                    return qualify_contingent_world_notice(r.ledger.world()[1],r.ledger.actors(),p(pred))
                self.assertEqual(verdict([mat])['status'],bad)
                before=r.ledger.actors()
                result=n.contribute('return','CARRY_OBJECT',target_object_ref='tile',destination='home')
                self.assertEqual(result['status'],'PERFORMED')
                self.assertEqual(r.ledger.actors(),before)
                human={'kind':'RECENT_AUTHORED_MATERIAL_ACT','human_ref':'visitor',
                    'human_event_ref':result['event_ref'],'object_ref':'tile','operation':'CARRY_OBJECT','max_age':2}
                self.assertEqual(verdict([mat,human])['status'],good)
                self.assertEqual(verdict([mat,{**human,'human_event_ref':'fiction'}])['status'],bad)
                self.assertEqual(verdict([mat,{**human,'operation':'TURN_OBJECT'}])['status'],bad)
                w=r.ledger.world()[1];people=r.ledger.actors()
                corrupt=deepcopy(w);corrupt['neighbor_user_events']=[e for e in corrupt['neighbor_user_events'] if e.get('event_ref')!=result['event_ref']]
                with self.assertRaises(ValueError):
                    qualify_contingent_world_notice(corrupt,people,p([mat,human]))
                # An actual authored departure is independent of the object.
                self.assertEqual(n.contribute('leave','LEAVE')['status'],'PERFORMED')
                self.assertEqual(verdict([mat,human])['status'],good)
                before=r.ledger.actors();q=p([mat,human])
                self.assertEqual(r.offer_contingent_world_notice(q)['status'],'ADMITTED_SOURCEFREE_NOTICE_ONLY')
                self.assertEqual(r.ledger.actors(),before)
                cue=r.ledger.world()[1]['cues'][-1]
                self.assertNotIn('human_event_ref',cue)
                self.assertNotIn('material_act_ref',cue)
                self.assertNotIn('qualified_context_analyst_only',cue)
                self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('evening',8))['status'],'PERFORMED')
                self.assertEqual(verdict([human])['status'],bad)
                acts=history(r.ledger.world()[1])[4]
                self.assertEqual(set(acts[drop_in_ref('evening',8)]),{'a'})
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
