"""REMONT B19: legacy fictional parent entrance must share project lifecycle admission."""
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.storage import Missing

PACKET={'answers':{'q':'fixture'}}
OMITTED=object()


def semantic(status=OMITTED):
    def propose(task, packet):
        if task=='adult_constructor':
            p={'id':'p','object':'care','means':['CARE'],'priority':.5}
            if status is not OMITTED:p['status']=status
            return {'task':task,'forms':[],'projects':[p]}
        if task=='actor_attempt':return {'task':task,'action':'WAIT'}
        if task=='development':return {'task':task,'candidates':[]}
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        raise AssertionError(task)
    return ValidatingSemanticService(CallbackLLMProvider(propose))


class ParentIngress(unittest.TestCase):
    def test_invalid_lifecycle_refuses_atomically_at_both_adult_entrances(self):
        for status in ({'bad':'shape'},[],None,True,0,'unknown','ACTIVE'):
            for entrance in ('parent','antecedent'):
                with self.subTest(status=status,entrance=entrance), tempfile.TemporaryDirectory() as d:
                    rt=ConstitutiveRuntime(str(Path(d)/'life.db'),semantic=semantic(status))
                    try:
                        with self.assertRaisesRegex(InvalidDevelopment,'INVALID_PROJECT_LIFECYCLE'):
                            if entrance=='parent':rt.initialize([('a','A',PACKET)])
                            else:rt.initialize_antecedent_adult('a','A',PACKET)
                        self.assertEqual(rt.ledger.actors(),{})
                        self.assertEqual(rt.ledger.events(),[])
                        with self.assertRaises(Missing):rt.ledger.world()
                    finally:rt.close()

    def test_lawful_lifecycles_and_omitted_default_survive_cold_reopen(self):
        for status in (OMITTED,'active','inactive','dormant','suspended','ended','completed','abandoned'):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as d:
                path=str(Path(d)/'life.db');svc=semantic(status)
                rt=ConstitutiveRuntime(path,semantic=svc)
                try:
                    rt.initialize([('a','A',PACKET)])
                    a=rt.ledger.actor('a')[1]
                    self.assertEqual(a['projects'][0].get('status','active'),'active' if status is OMITTED else status)
                    self.assertTrue(rt.verify()['valid'])
                finally:rt.close()
                rt=ConstitutiveRuntime(path,semantic=svc)
                try:
                    self.assertEqual(rt.ledger.actor('a')[1],a)
                    self.assertTrue(rt.verify()['valid'])
                finally:rt.close()

if __name__=='__main__':unittest.main()
