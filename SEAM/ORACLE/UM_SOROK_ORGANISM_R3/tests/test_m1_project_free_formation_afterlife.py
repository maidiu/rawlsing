"""An enacted ordinary formation can become a distinct further formation.

Actual native runtime histories, not authored episode, project or cue stores.
The infant and adult arms both use the same owner and bodily eligibility.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult, newborn, blank_world
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing, project_free_formation_source_rows
from um_sorok_organism.development import InvalidDevelopment


class ProjectFreeFormationAfterlife(unittest.TestCase):
    def arm(self, db, mode, child=False):
        state={'stage':'originate','offers':[],'choices':[]}
        def make_form(p,ident,op,content,source=None):
            e=p['experience']
            sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_'+op.lower() and c.get('source_actor')=='a')
            f={'id':ident,'kind':'PRACTICE','content':content,'cues':[sign['kind']],
               'enables':[op],'scope':{'locations':[e['location']]},'access':'tacit'}
            b={'experience_ref':e['ref'],'cue_refs':[sign['id']],
               'prior_episode_refs':[],'source_form_refs':[]}
            if source:
                b['prior_episode_refs']=[source['prior_episode_ref'] if mode!='forge_source' else 'invented']
                b['source_form_refs']=[source['source_form_ref']]
                b['exercised_form_source_refs']=[source['source_form_ref']]
            return {'kind':'ADD_FORM','form':f,'formation_basis':b}
        def policy(task,p):
            stage=state['stage']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if stage in ('originate','ordinary'):return {'task':task,'action':'REST'}
                if stage in ('elect','elect_second'):
                    fid,op=('pause','REST') if stage=='elect' else ('attend','ORIENT')
                    choices=[(o,row) for o in p['practical_options'] for row in o.get('historical_form_exercise_choices',[])
                             if row['source_form_ref']==fid and o['operation']==op]
                    self.assertEqual(len(choices),1)
                    o,row=choices[0];state['choices'].append(deepcopy(row))
                    if mode=='omit' and stage=='elect':return {'task':task,'practical_option_id':o['option_id']}
                    return {'task':task,'practical_option_id':o['option_id'],
                            'historical_form_exercise_ref':'invented' if mode=='forge_election' else row['id']}
                if stage=='receive':return {'task':task,'action':'ORIENT'}
                if stage=='receive_again':return {'task':task,'action':'REST'}
                if stage=='probe':
                    return {'task':task,'action':'REST' if any('quiet-return' in o.get('basis',[]) for o in p['options'] if o['action']=='REST') else 'WAIT'}
                return {'task':task,'action':'WAIT'}
            if task!='development':raise AssertionError(task)
            if p['actor']['id']!='a':return {'task':task,'candidates':[]}
            if stage=='originate':
                return {'task':task,'candidates':[make_form(p,'pause','REST','Settling into a quiet interval.')]}
            if stage in ('receive','receive_again'):
                wanted='pause' if stage=='receive' else 'attend'
                rows=[q for q in p.get('historically_exercised_formation_sources',[])
                      if q['source_form_ref']==wanted and q.get('actual_use_kind')=='EXPLICIT_PROJECT_FREE_FORM_EXERCISE']
                state['offers'].append(deepcopy(rows))
                if not rows or mode=='decline':return {'task':task,'candidates':[]}
                self.assertEqual(len(rows),1)
                candidate=make_form(p,'attend' if stage=='receive' else 'quiet-return',
                    'ORIENT' if stage=='receive' else 'REST',
                    'Quiet can open attention.' if stage=='receive' else 'Attention can give way to quiet.',rows[0])
                if mode=='forge_means':candidate['form']['enables'].append('REST')
                return {'task':task,'candidates':[candidate]}
            return {'task':task,'candidates':[]}
        semantic=ValidatingSemanticService(CallbackLLMProvider(policy))
        def reopen():return ConstitutiveRuntime(str(db),semantic=semantic)
        def snapshot(r):return r.ledger.world(),r.ledger.actors(),r.ledger.events()
        def step(r,stage,action):
            state['stage']=stage
            result=r.step('a')
            self.assertEqual((result['attempt'],result['status']),(action,'PERFORMED'))
        r=reopen()
        try:
            a=newborn('a','A') if child else adult('a','A')
            r.ledger.initialize(blank_world(),[a])
            step(r,'originate','REST')
            a=r.ledger.actor('a')[1];self.assertTrue(historical_form_standing(a,a['forms']['pause']))
            self.assertFalse(a['projects']);self.assertTrue(r.verify()['valid'])
        finally:r.close()
        r=reopen()
        try:
            state['stage']='elect'
            if mode=='forge_election':
                before=snapshot(r)
                with self.assertRaisesRegex(ValueError,'OPERATIVE_UNISSUED_PROJECT_FREE_FORM_EXERCISE'):r.step('a')
                self.assertEqual(snapshot(r),before);return
            if mode=='rebind':
                before=snapshot(r)
                with self.assertRaisesRegex(ValueError,'PROJECT_FREE_FORM_EXERCISE_CANNOT_BE_EXTERNALLY_REBOUND'):
                    r.step('a',object_ref='invented')
                self.assertEqual(snapshot(r),before);return
            if mode=='requested':
                self.assertEqual(r.step('a',requested_action='REST')['status'],'PERFORMED')
            else:step(r,'elect','REST')
            a=r.ledger.actor('a')[1];clock=r.ledger.world()[1]['clock']
            uses=project_free_formation_source_rows(a,a['forms']['pause'],'home',clock+1)
            self.assertEqual(len(uses),int(mode not in ('omit','requested')))
            self.assertFalse(a['projects'])
            state['stage']='receive'
            if mode in ('forge_source','forge_means'):
                before=snapshot(r)
                with self.assertRaises(InvalidDevelopment):r.step('a')
                self.assertEqual(snapshot(r),before);return
            step(r,'receive','ORIENT')
            a=r.ledger.actor('a')[1]
            admitted=mode=='accept'
            self.assertEqual(bool(state['offers'][0]),mode not in ('omit','requested'))
            self.assertEqual('attend' in a['forms'],admitted)
            self.assertFalse(a['projects']);self.assertTrue(r.verify()['valid'])
            if not admitted:return
            form=a['forms']['attend']
            self.assertTrue(historical_form_standing(a,form))
            receipt=form['historical_formation']
            self.assertEqual(receipt['exercised_formation_uses'][0]['use_kind'],'EXPLICIT_PROJECT_FREE_FORM_EXERCISE')
            self.assertEqual(receipt['project_free_formation_receiving_receipt']['operation'],'ORIENT')
            for field,ref in [('lived_genesis_episodes',uses[0]['episode_ref']),
                              ('lived_genesis_episodes',receipt['project_free_formation_receiving_receipt']['episode_ref'])]:
                cut=deepcopy(a);cut[field]=[q for q in cut[field] if q['id']!=ref]
                self.assertFalse(historical_form_standing(cut,form))
            cut=deepcopy(a)
            for path in cut['evidence_paths']:
                (path.get('pre_world_operative_policy_witness_analytic_only') or {}).pop('historical_form_exercise',None)
            self.assertFalse(historical_form_standing(cut,form))
            self.assertTrue(historical_form_standing(cut,cut['forms']['pause']))
        finally:r.close()
        r=reopen()
        try:
            step(r,'elect_second','ORIENT')
            step(r,'receive_again','REST')
            a=r.ledger.actor('a')[1];f=a['forms']['quiet-return']
            self.assertTrue(historical_form_standing(a,f));self.assertFalse(a['projects'])
            self.assertTrue(state['offers'][-1])
            cut=deepcopy(a);cut['forms'].pop('pause')
            self.assertFalse(historical_form_standing(cut,f))
            if child:self.assertEqual(a['forms']['quiet-return']['access'],'tacit')
            self.assertTrue(r.verify()['valid'])
        finally:r.close()
        r=reopen()
        try:
            step(r,'probe','REST')
            self.assertFalse(r.ledger.actor('a')[1]['projects']);self.assertTrue(r.verify()['valid'])
        finally:r.close()

    def test_adult_ordinary_form_repeated_historical_exercise(self):
        for mode in ('accept','decline','omit','requested','forge_election','forge_source','forge_means','rebind'):
            with self.subTest(mode=mode), TemporaryDirectory() as d:
                self.arm(Path(d)/'life',mode)

    def test_preverbal_newborn_can_use_and_reconstitute_form_without_adult_project(self):
        for mode in ('accept','omit'):
            with self.subTest(mode=mode), TemporaryDirectory() as d:
                self.arm(Path(d)/'life',mode,child=True)
