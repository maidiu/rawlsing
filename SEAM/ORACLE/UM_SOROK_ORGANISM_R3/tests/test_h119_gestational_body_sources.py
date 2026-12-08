import unittest
from copy import deepcopy
from um_sorok_organism.types import digest, stable_id, newborn
from um_sorok_organism.ordinary_life import gestational_opening, conserve_gestational_interval, gestational_course
from um_sorok_organism.historical_parent_bridge import FAMILY_SOURCE,FAMILY_GRADE,BIRTH_BODY_MODEL_POLICY,birth_from_gestational_course,qualify_birth_body_model

# Synthetic producer rows, not native settlement or a ledger replay.
def scenario(nutrition,*,model=True,gap=False):
    choice={'id':'family','source_ref':'fictional','intersection_clock':2,'intersection_site':'home','conception_clock':3,'birth_clock':9,'child_id':'n','child_name':'Nadia','counterpart_id':'f'}
    if model:choice['gestational_birth_model']={'policy':BIRTH_BODY_MODEL_POLICY,'source_ref':'fixture','reference_maternal_nutrition':.9,'sensitivity':.5,'maximum_reduction':.2}
    source={'mother':'m','grade':FAMILY_GRADE,'candidates':[choice]};sha=digest({'category':FAMILY_SOURCE,'content':source})
    path={k:v for k,v in choice.items() if k not in ('gestational_birth_model','counterpart_id')};path.update(mother='m',counterpart='f')
    world={'clock':3,'sites':{'home':{}},'positions':{'m':'home','f':'home'},'historical_periods':[],'historical_time_allocations':[], 'family_genesis':{'stage':'CONCEPTION_ADMITTED','selected_pathway':path,'source_digest':sha,'conception':{'id':'conception','clock':3}}}
    mother=newborn('m','Mother');mother['role']='adult';mother['body']['nutrition']=nutrition
    actors={'m':mother};start=3
    for end in (5,9):
        world['clock']=start
        op=gestational_opening(world,actors,end)
        mother['body']['nutrition']-=.01
        a={'id':f'alloc{end}','start_clock':start,'end_clock':end}
        p={'id':f'p{end}','start':start,'end':end,'qualified_material_time_allocation_ref':a['id']}
        world['clock']=end
        conserve_gestational_interval(world,actors,p,a,op)
        world['historical_periods'].append(p);world['historical_time_allocations'].append(a)
        start=end+int(gap)
    return world,source,sha,actors

class ExactSourceSlices(unittest.TestCase):
    def test_distinct_bodies_same_genealogy(self):
        low,s,sha,_=scenario(.5);hi,s2,sha2,_=scenario(.95)
        self.assertEqual(sha,sha2)
        a,f=birth_from_gestational_course(low,s,sha);b,g=birth_from_gestational_course(hi,s2,sha2)
        self.assertEqual(a['body']['nutrition'],.58)
        self.assertEqual(b['body']['nutrition'],.78)
        self.assertEqual({k:v for k,v in a.items() if k!='body'},{k:v for k,v in b.items() if k!='body'})
        self.assertEqual({k:v for k,v in a['body'].items() if k!='nutrition'},{k:v for k,v in b['body'].items() if k!='nutrition'})
        self.assertEqual(gestational_course(low)['covered_period_clock_units'],6)
        self.assertEqual(f['birth']['gestational_context']['model_status'],'APPLIED_DECLARED_SOURCEFREE_ENDPOINT_APPROXIMATION')
    def test_gap_is_not_an_average(self):
        w,s,sha,_=scenario(.5,gap=True);a,f=birth_from_gestational_course(w,s,sha)
        self.assertEqual(a,newborn('n','Nadia'));self.assertEqual(gestational_course(w)['unknown_intervals'],[[5,6]])
        self.assertEqual(f['birth']['gestational_context']['model_status'],'WITHHELD_INCOMPLETE_MODELED_COVERAGE')
    def test_no_model(self):
        w,s,sha,_=scenario(.2,model=False);a,f=birth_from_gestational_course(w,s,sha)
        self.assertEqual(a,newborn('n','Nadia'));self.assertEqual(f['birth']['gestational_context']['model_status'],'NO_DECLARED_BODY_MODEL')
    def test_source_and_tamper(self):
        w,s,sha,actors=scenario(.5)
        for mode in ('missing_allocation','duplicate','mother','birth_crossing','source'):
            bad=deepcopy(w)
            if mode=='missing_allocation':bad['historical_time_allocations'].pop()
            if mode=='duplicate':bad['historical_periods'].append(deepcopy(bad['historical_periods'][-1]))
            if mode=='mother':bad['historical_periods'][-1]['gestational_body_interval']['mother']='f'
            if mode=='source':
                altered=deepcopy(s);altered['candidates'][0]['gestational_birth_model']['sensitivity']=.1
                with self.assertRaises(ValueError):birth_from_gestational_course(bad,altered,sha)
                continue
            if mode=='birth_crossing':
                with self.assertRaisesRegex(ValueError,'CROSSES'):gestational_opening(bad,actors,10)
                continue
            with self.assertRaises(ValueError):gestational_course(bad)
    def test_malformed_coefficients(self):
        _,s,_,_=scenario(.5);m=s['candidates'][0]['gestational_birth_model']
        for value in (True,float('nan'),.26,-1):
            with self.assertRaises(ValueError):qualify_birth_body_model({**m,'maximum_reduction':value})

if __name__=='__main__':unittest.main()
