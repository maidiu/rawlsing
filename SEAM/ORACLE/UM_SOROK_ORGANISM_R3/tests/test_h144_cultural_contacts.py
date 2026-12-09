"""Cultural participation and personally received Other are distinct."""
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from tests.test_h122_open_ordinary_life import habitat,model
from um_sorok_organism.types import adult
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import (drop_in_ref,read_personally_received_cultural_contacts,
    personally_lived_drop_in_participation)

class CulturalContacts(unittest.TestCase):
    def test_two_independent_performances_not_a_shared_motive(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(model))
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                people=[adult(a,a.upper()) for a in ('a','b','c')]
                people[2]['location']='workshop'
                r.ledger.initialize(habitat(),people)
                r.background(4)
                ref=drop_in_ref('evening')
                self.assertEqual(r.step('a',requested_action='SING',object_ref=ref)['status'],'PERFORMED')
                self.assertEqual(r.step('b',requested_action='SING',object_ref=ref)['status'],'PERFORMED')
                w=r.ledger.world()[1]
                a=read_personally_received_cultural_contacts(r.ledger,'a',0,6)['contacts']
                b=read_personally_received_cultural_contacts(r.ledger,'b',0,6)['contacts']
                self.assertEqual([(q['other_as_received'],q['clock']) for q in a],[('b',6)])
                self.assertEqual([(q['other_as_received'],q['clock']) for q in b],[('a',5)])
                self.assertEqual(a[0]['received_modality'],'auditory')
                self.assertEqual(len(a[0]['prior_own_lived_participation_refs']),1)
                self.assertFalse(b[0]['prior_own_lived_participation_refs'])
                self.assertFalse(read_personally_received_cultural_contacts(r.ledger,'c',0,6)['contacts'])
                self.assertFalse(personally_lived_drop_in_participation(w,r.ledger.actor('c')[1],'evening'))
                self.assertTrue(all(q['not_shared_intention_affiliation_or_relation_formation'] for q in a+b))
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:self.assertEqual(read_personally_received_cultural_contacts(r.ledger,'a',0,6)['contacts'],a)
            finally:r.close()
