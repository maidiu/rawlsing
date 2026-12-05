"""Actual historical world course, not an empirical exhaustion law."""
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService


class PeriodReserve(unittest.TestCase):
    def arm(self, path, order, *, denied=False, rest=.12):
        def model(task,packet):
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':return {'task':task,'action':'REST'}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(model))
        rt=ConstitutiveRuntime(str(path),semantic=svc)
        try:
            w=blank_world();people=[adult('mother','Mother','workshop'),
                adult('father','Father','workshop'),newborn('nadia','Nadia','workshop'),
                adult('other','Other','workshop')]
            people[0]['body']['rest']=rest
            people[1]['body']['rest']=.8
            people[2]['body']['comfort']=.92
            for a in people[:2]:
                a['projects']=[{'id':'work','object':'material reproduction','means':['WORK'],
                    'status':'active','cue_terms':[]}, {'id':'care','object':'care','means':['CARE'],
                    'status':'active','cue_terms':[]}]
            if denied:
                w['institutional_access_rules']=[{'id':'care-denial','source_ref':'scenario:denial',
                    'location':'workshop','operation':'CARE','effective_from':0,'effective_until':None,
                    'all_of':[{'kind':'CURRENT_SITE','equals':'home'}]}]
            rt.ledger.initialize(w,people)
            specs=[('mother','QUALIFIED_WAGE_LABOR',8,None),
                   ('mother','QUALIFIED_REPRODUCTIVE_CARE',4,'nadia'),
                   ('father','QUALIFIED_REPRODUCTIVE_CARE',2,'nadia')]
            processes=[]
            for a,kind,h,recipient in specs:
                sr=rt.register_historical_routine_source({'kind':kind,'actor':a,'location':'workshop',
                    'start_clock':0,'end_clock':100,'max_hours_per_active_day':h,
                    'description':'qualified fictional continuing '+a+' '+kind})
                p={'kind':kind,'actor':a,'location':'workshop','source_ref':sr['source_ref'],
                   'hours_per_active_day':h,'provisional_exposure_fraction':1.}
                if recipient:p['recipient']=recipient
                processes.append(p)
            rt.background(100,[processes[i] for i in order])
            world=rt.ledger.world()[1];actors=rt.ledger.actors()
            alloc=world['historical_time_allocations'][-1]
            self.assertTrue(rt.verify()['valid'])
            rows={r['actor']:r for r in alloc['simultaneous_body_reserves']}
            claims=alloc['simultaneous_body_reserve_claims']
            for a,row in rows.items():
                actual=sum(x['realized_rest_expenditure_model'] for x in claims if x['actor']==a)
                self.assertAlmostEqual(actual,row['rest_before']-row['rest_after'],places=5)
                self.assertEqual(actors[a]['body']['rest'],row['rest_after'])
            self.assertGreater(world['accounts']['mother'],0)
            self.assertEqual(len(world.get('reproductive_labor_periods',[])),0 if denied else 2)
            if not denied:
                total=sum(x['recipient_comfort_effect_model'] for x in world['reproductive_labor_periods'])
                self.assertAlmostEqual(total,actors['nadia']['body']['comfort']-.92,places=5)
                self.assertLessEqual(actors['nadia']['body']['comfort'],1.)
                self.assertEqual(len(actors['nadia']['undergone_care_periods']),2 if rest>0 else 1)
            snapshot=(world,actors)
        finally:rt.close()
        cold=ConstitutiveRuntime(str(path),semantic=svc)
        try:
            self.assertEqual((cold.ledger.world()[1],cold.ledger.actors()),snapshot)
            self.assertEqual(cold.step('mother')['attempt'],'REST')
            self.assertTrue(cold.verify()['valid'])
        finally:cold.close()
        return world,actors,alloc

    def test_reordered_actual_wage_and_two_caregivers(self):
        with tempfile.TemporaryDirectory() as d:
            a,aa,ar=self.arm(Path(d)/'a.db',(0,1,2))
            b,ba,br=self.arm(Path(d)/'b.db',(2,1,0))
            for key in ('accounts','wage_labor_periods','reproductive_labor_periods'):
                self.assertEqual(a[key],b[key])
            for aid in aa:
                self.assertEqual(aa[aid]['body'],ba[aid]['body'])
                self.assertEqual(aa[aid]['undergone_care_periods'],ba[aid]['undergone_care_periods'])
            for key in ('simultaneous_body_reserves','simultaneous_body_reserve_claims'):
                self.assertEqual(ar[key],br[key])
            c,ca,cr=self.arm(Path(d)/'c.db',(0,1,2),denied=True)
            self.assertEqual(ca['nadia']['body']['comfort'],.92)
            self.assertEqual(c['accounts'],a['accounts'])
            self.assertFalse(any(x['kind']=='QUALIFIED_REPRODUCTIVE_CARE' for x in cr['simultaneous_body_reserve_claims']))

    def test_zero_opening_reserve_not_minted(self):
        with tempfile.TemporaryDirectory() as d:
            w,a,allocation=self.arm(Path(d)/'zero.db',(1,0,2),rest=0.)
            mother=next(r for r in w['reproductive_labor_periods'] if r['giver']=='mother')
            self.assertEqual(mother['giver_rest_expenditure_model'],0.)
            self.assertEqual(mother['recipient_comfort_effect_model'],0.)
            self.assertEqual(a['mother']['body']['rest'],0.)
            self.assertEqual(mother['modeled_labor_hours'],0.)


if __name__=='__main__':unittest.main()
