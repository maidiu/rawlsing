"""Actual own food reproduction and explicitly scoped supplemental care."""
import tempfile, unittest
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes,SUPPLEMENTAL_FEEDING_POLICY

class ReproductiveDependency(unittest.TestCase):
    def runtime(self,db,acquire=True):
        def model(task,p):
            if task=='actor_attempt':
                if p['actor']['id']=='nadia':
                    for o in p.get('practical_options',[]):
                        if (o.get('operation')=='EAT' and o.get('project_id')=='own-meals'
                                and o.get('selected_self_meal_source')=='GIVER_HELD_FOOD'):
                            return {'task':task,'practical_option_id':o['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                for o in p.get('historically_possible_recurrent_routines',[]):
                    if acquire and o['basis']['operation']=='EAT':
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':o['basis'],
                            'window_days':90,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,
                            'food_units_per_active_day':1.}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))

    def establish(self,rt,stock=10,deny=False,initial_rest=.75):
        w=blank_world();w['holdings']={'nadia':{'food':stock+3},'mother':{'food':20}}
        if deny:w['institutional_access_rules']=[{'id':'no-meal-now','source_ref':'fiction:food-window',
             'location':'home','operation':'EAT','effective_from':3,'effective_until':None,
             'all_of':[{'kind':'CURRENT_SITE','equals':'hall'}]}]
        a=adult('mother','Mother');a['body']['rest']=initial_rest;a['projects']=[{'id':'care','object':'care for child',
            'means':['CARE','FEED'],'addressed_party_ref':'nadia','status':'active'}]
        n=newborn('nadia','Nadia');n['age_days']=365;n['projects']=[{'id':'own-meals','object':'own nourishment',
            'means':['EAT'],'status':'active'}]
        rt.ledger.initialize(w,[a,n,adult('other','Other')])
        for _ in range(3):
            res=rt.step('nadia');self.assertEqual((res['attempt'],res['status']),('EAT','PERFORMED'))
        self.assertEqual(rt.ledger.world()[1]['holdings']['nadia']['food'],stock)

    def processes(self,rt,policy=True):
        start=rt.ledger.world()[1]['clock'];rows=[]
        spec={'kind':'QUALIFIED_MATERIAL_FEEDING','actor':'mother','location':'home',
            'start_clock':start,'end_clock':start+10,'max_hours_per_active_day':4.,
            'description':'Bounded optional supplementary feeding envelope'}
        if policy:spec.update(feeding_policy=SUPPLEMENTAL_FEEDING_POLICY,recipient='nadia')
        ref=rt.register_historical_routine_source(spec)['source_ref']
        rows.append({'kind':spec['kind'],'actor':'mother','recipient':'nadia','location':'home','source_ref':ref,
            'supply_origin':'GIVER_HELD_FOOD','hours_per_active_day':4.,'provisional_exposure_fraction':1.,
            'food_units_per_active_day':1.})
        spec={'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'mother','location':'home','start_clock':start,
              'end_clock':start+10,'max_hours_per_active_day':2.,'description':'Continuing nonfeeding care'}
        ref=rt.register_historical_routine_source(spec)['source_ref']
        rows.append({'kind':spec['kind'],'actor':'mother','recipient':'nadia','location':'home','source_ref':ref,
                     'hours_per_active_day':2.,'provisional_exposure_fraction':1.})
        return rows+[{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'}
                     for p in acquired_routine_processes(rt.ledger.world()[1]) if p['kind']=='QUALIFIED_SELF_MEAL']

    def arm(self,db,*,stock=10,acquire=True,deny=False,policy=True,reverse=False,initial_rest=.75):
        rt=self.runtime(db,acquire)
        try:
            self.establish(rt,stock,deny,initial_rest);rows=self.processes(rt,policy)
            if reverse:rows.reverse()
            before=rt.ledger.actors();period=rt.background(10,rows)['period'];w=rt.ledger.world()[1]
            feeding=w['material_provisioning_periods'][-1];own=w.get('material_self_meal_periods',[])
            expected_own=stock if acquire and not deny else 0
            expected_feed=10-expected_own if policy else 10
            self.assertEqual(sum(x['consumed_food_units'] for x in own),expected_own)
            self.assertEqual(feeding['consumed_food_units'],expected_feed)
            self.assertEqual(w['holdings']['mother']['food'],20-expected_feed)
            self.assertEqual(w['holdings']['nadia']['food'],stock-expected_own)
            alloc=w['historical_time_allocations'][-1];reserve=next(x for x in alloc['simultaneous_body_reserve_claims'] if x['kind']=='QUALIFIED_MATERIAL_FEEDING')
            self.assertEqual(reserve['modeled_hours'],4*expected_feed)
            self.assertEqual(alloc['actor_hour_claims_per_day']['mother'],6.)
            self.assertEqual(len(w['reproductive_labor_periods']),1)
            self.assertEqual(w['reproductive_labor_periods'][-1]['recipient'],'nadia')
            if policy:
                basis=feeding['supplemental_feeding_basis'];self.assertEqual(basis['substituted_own_food_units'],expected_own)
                self.assertEqual(basis['released_effort_hours_not_reallocated'],4*expected_own)
                self.assertEqual(basis['actual_own_meal_period_refs'],[x['id'] for x in own])
            else:self.assertNotIn('supplemental_feeding_basis',feeding)
            self.assertTrue(rt.verify()['valid']);result=(w,rt.ledger.actors())
        finally:rt.close()
        rt=self.runtime(db,acquire)
        try:
            self.assertEqual((rt.ledger.world()[1],rt.ledger.actors()),result)
            self.assertTrue(rt.verify()['valid'])
            if initial_rest==.132 and expected_feed==10:
                with self.assertRaisesRegex(ValueError,'ACTOR_ACTION_BODILY_INELIGIBLE:FATIGUE'):
                    rt.step('mother',requested_action='CARE',target='nadia')
                self.assertEqual((rt.ledger.world()[1],rt.ledger.actors()),result)
            else:
                self.assertEqual(rt.step('mother',requested_action='CARE',target='nadia')['status'],'PERFORMED')
        finally:rt.close()
        return result

    def test_actual_own_food_displaces_only_supplemental_effort(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);full=self.arm(p/'full');partial=self.arm(p/'partial',stock=4);none=self.arm(p/'none',stock=0)
            self.assertGreater(full[1]['mother']['body']['rest'],partial[1]['mother']['body']['rest'])
            self.assertGreater(partial[1]['mother']['body']['rest'],none[1]['mother']['body']['rest'])

    def test_standing_capacity_not_coverage_and_ordinary_feeding_unchanged(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);self.arm(p/'noacq',acquire=False);self.arm(p/'deny',deny=True);self.arm(p/'ordinary',policy=False)

    def test_scope_forgery_and_duplicate_supplement_refused(self):
        with tempfile.TemporaryDirectory() as d:
            rt=self.runtime(Path(d)/'bad')
            try:
                self.establish(rt);rows=self.processes(rt);before=(rt.ledger.world(),rt.ledger.actors())
                for changed in ([{**rows[0],'recipient':'other'}]+rows[1:],
                                [{**rows[0],'feeding_policy':SUPPLEMENTAL_FEEDING_POLICY}]+rows[1:],rows+[rows[0]]):
                    with self.assertRaises(ValueError):rt.background(10,changed)
                    self.assertEqual((rt.ledger.world(),rt.ledger.actors()),before)
            finally:rt.close()

    def test_relieved_effort_changes_later_actual_care_not_consent(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);yes=self.arm(p/'yes',initial_rest=.132)
            no=self.arm(p/'no',initial_rest=.132,acquire=False)
            self.assertGreaterEqual(yes[1]['mother']['body']['rest'],.125)
            self.assertLess(no[1]['mother']['body']['rest'],.125)

    def test_order_conserves_bodies_and_food(self):
        with tempfile.TemporaryDirectory() as d:
            a=self.arm(Path(d)/'a',stock=4);b=self.arm(Path(d)/'b',stock=4,reverse=True)
            self.assertEqual(a[0]['holdings'],b[0]['holdings'])
            self.assertEqual({k:v['body'] for k,v in a[1].items()},{k:v['body'] for k,v in b[1].items()})

if __name__=='__main__':unittest.main()
