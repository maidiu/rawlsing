"""Native continuing-life court; requires authorized runtime execution."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing,project_free_formation_source_rows


class RepeatedFormationLife(unittest.TestCase):
    def arm(self,db,mode):
        state={'stage':'origin','offers':[]}
        formed=mode=='form'
        def candidate(e,fid,op,content,**basis):
            sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_'+op.lower() and c.get('source_actor')=='a')
            return {'kind':'ADD_FORM','form':{'id':fid,'kind':'PRACTICE','content':content,'access':'tacit',
                'cues':[sign['kind']],'enables':[op],'scope':{'locations':[e['location']]}},
                'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],
                    'prior_episode_refs':[],'source_form_refs':[],**basis}}
        def choose(p,fid,omit=False):
            choices=[(o,q) for o in p['practical_options'] for q in o.get('historical_form_exercise_choices',[])
                     if q['source_form_ref']==fid and o['operation']=='REST']
            self.assertEqual(len(choices),1)
            o,q=choices[0];result={'task':'actor_attempt','practical_option_id':o['option_id']}
            if not omit:result['historical_form_exercise_ref']=q['id']
            return result
        def source(q):
            return {'source_form_refs':[q['source_form_ref']],'exercised_form_source_refs':[q['source_form_ref']],
                'prior_episode_refs':[q['prior_episode_ref']],
                'exercised_formation_use_refs':[q['historical_ingredient']['exercise_use_ref']],
                'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True}
        def policy(task,p):
            stage=state['stage']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if stage=='origin':return {'task':task,'action':'REST'}
                if stage in ('earlier','later'):return choose(p,'pause',mode=='omit_'+stage)
                if stage=='consequence':
                    if any(q['source_form_ref']=='quiet-return' for o in p['practical_options'] for q in o.get('historical_form_exercise_choices',[])):
                        return choose(p,'quiet-return')
                    return {'task':task,'action':'WAIT'}
                return {'task':task,'action':'ORIENT'}
            self.assertEqual(task,'development');e=p['experience'];cs=[]
            if stage=='origin':cs=[candidate(e,'pause','REST','Settling into quiet.')]
            elif stage=='later':
                rows=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='pause' and q.get('repeated_operation_current_use_ref')]
                state['offers']=deepcopy(rows)
                self.assertEqual(len(rows),0 if mode.startswith('omit_') else 1)
                if formed or mode=='forge':
                    b=source(rows[0])
                    if mode=='forge':b.pop('exercised_formation_use_refs')
                    cs=[candidate(e,'quiet-return','REST','Returning to quiet can itself be a way of living.',**b)]
            elif stage=='further':
                rows=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='quiet-return']
                self.assertEqual(len(rows),int(formed))
                if rows:cs=[candidate(e,'attend','ORIENT','Attend to what this quiet makes available.',**source(rows[0]))]
            return {'task':task,'candidates':cs}
        sem=ValidatingSemanticService(CallbackLLMProvider(policy))
        def reopen():return ConstitutiveRuntime(str(db),semantic=sem)
        def step(r,stage,op):
            state['stage']=stage;x=r.step('a');self.assertEqual((x['attempt'],x['status']),(op,'PERFORMED'))
        def snap(r):return r.ledger.world(),r.ledger.actors(),r.ledger.events()
        r=reopen()
        try:
            a=adult('a','A');a['body'].update(rest=.6,nutrition=.95);r.ledger.initialize(blank_world(),[a])
            step(r,'origin','REST');step(r,'earlier','REST')
            if mode=='forge':
                state['stage']='later';before=snap(r)
                with self.assertRaises(ValueError):r.step('a')
                self.assertEqual(snap(r),before);return
            step(r,'later','REST');a=r.ledger.actor('a')[1]
            self.assertEqual('quiet-return' in a['forms'],formed)
            if formed:
                f=a['forms']['quiet-return'];self.assertTrue(historical_form_standing(a,f))
                b=f['historical_formation'];prior=b['exercised_formation_uses'][0]
                current=b['project_free_formation_receiving_receipt']['repeated_operation_receipts'][prior['id']]
                self.assertNotEqual(prior['event_ref'],current['event_ref'])
                self.assertEqual(current['id'],state['offers'][0]['repeated_operation_current_use_ref'])
                for u in (prior,current):
                    cut=deepcopy(a);p=next(p for p in cut['evidence_paths'] if p['event']==u['event_ref'])
                    p['pre_world_operative_policy_witness_analytic_only'].pop('historical_form_exercise')
                    self.assertFalse(historical_form_standing(cut,cut['forms']['quiet-return']))
                    self.assertTrue(historical_form_standing(cut,cut['forms']['pause']))
            self.assertTrue(r.verify()['valid'])
        finally:r.close()
        r=reopen()
        try:
            step(r,'consequence','REST' if formed else 'WAIT');a=r.ledger.actor('a')[1]
            if formed:
                uses=project_free_formation_source_rows(a,a['forms']['quiet-return'],'home',r.ledger.world()[1]['clock']+1)
                self.assertEqual(len(uses),1)
            step(r,'further','ORIENT');a=r.ledger.actor('a')[1]
            self.assertEqual('attend' in a['forms'],formed)
            if formed:
                self.assertTrue(historical_form_standing(a,a['forms']['attend']))
                cut=deepcopy(a);cut['forms'].pop('quiet-return')
                self.assertFalse(historical_form_standing(cut,cut['forms']['attend']))
            self.assertFalse(a['projects']);self.assertTrue(r.verify()['valid'])
        finally:r.close()

    def test_repeated_actual_exercise_to_recursive_further_acquisition(self):
        for mode in ('form','abstain','omit_earlier','omit_later','forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)


if __name__=='__main__':unittest.main()
