"""POD36: sparse actual actor-local conjunction; no automatic motif."""
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.types import adult, blank_world


class Coactivation(unittest.TestCase):
    def test_actual_conjunction_distinguishes_inhibition_from_absent_and_body(self):
        stage={'formation':True,'action':'WAIT'}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'A day at home.'}
            if task=='actor_attempt':return {'task':task,'action':stage['action']}
            if task!='development':raise AssertionError(task)
            if p['actor']['id']!='a' or not stage['formation']:return {'task':task,'candidates':[]}
            stage['formation']=False
            forms=[]
            for fid,attrs in [('care',{'always_recruitable':True}),('avoid',{'always_recruitable':True}),
                              ('bodily',{'always_recruitable':True,'body_min':1.0}),('absent',{})]:
                forms.append({'kind':'ADD_FORM','form':{'id':fid,'kind':'PRACTICE','cues':['never_current'],
                    'enables':['REST'],'content':fid,**attrs}})
            forms.append({'kind':'LINK_FORMS','source':'care','target':'avoid','relation':'INHIBITS'})
            return {'task':task,'candidates':forms}
        service=ValidatingSemanticService(CallbackLLMProvider(policy))
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'actor.db');rt=ConstitutiveRuntime(db,semantic=service)
            try:
                rt.ledger.initialize(blank_world(),[adult('a','A'),adult('b','B','workshop')])
                self.assertEqual(rt.step('a')['status'],'PERFORMED')
                self.assertEqual(rt.ledger.actor('a')[1]['relational_motifs'],[])
                self.assertEqual(rt.step('a')['status'],'PERFORMED')
                a=rt.ledger.actor('a')[1];b=rt.ledger.actor('b')[1]
                receipts=[p['situated_coactivation_analytic_only'] for p in a['evidence_paths'] if 'situated_coactivation_analytic_only' in p]
                self.assertEqual(len(receipts),1);row=receipts[0]
                self.assertEqual(row['direct_form_refs'],['care']);self.assertEqual(row['reached_inhibited_form_refs'],['avoid'])
                self.assertEqual(set(row['form_origin_digests']),{'care','avoid'})
                self.assertTrue(row['not_actor_conscious_or_causal_proof'])
                self.assertEqual(a['relational_motifs'],[]);self.assertEqual(len(a['links']),1)
                self.assertFalse(any('situated_coactivation_analytic_only' in p for p in b['evidence_paths']))
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
            cold=ConstitutiveRuntime(db,semantic=service)
            try:self.assertEqual(cold.ledger.actor('a')[1],a)
            finally:cold.close()
