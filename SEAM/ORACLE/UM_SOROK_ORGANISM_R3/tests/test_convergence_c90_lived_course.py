"""JOB86 receiving: native mixed-resolution history and cultural contact at one verified cut."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
from tests.test_h162_material_play import play_world
from tests.test_h130_ordinary_cultural_series import model
from um_sorok_organism.ordinary_occasions import drop_in_ref,read_personally_received_cultural_contacts
from um_sorok_organism.ordinary_life import read_actor_lived_course
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from modern_generation_port_r28 import ModernDevelopmentOwner,RecursionRefusal
from um_sorok_organism.inference_handoffs import compile_checkpoint_context_references,expand_checkpoint_wire_request

class LivedCourse(unittest.TestCase):
    def test_native_mixed_history_and_received_material_contact_reads(self):
        with TemporaryDirectory() as d:
            rt=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
            owner=None
            try:
                rt.ledger.initialize(play_world(),[adult('a','A'),adult('b','B'),adult('c','C','workshop')])
                rt.background(4);ref=drop_in_ref('evening',4)
                for aid in ('a','b'):
                    self.assertEqual(rt.step(aid,requested_action='TURN_OBJECT',object_ref=ref)['status'],'PERFORMED')
                owner=ModernDevelopmentOwner(rt,'a',Path(d)/'receipt',sourcefree_attested=True)
                prior=owner.snapshot()
                asks=[dict(kind=kind,actor=aid,start_clock=0,end_clock=6,maximum_segments=32)
                      for kind in ('ACTOR_LIVED_COURSE','ACTOR_CULTURAL_CONTACTS') for aid in ('a','b','c')]
                rows=owner.resolve_analytic_reads(asks)
                context=owner.context(asks)
                self.assertEqual(context['selected_exact_analytic_reads'],rows)
                packet={'mode':'BOOTSTRAP','context':context,'previous':None}
                self.assertEqual(expand_checkpoint_wire_request(compile_checkpoint_context_references(packet)),packet)
                for ask,row in zip(asks,rows):
                    reader=read_actor_lived_course if ask['kind']=='ACTOR_LIVED_COURSE' else read_personally_received_cultural_contacts
                    self.assertEqual(row['value'],reader(rt.ledger,ask['actor'],0,6,maximum_segments=32))
                    self.assertTrue(row['analyst_only_not_actor_self_knowledge'])
                    self.assertEqual(row['source']['native_ledger_cut'],prior.state_hash)
                a,b,c=[x['value']['contacts'] for x in rows[3:]]
                self.assertEqual(a[0]['received_material_change']['surface_as_received']['hue'],'red')
                self.assertEqual(b[0]['received_material_change']['surface_as_received']['hue'],'blue')
                self.assertFalse(c)
                self.assertFalse(owner.resolve_analytic_reads([dict(asks[3],end_clock=5)])[0]['value']['contacts'])
                partial=owner.resolve_analytic_reads([dict(asks[0],start_clock=1,end_clock=3)])[0]['value']
                self.assertTrue(any(q['kind']=='UNRESOLVED_PARTIAL_AGGREGATE' for q in partial['timeline']))
                for bad in (dict(asks[0],actor='not-actor'),dict(asks[0],end_clock=7),dict(asks[0],maximum_segments=257),dict(asks[0],start_clock=6),dict(asks[0],maximum_segments=1),dict(asks[0],start_clock=True),dict(asks[0],invented=True)):
                    with self.assertRaises(RecursionRefusal):owner.resolve_analytic_reads([bad])
                with self.assertRaises(RecursionRefusal):owner.resolve_analytic_reads([asks[0],asks[0]])
                self.assertEqual(owner.snapshot(),prior);self.assertTrue(rt.verify()['valid'])
                print('C90 native mixed history: three actor cuts, distinct surfaces, bounded partial aggregate, exact context roundtrip')
            finally:
                if owner:owner.close()
                rt.close()
