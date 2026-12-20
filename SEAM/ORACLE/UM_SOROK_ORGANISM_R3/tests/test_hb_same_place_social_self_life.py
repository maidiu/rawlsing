"""Joined court. A's controlled elections, B's harness-directed independent movement.
Not autonomous B or live-model evidence. Execute only on the complete joined owner.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.historical_self_organization import project_qualified_self_model
from um_sorok_organism.development import InvalidDevelopment

class HBSamePlaceLife(unittest.TestCase):
    def arm(self,db,mode):
        state={'stage':'origin','offers':[]}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':return {'task':task,'action':'REST'}
            if task!='development':raise AssertionError(task)
            if p['actor']['id']!='a':return {'task':task,'candidates':[]}
            if state['stage']=='origin':return {'task':task,'candidates':[
                {'kind':'ACQUIRE_HISTORICAL_ORIENTATION','operation':'REST','orientation_mode':'APPROACH'}]}
            if state['stage']=='receive':
                rows=p.get('historically_possible_cross_context_self_organizations',[])
                state['offers'].extend(deepcopy(rows))
                if rows and mode!='decline':
                    self.assertEqual(len(rows),1);b=deepcopy(rows[0])
                    self.assertTrue(b['same_place_distinct_perceived_company'])
                    if mode=='forge':b['receiving_context']['received_social_field']['perceived_other_refs']=['invented']
                    return {'task':task,'candidates':[{'kind':'ACTOR_SELF_MODEL','operative_action':'REST',
                        'orientation_mode':'WITHHOLD','claim':'Resting here feels different in this company.',
                        'cross_context_self_basis':b}]}
            return {'task':task,'candidates':[]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        rt=ConstitutiveRuntime(str(db),semantic=svc)
        def a():return rt.ledger.actor('a')[1]
        def w():return rt.ledger.world()[1]
        def step(who,op=None,**kw):
            q=rt.step(who,requested_action=op,**kw) if op else rt.step(who)
            self.assertEqual(q['status'],'PERFORMED',q)
        def polarity(ref):
            return [x['polarity'] for x in rt.situated('a')['currents'] if x.get('ref')==ref]
        try:
            rt.ledger.initialize(blank_world(),[adult('a','A'),adult('b','B',location='workshop')])
            step('a');ori=a()['historical_orientations'][0]['id']
            state['stage']='earlier';step('a')
            if mode!='same_company':step('b','MOVE',object_ref='home')
            state['stage']='receive';before=(w(),rt.ledger.actors(),rt.verify()['events'])
            if mode=='forge':
                with self.assertRaisesRegex(InvalidDevelopment,'CROSS_CONTEXT_SELF_NOT_QUALIFIED'):rt.step('a')
                self.assertEqual((w(),rt.ledger.actors(),rt.verify()['events']),before);return
            step('a','REST' if mode=='requested' else None)
            self.assertEqual(bool(state['offers']),mode in ('accept','decline'))
            rows=a()['self_model'].get('operative',[])
            self.assertEqual(len(rows),int(mode=='accept'))
            self.assertEqual(polarity(ori),['APPROACH'])
            if rows:
                sf=rows[0];b=sf['cross_context_self_basis']
                self.assertEqual(b['earlier_context']['received_social_field']['perceived_other_refs'],[])
                self.assertEqual(b['receiving_context']['received_social_field']['perceived_other_refs'],['b'])
                self.assertEqual(polarity(sf['id']),['WITHHOLD'])
                for c in (b['earlier_context'],b['receiving_context']):
                    bad=deepcopy(a());p=next(p for p in bad['evidence_paths'] if p.get('event')==c['event_ref'])
                    p.pop('lived_affect_signs_analytic_only')
                    self.assertFalse(project_qualified_self_model(bad).get('operative',[]))
                    self.assertEqual(bad['self_model']['operative'],rows)
            state['stage']='quiet';snap=(w(),rt.ledger.actors());rt.close()
            rt=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual((w(),rt.ledger.actors()),snap)
            if rows:
                self.assertEqual(polarity(rows[0]['id']),['WITHHOLD'])
                step('b','MOVE',object_ref='workshop')
                self.assertEqual(w()['positions']['a'],'home');self.assertFalse(polarity(rows[0]['id']))
                self.assertEqual(polarity(ori),['APPROACH'])
                step('b','MOVE',object_ref='home');self.assertEqual(polarity(rows[0]['id']),['WITHHOLD'])
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_actual_context_and_cold_recruitment(self):
        for mode in ('accept','decline','same_company','requested','forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
