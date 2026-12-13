"""HA LXX: a later actual receiving act may transform supported group history."""
from pathlib import Path
from copy import deepcopy
from dataclasses import replace
import tempfile, unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.collective_interval import settled_plural_interval
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.historical_formation import historical_form_standing
from test_h42_m2_dependent_care import fixture


class CollectiveInterval(unittest.TestCase):
    def test_actual_collective_interval_and_receiving(self):
        for arm in ('resume','withheld_only','decline'):
            stage={'receive':False};offers=[]
            def model(task,p):
                if task=='expression':return {'task':task,'surface':'Singing together.'}
                if task=='actor_attempt':
                    if p['actor']['id']=='mother' and not p.get('requesting_actor'):
                        for q in p.get('ensemble_options',[]):
                            if q['invited_actor_refs']==['father','friend']:
                                return {'task':task,'practical_option_id':q['option_id']}
                    if p.get('requesting_actor')=='mother':
                        for q in p['practical_options']:
                            if q['operation']=='SING' and q['project_id']=='song':
                                return {'task':task,'practical_option_id':q['option_id']}
                    return {'task':task,'action':'WAIT'}
                if task!='development':raise AssertionError(task)
                if stage['receive'] and p['actor']['id']=='mother':
                    rows=[q for q in p.get('historically_possible_aggregate_practice_formations',[])
                          if q.get('plural_interval_scope')]
                    offers.extend(deepcopy(rows))
                    if rows and arm=='resume':
                        q=rows[-1];e=p['experience']
                        c=next(c for c in e['perceived_cues'] if c['id']==q['current_sign_ref'])
                        return {'task':task,'candidates':[{'kind':'ADD_FORM',
                            'form':{'id':'inhabited_company','kind':'PRACTICE',
                                'content':'Returning to our particular singing has become a familiar part of life.',
                                'cues':[c['kind']],'enables':['SING'],
                                'scope':{'locations':[q['location']]},'access':'tacit'},
                            'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],
                                'prior_episode_refs':[q['prior_episode_ref']],'source_form_refs':[],
                                'aggregate_practice_basis_ref':q['id'],
                                'aggregate_recruitment_mode':'INHABITED_LOCAL_CONTEXT'}}]}
                if not stage['receive']:
                    for q in p.get('historically_possible_recurrent_routines',[]):
                        if q['basis'].get('coactivity_group'):
                            return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE',
                                'basis':q['basis'],'window_days':90,'hours_per_active_day':4.,
                                'provisional_exposure_fraction':1.}]}
                return {'task':task,'candidates':[]}
            with tempfile.TemporaryDirectory() as d:
                r=ConstitutiveRuntime(str(Path(d)/arm),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,people=fixture();people.append(adult('friend','Friend','workshop'))
                    for a in people:
                        if a['id']=='neighbor':a['location']='home'
                        if a['id'] in ('mother','father','friend'):
                            a['location']='workshop'
                            a['projects'].append({'id':'song','object':'sing together','means':['SING'],'status':'active'})
                    r.ledger.initialize(w,people)
                    for _ in range(3):
                        result=r.step('mother');self.assertEqual((result['attempt'],result['status']),('SING','PERFORMED'))
                    w=r.ledger.world()[1]
                    rows=[{**q,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'}
                          for q in acquired_routine_processes(w)]
                    self.assertEqual(len(rows),3)
                    before=deepcopy(r.ledger.actors());events=deepcopy(w['public_history'])
                    periods=[]
                    if arm!='withheld_only':periods.append(r.background(2,rows)['period'])
                    interrupted=r.background(2,[q for q in rows if q['actor']!='friend'])['period']
                    self.assertFalse(interrupted['supported_practice_doses'])
                    if arm!='withheld_only':periods.append(r.background(2,rows)['period'])
                    w=r.ledger.world()[1];a=r.ledger.actor('mother')[1]
                    self.assertEqual(w['public_history'],events)
                    self.assertEqual(a['lived_genesis_episodes'],before['mother']['lived_genesis_episodes'])
                    self.assertEqual(a['memories'],before['mother']['memories'])
                    refs=[q['id'] for q in a['practice_exposures'] if q.get('support_configuration')=='PLURAL_COMPONENT_PRACTICE']
                    self.assertEqual(len(refs),len(periods))
                    self.assertTrue(all(settled_plural_interval(w,a,ref) for ref in refs))
                    self.assertNotIn('inhabited_company',a['forms'])
                    stage['receive']=True;self.assertEqual(r.step('mother')['status'],'PERFORMED')
                    a=r.ledger.actor('mother')[1];w=r.ledger.world()[1]
                    self.assertEqual({q['practice_ref'] for q in offers},set(refs))
                    self.assertEqual('inhabited_company' in a['forms'],arm=='resume')
                    if arm=='resume':
                        f=a['forms']['inhabited_company'];const=materialize(a,w);access=actor_access(a,w)
                        self.assertTrue(historical_form_standing(const,f))
                        self.assertIn(f['id'],[q['id'] for q in compose(const,access).recruited])
                        away=replace(access,cues=[c for c in access.cues if c.get('source_actor')!='friend'])
                        self.assertNotIn(f['id'],[q['id'] for q in compose(const,away).recruited])
                        cut=deepcopy(w);cut['historical_time_allocations']=[]
                        self.assertFalse(historical_form_standing(materialize(a,cut),f))
                        self.assertTrue(historical_form_standing(materialize(a,w),f))
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
