"""Own-product reencounter is not knowledge of custody or of another mind.

Native source-shaped historical receipts; no performed runtime here.
"""
import unittest
from copy import deepcopy
from test_hb_reciprocal_reflection import fixture
from um_sorok_organism.historical_productive_reciprocity import (
    possible_own_product_reencounters,possible_reciprocal_material_meanings,
    own_product_reencounter_standing,qualify_own_product_reencounter)
from um_sorok_organism.material_investments import (
    admit_material_investment,material_investment_standing,standing_material_investments,
    _revisable_material_basis)
from um_sorok_organism.reflective_regulation import _historical_material_investment_object

def scene():
    a,m,r=fixture()
    a['material_investments']=[]
    e={'actor':'maker','own_action':'INSPECT','status':'PERFORMED','ref':'ex6',
       'own_practical_selection':{'world_request':{'material_object_ref':'product'},
            'status':'ACTOR_POLICY_PRACTICAL_ATTEMPT','selected_project_refs':[]},
       'perceived_cues':[{'kind':'performed_inspect','source_actor':'maker',
            'material_object_ref':'product','id':'sign6'}]}
    return a,m,e,r

def cut(a,event):
    for k in ('object_encounters','evidence_paths','participation_history','lived_genesis_episodes'):
        a[k]=[q for q in a[k] if q.get('event_ref',q.get('event'))!=event]

def offers(a,e):
    return possible_own_product_reencounters(a,e,'ev6')

class HBOwnProductReencounter(unittest.TestCase):
    def test_distinct_historical_entrance(self):
        for case in ('complete_custody','missing_return','missing_acceptance','no_production',
                     'no_earlier_inspection','no_current_receipt','wrong_actor','not_performed',
                     'trial','project','foreign_sign','unchanged_appearance','no_selected_course'):
            with self.subTest(case=case):
                a,m,e,r=scene()
                if case=='missing_return':cut(a,'ev5')
                elif case=='missing_acceptance':cut(a,'ev4')
                elif case=='no_production':cut(a,'ev1')
                elif case=='no_earlier_inspection':cut(a,'ev2')
                elif case=='no_current_receipt':cut(a,'ev6')
                elif case=='wrong_actor':e['actor']='borrower'
                elif case=='not_performed':e['status']='BLOCKED'
                elif case=='trial':e['own_practical_selection']['possible_end_trial']='trial'
                elif case=='project':e['own_practical_selection']['selected_project_refs']=['project']
                elif case=='foreign_sign':e['perceived_cues'][0]['source_actor']='borrower'
                elif case=='unchanged_appearance':
                    a['object_encounters'][-1]['received_public_description']='visible material appearance: apparently_sound'
                elif case=='no_selected_course':e['own_practical_selection']={}
                before=deepcopy(a)
                rows=offers(a,e)
                self.assertEqual(bool(rows),case in ('missing_return','missing_acceptance'))
                if case=='complete_custody':self.assertEqual(len(possible_reciprocal_material_meanings(a,e,'ev6')),1)
                if rows:
                    self.assertTrue(rows[0]['custody_and_cause_not_established'])
                    self.assertNotIn('personally_received_return_ref',rows[0])
                self.assertEqual(a,before)

    def test_admit_stand_recruit_reflect_and_requalify(self):
        a,m,e,r=scene();cut(a,'ev5')
        offer=offers(a,e)[0]
        c={'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':'product','orientation':'SUSTAIN',
           'personal_meaning':'This has changed; I would still like to keep it usable.',
           'own_product_reencounter_basis_ref':offer['basis_ref']}
        b=qualify_own_product_reencounter(a,e,'ev6',c)
        self.assertTrue(own_product_reencounter_standing(a,b))
        for k in ('material_variation_basis','material_play_investment_basis','material_play_reconstitution_basis',
                  'material_revision_basis_ref','open_material_basis_ref','reciprocal_material_basis_ref'):
            with self.subTest(mixed=k):
                before=deepcopy(a)
                with self.assertRaisesRegex(ValueError,'OWN_PRODUCT_REENCOUNTER_MIXED_BASIS'):
                    admit_material_investment(a,e,'ev6',{**c,k:{}})
                self.assertEqual(a,before)
        admit_material_investment(a,e,'ev6',c)
        r=a['material_investments'][0]
        self.assertTrue(material_investment_standing(a,r))
        self.assertEqual(_revisable_material_basis(r),('workshop',6))
        self.assertEqual(standing_material_investments(a,{'product'},'workshop'),[r])
        self.assertEqual(standing_material_investments(a,{'product'},'home'),[])
        self.assertEqual(standing_material_investments(a,set(),'workshop'),[])
        self.assertFalse(offers(a,e))
        reflection=_historical_material_investment_object(a,m,r['id'])
        self.assertEqual(reflection['investment_ref'],r['id'])
        for event in ('ev1','ev2','ev6'):
            bad=deepcopy(a);cut(bad,event)
            self.assertFalse(material_investment_standing(bad,bad['material_investments'][0]))
        for k in ('material_play_investment_basis','material_play_reconstitution_basis','material_variation_basis'):
            bad=deepcopy(a);mixed=bad['material_investments'][0];mixed[k]={}
            self.assertFalse(material_investment_standing(bad,mixed))
            self.assertIsNone(_revisable_material_basis(mixed))
        self.assertTrue(material_investment_standing(a,r))

if __name__=='__main__':unittest.main()
