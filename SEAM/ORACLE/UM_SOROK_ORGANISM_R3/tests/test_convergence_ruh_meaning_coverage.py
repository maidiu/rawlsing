"""Existing recurrence and project-free use owners, as-of meaning coverage."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.recurrence_context import recurrent_context
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,blank_world,stable_id
from um_sorok_organism.historical_formation import project_free_formation_source_rows

class MeaningCoverage(unittest.TestCase):
    def test_known_unknown_not_a_change(self):
        def row(t,meaning=None):
            f={'form_ref':'f','origin_digest':'old','situated_role':'DIRECT'}
            if meaning is not None:f['meaning_digest']=meaning
            return {'actor':'a','event_ref':f'e{t}','experience_ref':f'x{t}',
                    'episode_ref':f'p{t}','episode_digest':f'd{t}','clock':t,'location':'home',
                    'operation':'REST','perceived_company':[], 'sources':[{'family':'COACTIVATION',
                    'receipt_ref':f'r{t}','receipt_digest':f'h{t}','configuration':[f]}]}
        for prior,current,expected in ((None,'m',None),('m',None,None),('m','n',False),('m','m',True),(None,None,True)):
            with self.subTest(prior=prior,current=current):
                rows=[row(1,prior),row(5,prior),row(9,prior),row(10,current),row(11,current)]
                before=deepcopy(rows);q,=recurrent_context(rows,'a','e11',11)
                self.assertIs(q['current_matches'],expected)
                if expected is None:
                    self.assertEqual(q['current_comparison_status'],'DIFFERENT_MEANING_WITNESS_COVERAGE_NOT_PSYCHIC_CONTRAST')
                    self.assertFalse(q['prior_qualified_contrasts']);self.assertEqual(q['prior_incomparable_observations'],[rows[-2]])
                elif expected is False:self.assertEqual(q['prior_qualified_contrasts'],[rows[-2]])
                self.assertEqual(before,rows)

    def test_native_project_free_exercise_retains_then_meaning(self):
        state={'phase':'form'};offered=[]
        def cb(task,p):
            if task=='expression':return {'task':task,'surface':'An ordinary pause.'}
            if task=='actor_attempt':
                if state['phase']=='exercise':
                    q,=[q for q in p['practical_options'] if q.get('operation')=='REST' and q.get('historical_form_exercise_choices')]
                    u,=q['historical_form_exercise_choices'];offered.append(deepcopy(u))
                    return {'task':task,'practical_option_id':q['option_id'],'historical_form_exercise_ref':u['id']}
                return {'task':task,'action':'REST'}
            e=p['experience'];cs=[]
            if state['phase']=='form':
                sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_rest' and c['source_actor']=='a')
                cs=[{'kind':'ADD_FORM','form':{'id':'pause','kind':'PRACTICE','content':'A pause I can inhabit.',
                    'cues':['performed_rest'],'enables':['REST'],'scope':{'locations':['home']}},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]
            return {'task':task,'candidates':cs}
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
            try:
                r.ledger.initialize(blank_world(),[adult('a','A')])
                self.assertEqual(r.step('a')['status'],'PERFORMED');state['phase']='exercise'
                self.assertEqual(r.step('a')['status'],'PERFORMED');a=r.ledger.actor('a')[1];f=a['forms']['pause']
                self.assertEqual(offered[0]['semantic_substance_at_choice']['content'],'A pause I can inhabit.')
                row,=project_free_formation_source_rows(a,f,'home',3)
                self.assertEqual(row['semantic_substance_at_choice'],offered[0]['semantic_substance_at_choice'])
                # Later content does not replace the historical substance.
                copy_a=deepcopy(a);copy_a['forms']['pause']['content']='A later meaning.'
                self.assertEqual(project_free_formation_source_rows(copy_a,copy_a['forms']['pause'],'home',3),[row])
                copy_a=deepcopy(a);u=copy_a['evidence_paths'][-1]['pre_world_operative_policy_witness_analytic_only']['historical_form_exercise'];u['semantic_substance_at_choice']['content']='Forged.'
                self.assertEqual(project_free_formation_source_rows(copy_a,copy_a['forms']['pause'],'home',3),[])
                # Exact legacy shape remains readable and cannot be upgraded.
                copy_a=deepcopy(a);u=copy_a['evidence_paths'][-1]['pre_world_operative_policy_witness_analytic_only']['historical_form_exercise'];u.pop('semantic_substance_at_choice');u['id']=stable_id('project_free_formation_exercise',{k:v for k,v in u.items() if k!='id'})
                old,=project_free_formation_source_rows(copy_a,copy_a['forms']['pause'],'home',3)
                self.assertNotIn('semantic_substance_at_choice',old)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
