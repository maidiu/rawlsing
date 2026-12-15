"""Component tests: actual receipt shape, optional particular scope, same shared gate."""
from copy import deepcopy
import unittest
from um_sorok_organism.expectation_afterlife import (
    _direct_received_sign_scope,particular_received_scope,particular_received_affect_solicited)

class ParticularReceivedSign(unittest.TestCase):
    def setUp(self):
        self.actor={'id':'mother'}
        self.path={'received_cue_refs':['sign'],'lived_affect_signs_analytic_only':[
            {'ref':'sign','kind':'performed_signal','source_actor':'nadia','tags':['signal']}]}
        self.ep={'event_ref':'origin','location':'home','received_sign_refs':['sign'],
            'personally_perceived_sign_sources':[{'cue_ref':'sign','kind':'performed_signal','source_actor':'nadia'}]}

    def test_exact_direct_source_and_severances(self):
        expected={'other_ref':'nadia','contexts':[{'location':'home','sign_kind':'performed_signal'}],
                  'origin_event_refs':['origin']}
        self.assertEqual(_direct_received_sign_scope(self.actor,self.path,self.ep,'sign'),expected)
        for cut in ('path_ref','episode_ref','path_sign','episode_sign','duplicate','foreign','self','anonymous','presence'):
            p,e=deepcopy((self.path,self.ep))
            if cut=='path_ref':p['received_cue_refs']=[]
            elif cut=='episode_ref':e['received_sign_refs']=[]
            elif cut=='path_sign':p['lived_affect_signs_analytic_only']=[]
            elif cut=='episode_sign':e['personally_perceived_sign_sources']=[]
            elif cut=='duplicate':p['lived_affect_signs_analytic_only']*=2
            elif cut=='foreign':p['lived_affect_signs_analytic_only'][0]['source_actor']='other'
            else:
                for row in (p['lived_affect_signs_analytic_only'][0],e['personally_perceived_sign_sources'][0]):
                    if cut=='self':row['source_actor']='mother'
                    elif cut=='anonymous':row['source_actor']=None
                    elif cut=='presence':row['kind']='coactor_present'
            self.assertIsNone(_direct_received_sign_scope(self.actor,p,e,'sign'),cut)
            self.assertEqual(_direct_received_sign_scope(self.actor,self.path,self.ep,'sign'),expected)

    def test_particular_scope_requires_actual_matching_other_kind_and_site(self):
        scope=_direct_received_sign_scope(self.actor,self.path,self.ep,'sign')
        self.assertIs(particular_received_scope({'particular_received_sign_scope':scope}),scope)
        self.assertIs(particular_received_scope({'particular_received_comparison_scope':scope}),scope)
        self.assertIsNone(particular_received_scope({'source_kind':'RECEIVED_SIGN'}))
        matching={'kind':'performed_signal','source_actor':'nadia'}
        self.assertTrue(particular_received_affect_solicited(scope,'home',[matching]))
        for loc,cues in [('home',[]),('workshop',[matching]),('home',[{**matching,'source_actor':'other'}]),
                         ('home',[{**matching,'kind':'coactor_present'}]),('home',[{**matching,'source_actor':None}])]:
            self.assertFalse(particular_received_affect_solicited(scope,loc,cues))
        # Existing portable shared-feature comparison scope remains separate.
        old={'mode':'INDEPENDENTLY_RECEIVED_SHARED_FEATURES','actor_ref':'mother',
             'contexts':scope['contexts'],'shared_received_features':['distress']}
        self.assertTrue(particular_received_affect_solicited(old,'home',[{**matching,'source_actor':'other','tags':['distress']}]))
        self.assertFalse(particular_received_affect_solicited(old,'home',[matching]))

if __name__=='__main__':unittest.main()
