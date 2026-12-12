"""An institution can precede birth without preinstalling the future person."""
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from copy import deepcopy
from tests.test_h137_originary_world import setting,packet
from tests.test_existing_family_continuity_r62 import pathway
from um_sorok_organism.originary_world import initialize_originary_antecedent,prepare_originary_world
from um_sorok_organism.ordinary_occasions import (DROP_IN_POLICY,OPEN_ROSTER_POLICY,
    occasion_terms,drop_in_ref,history,personally_lived_drop_in_participation)
from um_sorok_organism.ordinary_life import read_actor_lived_course
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import HeuristicSemanticProvider,CallbackLLMProvider,ValidatingSemanticService

def public_setting():
    s=setting()
    p={'id':'garden_practice','policy':DROP_IN_POLICY,'source_ref':'garden_charter',
       'site':'garden','activity':'PRACTICE','participants':[],'places':2,
       'start':7,'end':12,'public_notice_ref':'garden_notice',
       'eligibility_policy':OPEN_ROSTER_POLICY}
    s['ordinary_occasions']={p['id']:p}
    s['public_notices']=[{'id':'garden_notice','location':'garden','public':True,
        'public_text':'Ordinary practice in the garden','effective_from':0,
        'effective_until':12,'ordinary_occasion_terms':occasion_terms(p)}]
    return s

class LaterEntrants(unittest.TestCase):
    def test_open_charter_precedes_child_and_does_not_manufacture_attendance(self):
        s=public_setting();fallback=HeuristicSemanticProvider()
        def cb(task,p):
            if task=='family_pathway_selection':return {'task':task,'pathway_id':'retained'}
            if task=='actor_attempt':return {'task':task,'action':'WAIT'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            return fallback.propose(task,p)
        svc=ValidatingSemanticService(CallbackLLMProvider(cb))
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=svc)
            try:
                initialize_originary_antecedent(r,[(a,a.title(),packet(a)) for a in s['adult_locations']],s)
                initial=r.ledger.world()[1]
                self.assertNotIn('nadia',str(initial['ordinary_occasion_charters']))
                p=pathway();p.update(intersection_site='garden',birth_clock=6)
                sid=r.register_family_pathways('mother',[p])['source_seal_id']
                r.step('father',requested_action='TURN_OBJECT',object_ref='tile')
                r.step('mother',requested_action='MOVE',object_ref='garden')
                r.select_family_intersection(sid)
                r.step('father',requested_action='CARE',target='mother')
                r.admit_family_conception();r.background(3)
                self.assertNotIn('nadia',r.ledger.actors())
                self.assertFalse(r.ledger.world()[1].get('ordinary_occasion_history',[]))
                r.realize_family_birth()
                self.assertFalse(r.ledger.world()[1].get('ordinary_occasion_history',[]))
                r.step('mother',requested_action='WAIT')
                ref=drop_in_ref('garden_practice')
                self.assertEqual(r.step('nadia',requested_action='PRACTICE',object_ref=ref)['status'],'PERFORMED')
                w=r.ledger.world()[1];a=r.ledger.actor('nadia')[1]
                self.assertEqual(w['ordinary_occasion_charters'],initial['ordinary_occasion_charters'])
                self.assertEqual(set(history(w)[4][ref]),{'nadia'})
                own=personally_lived_drop_in_participation(w,a,'garden_practice')
                self.assertEqual(len(own),1)
                self.assertEqual(own[0]['clock'],8)
                self.assertEqual(read_actor_lived_course(r.ledger,'nadia',0,w['clock'])['timeline'][0],
                    {'kind':'NOT_YET_AN_ACTOR','start_clock':0,'end_clock':6})
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_no_premature_or_mixed_roster_authority(self):
        s=public_setting();p=s['ordinary_occasions']['garden_practice']
        p['participants']=['nadia']
        with self.assertRaises(ValueError):prepare_originary_world('w1',s,list(s['adult_locations']))
        p['participants']=['mother']
        with self.assertRaisesRegex(ValueError,'OCCASION_INVALID_OPEN_ROSTER'):
            prepare_originary_world('w1',s,list(s['adult_locations']))
