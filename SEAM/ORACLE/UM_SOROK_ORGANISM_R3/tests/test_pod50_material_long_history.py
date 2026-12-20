"""POD50: constructed native receipt chains, root open-source gate isolated.

All later path/participation/encounter, selected exercise and investment
identities are native. The root's pre-POD43 open history is intentionally
mocked: this is a standing/complexity test, not a lived runtime trajectory.
"""
import copy
import unittest
from unittest.mock import patch
from um_sorok_organism.types import GRADE,digest,stable_id
from um_sorok_organism.material_investments import (material_investment_standing,
    _material_standing_reader,open_material_revision_sources)


def history(depth):
    actor={'id':'a','material_investments':[],'lived_genesis_episodes':[],
           'evidence_paths':[],'object_encounters':[],'participation_history':[]}
    def occurrence(clock,op):
        event='event:'+str(clock);exp='experience:'+str(clock);sign='sign:'+str(clock);option='option:'+str(clock)
        eid=stable_id('personally_lived_genesis_episode',{'actor':'a','event':event,'experience':exp})
        oid=stable_id('object_experience',{'actor':'a','event':event,'cue':sign,'object':'o'})
        actor['lived_genesis_episodes'].append({'id':eid,'actor':'a','clock':clock,'location':'home',
            'event_ref':event,'experience_ref':exp,'actor_felt_attempt':op,
            'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE','selected_possible_end_trial_ref':None,
            'selected_project_refs':[],'selected_practical_option_ref':option,'received_sign_refs':[sign]})
        path={'event':event,'experience_ref':exp,'own_action':op,'practical_option_ref':option,
              'received_cue_refs':[sign],'lived_affect_signs_analytic_only':[{'ref':sign,'kind':'performed_'+op.lower()}]}
        actor['evidence_paths'].append(path)
        actor['object_encounters'].append({'id':oid,'actor':'a','event_ref':event,'experience_ref':exp,
              'material_object_ref':'o','perceived_cue_ref':sign,'source_kind':'performed_'+op.lower(),
              'personally_attempted_operation':op})
        actor['participation_history'].append({'actor':'a','event_ref':event,'experience_ref':exp,
             'own_attempted_operation':op,'own_status':'PERFORMED'})
        return {'episode_ref':eid,'clock':clock,'location':'home','encounter_ref':oid,'event_ref':event,
             'experience_ref':exp,'sign_ref':sign,'operation':op,'trial_ref':None,'option_ref':option},path
    def record(occ,orientation,field,basis):
        rid=stable_id('material_investment',{'actor':'a','event':occ['event_ref'],'object':'o',
                 'orientation':orientation,'source':occ['encounter_ref']})
        r={'id':rid,'actor':'a','material_object_ref':'o','orientation':orientation,'origin_event':occ['event_ref'],
           'experience_ref':occ['experience_ref'],'source_personal_encounter_refs':[occ['encounter_ref']],
           'status':'ACTIVE','personal_meaning':'historically changed meaning',field:basis}
        actor['material_investments'].append(r);return r
    root,_=occurrence(1,'INSPECT');parent=record(root,'SUSTAIN','open_material_basis',{
        'material_object_ref':'o','location':'home','later_inspection':root})
    for i in range(depth):
        op='REPAIR' if parent['orientation']=='SUSTAIN' else 'INSPECT'
        exercise,path=occurrence(2*i+2,op)
        b={'actor':'a','object_ref':'o','location':'home','as_of_clock':exercise['clock']-1,
            'option_ref':exercise['option_ref'],'investment_ref':parent['id'],'investment_digest':digest(parent),
            **({'operation':op} if op!='REPAIR' else {}),'not_a_causal_self_explanation':True}
        b={'id':stable_id('selected_open_material_exercise',b),**b};path['selected_open_material_exercise_analytic_only']=b
        later,_=occurrence(2*i+3,'INSPECT')
        x={'actor':'a','material_object_ref':'o','location':'home','prior_investment_ref':parent['id'],
           'prior_investment_digest':digest(parent),'selected_exercise':copy.deepcopy(b),
           ('actual_repair' if op=='REPAIR' else 'actual_inspection_exercise'):exercise,'later_inspection':later,
           'not_automatic_satisfaction_or_verified_causal_explanation':True,'grade':GRADE}
        x={'id':stable_id('open_material_revision_basis',x),**x}
        parent=record(later,'WITHHOLD' if op=='REPAIR' else 'SUSTAIN','material_revision_basis',x)
    return actor


class MaterialLongHistory(unittest.TestCase):
    @patch('um_sorok_organism.functional_correspondence.open_material_meaning_standing',return_value=True,create=True)
    def test_beyond_recursive_depth_and_reuse_within_one_read(self,root):
        a=history(1100);rs=a['material_investments'];read=_material_standing_reader(a)
        self.assertTrue(read(rs[-1]));self.assertTrue(all(read(r) for r in reversed(rs)))
        self.assertEqual(root.call_count,1)
        self.assertEqual(len(rs),1101)
    @patch('um_sorok_organism.functional_correspondence.open_material_meaning_standing',return_value=True,create=True)
    def test_cut_restores_valid_prefix_and_does_not_survive_new_read(self,root):
        a=history(8);rs=a['material_investments'];before=copy.deepcopy(rs)
        self.assertTrue(material_investment_standing(a,rs[-1]));b=rs[5]['material_revision_basis']
        source=b['actual_repair']['event_ref'] if 'actual_repair' in b else b['actual_inspection_exercise']['event_ref']
        a['participation_history']=[r for r in a['participation_history'] if r['event_ref']!=source]
        read=_material_standing_reader(a)
        self.assertTrue(all(read(r) for r in rs[:5]));self.assertTrue(all(not read(r) for r in rs[5:]))
        self.assertEqual(rs,before)
    @patch('um_sorok_organism.functional_correspondence.open_material_meaning_standing',return_value=True,create=True)
    def test_exact_basis_and_duplicate_parent_ref_are_not_substitutable(self,root):
        a=history(4);rs=a['material_investments'];end=rs[-1]
        basis=end['material_revision_basis']
        offered=open_material_revision_sources(a,end['origin_event'],end['experience_ref'])
        self.assertIn(basis,offered)
        forged=copy.deepcopy(end);forged['material_revision_basis']['id']='unissued'
        self.assertFalse(material_investment_standing(a,forged))
        a['material_investments'].append(copy.deepcopy(rs[-2]))
        self.assertFalse(material_investment_standing(a,end))
