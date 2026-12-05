"""Independent overlapping ensembles, not transferable consent or group mind."""
import tempfile, unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes

class DistributedPractice(unittest.TestCase):
    def runtime(self,db,*,acquire=True):
        def model(task,p):
            if task=='actor_attempt':
                aid=p['actor']['id']
                if aid=='nadia' and not p.get('requesting_actor'):
                    for option in p.get('ensemble_options',[]):
                        members=option['invited_actor_refs']
                        target='song-ab' if members==['a','b'] else 'song-cd' if members==['c','d'] else None
                        if target and option.get('project_id')==target:
                            return {'task':task,'practical_option_id':option['option_id']}
                if p.get('requesting_actor')=='nadia':
                    for option in p.get('practical_options',[]):
                        if option.get('operation')=='SING' and option.get('project_id')=='song-'+aid:
                            return {'task':task,'practical_option_id':option['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                for o in p.get('historically_possible_recurrent_routines',[]):
                    if acquire and o['basis'].get('coactivity_group'):
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':o['basis'],
                            'window_days':90,'hours_per_active_day':4.,'provisional_exposure_fraction':1.}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Singing together.'}
            raise AssertionError(task)
        return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))

    def establish(self,rt):
        n=newborn('nadia','Nadia');n['age_days']=1000;n['body'].update(motor=.78,sensor=.85,language=.7,rest=.9)
        n['projects']=[{'id':'song-ab','object':'sing with first group','means':['SING'],'status':'active'},
                       {'id':'song-cd','object':'sing with second group','means':['SING'],'status':'active'}]
        others=[adult(a,a,location='home' if a in 'ab' else 'workshop') for a in 'abcd']
        for a in others:a['projects']=[{'id':'song-'+a['id'],'object':'sing together','means':['SING'],'status':'active'}]
        others[0]['projects'].append({'id':'care-c','object':'care for c','means':['CARE'],'addressed_party_ref':'c','status':'active'})
        rt.ledger.initialize(blank_world(),[n]+others)
        for _ in range(3):
            result=rt.step('nadia');self.assertEqual((result['attempt'],result['status']),('SING','PERFORMED'),result)
        for a in 'ab':self.assertEqual(rt.step(a,requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
        for a in 'cd':self.assertEqual(rt.step(a,requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
        for _ in range(3):
            result=rt.step('nadia');self.assertEqual((result['attempt'],result['status']),('SING','PERFORMED'),result)
        for a in 'ab':self.assertEqual(rt.step(a,requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
        w=rt.ledger.world()[1];rows=acquired_routine_processes(w)
        self.assertEqual(len(rows),6,[(r['actor'],r.get('coactivity_group'),r.get('routine_project_ref')) for r in rows])
        return rows

    def arm(self,db,*,interrupt=False,reverse=False):
        rt=self.runtime(db)
        try:
            self.establish(rt)
            if interrupt:rt.step('b',requested_action='MOVE',object_ref='workshop')
            rows=[{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for p in acquired_routine_processes(rt.ledger.world()[1])]
            if reverse:rows.reverse()
            period=rt.background(10,rows)['period'];w=rt.ledger.world()[1];actors=rt.ledger.actors()
            receipts=period['supported_practice_doses'];self.assertEqual(len(receipts),3 if interrupt else 6)
            groups={tuple(p['coactivity_group']) for p in period['processes'] if p.get('coactivity_group')}
            self.assertEqual(groups,{('c','d','nadia')} if interrupt else {('a','b','nadia'),('c','d','nadia')})
            self.assertEqual(period['actor_time_claims']['nadia'],4. if interrupt else 8.)
            for r in receipts:
                self.assertEqual(len(r['required_reserve_claim_refs']),3)
                record=next(x for p in actors[r['actor']]['projects'] for x in p.get('recurrent_routines',[]) if x['id']==r['source_ref'])
                own=record['modeled_course_receipts'][-1]
                self.assertEqual(own['own_supported_practice_hours'],r['supported_hours'])
                self.assertEqual(own['own_supported_practice_ref'],r['id'])
                self.assertNotIn('required_reserve_claim_refs',own)
            self.assertTrue(rt.verify()['valid']);snapshot=(w,actors)
        finally:rt.close()
        rt=self.runtime(db)
        try:
            self.assertEqual((rt.ledger.world()[1],rt.ledger.actors()),snapshot);self.assertTrue(rt.verify()['valid'])
            if interrupt:
                rt.step('b',requested_action='MOVE',object_ref='home')
                rows=[{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for p in acquired_routine_processes(rt.ledger.world()[1])]
                later=rt.background(5,rows)['period']
                self.assertEqual(len(later['supported_practice_doses']),6)
                self.assertEqual(later['actor_time_claims']['nadia'],8.)
        finally:rt.close()
        return snapshot

    def test_distinct_groups_stand_and_interruption_does_not_destroy_other(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);both=self.arm(p/'both');one=self.arm(p/'one',interrupt=True)
            self.assertLess(both[1]['a']['body']['rest'],one[1]['a']['body']['rest'])
            self.assertEqual(len(both[1]['nadia']['practice_exposures']),2)
            self.assertEqual(len(one[1]['nadia']['practice_exposures']),1)

    def test_order_preserves_group_and_body_results(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);a=self.arm(p/'a');b=self.arm(p/'b',reverse=True)
            self.assertEqual({k:v['body'] for k,v in a[1].items()},{k:v['body'] for k,v in b[1].items()})

    def test_competing_reproductive_labor_interrupts_only_own_group(self):
        with tempfile.TemporaryDirectory() as d:
            rt=self.runtime(Path(d)/'care')
            try:
                self.establish(rt);start=rt.ledger.world()[1]['clock']
                rows=[{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for p in acquired_routine_processes(rt.ledger.world()[1])]
                care=rt.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'a','location':'home',
                    'start_clock':start,'end_clock':start+10,'max_hours_per_active_day':14.,
                    'description':'Explicitly qualified independent competing care course'})['source_ref']
                rows.append({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'a','recipient':'c','location':'home','source_ref':care,
                    'hours_per_active_day':14.,'provisional_exposure_fraction':1.})
                period=rt.background(10,rows)['period'];w=rt.ledger.world()[1]
                self.assertEqual({r['actor'] for r in period['supported_practice_doses']},{'c','d','nadia'})
                self.assertEqual(period['actor_time_claims']['nadia'],4.)
                self.assertEqual(period['actor_time_claims']['a'],14.)
                self.assertEqual(w['reproductive_labor_periods'][-1]['recipient'],'c')
                self.assertGreater(w['reproductive_labor_periods'][-1]['modeled_labor_hours'],0.)
                self.assertTrue(rt.verify()['valid'])
                next_rows=[{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for p in acquired_routine_processes(w)]
                next_period=rt.background(5,next_rows)['period']
                self.assertEqual(len(next_period['supported_practice_doses']),6)
                self.assertEqual(next_period['actor_time_claims']['nadia'],8.)
            finally:rt.close()

    def test_severed_group_anchor_refuses_instead_of_transferring_other_group(self):
        from um_sorok_organism.historical_social_reproduction import qualify_period_allocation
        with tempfile.TemporaryDirectory() as d:
            rt=self.runtime(Path(d)/'source')
            try:
                self.establish(rt);w=rt.ledger.world()[1];actors=rt.ledger.actors()
                rows=[{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for p in acquired_routine_processes(w)]
                before=deepcopy((w,actors));start=w['clock']
                allocation=qualify_period_allocation(w,actors,rows,start,10);self.assertEqual(len(allocation['qualified']),6)
                self.assertEqual((w,actors),before)
                for change in ('remove','duplicate','alter'):
                    broken=deepcopy(w)
                    if change=='remove':broken['ensemble_occurrences'].pop(0)
                    elif change=='duplicate':broken['ensemble_occurrences'].append(deepcopy(broken['ensemble_occurrences'][0]))
                    else:broken['ensemble_occurrences'][0]['actual_contributions'][0]['as_willing']=False
                    old=deepcopy((broken,actors))
                    with self.assertRaisesRegex(ValueError,'LIVED_PLURAL_ROUTINE_WORLD_ANCHOR_MISMATCH'):
                        qualify_period_allocation(broken,actors,rows,start,10)
                    self.assertEqual((broken,actors),old)
                self.assertEqual((w,actors),before);self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

if __name__=='__main__':unittest.main()
