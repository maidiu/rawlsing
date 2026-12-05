"""Actual resumed care may constitute a new situated self-maintenance end."""
import tempfile, unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.development import InvalidDevelopment
import test_h10_m2_historical_recovery as m2_recovery

class RecoveryFormation(unittest.TestCase):
    def arm(self, db, *, nominate=True, acquire=True, work_hours=8, forge=False, prior=True, denied=False):
        state={'stage':'prior','offers':[],'options':[]}
        def model(task,p):
            if task=='actor_attempt':
                if p['actor']['id']!='mother':return {'task':task,'action':'WAIT'}
                stage=state['stage']
                desired={'prior':('CARE','care'),'train':('REST','recovery'),
                         'resumed':('CARE','care'),'maintain':('REST','sustain_care'),
                         'later':('CARE','care')}.get(stage)
                if desired:
                    rows=[o for o in p.get('practical_options',[]) if
                          (o.get('operation'),o.get('project_id'))==desired]
                    if stage=='maintain':state['options'].append(deepcopy(rows))
                    if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                for offer in p.get('historically_possible_recurrent_routines',[]):
                    if acquire and offer['basis']['operation']=='REST':
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE',
                            'basis':offer['basis'],'window_days':90,'hours_per_active_day':4.,
                            'provisional_exposure_fraction':1.}]}
                offers=p.get('historically_possible_recovery_formations',[])
                if offers:state['offers'].extend(deepcopy(offers))
                if offers and (nominate or forge):
                    o=offers[0];self.assertNotIn('own_rest_recovery_model',str(o))
                    self.assertNotIn('allocation_ref',str(o))
                    return {'task':task,'candidates':[{'kind':'ADD_FORM',
                        'resumed_care_basis_ref':'forged' if forge else o['id'],
                        'formation_basis':{'experience_ref':p['experience']['ref'],
                            'cue_refs':[o['current_sign_ref'],o['recipient_presence_ref']],
                            'prior_episode_refs':[o['prior_care_episode_ref'],*o['rest_episode_refs']],
                            'source_form_refs':[]},
                        'form':{'id':'sustain_form','kind':'RELATIONAL_INVESTMENT',
                            'content':'Rest can matter to my continuing care.',
                            'cues':['nadia'],'enables':['REST'],'strength':.8,
                            'scope':{'locations':['workshop'],'counterpart':'nadia'}},
                        'new_undertaking':{'id':'sustain_care','object':'maintain capacity in our care relation',
                            'motive':'Make room for my own recuperation.','means':['REST'],'priority':.8}}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        def open_rt():return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
        rt=open_rt()
        try:
            w=blank_world();w['accounts']['workshop_steward']=100.
            a=adult('mother','Mother','workshop');a['body']['rest']=.95
            b=adult('father','Father','workshop');n=newborn('nadia','Nadia','workshop')
            a['projects']=[{'id':'recovery','object':'ordinary bodily recuperation','means':['REST'],'status':'active'},
                {'id':'work','object':'livelihood','means':['WORK'],'status':'active'},
                {'id':'care','object':'care for Nadia','means':['CARE'],'status':'active','addressed_party_ref':'nadia'}]
            b['projects']=[{'id':'care-other','object':'care for Nadia','means':['CARE'],'status':'active','addressed_party_ref':'nadia'}]
            if denied:w['institutional_access_rules']=[{'id':'no-rest-here','source_ref':'fiction:rest-closes',
                'location':'workshop','operation':'REST','effective_from':8,'effective_until':None,
                'all_of':[{'kind':'CURRENT_SITE','equals':'home'}]}]
            rt.ledger.initialize(w,[a,b,n])
            if prior:self.assertEqual(rt.step('mother')['attempt'],'CARE')
            else:rt.step('mother',requested_action='CARE',target='nadia')
            state['stage']='train'
            for _ in range(3):self.assertEqual(rt.step('mother')['attempt'],'REST')
            for _ in range(4):self.assertEqual(rt.step('mother',requested_action='WORK')['status'],'PERFORMED')
            self.assertLess(rt.ledger.actor('mother')[1]['body']['rest'],.125)
            rows,rests=m2_recovery.HistoricalRecovery().processes(rt,work_hours=work_hours)
            pre=rt.ledger.actor('mother')[1]
            rt.background(50,rows+rests)
            after=rt.ledger.actor('mother')[1]
            self.assertEqual(after['lived_genesis_episodes'],pre['lived_genesis_episodes'])
            state['stage']='resumed'
            before=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
            if not acquire or work_hours==12 or denied:
                self.assertLess(after['body']['rest'],.125)
                self.assertEqual(rt.step('mother')['attempt'],'WAIT')
                self.assertEqual(state['offers'],[])
                return
            if forge:
                with self.assertRaisesRegex(InvalidDevelopment,'RECOVERY_FORMATION_UNQUALIFIED'):
                    rt.step('mother')
                self.assertEqual((rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']),before)
                return
            self.assertEqual(rt.step('mother')['attempt'],'CARE')
            self.assertEqual(bool(state['offers']),prior)
            formed=nominate and prior
            a=rt.ledger.actor('mother')[1]
            self.assertEqual('sustain_form' in a['forms'],formed)
            if formed:
                from um_sorok_organism.historical_recovery_formation import historical_recovery_basis_available
                basis=a['forms']['sustain_form']['historical_formation']['resumed_care_basis']
                self.assertTrue(historical_recovery_basis_available(a,basis))
                sever=deepcopy(a);sever['projects'][0]['recurrent_routines'][0]['modeled_course_receipts']=[]
                self.assertFalse(historical_recovery_basis_available(sever,basis))
                from um_sorok_organism.constitution import materialize,actor_access,compose
                world=rt.ledger.world()[1]
                # Actual stored history remains standing but the severed
                # source or absent recipient cannot recruit this course.
                good=compose(materialize(a,world),actor_access(a,world))
                self.assertIn('sustain_form',[f['id'] for f in good.recruited])
                bad=compose(materialize(sever,world),actor_access(sever,world))
                self.assertNotIn('sustain_form',[f['id'] for f in bad.recruited])
                absent=deepcopy(world);absent['positions']['nadia']='home'
                self.assertNotIn('sustain_form',[f['id'] for f in compose(materialize(a,absent),actor_access(a,absent)).recruited])
            state['stage']='later'
            while rt.ledger.actor('mother')[1]['body']['rest']>=.125:
                self.assertEqual(rt.step('mother')['attempt'],'CARE')
            old=rt.ledger.actor('mother')[1]
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        rt=open_rt()
        try:
            self.assertEqual(rt.ledger.actor('mother')[1],old)
            state['stage']='maintain';before=rt.ledger.actor('mother')[1]['body']['rest']
            result=rt.step('mother')
            self.assertEqual(result['attempt'],'REST' if formed else 'WAIT')
            self.assertEqual(bool(state['options'][-1]),formed)
            if formed:self.assertGreater(rt.ledger.actor('mother')[1]['body']['rest'],before)
            state['stage']='later';comfort=rt.ledger.actor('nadia')[1]['body']['comfort']
            result=rt.step('mother')
            self.assertEqual(result['attempt'],'CARE' if formed else 'WAIT')
            if formed:
                self.assertEqual(result['status'],'PERFORMED')
                self.assertGreaterEqual(rt.ledger.actor('nadia')[1]['body']['comfort'],comfort)
                self.assertEqual(rt.ledger.world()[1]['public_history'][-1]['outcome'],'CARE_GIVEN')
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_recovered_care_generates_optional_new_self_maintenance(self):
        with tempfile.TemporaryDirectory() as d:
            for key,kw in [('positive',{}),('abstain',{'nominate':False}),('injected_prior',{'prior':False})]:
                with self.subTest(key=key):self.arm(Path(d)/key,**kw)

    def test_material_interruption_and_forged_formation(self):
        with tempfile.TemporaryDirectory() as d:
            for key,kw in [('no_acquisition',{'acquire':False}),('competing_work',{'work_hours':12}),('denied',{'denied':True}),('forged',{'forge':True})]:
                with self.subTest(key=key):self.arm(Path(d)/key,**kw)

if __name__=='__main__':unittest.main()
