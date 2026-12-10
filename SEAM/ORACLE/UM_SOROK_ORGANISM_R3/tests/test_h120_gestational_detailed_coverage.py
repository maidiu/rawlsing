"""Synthetic incumbent-ledger receipt discriminators; not native runtime."""
import unittest
from copy import deepcopy
from um_sorok_organism.ordinary_life import gestational_beat_receipt,gestational_course
from um_sorok_organism.historical_parent_bridge import birth_from_gestational_course
from um_sorok_organism.types import newborn
from test_h119_gestational_body_sources import scenario


def fixture():
    w,s,sha,_=scenario(.5,gap=True);w['id']='w1'
    prior=deepcopy(w);prior['clock']=5;w['clock']=6
    mother=newborn('m','Mother');mother['role']='adult';mother['body']['nutrition']=.49
    after=deepcopy(mother);after['body']['nutrition']=.48
    actual={'clock':6,'actor':'f','action':'FEED','status':'PERFORMED','primary_occurrence_cue_ref':'c1'}
    w['public_history']=[deepcopy(actual)]
    receipt=gestational_beat_receipt(prior,w,mother,after,'f',actual)
    event={'id':'evt_test','world_id':'w1','clock':6,'kind':'ACTOR_LIFE_TRANSITION','actor_id':'f',
        'envelope':{'world':'w1','clock':6,'kind':'ACTOR_LIFE_TRANSITION','actor':'f',
            'payload':{'actual':actual,'gestational_body_beat':receipt}}}
    w['clock']=9
    return w,s,sha,prior,mother,after,event


class GestationalDetailedCoverage(unittest.TestCase):
    def test_actual_other_changes_body_not_own_activity(self):
        w,s,sha,prior,mother,after,e=fixture()
        row=e['envelope']['payload']['gestational_body_beat']
        self.assertFalse(row['maternal_primary_activity'])
        self.assertTrue(row['maternal_subjective_participation_not_inferred'])
        self.assertEqual(gestational_course(w)['unknown_intervals'],[[5,6]])
        result=gestational_course(w,[e])
        self.assertEqual(result['covered_period_clock_units'],5)
        self.assertEqual(result['covered_detailed_clock_units'],1)
        self.assertEqual(result['covered_clock_units'],6)
        self.assertEqual(result['unknown_intervals'],[])
        child,family=birth_from_gestational_course(w,s,sha,[e])
        self.assertEqual(child['body']['nutrition'],.58)
        self.assertEqual(family['birth']['gestational_context']['covered_clock_units'],6)
    def test_unaffected_other_not_coverage(self):
        w,s,sha,prior,mother,after,e=fixture();w['clock']=6
        self.assertIsNone(gestational_beat_receipt(prior,w,mother,mother,'f',e['envelope']['payload']['actual']))
    def test_mismatched_actual_and_duplicate(self):
        w,s,sha,prior,mother,after,e=fixture()
        bad=deepcopy(e);bad['envelope']['payload']['actual']['action']='REST'
        with self.assertRaises(ValueError):gestational_course(w,[bad])
        with self.assertRaisesRegex(ValueError,'OVERLAP'):gestational_course(w,[e,e])
    def test_tampered_maternal_body(self):
        w,s,sha,prior,mother,after,e=fixture()
        e['envelope']['payload']['gestational_body_beat']['body_after']['nutrition']=.99
        with self.assertRaises(ValueError):gestational_course(w,[e])
