"""H137 actual differentiated worldly entrance, not the default family home."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_existing_family_continuity_r62 import packet
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import GRADE,digest
from um_sorok_organism.originary_world import (POLICY,SEAL_ID,SOURCE_CATEGORY,
    prepare_originary_world,initialize_originary_antecedent)
from um_sorok_organism.ordinary_mobility import POLICY as ROUTE
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
from um_sorok_organism.semantics import HeuristicSemanticProvider,CallbackLLMProvider,ValidatingSemanticService

def setting():
    return {'policy':POLICY,'source_ref':'fictional-town-origins',
        'sites':{
            'home':{'source_ref':'household-start','historical_premise':'A constrained opening household.',
                'opening':{'food':2,'stock':1,'access':'public','ordinary_lived_course':LIVED_COURSE_POLICY}},
            'garden':{'source_ref':'community-garden','historical_premise':'A public material setting founded before entry.',
                'opening':{'food':7,'stock':1,'access':'public','ordinary_surfaces':['bench'],'ordinary_lived_course':LIVED_COURSE_POLICY}}},
        'adult_locations':{'mother':'home','father':'garden','nurse':'workshop'},
        'opening_accounts':{'mother':1.0,'father':3.0},
        'ordinary_route_network':{'policy':ROUTE,'source_ref':'actual-road-premise','edges':[
            {'id':'out','origin':'home','destination':'garden','first_clock':0,'last_clock':20,'modes':['ACTOR']},
            {'id':'back','origin':'garden','destination':'home','first_clock':0,'last_clock':20,'modes':['ACTOR']}]},
        'ordinary_objects':{'tile':{'id':'tile','kind':'ORDINARY_MATERIAL_OBJECT','location':'garden',
            'visible':True,'grade':GRADE,'condition':.9,'owner':'community',
            'ordinary_handling':{'source_ref':'garden-tile','initial':{'location':'garden','surface':'bench','face':0},
                'faces':[{'hue':'red','contour':'round','pattern':'plain'},{'hue':'blue','contour':'round','pattern':'plain'}],
                'participants':['mother','father'],'destinations':['garden']}}}}

class OriginaryWorld(unittest.TestCase):
    def test_actual_independent_entrances_and_later_meeting(self):
        calls=[];fallback=HeuristicSemanticProvider()
        def cb(task,p):
            if task=='adult_constructor':calls.append(p['actor_id']);return fallback.propose(task,p)
            if task=='actor_attempt':return {'task':task,'action':'WAIT'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            return fallback.propose(task,p)
        svc=ValidatingSemanticService(CallbackLLMProvider(cb))
        entries=[(a,a.title(),packet(a)) for a in ('mother','father','nurse')]
        with TemporaryDirectory() as d:
            db=Path(d)/'life';r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                spec=setting()
                initialize_originary_antecedent(r,entries,spec)
                self.assertEqual(calls,['mother','father','nurse'])
                w=r.ledger.world()[1];a=r.ledger.actors()
                self.assertEqual(w['positions'],spec['adult_locations'])
                self.assertEqual(w['sites']['home']['food'],2)
                self.assertEqual(w['sites']['garden']['food'],7)
                self.assertEqual(w['accounts']['father'],3.)
                self.assertEqual(w['originary_material_setting']['source_digest'],digest(r.ledger.source(SEAL_ID)))
                self.assertEqual(r.ledger.source(SEAL_ID)['category'],SOURCE_CATEGORY)
                self.assertFalse(w['public_history'])
                self.assertFalse(w['relations'])
                self.assertNotIn('nadia',a)
                self.assertEqual(r.step('father',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                self.assertEqual(r.step('mother',requested_action='MOVE',object_ref='garden')['status'],'PERFORMED')
                self.assertEqual(r.ledger.actor('mother')[1]['location'],'garden')
                self.assertEqual(r.ledger.actor('nurse')[1]['location'],'workshop')
                self.assertEqual(r.step('father',requested_action='CARE',target='mother')['status'],'PERFORMED')
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world()[1],r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_invalid_origin_stops_before_constructor(self):
        for mode in ('unknown_site','foreign_roster','negative_stock','fake_object_history','overlap_route'):
            s=setting()
            if mode=='unknown_site':s['adult_locations']['father']='missing'
            if mode=='foreign_roster':s['adult_locations']['phantom']='garden'
            if mode=='negative_stock':s['sites']['garden']['opening']['stock']=-1
            if mode=='fake_object_history':s['ordinary_objects']['tile']['ordinary_handling_history']=[{'id':'imagined'}]
            if mode=='overlap_route':
                e=deepcopy(s['ordinary_route_network']['edges'][0]);e['id']='duplicate';s['ordinary_route_network']['edges'].append(e)
            with self.subTest(mode=mode),self.assertRaises(ValueError):
                prepare_originary_world('w1',s,['mother','father','nurse'])
