"""H276–278: an independently mobile material support, unenumerated child local use."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h39_m2_dependent_mobility import mobility_world
from test_h37_m2_food_production_household import semantic
from tests.test_h137_originary_world import setting
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import GRADE
from um_sorok_organism.originary_world import prepare_originary_world
from um_sorok_organism.material_objects import (
    OPEN_EXPLORATION_POLICY,ordinary_object_state,ordinary_object_options,
    qualify_ordinary_object_change,feasible_actor_local_object_change)
from um_sorok_organism.organism import eligible
from um_sorok_organism.ordinary_life import read_actor_lived_course
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice

def portable_world(mode):
    w,people=mobility_world()
    for site in ('home','workshop'):
        w['sites'][site]['ordinary_surfaces']=['table']
    w['material_objects']['tile']={'id':'tile','kind':'ORDINARY_MATERIAL_OBJECT',
        'location':'workshop','visible':True,'grade':GRADE,'condition':.96,
        'owner':'community','ordinary_handling':{'source_ref':'fictional portable tile',
        'initial':{'location':'workshop','surface':'table','face':0},
        'faces':[{'hue':'red','contour':'round','pattern':'plain'},
                 {'hue':'blue','contour':'round','pattern':'striped'}],
        'handling_policy':OPEN_EXPLORATION_POLICY,'participants':[],
        'transporters':['father'],'destinations':['workshop','home']}}
    if mode=='route_denied':
        edge=next(e for e in w['ordinary_route_network']['edges'] if e['origin']=='workshop' and e['destination']=='home')
        edge['modes']=['ACTOR','DEPENDENT','HUMAN']
    return w,people

class PortableOpenExploration(unittest.TestCase):
    def test_actual_carriage_changes_child_material_availability_without_prenaming(self):
        for mode in ('available','route_denied','not_carrier'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                db=str(Path(d)/'life');svc=semantic({});r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    w,people=portable_world(mode);r.ledger.initialize(w,people)
                    def world():return r.ledger.world()[1]
                    def child():return r.ledger.actor('nadia')[1]
                    w=world();obj=w['material_objects']['tile']
                    self.assertNotIn('nadia',str(obj['ordinary_handling']))
                    self.assertFalse(eligible(child()['body'],'TURN_OBJECT')[0])
                    def opening():
                        return feasible_actor_local_object_change(world(),r.ledger.actors(),'home','nadia','tile','TURN_OBJECT')
                    self.assertIsNone(opening())
                    self.assertEqual(ordinary_object_options(w,obj,'nadia','home'),[])
                    self.assertIn(('CARRY_OBJECT','home'),ordinary_object_options(w,obj,'father','workshop',known_sites=['home']))
                    self.assertNotIn(('CARRY_OBJECT','home'),ordinary_object_options(w,obj,'neighbor','workshop',known_sites=['home']))
                    self.assertIn(('TURN_OBJECT',None),ordinary_object_options(w,obj,'neighbor','workshop'))
                    who='neighbor' if mode=='not_carrier' else 'father'
                    out=r.step(who,requested_action='CARRY_OBJECT',object_ref='tile',target='home')
                    self.assertEqual(out['status'],'PERFORMED' if mode=='available' else 'BLOCKED')
                    w=world();obj=w['material_objects']['tile']
                    self.assertEqual(obj['location'],'home' if mode=='available' else 'workshop')
                    self.assertEqual(w['positions'][who],obj['location'])
                    self.assertEqual(w['positions']['nadia'],'home')
                    self.assertEqual(obj['owner'],'community')
                    if mode=='available':
                        carrier,=obj['ordinary_handling_history']
                        self.assertEqual(carrier['operation'],'CARRY_OBJECT')
                        self.assertEqual(carrier['participant'],'father')
                        self.assertEqual(w['ordinary_mobility_history'][-1]['mode'],'OBJECT')
                    else:self.assertFalse(obj.get('ordinary_handling_history'))
                    self.assertIsNone(opening())
                    # No grant of bodily power by the carrier. Native practice
                    # changes the child's own motor condition; no fixed end.
                    for _ in range(4):
                        self.assertEqual(r.step('nadia',requested_action='PRACTICE')['status'],'PERFORMED')
                    self.assertTrue(eligible(child()['body'],'TURN_OBJECT')[0])
                    w=world();obj=w['material_objects']['tile']
                    self.assertEqual(('TURN_OBJECT',None) in ordinary_object_options(w,obj,'nadia','home'),mode=='available')
                    q={'kind':'ACTOR_FEASIBLE_LOCAL_OBJECT_CHANGE','actor_ref':'nadia','object_ref':'tile','operation':'TURN_OBJECT','target':None}
                    notice={'offer_id':'material-exploration','at_world_clock':w['clock'],'location':'home',
                        'kind':'ordinary_contact','tags':['ordinary'],'description':'A material surface is here.',
                        'required_actor_locations':{},'required_context':[q]}
                    prior=(r.ledger.world(),r.ledger.actors())
                    possible=opening()
                    verdict=qualify_contingent_world_notice(w,prior[1],notice)
                    self.assertEqual(verdict['status'],'ELIGIBLE_SOURCEFREE_NOTICE_ONLY' if mode=='available' else 'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),prior)
                    if mode=='available':
                        self.assertEqual(possible['latest_actual_carriage_analyst_only']['act_ref'],carrier['id'])
                        self.assertEqual(verdict['qualified_context_analyst_only'][0]['basis'],possible)
                        self.assertEqual(r.offer_contingent_world_notice(notice)['status'],'ADMITTED_SOURCEFREE_NOTICE_ONLY')
                        self.assertEqual(r.ledger.actors(),prior[1])
                        self.assertNotIn('latest_actual_carriage_analyst_only',world()['cues'][-1])
                    else:self.assertIsNone(possible)
                    self.assertEqual(qualify_ordinary_object_change(w,'nadia','ACTOR','home','CARRY_OBJECT','tile','workshop')['status'],'BLOCKED')
                    self.assertEqual(r.step('nadia',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED' if mode=='available' else 'BLOCKED')
                    w=world();obj=w['material_objects']['tile']
                    self.assertEqual(ordinary_object_state(w,obj)['face'],1 if mode=='available' else 0)
                    if mode=='available':
                        row=obj['ordinary_handling_history'][-1];t=row['clock']
                        self.assertEqual(row['participant'],'nadia')
                        self.assertNotEqual(opening()['opening_state_digest'],possible['opening_state_digest'])
                        own=[q for q in read_actor_lived_course(r.ledger,'nadia',t-1,t)['timeline'] if q['kind']=='OWN_DETAILED_RECEIPT']
                        self.assertEqual(len(own),1)
                        self.assertEqual(own[0]['own_attempted_operation'],'TURN_OBJECT')
                        self.assertEqual(own[0]['own_status'],'PERFORMED')
                        self.assertTrue(any(s.get('received_material_change',{}).get('act_ref_as_received')==row['id'] for s in own[0]['received_sign_sources']))
                        bad=deepcopy(w);bad['material_objects']['tile']['ordinary_handling']['transporters']=['neighbor']
                        with self.assertRaises(ValueError):ordinary_object_state(bad,bad['material_objects']['tile'])
                    self.assertFalse(any(e['actor']=='nadia' and e['action'] in ('MOVE','CARRY_OBJECT') for e in w['public_history']))
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_originary_source_allows_bounded_adult_transport_not_future_child_roster(self):
        s=setting();s['sites']['home']['opening']['ordinary_surfaces']=['table']
        h=s['ordinary_objects']['tile']['ordinary_handling']
        h.update(participants=[],handling_policy=OPEN_EXPLORATION_POLICY,
                 transporters=['father'],destinations=['garden','home'])
        initial=prepare_originary_world('w1',s,list(s['adult_locations']))
        self.assertNotIn('nadia',str(initial['material_objects']))
        self.assertEqual(initial['material_objects']['tile']['ordinary_handling']['transporters'],['father'])
        for invalid in ([],['future-child'],['father','father']):
            bad=deepcopy(s);bad['ordinary_objects']['tile']['ordinary_handling']['transporters']=invalid
            with self.assertRaises(ValueError):prepare_originary_world('w1',bad,list(s['adult_locations']))
        bad=deepcopy(s);del bad['ordinary_objects']['tile']['ordinary_handling']['transporters']
        with self.assertRaises(ValueError):prepare_originary_world('w1',bad,list(s['adult_locations']))
