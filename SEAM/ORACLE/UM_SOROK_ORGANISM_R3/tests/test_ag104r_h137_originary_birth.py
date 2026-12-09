"""Actual differentiated adult entry, independent encounter, birth, later care.
All source packets and coefficients fictional; no PYAT survey or empirical claim.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import newborn,digest
from um_sorok_organism.storage import Missing
from um_sorok_organism.semantics import HeuristicSemanticProvider,CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_parent_bridge import BIRTH_BODY_MODEL_POLICY,BIRTH_CARE_MODEL_POLICY
from um_sorok_organism.ordinary_mobility import _authority
from um_sorok_organism.originary_world import SEAL_ID
from test_h137_originary_world import setting
from test_existing_family_continuity_r62 import packet,pathway

class OriginaryBirth(unittest.TestCase):
    def arm(self,db,mode):
        calls=[];packets=[];fallback=HeuristicSemanticProvider();phase={'father_memory':True,'child_response':False}
        def cb(task,p):
            if task=='adult_constructor':calls.append(p['actor_id']);return fallback.propose(task,p)
            if task=='family_pathway_selection':
                self.assertNotIn('private-garden-memory',str(p));return {'task':task,'pathway_id':'retained'}
            if task=='actor_attempt':
                if p['actor']['id']=='nadia':packets.append(deepcopy(p));return {'task':task,'action':'SIGNAL'}
                if phase['child_response'] and p['actor']['id']=='nurse' and mode=='care':
                    self.assertIn('CARE',[q['action'] for q in p['options']]);return {'task':task,'action':'CARE'}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if p['actor']['id']=='nadia':packets.append(deepcopy(p))
                if p['actor']['id']=='father' and phase['father_memory']:
                    phase['father_memory']=False
                    return {'task':task,'candidates':[{'kind':'MEMORY','content':'private-garden-memory','cue_terms':['material_object']}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            return fallback.propose(task,p)
        svc=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            spec=setting();spec['sites']['home']['opening']['food']=0 if mode=='poor' else 2
            spec['ordinary_route_network']['edges'].append({'id':'care-road','origin':'workshop','destination':'garden','first_clock':0,'last_clock':40,'modes':['ACTOR']})
            r.initialize_antecedent_adult('mother','Mother',packet('mother'),other_adults=[('father','Father',packet('father')),('nurse','Nurse',packet('nurse'))],originary_material_setting=spec)
            self.assertEqual(calls,['mother','father','nurse']);w=r.ledger.world()[1]
            self.assertEqual(w['positions'],spec['adult_locations']);self.assertFalse(w['relations']);self.assertNotIn('nadia',r.ledger.actors())
            self.assertEqual(w['originary_material_setting']['source_digest'],digest(r.ledger.source(SEAL_ID)))
            p=pathway();p.update(intersection_clock=4,intersection_site='garden',conception_clock=5,birth_clock=9)
            p['gestational_birth_model']={'policy':BIRTH_BODY_MODEL_POLICY,'source_ref':'bounded fictional nutritional premise','reference_maternal_nutrition':1.,'sensitivity':.5,'maximum_reduction':.25}
            p['postnatal_care_authority']={'policy':BIRTH_CARE_MODEL_POLICY,'source_ref':'independent fictional guardian','caregivers':['nurse'],'duration_clock_units':35,'max_age_days':300}
            sid=r.register_family_pathways('mother',[p])['source_seal_id']
            meal=r.step('mother',requested_action='EAT');self.assertEqual(meal['status'],'BLOCKED' if mode=='poor' else 'PERFORMED')
            self.assertEqual(r.step('father',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
            if mode=='absent':r.step('mother',requested_action='WAIT')
            else:self.assertEqual(r.step('mother',requested_action='MOVE',object_ref='garden')['status'],'PERFORMED')
            r.step('mother');self.assertEqual(r.ledger.world()[1]['clock'],4)
            before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
            if mode=='absent':
                with self.assertRaisesRegex(ValueError,'FAMILY_NO_SITUATED_PATHWAY'):r.select_family_intersection(sid)
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before);return None
            r.select_family_intersection(sid);self.assertEqual(r.ledger.actors(),before[1]);self.assertEqual(r.ledger.events()[:len(before[2])],before[2])
            self.assertEqual(r.step('father',requested_action='CARE',target='mother')['status'],'PERFORMED');r.admit_family_conception()
            self.assertEqual(r.step('mother',requested_action='REST')['status'],'PERFORMED');self.assertEqual(r.step('father',requested_action='CARE',target='mother')['status'],'PERFORMED');r.background(2)
            self.assertEqual(r.ledger.world()[1]['clock'],9);self.assertNotIn('nadia',r.ledger.actors())
            old=r.ledger.actors();r.realize_family_birth();people=r.ledger.actors();w=r.ledger.world()[1];child=people['nadia'];self.assertEqual({k:v for k,v in people.items() if k!='nadia'},old)
            self.assertEqual(child['location'],'garden');self.assertEqual(w['family_genesis']['birth']['biological_lineage_refs'],['mother','father']);self.assertEqual(_authority(w,'nadia')['caregivers'],['nurse'])
            ctx=w['family_genesis']['birth']['gestational_context'];self.assertEqual(ctx['covered_clock_units'],4);self.assertEqual(ctx['unknown_clock_units'],0);self.assertEqual(ctx['model_status'],'APPLIED_DECLARED_SOURCEFREE_ENDPOINT_APPROXIMATION')
            baseline=newborn('nadia','Nadia','garden');baseline['body']['nutrition']=child['body']['nutrition'];self.assertEqual(child,baseline)
            self.assertIn('private-garden-memory',str(people['father']['memories']));self.assertNotIn('private-garden-memory',str(child))
            self.assertEqual(r.ledger.actor('nurse')[1]['location'],'workshop');self.assertFalse(child['experienced_care_events'])
            self.assertEqual(r.step('nurse',requested_action='MOVE',object_ref='garden')['status'],'PERFORMED');phase['child_response']=True
            x=r.step('nadia',requested_action='SIGNAL',target='nurse');print('originary',mode,meal['status'],child['body']['nutrition'],x['status'],x.get('coactor'))
            later=r.ledger.actor('nadia')[1];self.assertEqual(bool(later['experienced_care_events']),mode=='care')
            self.assertNotIn('private-garden-memory',str(later));self.assertNotIn('private-garden-memory',str(packets));self.assertEqual(calls,['mother','father','nurse'])
            self.assertTrue(r.verify()['valid']);snap=(r.ledger.world()[1],r.ledger.actors())
        finally:r.close()
        r=ConstitutiveRuntime(str(db),semantic=svc)
        try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid']);return child['body']['nutrition']
        finally:r.close()
    def test_differentiated_world_actual_birth_and_independent_care(self):
        with TemporaryDirectory() as d:
            vals={m:self.arm(Path(d)/m,m) for m in ('care','poor','wait','absent')}
            self.assertLess(vals['poor'],vals['care']);self.assertEqual(vals['care'],vals['wait']);self.assertIsNone(vals['absent'])
    def test_unreceived_owners_refused_before_model_or_genesis(self):
        calls=[];fb=HeuristicSemanticProvider()
        def cb(task,p):calls.append(task);return fb.propose(task,p)
        svc=ValidatingSemanticService(CallbackLLMProvider(cb))
        with TemporaryDirectory() as d:
            for mode in ('sound','surface'):
                r=ConstitutiveRuntime(str(Path(d)/mode),semantic=svc)
                try:
                    s=setting()
                    if mode=='sound':s['ordinary_objects']['tile']['ordinary_sound']={'policy':'unreceived'}
                    else:s['sites']['garden']['opening']['ordinary_surface_orientation']='SOURCEFREE_VISIBLE_SURFACE_ORIENTATION_R1'
                    with self.assertRaisesRegex(ValueError,'OWNER_NOT_RECEIVED'):
                        r.initialize_antecedent_adult('mother','Mother',packet('mother'),other_adults=[('father','Father',packet('father')),('nurse','Nurse',packet('nurse'))],originary_material_setting=s)
                    self.assertEqual(calls,[]);self.assertEqual(r.ledger.actors(),{});self.assertEqual(r.ledger.events(),[])
                    with self.assertRaises(Missing):r.ledger.world()
                finally:r.close()
