"""C56 + M2 H126/H133 consumer acceptance. Apply the source-pinned detached patch.
No test passes merely because the aggregate source exists; optional proposal and
later own selected enactment must be actual. Not a native isolated-M2 test.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import newborn,blank_world
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService

class JoinedOrdinaryCourse(unittest.TestCase):
    def arm(self,db,dose,accept):
        from tests.test_early_ordinary_practice_r66 import EarlyOrdinaryPractice
        fixture=EarlyOrdinaryPractice()
        stage={'action':'SIGNAL','notice':False,'trial':False};issued=[]
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
            if task=='development':
                bases=p.get('historically_possible_ordinary_course_ends',[])
                if stage['notice']:
                    issued.extend(bases)
                    if accept and bases:
                        q=bases[0]
                        return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END',
                            'possible_object':'Explore practicing again','possible_means':['PRACTICE'],
                            'cue_terms':[],'perceived_cue_ref':q['perceived_cue_ref'],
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
            rt.step('nadia');proc=fixture.source(rt,'SIGNAL',fixture.anchor(rt,'SIGNAL'),100)
            rt.background(100,[proc]);stage['action']='PRACTICE';rt.step('nadia')
            proc=fixture.source(rt,'PRACTICE',fixture.anchor(rt,'PRACTICE'),20)
            rt.background(20,[proc] if dose else [])
            stage['notice']=True
            self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
            stage['notice']=False
            self.assertEqual(bool(issued),dose)
            actor=fixture.child(rt)
            ends=[q for q in actor['possible_ends'] if q.get('ordinary_course_end_basis')]
            self.assertEqual(len(ends),int(dose and accept))
            self.assertEqual(actor['projects'],[])
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        cold=runtime()
        try:
            stage['trial']=True
            self.assertEqual(cold.step('nadia')['attempt'],'PRACTICE' if dose and accept else 'WAIT')
            actor=fixture.child(cold)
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
