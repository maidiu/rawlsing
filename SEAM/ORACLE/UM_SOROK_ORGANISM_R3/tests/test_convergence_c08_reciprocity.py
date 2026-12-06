"""C08: independent material allocation -> actual child call -> optional
further purpose -> later exercise -> independent adult's further activity.

Controlled sourcefree R65-like household, adapted from H26 M1/M2. No claims
of live generation, full ontogenesis or universal social priority.
"""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import ValidatingSemanticService, CallbackLLMProvider
from um_sorok_organism.co_regulation_history import exercised_coregulation_sources
from um_sorok_organism.historical_formation import historical_form_standing
from test_h26_m2_commons_reserve import CommonsReserve, install_reserve

class ConvergenceReciprocity(unittest.TestCase):
    def test_independent_food_conditions_further_relational_history(self):
        rows=[]
        with tempfile.TemporaryDirectory() as d:
            for reserve,admit in ((True,True),(True,False),(False,False)):
                with self.subTest(reserve=reserve,admit=admit):
                    rows.append(self.arm(Path(d)/f'{reserve}-{admit}.db',reserve,admit))
        self.assertEqual(len(rows),3)
        self.assertEqual(rows[0]['before_call'],rows[1]['before_call'])
        self.assertEqual(rows[0]['after_call'],rows[1]['after_call'])
        self.assertEqual(rows[0]['source'],rows[1]['source'])
        self.assertEqual([x['later'] for x in rows],['SIGNAL','WAIT','WAIT'])
        print('C08_RECIPROCITY',rows,flush=True)

    def arm(self,db,reserve,admit):
        ctl={'phase':'donate','offers':[]}
        def policy(task,p):
            aid=p.get('actor',{}).get('id');phase=ctl['phase']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if aid=='giver' and p.get('requesting_actor')=='child':
                    return {'task':task,'action':'CARE' if phase=='return' else 'FEED'}
                if aid=='donor' and phase=='donate':
                    q=[x for x in p['practical_options'] if x.get('project_id')=='pool' and x['operation']=='CONTRIBUTE_FOOD_COMMONS']
                    self.assertTrue(q);return {'task':task,'practical_option_id':q[0]['option_id']}
                if aid=='child':
                    if phase in ('acquire','receive'):return {'task':task,'action':'ORIENT'}
                    if phase=='later':
                        q=[x for x in p['practical_options'] if x.get('project_id')=='renew_contact' and x['operation']=='ORIENT']
                        return {'task':task,'practical_option_id':q[0]['option_id']} if q else {'task':task,'action':'WAIT'}
                    if phase=='return' and 'renew-contact' not in {x['id'] for x in p['situated']['recruited']}:
                        return {'task':task,'action':'WAIT'}
                    if phase in ('call','return'):
                        q,=[x for x in p['practical_options'] if x.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION' and x['world_request']['addressed_party_ref']=='giver']
                        return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            self.assertEqual(task,'development');cs=[]
            if aid=='child' and phase=='acquire':
                q,=[x for x in p['historically_possible_plural_care'] if x['caregiver_ref']=='giver']
                cs=[{'kind':'ACQUIRE_CO_REGULATION_ORIENTATION','caregiver_ref':'giver','perceived_cue_ref':q['perceived_cue_ref'],'period_refs':[],'lived_care_event_refs':q['high_resolution_care_refs'][-1:]}]
            if aid=='child' and phase=='receive':
                rows=p.get('historically_exercised_coregulation_sources',[]);ctl['offers']=deepcopy(rows)
                if admit:
                    q,=rows;exp=p['experience']
                    sign,=[x for x in exp['perceived_cues'] if x.get('kind')=='performed_orient' and x.get('source_actor')=='child']
                    presence,=[x for x in exp['perceived_cues'] if x.get('kind')=='coactor_present' and x.get('source_actor')=='giver']
                    cs=[{'kind':'ADD_FORM','formation_basis':{'experience_ref':exp['ref'],'cue_refs':[sign['id'],presence['id']],'prior_episode_refs':[q['episode_ref']],'source_form_refs':[],'exercised_coregulation_source_ref':q['id']},
                         'form':{'id':'renew-contact','kind':'MEDIATOR','content':'Return toward renewed contact.','cues':['giver'],'enables':['ORIENT'],'scope':{'locations':['home'],'counterpart':'giver'}},
                         'new_undertaking':{'id':'renew_contact','object':'Return to shared encounter','motive':'A further occasion for contact','means':['ORIENT'],'priority':.9}}]
            return {'task':task,'candidates':cs}
        def runtime():
            return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        def child(rt):return rt.ledger.actor('child')[1]
        def giver(rt):return rt.ledger.actor('giver')[1]
        def stock(rt):return rt.ledger.world()[1]['sites']['home']['mutual_aid_food']
        rt=runtime()
        try:
            CommonsReserve().seed(rt)
            for _ in range(2):
                x=rt.step('donor');self.assertEqual((x['attempt'],x['status']),('CONTRIBUTE_FOOD_COMMONS','PERFORMED'))
                rt.step('donor',requested_action='REST')
            self.assertEqual(stock(rt),2)
            if reserve:install_reserve(rt)
            ctl['phase']='quiet'
            # First supporting call requested; only the later call must be
            # selected through acquired personal history.
            x=rt.step('child',requested_action='SIGNAL',target='giver')
            self.assertEqual((x['coactor'],x['status']),('FEED','PERFORMED'))
            self.assertEqual(stock(rt),1)
            ctl['phase']='acquire';self.assertEqual(rt.step('child')['attempt'],'ORIENT')
            ori,=child(rt)['co_regulation_orientations']
            self.assertTrue(ori['source_lived_care_event_refs'])
            ctl['phase']='quiet'
            # Same requested self-meal, independent world availability differs.
            x=rt.step('other',requested_action='EAT')
            self.assertEqual(x['status'],'BLOCKED' if reserve else 'PERFORMED')
            self.assertEqual(stock(rt),int(reserve))
            rt.step('giver',requested_action='REST')
            before=child(rt)['body']['nutrition'];ncare=len(child(rt)['experienced_care_events'])
            ctl['phase']='call';x=rt.step('child')
            self.assertEqual((x['attempt'],x['coactor'],x['status']),('SIGNAL','FEED','PERFORMED' if reserve else 'PARTIAL'))
            self.assertEqual(stock(rt),0)
            after=child(rt)['body']['nutrition']
            self.assertEqual(len(child(rt)['experienced_care_events']),ncare+int(reserve))
            if reserve:self.assertGreater(after,before)
            else:self.assertLessEqual(after,before)
            sources=exercised_coregulation_sources(child(rt),'home',rt.ledger.world()[1]['clock']+1)
            self.assertEqual(bool(sources),reserve)
            ctl['phase']='receive';self.assertEqual(rt.step('child')['attempt'],'ORIENT')
            self.assertEqual(bool(ctl['offers']),reserve)
            state=child(rt);self.assertEqual('renew-contact' in state['forms'],admit)
            if admit:
                f=state['forms']['renew-contact'];self.assertTrue(historical_form_standing(state,f))
                u=f['historical_formation']['exercised_coregulation_use']
                self.assertEqual(u,ctl['offers'][0])
                broken=deepcopy(state);broken['experienced_care_events']=[x for x in broken['experienced_care_events'] if x['id']!=u['care_ref']]
                self.assertFalse(historical_form_standing(broken,f))
            frozen=(rt.ledger.world(),rt.ledger.actors());rt.close();rt=runtime()
            self.assertEqual((rt.ledger.world(),rt.ledger.actors()),frozen)
            ctl['phase']='later';self.assertEqual(rt.step('child')['attempt'],'ORIENT' if admit else 'WAIT')
            ctl['phase']='quiet';rt.step('giver',requested_action='REST');rt.step('child',requested_action='WAIT')
            old=len(giver(rt).get('care_contribution_episodes',[]));rest=giver(rt)['body']['rest']
            ctl['phase']='return';x=rt.step('child')
            self.assertEqual(x['attempt'],'SIGNAL' if admit else 'WAIT')
            if admit:
                self.assertEqual((x['coactor'],x['status']),('CARE','PERFORMED'))
                self.assertLess(giver(rt)['body']['rest'],rest)
                self.assertEqual(len(giver(rt)['care_contribution_episodes']),old+1)
                self.assertNotIn('renew-contact',giver(rt)['forms'])
            else:self.assertEqual(len(giver(rt).get('care_contribution_episodes',[])),old)
            self.assertTrue(rt.verify()['valid'])
            return {'reserve':reserve,'admit':admit,'before_call':before,'after_call':after,'source':bool(sources),'later':x['attempt'],'adult_care_delta':len(giver(rt).get('care_contribution_episodes',[]))-old}
        finally:rt.close()
