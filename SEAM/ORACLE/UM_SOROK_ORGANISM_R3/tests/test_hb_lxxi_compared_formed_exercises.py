"""Controlled comparison and existing exercise-reader ports."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism import historical_formation as hf


class ComparedFormExercises(unittest.TestCase):
    def setUp(self):
        self.f={'id':'f','actor':'a','origin':['genesis'],'historical_formation':{'event':'genesis'}}
        self.a={'id':'a','forms':{'f':self.f},'lived_genesis_episodes':[], 'uses':[]}
        for ev,clock,site in [('one',2,'work'),('two',4,'home'),('compare',6,'park')]:
            self.a['lived_genesis_episodes'].append({'id':'ep-'+ev,'actor':'a','event_ref':ev,'experience_ref':'ex-'+ev,'clock':clock,'location':site})
            if ev!='compare':self.a['uses'].append({'id':'use-'+ev,'actor':'a','operation':'PRACTICE','source_form_ref':'f','event_ref':ev,'experience_ref':'ex-'+ev,'episode_ref':'ep-'+ev,'location':site,'semantic_substance_at_choice':{'content':'one meaning'},'route':ev})
        rec={'id':'rec','actor':'a','event_ref':'compare','experience_ref':'ex-compare','clock':6,'realization_mode':'ACTOR_LIMITED_SELF_LANGUAGE'}
        self.a['memories']=[{'private_rehearsals':[rec]}]
        self.a['lived_genesis_episodes'][-1].update(actor_felt_attempt='WAIT',selected_project_refs=[])
        self.p={'kind':'PRIVATE_COMPARISON','source_events':['one','two'],'comparison_ref':'rec','comparison_digest':hf.digest(rec),'location':'park'}
        self.b={'event':'compare','experience_ref':'ex-compare','prior_episodes':[{'ref':'ep-'+ev,'event':ev,'experience_ref':'ex-'+ev} for ev in ('one','two')]}
        def rows(route):
            def read(owner,form,site,clock,refs):
                return [u for u in owner['uses'] if u['route']==route and u['source_form_ref']==form['id'] and u['location']==site and u['episode_ref'] in refs and clock==6]
            return read
        for name,fn in [('exercised_formation_source_rows',rows('one')),('project_free_formation_source_rows',rows('two')),('_private_comparison_witness',lambda *a:self.p),('_receiving_exercise',lambda a,*args:a['lived_genesis_episodes'][-1]),('historical_form_standing_reader',lambda a:lambda f:True)]:
            p=patch.object(hf,name,side_effect=fn);p.start();self.addCleanup(p.stop)

    def pair(self):return hf._compared_formed_exercise_pair(self.a,self.f,self.p,self.b)

    def test_two_actual_uses_same_power_different_settings(self):
        before=deepcopy(self.a);q=self.pair();self.assertEqual([u['id'] for u in q['uses']],['use-one','use-two'])
        self.assertEqual(q['origins'],['genesis']);self.assertEqual(self.a,before)
        self.assertEqual(q['uses'][0]['semantic_substance_at_choice'],q['uses'][1]['semantic_substance_at_choice'])

    def test_both_selected_receipts_indispensable(self):
        q=self.pair();original=deepcopy(self.a['uses'])
        for i in range(2):
            self.a['uses']=deepcopy(original);self.a['uses'].pop(i);self.assertIsNone(self.pair())
        self.a['uses']=deepcopy(original);self.assertEqual(self.pair(),q)
        self.a['uses'][1]['semantic_substance_at_choice']['content']='changed';self.assertNotEqual(self.pair()['id'],q['id'])

    def test_no_substitute_or_ambiguous_exercise(self):
        original=deepcopy(self.a['uses']);self.a['uses'][1]['source_form_ref']='sibling';self.assertIsNone(self.pair())
        self.a['uses']=deepcopy(original);self.a['uses'].append({**original[1],'id':'ambiguous'});self.assertIsNone(self.pair())
        self.a['uses']=original;self.p['source_events']=['one','one'];self.assertIsNone(self.pair())

    def test_actual_comparison_cut_and_exact_target(self):
        q=self.pair();b={**self.b,'source_form_refs':['f'],'compared_formed_exercise_ref':q['id']}
        d=[{'source_form_ref':'f','contexts':['park']}]
        self.assertEqual(hf._compared_formed_exercise_target(self.a,b,self.p,d),[q])
        self.assertIsNone(hf._compared_formed_exercise_target(self.a,b,self.p,[{'source_form_ref':'f','contexts':['home']}]))
        b['compared_formed_exercise_ref']='wrong';self.assertIsNone(hf._compared_formed_exercise_target(self.a,b,self.p,d))
        self.a['lived_genesis_episodes'][1]['clock']=6;self.assertIsNone(self.pair())

    def test_offer_is_developmental_not_memory(self):
        x={'actor':'a','status':'PERFORMED','location':'park','ref':'ex-compare'}
        q=hf.possible_compared_formed_exercises(self.a,x,'compare',{'id':'rec','comparison_sources':[{},{}]})
        self.assertEqual(q[0]['basis_ref'],self.pair()['id']);self.assertTrue(q[0]['optional_local_reconstitution_not_recollection'])
        self.assertEqual(hf.possible_compared_formed_exercises(self.a,x,'compare',None),[])
        x['status']='BLOCKED';self.assertEqual(hf.possible_compared_formed_exercises(self.a,x,'compare',{'id':'rec','comparison_sources':[{},{}]}),[])


if __name__=='__main__':unittest.main()
