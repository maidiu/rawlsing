"""H123 C56 consumer: own inspected terms, independent attendance, no prior project."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.ordinary_occasions import drop_in_ref,preproject_occasion_alternatives,history
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from test_h122_open_ordinary_life import habitat

class DropInConsumer(unittest.TestCase):
    def test_prior_own_inspection_then_optional_separate_cultural_participation(self):
        choice={};options={}
        def cb(task,p):
            if task=='actor_attempt':
                a=p['actor']['id'];rows=[q for q in p.get('practical_options',[])
                    if q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION']
                options[a]=deepcopy(rows)
                for q in rows:
                    if q['operation']==choice.get(a) and (q['operation']!='SING' or q['world_request']['material_object_ref']==drop_in_ref('evening')):
                        return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(cb))
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=svc)
            try:
                r.ledger.initialize(habitat(),[adult(a,a.upper()) for a in ('a','b','c')])
                for aid in ('a','b'):
                    choice[aid]='INSPECT';x=r.step(aid)
                    self.assertEqual((x['attempt'],x['status']),('INSPECT','PERFORMED'))
                r.background(4-r.ledger.world()[1]['clock'])
                w=r.ledger.world()[1]
                for aid in ('a','b','c'):
                    a=r.ledger.actor(aid)[1]
                    rows=preproject_occasion_alternatives(w,a,actor_access(a,w),'SING')
                    self.assertEqual(bool(rows),aid!='c')
                    if rows:
                        self.assertNotIn('participants',str(rows))
                        fake=deepcopy(a);fake['evidence_paths']=[]
                        self.assertEqual(preproject_occasion_alternatives(w,fake,actor_access(fake,w),'SING'),[])
                choice.update(a='SING',b='WAIT',c='SING')
                self.assertEqual(r.step('a')['attempt'],'SING')
                self.assertEqual(r.step('b')['attempt'],'WAIT')
                self.assertEqual(r.step('c')['attempt'],'WAIT')
                choice['b']='SING';self.assertEqual(r.step('b')['attempt'],'SING')
                self.assertEqual(set(history(r.ledger.world()[1])[-1][drop_in_ref('evening')]),{'a','b'})
                self.assertTrue(all(not a['projects'] for a in r.ledger.actors().values()))
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
