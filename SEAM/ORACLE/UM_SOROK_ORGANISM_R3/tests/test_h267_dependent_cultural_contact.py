"""H267–269: actual carried arrival opens independent culture, not guaranteed uptake."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h39_m2_dependent_mobility import mobility_world
from test_h37_m2_food_production_household import semantic
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.ordinary_occasions import (DROP_IN_POLICY,OPEN_ROSTER_POLICY,drop_in_ref,occasion_terms,
    feasible_cultural_contact_after_dependent_arrival,actual_cultural_contact_after_dependent_arrival,
    read_lived_cultural_contact_after_dependent_arrival)
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice

class DependentCulturalContact(unittest.TestCase):
    def test_same_other_singing_distinct_child_material_arrival_and_personal_reception(self):
        for mode in ('audible','blocked_sound','route_denied'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                db=str(Path(d)/'life');svc=semantic({});r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    w,people=mobility_world()
                    if mode=='route_denied':w['ordinary_route_network']['edges'][0]['modes']=['ACTOR','HUMAN']
                    sound='blocked' if mode=='blocked_sound' else 'audible'
                    w['sites']['workshop']['ordinary_environment']={'source_ref':'independent workshop acoustics',
                        'origin_clock':0,'phases':[{'ticks':20,'light':'lit','sound_path':sound},
                           {'ticks':20,'light':'dark','sound_path':'audible' if sound=='blocked' else 'blocked'}]}
                    p={'id':'free-song','policy':DROP_IN_POLICY,'source_ref':'fictional open singing',
                       'site':'workshop','activity':'SING','participants':[],'places':2,'start':1,'end':20,
                       'eligibility_policy':OPEN_ROSTER_POLICY,'public_notice_ref':'song-notice'}
                    w['ordinary_occasion_charters']={p['id']:p}
                    w['public_notices'].append({'id':'song-notice','location':'workshop','public':True,
                        'effective_from':0,'effective_until':20,'public_text':'A free singing occasion.',
                        'ordinary_occasion_terms':occasion_terms(p)})
                    r.ledger.initialize(w,people)
                    def world():return r.ledger.world()[1]
                    result=r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')
                    self.assertEqual(result['status'],'BLOCKED' if mode=='route_denied' else 'PERFORMED')
                    w=world();crossing=w['ordinary_mobility_history'][-1]['id'] if mode!='route_denied' else 'absent'
                    def opening(w,actors):return feasible_cultural_contact_after_dependent_arrival(
                        w,actors,'workshop','nadia','neighbor',crossing,'free-song','SING',4)
                    q={'kind':'DEPENDENT_ARRIVAL_OTHER_CULTURAL_OPENING','child_ref':'nadia','other_ref':'neighbor',
                       'crossing_ref':crossing,'program_ref':'free-song','activity':'SING','max_crossing_gap':4}
                    notice={'offer_id':'arrival-opportunity','at_world_clock':w['clock'],'location':'workshop',
                       'kind':'ordinary_contact','tags':['ordinary'],'description':'An ordinary song may be heard.',
                       'required_actor_locations':{},'required_context':[q]}
                    snap=(r.ledger.world(),r.ledger.actors())
                    self.assertEqual(opening(w,snap[1]) is not None,mode!='route_denied')
                    self.assertEqual(qualify_contingent_world_notice(w,snap[1],notice)['status'],
                        'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED' if mode=='route_denied' else 'ELIGIBLE_SOURCEFREE_NOTICE_ONLY')
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    window=drop_in_ref('free-song')
                    self.assertEqual(r.step('neighbor',requested_action='SING',object_ref=window)['status'],'PERFORMED')
                    w=world()
                    def actual(w):return actual_cultural_contact_after_dependent_arrival(w,'nadia','neighbor',
                        crossing,'free-song',window,4)
                    def lived():return read_lived_cultural_contact_after_dependent_arrival(r.ledger,'nadia','neighbor',
                        crossing,'free-song',window,4)
                    basis=actual(w);received=lived()
                    if mode=='route_denied':
                        self.assertIsNone(basis);self.assertIsNone(received)
                    else:
                        self.assertEqual(received['actual_material_course_analyst_only'],basis)
                        self.assertEqual(received['own_received_cultural_contact'] is not None,mode=='audible')
                        self.assertEqual(received['own_transport_receipt']['actor'],'nadia')
                        self.assertIsNotNone(received['own_transport_receipt']['own_participated_receipt_ref'])
                        self.assertFalse(any(e['actor']=='nadia' and e['action'] in ('MOVE','SING') for e in w['public_history']))
                        self.assertIsNone(actual_cultural_contact_after_dependent_arrival(w,'nadia','father',
                            crossing,'free-song',window,4))
                        self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='home')['status'],'PERFORMED')
                        w=world();self.assertEqual(actual(w),basis)
                        self.assertIsNone(opening(w,r.ledger.actors()))
                        self.assertEqual(lived()['own_received_cultural_contact'],received['own_received_cultural_contact'])
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                    final=lived()
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    self.assertEqual(lived(),final);self.assertTrue(r.verify()['valid'])
                finally:r.close()
