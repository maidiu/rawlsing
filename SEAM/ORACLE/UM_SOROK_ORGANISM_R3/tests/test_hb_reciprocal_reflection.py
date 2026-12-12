"""A reciprocal-product concern can itself become an object of reflection.

Direct native-owner fixture, not an actual runtime, memory admission or
successful private comparison. All historical child readers are unmocked.
"""
import unittest
from copy import deepcopy
from um_sorok_organism.types import stable_id, digest
from um_sorok_organism.historical_productive_reciprocity import (
    _own,_received_custody,_basis,reciprocal_basis_standing)
from um_sorok_organism.historical_new_direction import _occurrence
from um_sorok_organism.material_investments import material_investment_standing
from um_sorok_organism.reflective_regulation import _historical_material_investment_object

def fixture():
    a={'id':'maker','projects':[],'evidence_paths':[],'lived_genesis_episodes':[],
       'participation_history':[],'object_encounters':[],'material_investments':[]}
    obj='product';rows=[]
    def add(i,op,description,other=None):
        ev,ex,sign,option='ev'+str(i),'ex'+str(i),'sign'+str(i),'option'+str(i)
        q={'id':stable_id('object_experience',{'actor':'maker','event':ev,'cue':sign,'object':obj}),
           'actor':'maker','event_ref':ev,'experience_ref':ex,'material_object_ref':obj,
           'perceived_cue_ref':sign,'source_kind':'performed_'+op.lower(),
           'personally_attempted_operation':op if other is None else None,
           'received_source_actor':other or 'maker','received_clock':i,'received_location':'workshop',
           'received_public_description':description}
        a['object_encounters'].append(q)
        a['evidence_paths'].append({'event':ev,'experience_ref':ex,'own_action':op if other is None else None,
            'practical_option_ref':option,'received_cue_refs':[sign],
            'lived_affect_signs_analytic_only':[{'ref':sign,'kind':q['source_kind'],'source_actor':other or 'maker','tags':['material_object']}]})
        if other is not None:return _received_custody(a,q,op,other)
        a['lived_genesis_episodes'].append({'id':stable_id('personally_lived_genesis_episode',{'actor':'maker','event':ev,'experience':ex}),
            'actor':'maker','event_ref':ev,'experience_ref':ex,'clock':i,'location':'workshop',
            'actor_felt_attempt':op,'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE',
            'selected_possible_end_trial_ref':None,'selected_project_refs':[],
            'selected_practical_option_ref':option,'selected_addressed_party_ref':'borrower' if op=='OFFER_ARTIFACT_LOAN' else None,
            'received_sign_refs':[sign],'personally_perceived_sign_sources':[{'cue_ref':sign,'source_actor':'maker','kind':q['source_kind']}]})
        a['participation_history'].append({'actor':'maker','event_ref':ev,'experience_ref':ex,
            'own_attempted_operation':op,'own_status':'PERFORMED'})
        return _own(a,q,op)
    rows.append(add(1,'MAKE_OBJECT','produced object'))
    rows.append(add(2,'INSPECT','visible material appearance: apparently_sound'))
    rows.append(add(3,'OFFER_ARTIFACT_LOAN','OFFER_ARTIFACT_LOAN_PERFORMED'))
    rows.append(add(4,'ACCEPT_ARTIFACT_LOAN','ACCEPT_ARTIFACT_LOAN_PERFORMED','borrower'))
    rows.append(add(5,'RETURN_ARTIFACT_LOAN','RETURN_ARTIFACT_LOAN_PERFORMED','borrower'))
    rows.append(add(6,'INSPECT','visible material appearance: visibly_worn'))
    b=_basis(a,obj,rows)
    if not b:raise AssertionError('fixture failed actual reciprocal basis')
    later=b['later_inspection']
    rec={'id':stable_id('material_investment',{'actor':'maker','event':'ev6','object':obj,
            'orientation':'SUSTAIN','source':later['encounter_ref']}),
         'actor':'maker','origin_event':'ev6','experience_ref':'ex6','material_object_ref':obj,
         'source_personal_encounter_refs':[later['encounter_ref']],'orientation':'SUSTAIN','status':'ACTIVE',
         'reciprocal_material_basis':b,'personal_meaning':'This particular thing still matters.'}
    a['material_investments'].append(rec)
    m={'id':'ordinary-memory','origin':['ev6'],'experience':'ex6','cue_terms':['material_object']}
    return a,m,rec

class HBReciprocalReflection(unittest.TestCase):
    def test_exact_reflection_object(self):
        a,m,r=fixture();snap=deepcopy(a)
        self.assertTrue(reciprocal_basis_standing(a,r['reciprocal_material_basis']))
        self.assertTrue(material_investment_standing(a,r))
        obj=_historical_material_investment_object(a,m,r['id'])
        self.assertEqual(obj['investment_ref'],r['id'])
        self.assertEqual(obj['investment_digest'],digest(r))
        self.assertEqual(obj['origin_inspection'],_occurrence(a,'ev6','ex6','INSPECT','product','sign6'))
        self.assertNotIn('receipt_digest',obj['origin_inspection'])
        self.assertNotIn('addressed_party_ref',obj['origin_inspection'])
        self.assertEqual(a,snap)

    def test_qualified_memory_and_full_ancestry(self):
        for case in ('old_origin','wrong_experience','no_material_cue','special_memory','source_cut',
                     'wrong_actor','ambiguous_record','forged_description','mixed_basis','foreign_sign'):
            with self.subTest(case=case):
                a,m,r=fixture()
                if case=='old_origin':m['origin']=['ev2']
                elif case=='wrong_experience':m['experience']='ex2'
                elif case=='no_material_cue':m['cue_terms']=['other']
                elif case=='special_memory':m['private_product_memory']={}
                elif case=='source_cut':a['evidence_paths']=[p for p in a['evidence_paths'] if p['event']!='ev5']
                elif case=='wrong_actor':r['actor']='borrower'
                elif case=='ambiguous_record':a['material_investments'].append(deepcopy(r))
                elif case=='forged_description':r['reciprocal_material_basis']['later_inspection']['description']='invented'
                elif case=='mixed_basis':r['open_material_basis']=r['reciprocal_material_basis']
                elif case=='foreign_sign':a['evidence_paths'][-1]['lived_affect_signs_analytic_only'][0]['source_actor']='borrower'
                self.assertIsNone(_historical_material_investment_object(a,m,r['id']))

if __name__=='__main__':unittest.main()
