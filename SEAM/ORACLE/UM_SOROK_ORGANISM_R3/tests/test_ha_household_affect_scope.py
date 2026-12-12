"""Exact local scope/temporal predicates, not a joined life execution."""
from copy import deepcopy
from types import SimpleNamespace
import unittest
from um_sorok_organism.household_reproduction import household_affect_solicited,household_affect_parent_compatible


def fixtures():
    course={'actor':'a','household_ref':'h','id':'earlier'}
    form={'id':'f','actor':'a','lived_affect':{'basis':{
        'location':'site','clock':4,'own_household_cargo_course':course}}}
    actor={'id':'a','forms':{'f':form}}
    later={'actor':'a','household_ref':'h','id':'later'}
    ep={'clock':8,'location':'site'}
    path={'pre_event_affective_recruitment_analytic_only':['f']}
    access=SimpleNamespace(actor='a',location='site',own_cargo_household_refs=['h'],
                           received_household_delivery_refs=[])
    return actor,form,later,ep,path,access


class HouseholdAffectScope(unittest.TestCase):
    def test_direct_solicitation(self):
        _,f,_,_,_,access=fixtures()
        cases=[('current',{},True),
               ('received',{'own_cargo_household_refs':[],'received_household_delivery_refs':['h']},True),
               ('absent',{'own_cargo_household_refs':[]},False),
               ('foreign household',{'own_cargo_household_refs':['h2']},False),
               ('foreign delivery',{'own_cargo_household_refs':[],'received_household_delivery_refs':['h2']},False),
               ('wrong actor',{'actor':'b'},False),
               ('wrong site',{'location':'site2'},False)]
        for name,changes,want in cases:
            with self.subTest(name=name):
                self.assertEqual(household_affect_solicited(f,SimpleNamespace(**{**vars(access),**changes})),want)
        self.assertFalse(household_affect_solicited({'id':'f'},access))

    def test_parent_compatibility(self):
        a,f,c,e,p,_=fixtures()
        self.assertTrue(household_affect_parent_compatible(a,'f',c,e,p))
        for key,value in [('actor','b'),('household_ref','h2'),('id','earlier'),('id',None)]:
            with self.subTest(key=key,value=value):
                self.assertFalse(household_affect_parent_compatible(a,'f',{**c,key:value},e,p))
        for key,value in [('clock',4),('clock',3),('clock',True),('location','site2')]:
            with self.subTest(key=key,value=value):
                self.assertFalse(household_affect_parent_compatible(a,'f',c,{**e,key:value},p))
        self.assertFalse(household_affect_parent_compatible(a,'f',c,e,{}))
        self.assertFalse(household_affect_parent_compatible(a,'missing',c,e,p))
        cut=deepcopy(a);cut['forms']['f']['actor']='b'
        self.assertFalse(household_affect_parent_compatible(cut,'f',c,e,p))
        cut=deepcopy(a);cut['forms']['f']['lived_affect']['basis'].pop('own_household_cargo_course')
        self.assertFalse(household_affect_parent_compatible(cut,'f',c,e,p))

if __name__=='__main__':unittest.main()
