"""Older source-qualified conjunction is an optional associative opportunity.
Direct source-shaped receipt fixture, not an actual joined runtime.
"""
import unittest
from copy import deepcopy
from um_sorok_organism.relational_metabolism import (
    freeze_situated_coactivation,possible_coactivation_motifs,_coactivation_motif_standing)

def fixture():
    a={'id':'a','forms':{
        'one':{'id':'one','actor':'a','origin':['origin1'],'enables':['REST']},
        'two':{'id':'two','actor':'a','origin':['origin2'],'enables':[]},
        'target':{'id':'target','actor':'a','origin':['origin3'],'enables':[]}},
        'evidence_paths':[]}
    def receive(i,refs,site='home'):
        ev,ex='event'+str(i),'exp'+str(i)
        prior={'location':site,'clock':2*i,'recruited_form_refs':refs,'reached_inhibited_form_refs':[]}
        experience={'actor':'a','location':site,'clock':2*i+1,'ref':ex,'participated':True,
                    'perceived_cues':[{'id':'sign'+str(i)}]}
        r=freeze_situated_coactivation(a,prior,experience,ev)
        p={'event':ev,'experience_ref':ex,'received_cue_refs':['sign'+str(i)],
           'pre_event_affective_recruitment_analytic_only':refs,
           'situated_coactivation_analytic_only':r}
        return p,experience,ev
    p,_,_=receive(1,['one','two','target']);a['evidence_paths'].append(p)
    for i in range(2,45):
        a['evidence_paths'].append({'event':'irrelevant'+str(i),'experience_ref':'other'+str(i)})
    p,e,ev=receive(45,['one','two']);a['evidence_paths'].append(p)
    return a,e,ev,receive

class HBOlderConjunction(unittest.TestCase):
    def test_old_conjunction_recruits_a_distinct_historical_affective_target(self):
        a,e,ev,_=fixture();snap=deepcopy(a)
        rows=possible_coactivation_motifs(a,e,ev)
        self.assertEqual(len(rows),1)
        b=rows[0]
        self.assertEqual(b['earlier_receipt_ref'],a['evidence_paths'][0]['situated_coactivation_analytic_only']['id'])
        self.assertEqual(b['earlier_direct_associative_targets'],['target'])
        motif={'source_forms':['one','two'],'locations':['home'],'cue_terms':[],
               'effects':[{'kind':'RECRUIT_FORM','target_form':'target'}],
               'origin':[ev],'experience_ref':e['ref'],'coactivation_origin':b}
        self.assertTrue(_coactivation_motif_standing(a,motif))
        self.assertEqual(a,snap)
        a['evidence_paths'].pop(0)
        self.assertFalse(possible_coactivation_motifs(a,e,ev))
        self.assertFalse(_coactivation_motif_standing(a,motif))

    def test_recent_prefix_and_exact_sources(self):
        a,e,ev,receive=fixture()
        p,_,_=receive(44,['one','two'])
        a['evidence_paths'].insert(-1,p)
        rows=possible_coactivation_motifs(a,e,ev)
        self.assertEqual(len(rows),2)
        self.assertEqual(rows[0]['earlier_receipt_ref'],p['situated_coactivation_analytic_only']['id'])
        self.assertEqual(rows[1]['earlier_direct_associative_targets'],['target'])
        a['forms']['two']['origin']=['changed']
        self.assertEqual(possible_coactivation_motifs(a,e,ev),[])

    def test_ambiguous_older_source_does_not_issue(self):
        a,e,ev,_=fixture()
        a['evidence_paths'].insert(0,deepcopy(a['evidence_paths'][0]))
        self.assertEqual(possible_coactivation_motifs(a,e,ev),[])

if __name__=='__main__':unittest.main()
