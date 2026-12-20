"""H125: actual independent nonparent care authority at birth; H115/H120/H125 joins required."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world,newborn
from um_sorok_organism.historical_parent_bridge import BIRTH_CARE_MODEL_POLICY,birth_from_gestational_course
from um_sorok_organism.ordinary_mobility import POLICY,_authority
from um_sorok_organism.dependent_care import POLICY as PROGRAM,history,active_grant
from um_sorok_organism.storage import Conflict
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService,HeuristicSemanticProvider
from test_existing_family_continuity_r62 import pathway

class OriginaryCareEcology(unittest.TestCase):
    def arm(self,response):
        fallback=HeuristicSemanticProvider()
        def model(task,p):
            if task=='family_pathway_selection':return {'task':task,'pathway_id':'retained'}
            if task=='actor_attempt':return {'task':task,'action':'WAIT'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            return fallback.propose(task,p)
        svc=ValidatingSemanticService(CallbackLLMProvider(model))
        with TemporaryDirectory() as d:
            db=Path(d)/'life';r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                w=blank_world()
                w['ordinary_route_network']={'policy':POLICY,'source_ref':'actual-place-network',
                    'edges':[{'id':'home-workshop','origin':'home','destination':'workshop','first_clock':0,
                        'last_clock':50,'modes':['ACTOR','DEPENDENT']}]}
                w['dependent_care_programs']={'local-care':{'id':'local-care','policy':PROGRAM,'source_ref':'ordinary care institution',
                    'site':'home','providers':['nurse'],'permitted_destinations':['workshop'],
                    'places':1,'offer_window':4,'duration':10}}
                r.ledger.initialize(w,[adult('mother','Mother'),adult('father','Father'),adult('aunt','Aunt'),adult('nurse','Nurse')])
                p=pathway();p['birth_clock']=5
                p['postnatal_care_authority']={'policy':BIRTH_CARE_MODEL_POLICY,'source_ref':'explicit fictional guardianship',
                    'caregivers':['aunt'],'duration_clock_units':35,'max_age_days':300}
                for missing in ('invented','nadia'):
                    bad=deepcopy(p);bad['postnatal_care_authority']['caregivers']=[missing]
                    with self.assertRaises(ValueError):r.register_family_pathways('mother',[bad])
                sid=r.register_family_pathways('mother',[p])['source_seal_id']
                r.step('father',requested_action='CARE',target='mother');r.step('mother')
                r.select_family_intersection(sid);r.step('father',requested_action='CARE',target='mother')
                r.admit_family_conception();r.background(2)
                v,w=r.ledger.world();old=r.ledger.actors();source,sha=r._family_source(sid)
                child,family=birth_from_gestational_course(w,source,sha,r.ledger.events(),actors=old)
                self.assertEqual(child,newborn('nadia','Nadia'))
                self.assertNotIn('nadia',old)
                forged=deepcopy(family);forged['birth']['postnatal_care_authority']['caregivers']=['father']
                before=(r.ledger.world(),old,r.ledger.events())
                with self.assertRaises(Conflict):
                    r._admit_family_actor(v,deepcopy(w),child,forged,'FAMILY_CHILD_BORN',sid,sha)
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                r.realize_family_birth()
                self.assertEqual({k:v for k,v in r.ledger.actors().items() if k!='nadia'},old)
                w=r.ledger.world()[1];c=_authority(w,'nadia')
                self.assertEqual(c['caregivers'],['aunt'])
                self.assertEqual(w['family_genesis']['birth']['biological_lineage_refs'],['mother','father'])
                self.assertFalse(w.get('dependent_care_history'))
                self.assertEqual(r.step('father',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')['status'],'BLOCKED')
                self.assertEqual(r.step('nurse',requested_action='CARE',target='nadia')['status'],'BLOCKED')
                self.assertEqual(r.step('aunt',requested_action='OFFER_DEPENDENT_CARE',target='nurse',object_ref='nadia')['status'],'PERFORMED')
                offer=r.ledger.world()[1]['dependent_care_history'][-1]['id']
                self.assertIsNone(active_grant(r.ledger.world()[1],'nurse','nadia'))
                self.assertEqual(r.step('nurse',requested_action=response,target='aunt',object_ref=offer)['status'],'PERFORMED')
                grant=active_grant(r.ledger.world()[1],'nurse','nadia')
                self.assertEqual(bool(grant),response=='ACCEPT_DEPENDENT_CARE')
                status=r.step('nurse',requested_action='CARE',target='nadia')['status']
                self.assertEqual(status,'PERFORMED' if grant else 'BLOCKED')
                carrier='nurse' if grant else 'aunt'
                self.assertEqual(r.step(carrier,requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')['status'],'PERFORMED')
                self.assertEqual(r.ledger.actor('nadia')[1]['location'],'workshop')
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world()[1],r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_actual_distinct_guardianship_and_delegation(self):
        for response in ('ACCEPT_DEPENDENT_CARE','DECLINE_DEPENDENT_CARE'):
            with self.subTest(response=response):self.arm(response)
