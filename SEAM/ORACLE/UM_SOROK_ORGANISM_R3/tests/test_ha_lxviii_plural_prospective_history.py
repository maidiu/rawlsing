"""HA LXVIII exact projection and source severance (synthetic owner witnesses).
Native H86 separately exercises actual ensemble formation and period settlement.
"""
from copy import deepcopy
import unittest
from unittest.mock import patch
from um_sorok_organism.prospective_course_selection import _particular_company_history,_situated_course_context
from um_sorok_organism.routine_sources import LIVED_CLASS


class ParticularCompanyHistory(unittest.TestCase):
    def setUp(self):
        g=['a','b','c'];xs=[];paths=[];episodes=[];parts=[]
        for i in (1,2,3):
            x={'actor':'a','project_ref':'p','operation':'SING','location':'hall','clock':i,
               'event_ref':f'e{i}','experience_ref':f'x{i}','ensemble_occurrence_ref':f'g{i}',
               'coactivity_group':g}
            xs.append(x);refs=[f'b{i}',f'c{i}']
            paths.append({'event':x['event_ref'],'experience_ref':x['experience_ref'],'own_action':'SING',
                'routine_exercise_analytic_only':x,'received_cue_refs':refs,
                'lived_affect_signs_analytic_only':[{'ref':v,'kind':'performed_sing','source_actor':v[0],
                    'tags':['sing']} for v in refs]})
            episodes.append({'id':f'ep{i}','event_ref':x['event_ref'],'experience_ref':x['experience_ref'],
                'actor':'a','clock':i,'location':'hall','actor_felt_attempt':'SING',
                'selected_project_refs':['p'],'received_sign_refs':refs,
                'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'})
            parts.append({'actor':'a','event_ref':x['event_ref'],'experience_ref':x['experience_ref'],
                'own_attempted_operation':'SING','own_status':'PERFORMED'})
        r={'id':'r','actor':'a','project_ref':'p','operation':'SING','location':'hall',
           'coactivity_group':g,'admitted_clock':3,'through_clock':90,
           'basis':{'coactivity_group':g,'exercises':xs}}
        self.a={'id':'a','projects':[{'id':'p','recurrent_routines':[r]}],
                'evidence_paths':paths,'lived_genesis_episodes':episodes,'participation_history':parts,
                'memories':[{'id':'m','origin':['e2'],'experience':'x2','status':'ACTOR_ACCESSIBLE',
                    'content':'I liked the sound of us together.','cue_terms':['sing']}]}
        self.w={'clock':10,'routine_source_registry':{'r':{'id':'r','actor':'a','operation':'SING',
            'location':'hall','evidence_class':LIVED_CLASS,'from_clock':3,'through_clock':90,
            'basis_event_refs':['e1','e2','e3'],'process':{'actor':'a','source_ref':'r','operation':'SING',
                'location':'hall','routine_project_ref':'p','mode':'PLURAL_COMPONENT_PRACTICE','coactivity_group':g}}}}
        self.q={'actor':'a','project_ref':'p','source_ref':'r','operation':'SING','location':'hall',
                'start_clock':10,'days':2,'kind':'QUALIFIED_ROUTINE_PRACTICE','known_company_refs':['b','c']}
        self.o={'project_courses':[{'project_id':'p','object':'sing'}],
                'practical_alternatives':[{'project_id':'p','course_affective_organizations':[{'id':'solo'}]}]}

    def read(self):
        before=deepcopy((self.w,self.a,self.q))
        with patch('um_sorok_organism.routine_sources._qualify_plural_course_anchors'),patch(
                'um_sorok_organism.historical_memory_access.restored_access_qualified',return_value=True):
            out=_particular_company_history(self.w,self.a,self.q)
        self.assertEqual(before,(self.w,self.a,self.q));return out

    def test_particular_meaning_and_no_solo_borrowing(self):
        x=self.read();self.assertEqual(len(x['own_particular_occasions']),3)
        self.assertEqual(x['own_particular_occasions'][1]['accessible_occasion_memories'][0]['memory_ref'],'m')
        with patch('um_sorok_organism.routine_sources._qualify_plural_course_anchors'),patch(
                'um_sorok_organism.historical_memory_access.restored_access_qualified',return_value=True):
            result=_situated_course_context(self.w,self.a,self.q,self.o)
        self.assertEqual(result['own_particular_company_history'],x)
        self.assertNotIn('situated_course_alternatives',result)

    def test_wrong_roster_foreign_choice_missing_personal_receipt(self):
        for field,value in [('known_company_refs',['b','d']),('actor','b'),('start_clock',9)]:
            old=self.q[field];self.q[field]=value;self.assertIsNone(self.read());self.q[field]=old
        old=deepcopy(self.a)
        self.a['evidence_paths'][0]['received_cue_refs']=['b1'];self.assertIsNone(self.read())
        self.a=deepcopy(old);self.a['participation_history'].pop();self.assertIsNone(self.read())
        self.a=deepcopy(old);self.a['memories'][0]['status']='DORMANT'
        self.assertNotIn('accessible_occasion_memories',self.read()['own_particular_occasions'][1])
        self.a=old;self.assertIsNotNone(self.read())

    def test_objective_owner_refusal_not_overridden(self):
        with patch('um_sorok_organism.routine_sources._qualify_plural_course_anchors',side_effect=ValueError('cut')):
            self.assertIsNone(_particular_company_history(self.w,self.a,self.q))
