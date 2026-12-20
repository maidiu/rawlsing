"""H03 shared consumers of the exact M2 independent settlement interfaces."""
import tempfile
import unittest
import sys
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'NEIGHBORMULCH'))
from neighbor_runtime import NeighborEncounter


class JoinedConsumers(unittest.TestCase):
    def test_neutral_independent_policy_not_enacted_or_refused(self):
        with tempfile.TemporaryDirectory() as d:
            stage={'response':'WAIT'};seen=[]
            def model(task,p):
                if task=='development':return {'task':task,'candidates':[]}
                if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                if task=='actor_attempt':
                    if p.get('requesting_actor'):
                        seen.append([x['action'] for x in p['options']]);return {'task':task,'action':stage['response']}
                    return {'task':task,'action':'REST'}
                raise AssertionError(task)
            rt=ConstitutiveRuntime(str(Path(d)/'life.db'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
            try:
                rt.ledger.initialize(blank_world(),[newborn('nadia','Nadia'),adult('mother','Mother')])
                before=rt.ledger.actor('mother')[1]['body']
                r=rt.step('nadia',requested_action='SIGNAL',target='mother')
                self.assertEqual(r['status'],'PARTIAL');self.assertIsNone(r['coactor'])
                self.assertIn('WAIT',seen[-1]);self.assertIn('REFUSE',seen[-1])
                ev=rt.ledger.events()[-1]['envelope']['payload']
                self.assertEqual(ev['coactor_policy_receipt']['disposition'],'INDEPENDENT_NONPARTICIPATION')
                self.assertIsNone(ev['coactor_attempt']);self.assertEqual(rt.ledger.actor('mother')[1]['body'],before)
                self.assertEqual(rt.step('mother')['status'],'PERFORMED')
                stage['response']='REFUSE';self.assertEqual(rt.step('nadia',requested_action='SIGNAL',target='mother')['coactor'],'REFUSE')
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_actual_current_human_contribution_with_administrative_tail(self):
        with tempfile.TemporaryDirectory() as d:
            for tail in (False,True):
                with self.subTest(tail=tail):
                    def model(task,p):
                        if task=='development':return {'task':task,'candidates':[]}
                        if task=='expression':return {'task':task,'surface':'Ordinary singing.'}
                        if task=='actor_attempt':
                            opts=[a for a in p['practical_options'] if a['operation']=='SING' and a['world_request']['addressed_party_ref']=='visitor']
                            self.assertTrue(opts)
                            return {'task':task,'action':'SING','practical_option_id':opts[0]['option_id']}
                        raise AssertionError(task)
                    rt=ConstitutiveRuntime(str(Path(d)/f'neighbor{tail}.db'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                    try:
                        rt.ledger.initialize(blank_world(),[adult('singer','Singer')]);n=NeighborEncounter(rt,'visitor')
                        n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY',
                            'user_conditions':{'home':{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'}},
                            'actor_conditions':{'singer':{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'}}},request_id='geom')
                        n.contribute('arrive','MOVE',destination='home');self.assertEqual(n.contribute('song','SING',target_actor_ref='singer')['status'],'PERFORMED')
                        if tail:rt.ledger.seal_source('h03:unrelated','SOURCEFREE_FIXTURE',{'unrelated':True})
                        result=rt.step('singer');self.assertEqual(result['status'],'PERFORMED')
                        a=rt.ledger.actor('singer')[1]
                        self.assertEqual(a['participation_history'][-1]['reciprocated_partner_actor_visible'],'visitor')
                        self.assertTrue(rt.verify()['valid'])
                    finally:rt.close()

if __name__=='__main__':unittest.main()
