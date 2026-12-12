"""H206: independently enacted care can release a caregiver's cultural life."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h42_m2_dependent_care import fixture,do,offer,semantic
from tests.test_h155_particular_material_contexts import proposal
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.ordinary_mobility import SUPERVISION_POLICY
from um_sorok_organism.ordinary_occasions import (DROP_IN_POLICY,OPEN_ROSTER_POLICY,
    occasion_terms,drop_in_ref,history,departable_to_free_drop_in,
    actual_care_mediated_drop_in,personally_lived_care_mediated_drop_in)
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice

class CareReleasesCulturalLife(unittest.TestCase):
    def test_actual_care_not_merely_grant_releases_an_independent_cultural_occasion(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'life';r=ConstitutiveRuntime(str(db),semantic=semantic({}))
            try:
                w,people=fixture()
                w['dependent_mobility_authorities']['nadia'].update(
                    caregivers=['mother'],supervised_departure={'policy':SUPERVISION_POLICY,'max_care_age_beats':2})
                w['dependent_care_programs']['nursery']['duration']=20
                p={'id':'free-evening','policy':DROP_IN_POLICY,'source_ref':'ordinary free singing',
                   'site':'home','activity':'SING','participants':[],'places':2,'start':1,'end':20,
                   'eligibility_policy':OPEN_ROSTER_POLICY,'public_notice_ref':'free-evening-notice'}
                w['ordinary_occasion_charters']={p['id']:p}
                w['public_notices'].append({'id':p['public_notice_ref'],'location':'home','public':True,
                    'effective_from':0,'effective_until':20,'public_text':'An ordinary free singing window.',
                    'ordinary_occasion_terms':occasion_terms(p)})
                r.ledger.initialize(w,people)
                self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED')
                q={'kind':'ACTOR_DEPARTABLE_TO_FREE_DROP_IN','actor_ref':'mother',
                    'destination_ref':'home','program_ref':'free-evening','activity':'SING'}
                good='ELIGIBLE_SOURCEFREE_NOTICE_ONLY';bad='INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED'
                def verdict(q=q):
                    w=r.ledger.world()[1]
                    return qualify_contingent_world_notice(w,r.ledger.actors(),proposal(w,'workshop',[q]))
                self.assertEqual(verdict()['status'],bad)
                x,ref=offer(r);self.assertEqual(x['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',ref)['status'],'PERFORMED')
                self.assertEqual(verdict()['status'],bad)
                w=r.ledger.world()[1];snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                self.assertEqual(r.offer_contingent_world_notice(proposal(w,'workshop',[q]))['status'],bad)
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                self.assertEqual(do(r,'neighbor','CARE','nadia')['status'],'PERFORMED')
                self.assertEqual(verdict()['status'],good)
                r.background(2)
                self.assertEqual(verdict()['status'],bad)
                self.assertEqual(do(r,'neighbor','CARE','nadia')['status'],'PERFORMED')
                w=r.ledger.world()[1];v=verdict();self.assertEqual(v['status'],good)
                basis=v['qualified_context_analyst_only'][0]['basis']
                self.assertEqual(basis['route_ref'],'workshop-home')
                self.assertEqual(basis['actual_departure_care_release'][0]['remaining_caregiver'],'neighbor')
                self.assertEqual(basis['actual_departure_care_release'][0]['care_ref'],w['social_reproductive_labor'][-1]['id'])
                self.assertTrue(basis['not_arrival_or_future_body_or_destination_actor_gate_or_actual_attendance'])
                self.assertEqual(verdict({**q,'destination_ref':'hall'})['status'],bad)
                weak=deepcopy(r.ledger.actors());weak['mother']['body']['rest']=0.
                self.assertIsNone(departable_to_free_drop_in(w,weak,'workshop','mother','home','free-evening','SING'))
                # Qualification does not force movement. Exercise the existing
                # world owner, then requalify actual destination participation.
                self.assertEqual(do(r,'mother','MOVE',obj='home')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(w['ordinary_mobility_history'][-1]['care_release'],basis['actual_departure_care_release'])
                self.assertEqual(do(r,'mother','SING',obj=drop_in_ref('free-evening'))['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(w['positions']['nadia'],'workshop')
                self.assertEqual(w['positions']['neighbor'],'workshop')
                self.assertEqual(set(history(w)[4][drop_in_ref('free-evening')]),{'mother'})
                self.assertEqual(verdict()['status'],bad)
                # H211/212: the exact causal release survives as worldly
                # history; own singing receipt is separate from knowledge
                # of why the departure was materially allowed.
                window=drop_in_ref('free-evening')
                actual=actual_care_mediated_drop_in(w,'mother','free-evening',window,4)
                crossing=w['ordinary_mobility_history'][-1]
                self.assertEqual(actual['crossing_ref'],crossing['id'])
                self.assertEqual(actual['actual_departure_care_release'],basis['actual_departure_care_release'])
                self.assertIsNone(actual_care_mediated_drop_in(w,'neighbor','free-evening',window,4))
                own=personally_lived_care_mediated_drop_in(w,r.ledger.actor('mother')[1],'free-evening',window,4)
                self.assertEqual(own['material_relation_analyst_only'],actual)
                self.assertTrue(own['not_personally_received_care_or_formed_meaning'])
                bare=deepcopy(r.ledger.actor('mother')[1]);bare['evidence_paths']=[]
                self.assertIsNone(personally_lived_care_mediated_drop_in(w,bare,'free-evening',window,4))
                q2={'kind':'RECENT_CARE_MEDIATED_DROP_IN','actor_ref':'mother','program_ref':'free-evening',
                    'window_ref':window,'crossing_ref':crossing['id'],'max_age':2,'max_crossing_gap':4}
                p2=proposal(w,'home',[q2])
                self.assertEqual(qualify_contingent_world_notice(w,r.ledger.actors(),p2)['qualified_context_analyst_only'][0]['basis'],actual)
                self.assertEqual(qualify_contingent_world_notice(w,r.ledger.actors(),proposal(w,'home',[{**q2,'crossing_ref':'wrong'}]))['status'],bad)
                bad_world=deepcopy(w);bad_world['social_reproductive_labor']=[]
                with self.assertRaises(ValueError):actual_care_mediated_drop_in(bad_world,'mother','free-evening',window,4)
                before=r.ledger.actors()
                self.assertEqual(r.offer_contingent_world_notice(p2)['status'],'ADMITTED_SOURCEFREE_NOTICE_ONLY')
                self.assertEqual(r.ledger.actors(),before)
                self.assertNotIn('actual_departure_care_release',r.ledger.world()[1]['cues'][-1])
                r.background(2)
                w=r.ledger.world()[1]
                self.assertEqual(actual_care_mediated_drop_in(w,'mother','free-evening',window,4),actual)
                self.assertEqual(qualify_contingent_world_notice(w,r.ledger.actors(),proposal(w,'home',[q2]))['status'],bad)
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=semantic({}))
            try:
                self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
