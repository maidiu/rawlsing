"""HA LXI: qualified-comparison boundary fixture, no actual selected WAIT."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism.expectation_afterlife import (
    _lived_affect_basis,_lived_affect_scope,particular_received_affect_solicited)


def fixture():
    a={'id':'a'}
    e={'clock':20,'event_ref':'reflection','experience_ref':'private','location':'away'}
    opts=[]
    for n,loc,kind in [(1,'home','performed_turn_object'),(2,'workshop','performed_sing')]:
        w={'actor':'a','source_actor':'b','clock':n,'event_ref':f'ev{n}',
           'experience_ref':f'ex{n}','memory_ref':f'm{n}','sign_ref':f's{n}',
           'location':loc,'sign_kind':kind}
        opts.append({'actor':'a','as_of_clock':19,'affect_ref':None,'memory_ref':w['memory_ref'],
                     'memory_event_ref':w['event_ref'],'memory_experience_ref':w['experience_ref'],
                     'historical_received_cue_refs':[w['sign_ref']],'received_event_memory':w})
    r={'id':'comparison','actor':'a','event_ref':'reflection','experience_ref':'private','clock':20,
       'realization_mode':'ACTOR_LIMITED_SELF_LANGUAGE','comparison_sources':[{'option':q} for q in opts]}
    return a,e,r


class ParticularReceivedAffect(unittest.TestCase):
    def basis(self,a,e,r):
        before=deepcopy((a,e,r))
        with patch('um_sorok_organism.expectation_afterlife._comparison_record',return_value=r):
            b=_lived_affect_basis(a,({},e),'PRIVATE_COMPARISON',comparison='comparison')
        self.assertEqual((a,e,r),before)
        return b

    def test_absent_formation_and_later_particular_recruitment(self):
        a,e,r=fixture();b=self.basis(a,e,r)
        self.assertIsNotNone(b);scope=b['particular_received_comparison_scope']
        self.assertEqual(_lived_affect_scope(b),{'locations':['home','workshop'],'counterpart':'b'})
        for loc,other,kind,expected in [
            ('home','b','performed_turn_object',True),('workshop','b','performed_sing',True),
            ('home','c','performed_turn_object',False),('home','b','performed_sing',False),
            ('away','b','performed_sing',False),('home','b','coactor_present',False)]:
            self.assertEqual(particular_received_affect_solicited(scope,loc,[{'source_actor':other,'kind':kind}]),expected)
        self.assertFalse(particular_received_affect_solicited(scope,'home',[]))

    def test_no_unqualified_generic_or_foreign_comparison(self):
        for case in ('legacy','different_other','foreign_memory','future','duplicate','copresence','wrong_selection_clock','wrong_cue'):
            a,e,r=fixture();q=r['comparison_sources'][1]['option'];w=q['received_event_memory']
            if case=='legacy':r.pop('realization_mode')
            elif case=='different_other':w['source_actor']='c'
            elif case=='foreign_memory':w['actor']='c'
            elif case=='future':w['clock']=20
            elif case=='duplicate':w['event_ref']='ev1';q['memory_event_ref']='ev1'
            elif case=='copresence':w['sign_kind']='coactor_present'
            elif case=='wrong_selection_clock':q['as_of_clock']=18
            else:q['historical_received_cue_refs']=['foreign']
            with self.subTest(case=case):self.assertIsNone(self.basis(a,e,r))


if __name__=='__main__':unittest.main()
