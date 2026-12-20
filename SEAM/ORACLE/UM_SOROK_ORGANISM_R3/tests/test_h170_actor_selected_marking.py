"""H170 exact actor-local public mark/erase choices, not simulated collective
meaning. Overlay builds on H163's executed exact-option selection."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h169_material_mark_course import mark_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import history,drop_in_ref
from um_sorok_organism.material_objects import ordinary_surface,ordinary_object_state

class ActorSelectedMarking(unittest.TestCase):
    def test_personal_read_and_independent_selection(self):
        with TemporaryDirectory() as d:
            stage={'operation':'MARK_OBJECT','notice':'evening-notice','select':True};offered=[]
            def policy(task,p):
                if task=='expression':return {'task':task,'surface':'Ordinary material activity.'}
                if task=='development':return {'task':task,'candidates':[]}
                if task=='actor_attempt':
                    rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION'
                        and q['operation']==stage['operation'] and q.get('occasion_notice_ref')==stage['notice']]
                    offered.extend(rows)
                    if rows and stage['select']:return {'task':task,'practical_option_id':rows[0]['option_id']}
                    return {'task':task,'action':'WAIT'}
                raise AssertionError(task)
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
            try:
                w=mark_world();stage['notice']=w['ordinary_occasion_charters']['evening']['public_notice_ref']
                r.ledger.initialize(w,[adult(a,a.upper()) for a in ('a','b','c')])
                self.assertEqual(r.plan('a').action,'WAIT');self.assertFalse(offered)
                stage['operation']='INSPECT'
                self.assertEqual(r.step('a')['status'],'PERFORMED')
                stage['notice']='erase-notice'
                self.assertEqual(r.step('b')['status'],'PERFORMED')
                r.background(2);stage.update(operation='MARK_OBJECT',notice=w['ordinary_occasion_charters']['evening']['public_notice_ref'])
                offered.clear();self.assertEqual(r.plan('b').action,'WAIT');self.assertFalse(offered)
                stage['select']=False;self.assertEqual(r.plan('a').action,'WAIT');self.assertTrue(offered)
                self.assertEqual(offered[-1]['occasion_terms']['activity_mark_form'],'circle')
                stage['select']=True
                with self.assertRaisesRegex(ValueError,'OCCASION_COURSE_CANNOT_BE_EXTERNALLY_REBOUND'):
                    r.plan('a',target='line')
                self.assertEqual(r.step('a')['status'],'PERFORMED')
                w1=r.ledger.world()[1];self.assertEqual(ordinary_surface(w1,w1['material_objects']['tile'],close=True)['mark_1'],'circle')
                r.background(2);stage.update(operation='ERASE_OBJECT_MARK',notice='erase-notice')
                offered.clear();self.assertEqual(r.plan('a').action,'WAIT');self.assertFalse(offered)
                self.assertEqual(r.step('b')['status'],'PERFORMED')
                w2=r.ledger.world()[1];obj=w2['material_objects']['tile']
                self.assertEqual(ordinary_surface(w2,obj,close=True)['marked'],'no')
                self.assertEqual(ordinary_object_state(w2,obj)['mark_budget'],0)
                self.assertEqual(set(history(w2)[4][drop_in_ref('evening',4)]),{'a'})
                self.assertEqual(set(history(w2)[4][drop_in_ref('erase')]),{'b'})
                for aid in ('a','b','c'):self.assertFalse(r.ledger.actor(aid)[1]['projects'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
