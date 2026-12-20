"""H133 detached consumer join, adapted missing R66 test helper, plus source controls."""
import copy, unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import newborn,blank_world
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.ordinary_course_formation import ordinary_course_world_standing,projected_ordinary_course_ends

class JoinedOrdinaryCourse(unittest.TestCase):
    def child(self, rt):
        return rt.ledger.actor('nadia')[1]
    def source(self, rt, operation, ref, days):
        w=rt.ledger.world()[1]
        source=rt.register_historical_routine_source({
            'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home',
            'start_clock':w['clock'],'end_clock':w['clock']+days,
            'max_hours_per_active_day':1,'description':'bounded ordinary bodily exploration',
            'operation':operation,'preproject_exercise_ref':ref})
        return {'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home',
                'source_ref':source['source_ref'],'hours_per_active_day':1,
                'provisional_exposure_fraction':1.,'operation':operation,
                'mode':'SOLO_COMPONENT_PRACTICE','preproject_exercise_ref':ref}
    def anchor(self, rt, operation):
        rows=[r for r in self.child(rt)['power_exercises']
              if r['operation']==operation and r.get('actor_selected_preproject_exercise')]
        self.assertEqual(len(rows),1)
        return rows[0]['id']
    def arm(self,db,dose,accept,forged=False):
        stage={'action':'SIGNAL','notice':False,'trial':False};issued=[]
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
            if task=='development':
                bases=p.get('historically_possible_ordinary_course_ends',[])
                if stage['notice']:
                    issued.extend(bases)
                    if accept and bases:
                        q=copy.deepcopy(bases[0]);ref=q['perceived_cue_ref']
                        if forged:q['source']['practice_ref']='fabricated'
                        return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END',
                            'possible_object':'Explore practicing again','possible_means':['PRACTICE'],
                            'cue_terms':[],'perceived_cue_ref':ref,
                            'ordinary_course_end_basis':q}]}
                return {'task':task,'candidates':[]}
            if task=='actor_attempt':
                if stage['trial']:
                    rows=[q for q in p.get('possible_end_trials',[]) if q.get('ordinary_course_basis_ref')]
                    if rows:return {'task':task,'possible_end_trial_id':rows[0]['trial_id']}
                    return {'task':task,'action':'WAIT'}
                return {'task':task,'action':stage['action']}
            raise AssertionError(task)
        def runtime():
            return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        rt=runtime()
        try:
            w=blank_world();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
            rt.ledger.initialize(w,[newborn('nadia','Nadia')])
            rt.step('nadia');proc=self.source(rt,'SIGNAL',self.anchor(rt,'SIGNAL'),100)
            rt.background(100,[proc]);stage['action']='PRACTICE';rt.step('nadia')
            proc=self.source(rt,'PRACTICE',self.anchor(rt,'PRACTICE'),20)
            rt.background(20,[proc] if dose else [])
            stage['notice']=True
            if forged:
                before=(rt.ledger.world(),rt.ledger.actors(),rt.ledger.events())
                with self.assertRaisesRegex(InvalidDevelopment,'ORDINARY_COURSE_END_NOT_ISSUED'):rt.step('nadia')
                self.assertEqual((rt.ledger.world(),rt.ledger.actors(),rt.ledger.events()),before)
                return
            self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
            stage['notice']=False
            self.assertEqual(bool(issued),dose)
            actor=self.child(rt)
            ends=[q for q in actor['possible_ends'] if q.get('ordinary_course_end_basis')]
            self.assertEqual(len(ends),int(dose and accept))
            self.assertEqual(actor['projects'],[])
            self.assertTrue(rt.verify()['valid'])
            if ends:
                end=ends[0];basis=end['ordinary_course_end_basis'];w=rt.ledger.world()[1]
                self.assertTrue(ordinary_course_world_standing(w,actor,basis))
                for mode in ('practice','episode','period','allocation','dose','relation','registry','reserve'):
                    a=copy.deepcopy(actor);z=copy.deepcopy(w)
                    if mode=='practice':a['practice_exposures']=[q for q in a['practice_exposures'] if q['id']!=basis['source']['practice_ref']]
                    elif mode=='episode':a['lived_genesis_episodes']=[q for q in a['lived_genesis_episodes'] if q['id']!=basis['focal_episode_ref']]
                    elif mode=='period':z['historical_periods']=[q for q in z['historical_periods'] if q['id']!=basis['source']['period_ref']]
                    elif mode=='allocation':z['historical_time_allocations']=[]
                    elif mode=='dose':next(q for q in z['historical_periods'] if q['id']==basis['source']['period_ref'])['supported_practice_doses']=[]
                    elif mode=='registry':z['routine_source_registry']={}
                    elif mode=='reserve':
                        p=next(q for q in z['historical_periods'] if q['id']==basis['source']['period_ref'])
                        al=next(q for q in z['historical_time_allocations'] if q['id']==p['qualified_material_time_allocation_ref'])
                        al['simultaneous_body_reserve_claims']=[]
                    else:next(q for q in a['possible_ends'] if q['id']==end['id'])['possible_means']=['SING']
                    q=next(q for q in projected_ordinary_course_ends(z,a) if q['id']==end['id'])
                    self.assertTrue(q['ordinary_course_source_unavailable'],mode)
                    self.assertIn(end['id'],[q['id'] for q in a['possible_ends']])
        finally:rt.close()
        cold=runtime()
        try:
            # At the exact admission clock the origin is not yet a later
            # occasion. Preserve the strict future-clock guard and settle
            # an actual intervening WAIT in every matched history.
            stage.update(action='WAIT',trial=False)
            self.assertEqual(cold.step('nadia')['attempt'],'WAIT')
            stage['trial']=True
            self.assertEqual(cold.step('nadia')['attempt'],'PRACTICE' if dose and accept else 'WAIT')
            actor=self.child(cold)
            self.assertEqual(actor['projects'],[])
            if dose and accept:
                end=next(q for q in actor['possible_ends'] if q.get('ordinary_course_end_basis'))
                self.assertTrue(end.get('trial_history'))
            self.assertTrue(cold.verify()['valid'])
        finally:cold.close()
    def test_actual_compressed_history_optional_focal_formation_and_cold_trial(self):
        with TemporaryDirectory() as d:
            for dose,accept in ((True,True),(True,False),(False,True)):
                with self.subTest(dose=dose,accept=accept):
                    self.arm(Path(d)/f'{dose}-{accept}',dose,accept)
    def test_forged_ordinary_source_atomic(self):
        with TemporaryDirectory() as d:self.arm(Path(d)/'forged',True,True,True)
