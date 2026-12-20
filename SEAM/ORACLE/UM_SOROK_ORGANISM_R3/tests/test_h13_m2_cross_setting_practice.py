"""Actual fresh local participation, not transposed routine or consent."""
import tempfile, unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult, newborn, blank_world
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.historical_social_reproduction import qualify_period_allocation
import test_h12_m2_distributed_practice as fixture

class CrossSettingPractice(unittest.TestCase):
    def establish(self,rt,*,closure=False):
        n=newborn('nadia','Nadia');n['age_days']=1000;n['body'].update(motor=.78,sensor=.85,language=.7,rest=.95)
        n['projects']=[{'id':'song-ab','object':'sing with A and B','means':['SING'],'status':'active'}]
        others=[adult(a,a,location='home') for a in 'ab']
        for a in others:
            a['body']['rest']=.99
            a['projects']=[{'id':'song-'+a['id'],'object':'sing together','means':['SING'],'status':'active'}]
        w=blank_world()
        seals=[]
        if closure:
            from um_sorok_organism.material_conjunction import admit_authored_structural_history
            spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'fiction:workshop-quiet-hours',
                  'positions':[], 'rules':[{'id':'quiet-hours','operation':'SING','location':'workshop',
                     'source_ref':'fiction:quiet-hours-rule','effective_from':10,'effective_until':14,
                     'all_of':[{'kind':'CURRENT_SITE','equals':'home'}]}]}
            admit_authored_structural_history(w,{'nadia','a','b'},spec)
            seals=[('quiet_hours','FICTIONAL_WORLD_CONDITIONING',spec)]
        rt.ledger.initialize(w,[n]+others,source_seals=seals)
        self.sing(rt,3)
        rows=acquired_routine_processes(rt.ledger.world()[1]);self.assertEqual(len(rows),3)
        return rows

    def sing(self,rt,count):
        for _ in range(count):
            r=rt.step('nadia');self.assertEqual((r['attempt'],r['status']),('SING','PERFORMED'),r)

    def move(self,rt,site,actors=('nadia','a','b')):
        for a in actors:self.assertEqual(rt.step(a,requested_action='MOVE',object_ref=site)['status'],'PERFORMED')

    def rows(self,rt):
        return [{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for p in acquired_routine_processes(rt.ledger.world()[1])]

    def test_fresh_local_exercise_and_return_original_course(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'world';factory=fixture.DistributedPractice().runtime;rt=factory(db)
            try:
                original=self.establish(rt);self.move(rt,'workshop')
                held=rt.background(2,self.rows(rt))['period'];self.assertEqual(held['supported_practice_doses'],[])
                self.assertEqual({x['reason'] for x in held['situationally_withheld_processes']},{'ACTOR_ELSEWHERE'})
                self.sing(rt,2);self.assertEqual(len(self.rows(rt)),3)
                self.sing(rt,1);rows=self.rows(rt);self.assertEqual(len(rows),6)
                self.assertEqual({x['location'] for x in rows},{'home','workshop'})
                oldrefs={x['source_ref'] for x in original};newrefs={x['source_ref'] for x in rows if x['location']=='workshop'}
                self.assertFalse(oldrefs&newrefs)
                # Further practice cannot repeatedly admit the same local course.
                self.sing(rt,1);self.assertEqual(len(self.rows(rt)),6)
                p=rt.background(5,list(reversed(self.rows(rt))))['period']
                self.assertEqual({x['source_ref'] for x in p['supported_practice_doses']},newrefs)
                self.assertEqual(p['actor_time_claims']['nadia'],4.)
                self.assertTrue(rt.verify()['valid']);snap=(rt.ledger.world()[1],rt.ledger.actors())
            finally:rt.close()
            rt=factory(db)
            try:
                self.assertEqual((rt.ledger.world()[1],rt.ledger.actors()),snap)
                self.move(rt,'home');p=rt.background(5,self.rows(rt))['period']
                self.assertEqual({x['source_ref'] for x in p['supported_practice_doses']},oldrefs)
                self.assertEqual(p['actor_time_claims']['nadia'],4.)
                n=rt.ledger.actors()['nadia'];self.assertEqual({x['location'] for x in n['practice_exposures']},{'home','workshop'})
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_new_setting_missing_other_does_not_borrow_prior_group(self):
        with tempfile.TemporaryDirectory() as d:
            rt=fixture.DistributedPractice().runtime(Path(d)/'partial')
            try:
                self.establish(rt);self.move(rt,'workshop',('nadia','a'))
                p=rt.background(3,self.rows(rt))['period']
                self.assertEqual(p['supported_practice_doses'],[])
                self.assertEqual(len(self.rows(rt)),3)
                self.move(rt,'workshop',('b',));self.sing(rt,3);self.move(rt,'home',('b',))
                p=rt.background(3,self.rows(rt))['period']
                self.assertEqual(p['supported_practice_doses'],[])
                self.assertEqual(len(self.rows(rt)),6)
                self.move(rt,'workshop',('b',));p=rt.background(2,self.rows(rt))['period']
                self.assertEqual(len(p['supported_practice_doses']),3)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_local_closure_withholds_practice_without_destroying_standing(self):
        with tempfile.TemporaryDirectory() as d:
            rt=fixture.DistributedPractice().runtime(Path(d)/'closed')
            try:
                self.establish(rt,closure=True);self.move(rt,'workshop');self.sing(rt,3)
                self.assertEqual(rt.ledger.world()[1]['clock'],9)
                refs={x['source_ref'] for x in self.rows(rt)};self.assertEqual(len(refs),6)
                before=(rt.ledger.world()[1],rt.ledger.actors())
                with self.assertRaisesRegex(ValueError,'HISTORICAL_TIME_SPLIT_AT_STRUCTURAL_GATE'):
                    rt.background(2,self.rows(rt))
                self.assertEqual((rt.ledger.world()[1],rt.ledger.actors()),before)
                self.assertEqual(len(rt.background(1,self.rows(rt))['period']['supported_practice_doses']),3)
                held=rt.background(5,self.rows(rt))['period']
                self.assertEqual(held['supported_practice_doses'],[])
                self.assertEqual(len(held['structurally_withheld_processes']),3)
                self.assertEqual({x['source_ref'] for x in self.rows(rt)},refs)
                self.assertEqual(len(rt.background(2,self.rows(rt))['period']['supported_practice_doses']),3)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_cross_site_source_or_receipt_substitution_refused(self):
        with tempfile.TemporaryDirectory() as d:
            rt=fixture.DistributedPractice().runtime(Path(d)/'tamper')
            try:
                self.establish(rt);self.move(rt,'workshop');self.sing(rt,3)
                w=rt.ledger.world()[1];actors=rt.ledger.actors();rows=self.rows(rt)
                self.assertEqual(len(rows),6);start=w['clock']
                n=next(x for x in rows if x['actor']=='nadia' and x['location']=='workshop')
                wrong=deepcopy(rows);next(x for x in wrong if x['source_ref']==n['source_ref'])['location']='home'
                with self.assertRaisesRegex(ValueError,'HISTORICAL_PROCESS_SOURCE_SCOPE_MISMATCH'):
                    qualify_period_allocation(w,actors,wrong,start,2)
                for change in ('site','exercises'):
                    broken=deepcopy(actors);p=broken['nadia']['projects'][0];old,new=p['recurrent_routines']
                    if change=='site':new['basis']['location']='home'
                    else:new['basis']['exercises']=deepcopy(old['basis']['exercises'])
                    snapshot=deepcopy((w,broken))
                    with self.assertRaisesRegex(ValueError,'LIVED_PRACTICE_LOCAL_SOURCE_DIVERGENCE'):
                        qualify_period_allocation(w,broken,rows,start,2)
                    self.assertEqual((w,broken),snapshot)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

if __name__=='__main__':unittest.main()
