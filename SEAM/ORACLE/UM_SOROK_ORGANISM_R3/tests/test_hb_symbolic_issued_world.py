"""Actual symbolic issuer/admission boundary with controlled source reader."""
from copy import deepcopy
from unittest import TestCase
from unittest.mock import patch
from um_sorok_organism.historical_symbolic_means import qualify_symbolic_means


class SymbolicIssuedWorld(TestCase):
    def test_world_and_exact_packet_both_required(self):
        actor={'id':'nadia'};experience={'ref':'ex'};world={'settled':True};cut={'settled':False}
        row={'id':'source','formation_sign_ref':'sign','source_event_refs':['actual']}
        before=deepcopy((actor,experience,world,row))
        def source(a,e,ev,*,world=None):
            return [deepcopy(row)] if world is None or world['settled'] else []
        with patch('um_sorok_organism.historical_symbolic_means.symbolic_formation_sources',side_effect=source):
            self.assertEqual(qualify_symbolic_means(actor,experience,'event','source',['sign'],world=world,issued=[row]),row)
            self.assertEqual(qualify_symbolic_means(actor,experience,'event','source',['sign']),row)
            with self.assertRaisesRegex(ValueError,'UNQUALIFIED_SOURCE'):
                qualify_symbolic_means(actor,experience,'event','source',['sign'],world=cut,issued=[row])
            with self.assertRaisesRegex(ValueError,'UNQUALIFIED_SOURCE'):
                qualify_symbolic_means(actor,experience,'event','source',['other'],world=world,issued=[row])
            for rows in ([],[{**row,'source_event_refs':['other']}],[row,row]):
                with self.assertRaisesRegex(ValueError,'UNISSUED_WORLD_SOURCE'):
                    qualify_symbolic_means(actor,experience,'event','source',['sign'],world=world,issued=rows)
        self.assertEqual((actor,experience,world,row),before)
