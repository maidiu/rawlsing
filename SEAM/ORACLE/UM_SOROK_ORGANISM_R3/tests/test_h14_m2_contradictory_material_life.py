"""Actual differentiated work/care/recovery/practice under independent changes.
Bounded authored institutional recurring-hours windows, not employment law.
"""
import tempfile, unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.labor_dependency import recurring_work_capacity
from um_sorok_organism.historical_social_reproduction import qualify_period_allocation

class ContradictoryMaterialLife(unittest.TestCase):
    def runtime(self,db,control):
        def model(task,p):
            if task=='actor_attempt':
                if p['actor']['id']=='mother':
                    for o in p.get('practical_options',[]):
                        if o.get('operation')==control['op'] and o.get('project_id')==control['project']:
                            return {'task':task,'practical_option_id':o['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if control.get('revise'):
                    for o in p.get('historically_possible_routine_revisions',[]):
                        if o['basis']['operation']=='PRACTICE' and 'PAUSE' in o['allowed_modes']:
                            return {'task':task,'candidates':[{'kind':'REVISE_RECURRENT_ROUTINE',
                                'basis':o['basis'],'mode':'PAUSE',
                                'interpretive_hypothesis':'In this particular course, keep the cultural project but pause its recurring time to make room for care and work.'}]}
                for o in p.get('historically_possible_recurrent_routines',[]):
                    if o['basis']['operation'] in ('CARE','PRACTICE','REST'):
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE',
                            'basis':o['basis'],'window_days':90,'hours_per_active_day':4.,
                            'provisional_exposure_fraction':1.}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))

    def select(self,rt,control,op,project):
        control.update(op=op,project=project)
        result=rt.step('mother')
        self.assertEqual((result['attempt'],result['status']),(op,'PERFORMED'),result)
        return result

    def establish(self,rt,control,*,ceiling=4.):
        w=blank_world();w['accounts']['workshop_steward']=100.
        a=adult('mother','Mother','workshop');a['body']['rest']=1.
        a['projects']=[{'id':'work','object':'earn a living','means':['WORK'],'status':'active'},
            {'id':'care','object':'care for Nadia','means':['CARE'],'addressed_party_ref':'nadia','status':'active'},
            {'id':'recovery','object':'bodily recuperation','means':['REST'],'status':'active'},
            {'id':'culture','object':'cultivate practical skill','means':['PRACTICE'],'status':'active'}]
        n=newborn('nadia','Nadia','workshop');n['body']['comfort']=.2
        b=adult('other','Other','workshop')
        rt.ledger.initialize(w,[a,n,b])
        spec={'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO','site':'workshop',
              'source_ref':'fiction:h14:employment','controller':'workshop_steward',
              'eligible_workers':['mother'],'delegates':['other']}
        if ceiling is not None:
            spec['aggregate_work_capacity_windows']=[{'worker':'mother','source_ref':'fiction:h14:contraction',
                'effective_from':14,'effective_until':24,'max_hours_per_active_day':ceiling}]
        reg=rt.register_sourcefree_work_regime(spec)
        rt.step('mother',requested_action='INSPECT',object_ref=reg['terms_notice_ref'])
        self.assertEqual(rt.step('mother',requested_action='ACCEPT_WORK_TERMS')['status'],'PERFORMED')
        # Actual work and the three personally exercised, optional routines.
        for _ in range(3):
            self.select(rt,control,'WORK','work')
            self.select(rt,control,'REST','recovery')
            self.select(rt,control,'CARE','care')
            self.select(rt,control,'PRACTICE','culture')
        world=rt.ledger.world()[1];self.assertEqual(world['clock'],14)
        self.assertEqual(len(acquired_routine_processes(world)),3)
        ref=rt.register_historical_routine_source({'kind':'QUALIFIED_WAGE_LABOR','actor':'mother',
              'location':'workshop','start_clock':14,'end_clock':44,'max_hours_per_active_day':8.,
              'description':'Bounded sourcefree recurring work course, independently limited by actual institutional availability'})['source_ref']
        return {'kind':'QUALIFIED_WAGE_LABOR','actor':'mother','location':'workshop','source_ref':ref,
                'hours_per_active_day':8.,'provisional_exposure_fraction':1.}

    def processes(self,rt,work):
        return [work]+[{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'}
                      for p in acquired_routine_processes(rt.ledger.world()[1])]

    def arm(self,db,*,ceiling=4.,revise=False,reverse=False):
        ctl={'op':'WAIT','project':None};rt=self.runtime(db,ctl)
        try:
            work=self.establish(rt,ctl,ceiling=ceiling)
            start=rt.ledger.world()[1];actor=rt.ledger.actor('mother')[1]
            original=deepcopy({p['id']:p.get('recurrent_routines',[]) for p in actor['projects']})
            rows=self.processes(rt,work)
            if reverse:rows.reverse()
            # Explicit passage cannot pretend a dated contraction persists.
            if ceiling is not None:
                snapshot=deepcopy((rt.ledger.world(),rt.ledger.actors()))
                with self.assertRaisesRegex(ValueError,'LIVED_ROUTINE_SPLIT_AT_WORK_PERMISSION_CHANGE'):
                    rt.background(11,rows)
                self.assertEqual((rt.ledger.world(),rt.ledger.actors()),snapshot)
            period=rt.background(10,rows)['period'];w=rt.ledger.world()[1]
            self.assertEqual(w['clock'],24)
            expected=8. if ceiling is None else ceiling
            wage=w.get('wage_labor_periods',[])
            if expected>0:
                self.assertEqual(wage[-1]['modeled_labor_hours'],10*expected)
                self.assertEqual(wage[-1]['actual_paid_model'],round(10*expected/8*.25,5))
                if ceiling is not None:
                    cap=wage[-1]['aggregate_work_capacity'];self.assertEqual(cap['requested_modeled_hours_per_day'],8.)
                    self.assertEqual(cap['capacity_bounded_modeled_hours_per_day'],ceiling)
            else:self.assertFalse(wage)
            qualified=ceiling is not None and ceiling<=4
            self.assertEqual(bool(period.get('care_period_refs')),qualified)
            self.assertEqual(bool(period.get('rest_recovery_refs')),qualified)
            self.assertEqual(bool(period.get('supported_practice_doses')),qualified)
            if qualified:
                self.assertEqual(period['actor_time_claims']['mother'],12+expected)
                self.assertEqual(w['reproductive_labor_periods'][-1]['recipient'],'nadia')
            else:
                self.assertEqual(period['actor_time_claims']['mother'],8.)
                self.assertEqual(len(period['situationally_withheld_processes']),3)
            now=rt.ledger.actor('mother')[1]
            for p in now['projects']:
                for old,new in zip(original[p['id']],p.get('recurrent_routines',[])):
                    # Objective hour limits never replace personal formation.
                    self.assertEqual({k:v for k,v in new.items() if k!='modeled_course_receipts'},old)
            self.assertTrue(rt.verify()['valid'])
            frozen=(w,rt.ledger.actors())
        finally:rt.close()
        rt=self.runtime(db,ctl)
        try:
            self.assertEqual((rt.ledger.world()[1],rt.ledger.actors()),frozen)
            if revise:
                ctl['revise']=True
                self.select(rt,ctl,'REST','recovery')
                ctl['revise']=False
            rows=self.processes(rt,work)
            later=rt.background(5,rows)['period'];final=rt.ledger.world()[1]
            self.assertEqual(final['wage_labor_periods'][-1]['modeled_labor_hours'],40.)
            self.assertEqual(bool(later.get('care_period_refs')),revise)
            self.assertEqual(bool(later.get('rest_recovery_refs')),revise)
            self.assertFalse(later.get('supported_practice_doses'))
            culture=next(p for p in rt.ledger.actor('mother')[1]['projects'] if p['id']=='culture')
            self.assertEqual(culture['status'],'active')
            self.assertEqual(bool(culture['recurrent_routines'][0].get('revisions')),revise)
            if revise:self.assertEqual(culture['recurrent_routines'][0]['revisions'][-1]['effective_dose']['state'],'PAUSED')
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        return frozen

    def test_same_acquisition_different_material_conditions(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);contracted=self.arm(p/'contracted');ordinary=self.arm(p/'ordinary',ceiling=None)
            self.assertLess(contracted[0]['accounts']['mother'],ordinary[0]['accounts']['mother'])
            self.assertGreater(contracted[1]['nadia']['body']['comfort'],ordinary[1]['nadia']['body']['comfort'])
            self.assertGreater(contracted[1]['mother']['body']['rest'],ordinary[1]['mother']['body']['rest'])

    def test_actor_local_revision_changes_later_material_life(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);self.arm(p/'revised',revise=True);self.arm(p/'abstain')

    def test_zero_recurring_hours_and_reverse(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);zero=self.arm(p/'zero',ceiling=0.);self.assertFalse(zero[0].get('wage_labor_periods'))
            a=self.arm(p/'a');b=self.arm(p/'b',reverse=True)
            self.assertEqual(a[0]['accounts'],b[0]['accounts'])
            self.assertEqual({k:v['body'] for k,v in a[1].items()},{k:v['body'] for k,v in b[1].items()})

    def test_policy_and_source_negatives(self):
        with tempfile.TemporaryDirectory() as d:
            ctl={'op':'WAIT','project':None};rt=self.runtime(Path(d)/'test',ctl)
            try:
                work=self.establish(rt,ctl);w=rt.ledger.world()[1];a=rt.ledger.actors();rows=self.processes(rt,work)
                self.assertEqual(recurring_work_capacity(w,'mother','workshop')['max_hours_per_active_day'],4.)
                for mutation in ('alter','remove','duplicate'):
                    broken=deepcopy(w);policy=broken['work_regimes']['workshop']
                    if mutation=='alter':policy['aggregate_work_capacity']['basis']['windows'][0]['max_hours_per_active_day']=8.
                    elif mutation=='remove':policy.pop('aggregate_work_capacity')
                    else:policy['aggregate_work_capacity']['basis']['windows']*=2
                    before=deepcopy((broken,a))
                    with self.assertRaisesRegex(ValueError,'WORK_CAPACITY_'):
                        qualify_period_allocation(broken,a,rows,14,10)
                    self.assertEqual((broken,a),before)
                snapshot=deepcopy((rt.ledger.world(),rt.ledger.actors()))
                with self.assertRaisesRegex(ValueError,'WORK_CAPACITY_MUST_BE_WORLD_OWNED'):
                    rt.background(10,[{**work,'aggregate_work_capacity':{'max_hours_per_active_day':8.}}])
                self.assertEqual((rt.ledger.world(),rt.ledger.actors()),snapshot)
                with self.assertRaisesRegex(ValueError,'WORK_CAPACITY_AMBIGUOUS_MULTIPLE_COURSES'):
                    rt.background(10,[work,work])
                self.assertEqual((rt.ledger.world(),rt.ledger.actors()),snapshot)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()


    def test_mixed_history_recomputes_at_actual_capacity_boundary(self):
        with tempfile.TemporaryDirectory() as d:
            ctl={'op':'WAIT','project':None};rt=self.runtime(Path(d)/'mixed',ctl)
            try:
                work=self.establish(rt,ctl)
                self.assertEqual(rt.ledger.world()[1]['clock'],14)
                result=rt.continue_mixed_history(34,cadence_origin=14,ordinary_span=60,
                                                detail_beats=1,period_processes=[work])
                self.assertEqual(result['status'],'MODELED_HISTORY_CUT_REACHED')
                self.assertEqual(result['independent_actor_beats'],0)
                w=rt.ledger.world()[1];rows=w['wage_labor_periods']
                self.assertEqual((rows[0]['start_clock'],rows[-1]['end_clock']),(14,34))
                self.assertTrue(all(a['end_clock']==b['start_clock'] for a,b in zip(rows,rows[1:])))
                self.assertTrue(all(not x['start_clock']<24<x['end_clock'] for x in rows))
                self.assertEqual(sum(x['modeled_labor_hours'] for x in rows if x['end_clock']<=24),40.)
                self.assertEqual(sum(x['modeled_labor_hours'] for x in rows if x['start_clock']>=24),80.)
                self.assertTrue(w['reproductive_labor_periods'])
                self.assertTrue(all(x['end_clock']<=24 for x in w['reproductive_labor_periods']))
                for period in w['historical_periods']:
                    self.assertEqual(bool(period['supported_practice_doses']),period['end']<=24)
                # The original institutional provenance cannot be silently
                # erased or rewritten after it produced material results.
                broken=deepcopy(w);reg=broken['work_regimes']['workshop'];reg.pop('aggregate_work_capacity');reg.pop('aggregate_work_capacity_ref')
                with self.assertRaisesRegex(ValueError,'WORK_CAPACITY_MISSING_HISTORICAL_POLICY'):
                    recurring_work_capacity(broken,'mother','workshop')
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

if __name__=='__main__':unittest.main()
