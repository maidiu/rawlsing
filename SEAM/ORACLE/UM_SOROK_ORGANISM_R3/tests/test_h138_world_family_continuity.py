"""Actual independently situated adults meet, and a child enters their same world."""
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from tests.test_h137_originary_world import setting,packet
from tests.test_existing_family_continuity_r62 import pathway
from um_sorok_organism.originary_world import (originary_adult_context,prepare_originary_world,
    initialize_originary_antecedent)
from um_sorok_organism.ordinary_life import gestational_course,read_actor_lived_course
from um_sorok_organism.types import newborn
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import HeuristicSemanticProvider,CallbackLLMProvider,ValidatingSemanticService

class WorldAndFamilyContinuity(unittest.TestCase):
    def test_exact_local_material_context_and_no_other_private_roster(self):
        s=setting();w=prepare_originary_world('w1',s,list(s['adult_locations']))
        m=originary_adult_context(w,s,'mother');f=originary_adult_context(w,s,'father')
        self.assertEqual(m['opening_site'],'home')
        self.assertEqual(f['opening_site'],'garden')
        self.assertEqual(m['own_material_opening']['food'],2)
        self.assertEqual(f['own_material_opening']['food'],7)
        self.assertEqual(m['own_opening_cash'],1.)
        self.assertEqual(f['own_opening_cash'],3.)
        self.assertNotIn('father',str(m))
        self.assertNotIn('participants',str(f))
        self.assertNotIn('opening',f['local_historical_premise'])
        bad=deepcopy(w);bad['sites']['home']['food']=100
        with self.assertRaisesRegex(ValueError,'ORIGINARY_CONTEXT_SETTING_DIVERGENCE'):
            originary_adult_context(bad,s,'mother')

    def test_independent_adult_life_birth_and_actual_nonparent_care(self):
        s=setting();s['ordinary_route_network']['edges'].append({'id':'nurse-to-garden',
            'origin':'workshop','destination':'garden','first_clock':0,'last_clock':20,'modes':['ACTOR']})
        calls=[];fallback=HeuristicSemanticProvider()
        def cb(task,p):
            if task=='adult_constructor':calls.append(p['actor_id']);return fallback.propose(task,p)
            if task=='family_pathway_selection':return {'task':task,'pathway_id':'retained'}
            if task=='actor_attempt':return {'task':task,'action':'WAIT'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            return fallback.propose(task,p)
        svc=ValidatingSemanticService(CallbackLLMProvider(cb))
        with TemporaryDirectory() as d:
            db=Path(d)/'life';r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                initialize_originary_antecedent(r,[(a,a.title(),packet(a)) for a in s['adult_locations']],s)
                p=pathway();p.update(intersection_site='garden',birth_clock=6)
                sid=r.register_family_pathways('mother',[p])['source_seal_id']
                self.assertEqual(r.step('father',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                self.assertEqual(r.step('mother',requested_action='MOVE',object_ref='garden')['status'],'PERFORMED')
                before=r.ledger.actors();r.select_family_intersection(sid)
                self.assertEqual(before,r.ledger.actors())
                self.assertEqual(r.step('father',requested_action='CARE',target='mother')['status'],'PERFORMED')
                r.admit_family_conception()
                p=r.background(3)['period']
                w=r.ledger.world()[1];course=gestational_course(w,r.ledger.events())
                self.assertEqual(course['interval_refs'],[p['gestational_body_interval']['id']])
                self.assertEqual(course['unmodeled_clock_units'],0)
                self.assertNotIn('nadia',r.ledger.actors())
                self.assertEqual(calls,['mother','father','nurse'])
                before=r.ledger.actors();r.realize_family_birth()
                self.assertEqual(r.ledger.actor('nadia')[1],newborn('nadia','Nadia','garden'))
                self.assertEqual({k:v for k,v in r.ledger.actors().items() if k!='nadia'},before)
                self.assertEqual(r.ledger.world()[1]['family_genesis']['birth']['biological_lineage_refs'],['mother','father'])
                self.assertEqual(r.step('nurse',requested_action='MOVE',object_ref='garden')['status'],'PERFORMED')
                self.assertEqual(r.step('nurse',requested_action='CARE',target='nadia')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertTrue(any(q['giver']=='nurse' and q['recipient']=='nadia' for q in w['social_reproductive_labor']))
                self.assertEqual(gestational_course(w,r.ledger.events()),course)
                child_course=read_actor_lived_course(r.ledger,'nadia',0,w['clock'])
                self.assertEqual(child_course['timeline'][0],{'kind':'NOT_YET_AN_ACTOR','start_clock':0,'end_clock':6})
                care=next(q for q in child_course['timeline'] if q.get('undergone_effect_kind')=='RECEIVED_CARE')
                self.assertIsNone(care['own_attempted_operation'])
                self.assertTrue(care['participated'])
                self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()
