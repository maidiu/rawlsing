"""Fresh H264–266 world producer, exact occurrence, and existing POD83 consumer."""
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from tests.test_labor_dependency_r19 import PARENT,employment_spec
from tests.test_pod76_vocal_livelihood import VocalLivelihood
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.labor_dependency import qualified_work_obstruction
from um_sorok_organism.types import stable_id

class ActualWorkObstruction(unittest.TestCase):
    def test_no_contract_sanction_and_cold_history(self):
        with TemporaryDirectory() as d:
            db=str(Path(d)/'life')
            rt=ConstitutiveRuntime(db)
            try:
                rt.initialize([('mother','Mother',PARENT),('father','Father',PARENT)])
                terms=rt.register_sourcefree_work_regime(employment_spec())
                def step(who,op,**kw):return rt.step(who,requested_action=op,**kw)
                for who in ('mother','father'):
                    self.assertEqual(step(who,'MOVE',object_ref='workshop')['status'],'PERFORMED')
                self.assertEqual(step('mother','WORK')['status'],'BLOCKED')
                def world():return rt.ledger.world('w1')[1]
                w=world();row=w['work_regimes']['workshop']['work_obstructions'][-1]
                key=('mother','workshop',row['clock'],row['sign_ref'])
                self.assertEqual(qualified_work_obstruction(w,*key),row)
                self.assertEqual(row['opening']['reason_analyst_only'],'NO_ACCEPTED_WAGE_CONTRACT')
                self.assertEqual(rt.snapshot('mother')['labor_dependency_encounters'][-1]['received_unfinished_sign_ref'],row['sign_ref'])
                self.assertEqual(rt.snapshot('mother')['labor_dependency_encounters'][-1]['reason_employer_or_body_or_structural'],'NOT_INFERRED')
                self.assertIsNone(qualified_work_obstruction(w,'father',*key[1:]))
                self.assertIsNone(qualified_work_obstruction(w,key[0],'home',*key[2:]))
                self.assertIsNone(qualified_work_obstruction(w,*key[:3],'wrong-sign'))
                for who in ('mother','father'):
                    self.assertEqual(step(who,'INSPECT',object_ref=terms['terms_notice_ref'])['status'],'PERFORMED')
                    self.assertEqual(step(who,'ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                self.assertEqual(step('mother','WORK')['status'],'PERFORMED')
                self.assertEqual(step('father','SUSPEND_WAGE_WORK',target='mother')['status'],'PERFORMED')
                self.assertEqual(step('mother','WORK')['status'],'BLOCKED')
                w=world();second=w['work_regimes']['workshop']['work_obstructions'][-1]
                second_key=('mother','workshop',second['clock'],second['sign_ref'])
                self.assertEqual(second['opening']['reason_analyst_only'],'EMPLOYER_SANCTION_PREVENTS_PAID_WORK')
                self.assertEqual(qualified_work_obstruction(w,*second_key),second)
                self.assertEqual(qualified_work_obstruction(w,*key),row)
                for flaw in ('row','cue','event','sanction','reason'):
                    bad=deepcopy(w);reg=bad['work_regimes']['workshop']
                    if flaw=='row':reg['work_obstructions'].pop()
                    elif flaw=='cue':bad['cues']=[c for c in bad['cues'] if c['id']!=second['sign_ref']]
                    elif flaw=='event':next(e for e in bad['public_history'] if e.get('primary_occurrence_cue_ref')==second['sign_ref'])['status']='PERFORMED'
                    elif flaw=='sanction':reg['suspensions']=[]
                    else:
                        q=reg['work_obstructions'][-1];q['opening']['reason_analyst_only']='BODILY_FATIGUE'
                        q['id']=stable_id('actual_work_obstruction',{k:v for k,v in q.items() if k!='id'})
                    self.assertIsNone(qualified_work_obstruction(bad,*second_key),flaw)
                rt.background(5)
                self.assertEqual(qualified_work_obstruction(world(),*second_key),second)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
            rt=ConstitutiveRuntime(db)
            try:
                self.assertEqual(qualified_work_obstruction(rt.ledger.world('w1')[1],*key),row)
                self.assertEqual(qualified_work_obstruction(rt.ledger.world('w1')[1],*second_key),second)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_existing_pod83_obstruction_formation_and_lawful_decline(self):
        # Exact incumbent consumer; do not replace its psychological policies.
        with TemporaryDirectory() as d:
            for mode in ('obstruction','obstruction-decline'):
                with self.subTest(mode=mode):
                    VocalLivelihood().arm(str(Path(d)/mode),mode)
