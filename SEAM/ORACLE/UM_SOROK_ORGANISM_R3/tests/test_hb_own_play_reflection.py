"""Direct own-play reflective entrance; no synthetic received-Other memory.

This test intentionally controls only the complete ancestral investment
standing gate, and separately uses the real current own-course receipt reader.
It is not a claim of actual trial, play, private comparison or new affect.
"""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism.types import stable_id,digest
from um_sorok_organism.ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
from um_sorok_organism.material_investments import _performed_material_course
from um_sorok_organism.reflective_regulation import _historical_material_investment_object

def fixture():
    a={'id':'a','projects':[],'evidence_paths':[],'lived_genesis_episodes':[],
       'participation_history':[],'object_encounters':[],'material_investments':[]}
    op=sorted(MATERIAL_PLAY_ACTIVITIES)[0];obj='material';ev='event';ex='experience';sign='sign';option='option'
    variation={'act_ref':'variation','surface':{'mark':'blue'},'source_actor_as_received':'a',
               'modality':'visual','not_own_act_or_other_motive_inferred':True}
    rec={'id':stable_id('object_experience',{'actor':'a','event':ev,'cue':sign,'object':obj}),
        'actor':'a','event_ref':ev,'experience_ref':ex,'material_object_ref':obj,'perceived_cue_ref':sign,
        'source_kind':'performed_'+op.lower(),'personally_attempted_operation':op,'received_material_variation':variation}
    v={'encounter_ref':rec['id'],'encounter_digest':digest(rec),'experience_ref':ex,'event_ref':ev,
       'own_attempt_as_felt':op,'received_material_variation':variation}
    terms={'activity':op,'activity_object_ref':obj}
    request={'operation':op,'material_object_ref':'actual-play-target','addressed_party_ref':None}
    p={'event':ev,'experience_ref':ex,'own_action':op,'selected_project_refs':[],
       'practical_option_ref':option,'received_cue_refs':[sign],
       'selected_material_play_course_analytic_only':{'option_id':option,'selection_status':'ACTOR_POLICY_PRACTICAL_ATTEMPT',
            'occasion_terms':terms,'world_request':request},
       'lived_affect_signs_analytic_only':[{'ref':sign,'kind':rec['source_kind'],'source_actor':'a','tags':['play']}]}
    ep={'id':stable_id('personally_lived_genesis_episode',{'actor':'a','event':ev,'experience':ex}),
        'actor':'a','event_ref':ev,'experience_ref':ex,'clock':8,'location':'home','actor_felt_attempt':op,
        'unfinished_own_activity':False,'received_sign_refs':[sign],'selected_project_refs':[],
        'selected_practical_option_ref':option}
    part={'id':stable_id('participation',{'actor':'a','event':ev,'experience':ex,'operation':op}),
        'actor':'a','event_ref':ev,'experience_ref':ex,'own_attempted_operation':op,'own_status':'PERFORMED',
        'received_cue_refs':[sign],'experienced_clock':8}
    a['object_encounters'].append(rec);a['evidence_paths'].append(p)
    a['lived_genesis_episodes'].append(ep);a['participation_history'].append(part)
    later=_performed_material_course(a,v,op)
    if not later:raise AssertionError('own course fixture did not qualify')
    r={'id':'investment','actor':'a','origin_event':ev,'experience_ref':ex,'material_object_ref':obj,
       'source_personal_encounter_refs':[rec['id']], 'orientation':'SUSTAIN','status':'ACTIVE',
       'material_play_investment_basis':{'actor':'a','material_object_ref':obj,'origin_event':ev,
           'origin_experience_ref':ex,'later_independent_course':later}}
    a['material_investments'].append(r)
    return a,{'origin':[ev],'experience':ex,'cue_terms':['play']},r

class HBOwnPlayReflection(unittest.TestCase):
    def test_own_receipt_and_ancestral_gate(self):
        for case in ('intact','wrong_memory','foreign_sign','wrong_play_op','lost_participation',
                     'lost_selection','other_basis','mixed_basis','broken_ancestry','no_object_now'):
            with self.subTest(case=case):
                a,m,r=fixture();original=deepcopy(r);op=r['material_play_investment_basis']['later_independent_course']['encounter']['own_attempt_as_felt']
                if case=='wrong_memory':m['cue_terms']=['unrelated']
                elif case=='foreign_sign':a['evidence_paths'][0]['lived_affect_signs_analytic_only'][0]['source_actor']='other'
                elif case=='wrong_play_op':r['material_play_investment_basis']['later_independent_course']['encounter']['own_attempt_as_felt']='INSPECT'
                elif case=='lost_participation':a['participation_history']=[]
                elif case=='lost_selection':a['evidence_paths'][0].pop('selected_material_play_course_analytic_only')
                elif case=='other_basis':r['material_play_reconstitution_basis']=r.pop('material_play_investment_basis')
                elif case=='mixed_basis':r['material_variation_basis']=[]
                elif case=='no_object_now':a['location']='away'
                # Controlled full-ancestry result. It must not substitute for
                # actual own-course and memory cue qualification.
                with patch('um_sorok_organism.material_investments.material_investment_standing',
                    side_effect=lambda owner,record:record==original and case!='broken_ancestry'):
                    obj=_historical_material_investment_object(a,m,r['id'])
                if case in ('intact','no_object_now'):
                    self.assertEqual(obj['origin_own_material_play']['operation'],op)
                    self.assertEqual(obj['investment_digest'],digest(r))
                    self.assertNotIn('world_request',obj['origin_own_material_play'])
                    self.assertNotIn('occasion_terms',obj['origin_own_material_play'])
                    self.assertNotIn('origin_inspection',obj)
                else:self.assertIsNone(obj)

    def test_receiving_affect_branch_keeps_play_and_inspection_distinct(self):
        from um_sorok_organism.expectation_afterlife import _lived_affect_basis
        from test_hb_reciprocal_reflection import fixture as reciprocal_fixture
        for source in ('own_play','inspection'):
            for case in ('intact','wrong_sign_kind','foreign_sign','lost_origin','two_anchors',
                         'future_origin','nonlimited_language','extra_affect','parent'):
                with self.subTest(source=source,case=case):
                    if source=='own_play':
                        a,m,investment=fixture()
                        with patch('um_sorok_organism.material_investments.material_investment_standing',
                                   return_value=True):
                            obj=_historical_material_investment_object(a,m,investment['id'])
                        origin_key='origin_own_material_play'
                    else:
                        a,m,investment=reciprocal_fixture()
                        obj=_historical_material_investment_object(a,m,investment['id'])
                        origin_key='origin_inspection'
                    self.assertIsNotNone(obj)
                    origin=obj[origin_key]
                    event,experience='comparison-event','comparison-experience'
                    p={'event':event,'experience_ref':experience}
                    e={'event_ref':event,'experience_ref':experience,'clock':100,'location':'home'}
                    comparison={'id':'comparison','event_ref':event,'experience_ref':experience,'clock':100,
                        'realization_mode':'ACTOR_LIMITED_SELF_LANGUAGE',
                        'comparison_sources':[{'option':{'material_investment_object':obj,
                            'memory_event_ref':origin['event_ref'],'memory_experience_ref':origin['experience_ref']}},{'option':{}}]}
                    prior=next(q for q in a['evidence_paths'] if q['event']==origin['event_ref'])
                    if case=='wrong_sign_kind':prior['lived_affect_signs_analytic_only'][0]['kind']='unrelated'
                    elif case=='foreign_sign':prior['lived_affect_signs_analytic_only'][0]['source_actor']='other'
                    elif case=='lost_origin':a['evidence_paths'].remove(prior)
                    elif case=='two_anchors':
                        obj['origin_inspection' if source=='own_play' else 'origin_own_material_play']=deepcopy(origin)
                    elif case=='future_origin':origin['clock']=101
                    elif case=='nonlimited_language':comparison['realization_mode']='OTHER'
                    elif case=='extra_affect':comparison['comparison_sources'][1]['option']['affect_ref']='other'
                    # Control the already qualified comparison boundary, not
                    # the consumer's own actual origin receipt or cue reader.
                    with patch('um_sorok_organism.expectation_afterlife._comparison_record',return_value=comparison):
                        b=_lived_affect_basis(a,(p,e),'PRIVATE_COMPARISON',comparison='comparison',
                                             parent='other' if case=='parent' else None)
                    if case=='intact':
                        self.assertEqual(b['material_investment_object'],obj)
                        self.assertTrue(b['not_automatic_material_revision_or_end'])
                        self.assertTrue(b['cue_terms'])
                    else:self.assertIsNone(b)

if __name__=='__main__':unittest.main()
