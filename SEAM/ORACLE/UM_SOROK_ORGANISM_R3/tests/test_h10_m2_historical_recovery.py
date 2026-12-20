"""Finite acquired recovery and later actual social reproduction, not a sleep law."""
import tempfile, unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes, REST_RECOVERY_KIND


class HistoricalRecovery(unittest.TestCase):
    def runtime(self,db,*,acquire=True,choice='REST'):
        def model(task,p):
            if task=='actor_attempt':
                if p['actor']['id']=='mother':
                    for option in p.get('practical_options',[]):
                        if option.get('operation')==choice and option.get('project_id')=='recovery':
                            return {'task':task,'practical_option_id':option['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                for offer in p.get('historically_possible_recurrent_routines',[]):
                    if acquire and offer['basis']['operation']=='REST':
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE',
                          'basis':offer['basis'],'window_days':90,'hours_per_active_day':4.,
                          'provisional_exposure_fraction':1.}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))

    def establish(self,rt,*,denied=False):
        w=blank_world();w['accounts']['workshop_steward']=100.
        a=adult('mother','Mother','workshop');b=adult('father','Father','workshop')
        n=newborn('nadia','Nadia','workshop');a['body']['rest']=.95
        a['projects']=[{'id':'recovery','object':'ordinary bodily recuperation','means':['REST'],'status':'active'},
            {'id':'work','object':'livelihood','means':['WORK'],'status':'active'},
            {'id':'care','object':'care for Nadia','means':['CARE'],'status':'active','addressed_party_ref':'nadia'}]
        b['projects']=[{'id':'care-other','object':'care for Nadia','means':['CARE'],'status':'active','addressed_party_ref':'nadia'}]
        if denied:w['institutional_access_rules']=[{'id':'no-rest-here','source_ref':'fiction:rest-closes',
            'location':'workshop','operation':'REST','effective_from':7,'effective_until':None,
            'all_of':[{'kind':'CURRENT_SITE','equals':'home'}]}]
        rt.ledger.initialize(w,[a,b,n])
        for _ in range(3):
            result=rt.step('mother')
            self.assertEqual((result['attempt'],result['status']),('REST','PERFORMED'))
        for _ in range(4):
            self.assertEqual(rt.step('mother',requested_action='WORK')['status'],'PERFORMED')
        self.assertEqual(rt.ledger.world()[1]['clock'],7)
        self.assertLess(rt.ledger.actor('mother')[1]['body']['rest'],.125)

    def processes(self,rt,*,work_hours=8,days=50):
        w=rt.ledger.world()[1];start=w['clock'];rows=[]
        for aid,kind,hours,target in [('mother','QUALIFIED_WAGE_LABOR',work_hours,None),
            ('mother','QUALIFIED_REPRODUCTIVE_CARE',4,'nadia'),
            ('father','QUALIFIED_REPRODUCTIVE_CARE',2,'nadia')]:
            sr=rt.register_historical_routine_source({'kind':kind,'actor':aid,'location':'workshop',
                'start_clock':start,'end_clock':start+days,'max_hours_per_active_day':hours,
                'description':'Explicit continuing material burden'})['source_ref']
            p={'kind':kind,'actor':aid,'location':'workshop','source_ref':sr,
               'hours_per_active_day':hours,'provisional_exposure_fraction':1.}
            if target:p['recipient']=target
            rows.append(p)
        rests=[{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'}
               for p in acquired_routine_processes(w) if p['kind']==REST_RECOVERY_KIND]
        return rows,rests

    def arm(self,db,*,acquire=True,denied=False,work_hours=8,reverse=False):
        rt=self.runtime(db,acquire=acquire)
        try:
            self.establish(rt,denied=denied)
            rows,rests=self.processes(rt,work_hours=work_hours)
            self.assertEqual(len(rests),int(acquire))
            start=rt.ledger.world()[1]['clock'];events=rt.ledger.events()
            proposal=rows+rests
            if reverse:proposal.reverse()
            period=rt.background(50,proposal)['period']
            world=rt.ledger.world()[1];alloc=world['historical_time_allocations'][-1]
            actual=alloc.get('rest_recovery_periods',[])
            should_recover=acquire and not denied and work_hours==8
            self.assertEqual(len(actual),int(should_recover))
            mother=rt.ledger.actor('mother')[1];father=rt.ledger.actor('father')[1]
            self.assertEqual(world['clock'],start+50)
            self.assertEqual(len(rt.ledger.events()),len(events)+1)
            if should_recover:
                effect=actual[0];prior=next(x for x in alloc['simultaneous_body_reserves'] if x['actor']=='mother')
                self.assertEqual(effect['rest_before_recovery'],prior['rest_after'])
                self.assertEqual(effect['actual_rest_recovery_model'],.3)
                self.assertEqual(effect['rest_after_recovery'],mother['body']['rest'])
                self.assertEqual(period['rest_recovery_refs'],[effect['id']])
                course=mother['projects'][0]['recurrent_routines'][0]['modeled_course_receipts'][-1]
                self.assertEqual(course['own_aggregate_effect_refs'],[effect['id']])
                self.assertEqual(course['own_rest_recovery_model'],.3)
                self.assertEqual(course['own_modeled_hours'],200.)
                self.assertEqual(alloc['actor_hour_claims_per_day']['mother'],16.)
            else:
                prior=next(x for x in alloc['simultaneous_body_reserves'] if x['actor']=='mother')
                self.assertEqual(mother['body']['rest'],prior['rest_after'])
                self.assertLess(mother['body']['rest'],.125)
            if denied:
                self.assertTrue(any(x['source_ref']==rests[0]['source_ref'] for x in alloc['structurally_withheld_processes']))
            if acquire and work_hours==12:
                self.assertTrue(any(x['reason']=='UNRESOLVED_COMPETING_ROUTINE_TIME_CLAIMS' for x in alloc['situationally_withheld_processes']))
                self.assertEqual(alloc['actor_hour_claims_per_day']['mother'],16.)
            result=(world,rt.ledger.actors(),alloc)
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        rt=self.runtime(db,acquire=acquire)
        try:
            self.assertEqual((rt.ledger.world()[1],rt.ledger.actors()),result[:2])
            before=rt.ledger.actor('nadia')[1]['body']['comfort']
            if should_recover:
                self.assertEqual(rt.step('mother',requested_action='CARE',target='nadia')['status'],'PERFORMED')
                self.assertGreater(rt.ledger.actor('nadia')[1]['body']['comfort'],before)
            else:
                with self.assertRaisesRegex(ValueError,'ACTOR_ACTION_BODILY_INELIGIBLE:FATIGUE'):
                    rt.step('mother',requested_action='CARE',target='nadia')
                self.assertEqual((rt.ledger.world()[1],rt.ledger.actors()),result[:2])
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        return result

    def test_recovery_changes_later_care_not_same_period_claims(self):
        with tempfile.TemporaryDirectory() as d:
            yes=self.arm(Path(d)/'yes.db');no=self.arm(Path(d)/'no.db',acquire=False)
            for field in ('wage_labor_periods','reproductive_labor_periods','accounts'):
                # Independently qualified material outcomes unaffected by the end-boundary recovery.
                self.assertEqual(yes[0][field],no[0][field])
            self.assertEqual(yes[1]['father']['body'],no[1]['father']['body'])
            self.assertEqual(yes[1]['nadia']['body'],no[1]['nadia']['body'])
            self.assertEqual(yes[2]['simultaneous_body_reserve_claims'],no[2]['simultaneous_body_reserve_claims'])

    def test_independent_rule_and_competing_work_interrupt_recovery(self):
        with tempfile.TemporaryDirectory() as d:
            self.arm(Path(d)/'denied.db',denied=True)
            self.arm(Path(d)/'over.db',work_hours=12)

    def test_order_and_forged_source(self):
        with tempfile.TemporaryDirectory() as d:
            a=self.arm(Path(d)/'a.db');b=self.arm(Path(d)/'b.db',reverse=True)
            self.assertEqual({k:v['body'] for k,v in a[1].items()},{k:v['body'] for k,v in b[1].items()})
            self.assertEqual(a[0]['wage_labor_periods'],b[0]['wage_labor_periods'])
            self.assertEqual(a[0]['reproductive_labor_periods'],b[0]['reproductive_labor_periods'])
            self.assertEqual(a[2]['rest_recovery_periods'][0]['actual_rest_recovery_model'],b[2]['rest_recovery_periods'][0]['actual_rest_recovery_model'])
            rt=self.runtime(Path(d)/'forged.db')
            try:
                self.establish(rt);rows,rests=self.processes(rt)
                before=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
                for r in ({**rests[0],'actor':'father'}, {**rests[0],'hours_per_active_day':8.}, {**rests[0],'source_ref':'forged'}):
                    with self.assertRaises(ValueError):rt.background(50,rows+[r])
                    self.assertEqual((rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']),before)
                with self.assertRaises(ValueError):rt.background(50,rows+rests+rests)
                self.assertEqual((rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']),before)
            finally:rt.close()

    def test_existing_mixed_history_recruits_recovery_until_source_expiry(self):
        with tempfile.TemporaryDirectory() as d:
            rt=self.runtime(Path(d)/'mixed.db')
            try:
                a=adult('mother','Mother','home')
                a['projects']=[{'id':'recovery','object':'ordinary bodily recuperation',
                              'means':['REST'],'status':'active'}]
                rt.ledger.initialize(blank_world(),[a])
                for _ in range(3):
                    self.assertEqual(rt.step('mother')['attempt'],'REST')
                w=rt.ledger.world()[1];ref=acquired_routine_processes(w)[0]['source_ref']
                expiry=w['routine_source_registry'][ref]['through_clock']
                self.assertEqual(expiry,w['clock']+90)
                origin=w['clock']
                # No externally supplied rest process or invented detailed acts.
                r=rt.continue_mixed_history(expiry+1,cadence_origin=origin,ordinary_span=120,detail_beats=1)
                self.assertEqual(r['status'],'MODELED_HISTORY_CUT_REACHED')
                self.assertEqual(r['independent_actor_beats'],0)
                w=rt.ledger.world()[1];allocs=w['historical_time_allocations']
                recoveries=[e for a in allocs for e in a.get('rest_recovery_periods',[])]
                self.assertTrue(recoveries)
                self.assertEqual(sum(e['modeled_hours'] for e in recoveries),360.)
                self.assertTrue(all(e['source_ref']==ref and e['end_clock']<=expiry for e in recoveries))
                self.assertTrue(any(e['unused_recovery_headroom_limited']>0 for e in recoveries))
                self.assertTrue(all(e['rest_after_recovery']<=1 for e in recoveries))
                self.assertFalse(allocs[-1].get('rest_recovery_periods'))
                self.assertEqual(allocs[-1]['start_clock'],expiry)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

if __name__=='__main__':unittest.main()
