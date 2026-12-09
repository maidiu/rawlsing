"""H163: own read of posted terms, independently selected physical play.
Disposable shared-owner overlay; a controlled provider, not a human law."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h162_material_play import play_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import history,drop_in_ref,personally_lived_drop_in_participation

class ActorSelectedPlay(unittest.TestCase):
    def test_read_and_exact_choice_not_calendar_or_private_roster(self):
        with TemporaryDirectory() as d:
            stage={'action':'WAIT','choose':False};offered=[]
            def policy(task,p):
                if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
                if task=='development':return {'task':task,'candidates':[]}
                if task=='actor_attempt':
                    rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION' and q['operation']==stage['action']]
                    offered.extend(rows)
                    if rows and stage['choose']:return {'task':task,'practical_option_id':rows[0]['option_id']}
                    return {'task':task,'action':'WAIT'}
                raise AssertionError(task)
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
            try:
                r.ledger.initialize(play_world(),[adult(a,a.upper()) for a in ('a','b','c')])
                stage.update(action='INSPECT',choose=True)
                self.assertEqual(r.step('a')['status'],'PERFORMED')
                self.assertTrue(offered);offered.clear()
                r.background(3);ref=drop_in_ref('evening',4)
                stage.update(action='TURN_OBJECT',choose=True)
                self.assertEqual(r.step('b')['attempt'],'WAIT')
                self.assertFalse(offered)
                with self.assertRaisesRegex(ValueError,'OCCASION_COURSE_CANNOT_BE_EXTERNALLY_REBOUND'):
                    r.plan('a',object_ref='tile')
                self.assertTrue(offered);offered.clear()
                stage['choose']=False
                self.assertEqual(r.step('a')['attempt'],'WAIT')
                self.assertNotIn(ref,history(r.ledger.world()[1])[4])
                stage['choose']=True
                self.assertEqual(r.step('a')['status'],'PERFORMED')
                w=r.ledger.world()[1];row=history(w)[4][ref]['a']
                self.assertIn('ordinary_object_act_ref',row)
                self.assertEqual(len(personally_lived_drop_in_participation(w,r.ledger.actor('a')[1],'evening')),1)
                self.assertFalse(r.ledger.actor('a')[1]['projects'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
