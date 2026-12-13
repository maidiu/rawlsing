"""HA LVIII: projection court with synthetic composed reads, not native life."""
from copy import deepcopy
import unittest
from um_sorok_organism.prospective_course_selection import _situated_course_context


class ProspectiveParticularity(unittest.TestCase):
    def setUp(self):
        self.w={'clock':10,'routine_source_registry':{}}
        self.a={'id':'a'}
        self.q={'project_ref':'p','operation':'SING','source_ref':'r'}
        self.alt={'actor':'a','as_of_clock':10,'project_id':'p','operation':'SING',
                  'option_id':'actual-p','binding_status':'NO_ADDRESSED_PARTY',
                  'world_request':{'operation':'SING','addressed_party_ref':None,'material_object_ref':None},
                  'course_affective_organizations':[{'id':'a1','course_orientation':'APPROACH'},
                                                   {'id':'a2','course_orientation':'WITHHOLD'}],
                  'course_psychodynamic_status':'UNRESOLVED_CONTRADICTION'}
        self.o={'project_courses':[{'project_id':'p','object':'music','motive_hypothesis':'private pleasure'},
                                   {'project_id':'q','object':'wages','motive_hypothesis':'money'}],
                'practical_alternatives':[self.alt]}

    def read(self):
        before=deepcopy((self.w,self.a,self.q,self.o))
        x=_situated_course_context(self.w,self.a,self.q,self.o)
        self.assertEqual(before,(self.w,self.a,self.q,self.o))
        return x

    def test_differentiated_same_operation(self):
        x=self.read()
        self.assertEqual(x['available_project_course']['motive_hypothesis'],'private pleasure')
        self.assertEqual(len(x['situated_course_alternatives'][0]['course_affective_organizations']),2)
        self.q['project_ref']='q'
        x=self.read()
        self.assertEqual(x['available_project_course']['object'],'wages')
        self.assertNotIn('situated_course_alternatives',x)

    def test_exact_dyad_not_solo(self):
        self.q['known_company_refs']=['b']
        self.assertNotIn('situated_course_alternatives',self.read())
        self.alt['binding_status']='QUALIFIED_AS_PRESENT'
        self.alt['world_request']['addressed_party_ref']='b'
        self.assertIn('situated_course_alternatives',self.read())
        self.alt['singing_course_context']={'kind':'UNPAID_SINGING'}
        self.assertNotIn('situated_course_alternatives',self.read())
        del self.alt['singing_course_context']
        self.q['known_company_refs']=['b','c']
        self.assertNotIn('situated_course_alternatives',self.read())

    def test_foreign_stale_object_or_unbound(self):
        for key,value in [('actor','b'),('as_of_clock',9),('binding_status','UNBOUND_PARTY_NOT_PRESENT')]:
            old=self.alt[key];self.alt[key]=value
            self.assertNotIn('situated_course_alternatives',self.read())
            self.alt[key]=old
        self.alt['world_request']['material_object_ref']='another-object'
        self.assertNotIn('situated_course_alternatives',self.read())

    def test_care_own_recipient(self):
        self.q['operation']=self.alt['operation']=self.alt['world_request']['operation']='CARE'
        self.alt['binding_status']='QUALIFIED_AS_PRESENT'
        self.alt['world_request']['addressed_party_ref']='b'
        self.assertNotIn('situated_course_alternatives',self.read())
        self.w['routine_source_registry']['r']={'actor':'a','process':{'source_ref':'r','routine_project_ref':'p','recipient':'b'}}
        self.assertIn('situated_course_alternatives',self.read())
        self.w['routine_source_registry']['r']['process']['recipient']='c'
        self.assertNotIn('situated_course_alternatives',self.read())

    def test_no_project_and_ambiguous_project(self):
        self.q['project_ref']=None
        self.assertEqual(self.read(),{})
        self.q['project_ref']='p'
        self.o['project_courses'].append(self.o['project_courses'][0])
        self.assertEqual(self.read(),{})

if __name__=='__main__':unittest.main()
