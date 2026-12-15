"""Exact paired developmental projection and bounded issue contract."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism import historical_formation as hf
from um_sorok_organism.types import canonical


def offer(ref='pair',ancestry=None):
    return {'basis_ref':ref,'comparison_ref':'compare','source_form_ref':'f',
            'prior_episode_refs':['one','two'],'actual_exercises':[{'id':'u1'},{'id':'u2'}],
            'historical_ingredients':[{'exercise_use_ref':'u1','meaning':'same','received':'company'},
                                      {'exercise_use_ref':'u2','meaning':'same','received':'alone'}],
            **({'acquisition_apprehension_ancestry':ancestry} if ancestry is not None else {})}


def candidate(ref='pair'):
    return {'kind':'ADD_FORM','formation_basis':{'compared_formed_exercise_ref':ref,
        'private_comparison_ref':'compare','source_form_refs':['f'],'prior_episode_refs':['one','two']}}


class PairProjection(unittest.TestCase):
    def test_same_meaning_distinct_circumstances_common_ancestry_once(self):
        uses=[{'id':'u1','semantic':'same','received':'company'}, {'id':'u2','semantic':'same','received':'alone'}]
        pair={'uses':uses};before=deepcopy(pair)
        def ingredient(a,f,u):return {'exercise_use_ref':u['id'],'meaning':u['semantic'],'received':u['received'],
            'acquisition_apprehension_ancestry':{'sources':['earlier attention']}}
        with patch.object(hf,'_exercise_ingredient_offer',side_effect=ingredient):
            q=hf._compared_exercise_ingredients({}, {},pair)
        self.assertEqual([i['received'] for i in q['historical_ingredients']],['company','alone'])
        self.assertEqual([i['meaning'] for i in q['historical_ingredients']],['same','same'])
        self.assertEqual(q['acquisition_apprehension_ancestry'],{'sources':['earlier attention']})
        self.assertTrue(all('acquisition_apprehension_ancestry' not in i for i in q['historical_ingredients']))
        self.assertEqual(pair,before)

    def test_complete_pairs_before_optional_ancestry(self):
        packet={'existing':'retain'};a=offer('a','x'*4000);b=offer('b')
        base={'existing':'retain','historically_possible_compared_formed_exercises':[offer('a'),b]}
        cap=len(canonical(base).encode('utf-8'));before=deepcopy((packet,a,b))
        q=hf.attach_compared_formed_exercises(packet,[a,b],raw_cap=cap)
        self.assertEqual(q,base);self.assertEqual((packet,a,b),before)
        self.assertEqual(hf.attach_compared_formed_exercises(packet,[a,b],raw_cap=1),packet)
        self.assertEqual(hf.attach_compared_formed_exercises(q,[a,b]),q)

    def test_optional_ancestry_when_capacity(self):
        packet={};a=offer(ancestry={'sources':['history']});q=hf.attach_compared_formed_exercises(packet,[a])
        self.assertEqual(q['historically_possible_compared_formed_exercises'],[a])
        self.assertEqual(packet,{})

    def test_exact_issued_pair_only(self):
        packet=hf.attach_compared_formed_exercises({},[offer()]);hf.require_issued_compared_formed_exercises([candidate()],packet)
        for k,v in [('compared_formed_exercise_ref','omitted'),('private_comparison_ref','other'),
                    ('source_form_refs',['other']),('prior_episode_refs',['two','one'])]:
            c=candidate();c['formation_basis'][k]=v
            with self.assertRaisesRegex(ValueError,'UNISSUED_COMPARED_FORM_EXERCISES'):
                hf.require_issued_compared_formed_exercises([c],packet)
        with self.assertRaises(ValueError):hf.require_issued_compared_formed_exercises([candidate()],{})
        hf.require_issued_compared_formed_exercises([{'kind':'ADD_FORM','formation_basis':{}}],{})


if __name__=='__main__':unittest.main()
