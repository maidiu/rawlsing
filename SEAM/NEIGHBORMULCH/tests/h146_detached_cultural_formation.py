"""Detached H141 consumer: personally lived culture, optional meaning, real later trial."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h122_open_ordinary_life import habitat
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref

class JoinedCulturalFormation(unittest.TestCase):
    def arm(self,db,prior,accept):
        stage={'action':'WAIT','notice':False,'trial':False};issued=[]
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
            if task=='development':
                bases=[q for q in p.get('historically_possible_ordinary_course_ends',[])
                    if q['actor']=='a' and q['source'].get('source_kind')=='PERSONALLY_LIVED_DROP_IN']
                if stage['notice']:
                    issued.extend(bases)
                    if accept and bases:
                        q=bases[0]
                        return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END',
                            'possible_object':'Explore singing again','possible_means':['SING'],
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
        r=runtime()
        try:
            r.ledger.initialize(habitat(),[adult(a,a.upper()) for a in ('a','b','c')])
            r.background(4)
            # Both histories contain actual SING and enable the same later
            # actor-selected focal operation. Only one is a settled cultural
            # participation, not a mere personal vocal practice.
            x=r.step('a',requested_action='SING',object_ref=drop_in_ref('evening') if prior else None)
            self.assertEqual(x['status'],'PERFORMED')
            from um_sorok_organism.ordinary_occasions import personally_lived_drop_in_participation
            self.assertEqual(bool(personally_lived_drop_in_participation(
                r.ledger.world()[1],r.ledger.actor('a')[1],'evening')),prior)
            stage.update(action='SING',notice=True)
            self.assertEqual(r.step('a')['status'],'PERFORMED')
            stage['notice']=False
            self.assertEqual(bool(issued),prior)
            actor=r.ledger.actor('a')[1]
            self.assertEqual(len([q for q in actor['possible_ends'] if q.get('ordinary_course_end_basis')]),int(prior and accept))
            self.assertFalse(actor['projects'])
            self.assertTrue(r.verify()['valid'])
        finally:r.close()
        r=runtime()
        try:
            stage['trial']=True
            self.assertEqual(r.step('a')['attempt'],'SING' if prior and accept else 'WAIT')
            actor=r.ledger.actor('a')[1]
            self.assertFalse(actor['projects'])
            if prior and accept:
                end=next(q for q in actor['possible_ends'] if q.get('ordinary_course_end_basis'))
                self.assertTrue(end['trial_history'])
            self.assertTrue(r.verify()['valid'])
        finally:r.close()

    def test_prior_culture_is_neither_advertisement_nor_automatic_motive(self):
        with TemporaryDirectory() as d:
            for prior,accept in ((True,True),(True,False),(False,True)):
                with self.subTest(prior=prior,accept=accept):
                    self.arm(Path(d)/f'{prior}-{accept}',prior,accept)
