"""Second-generation continuation of the existing M1 native court.

The callback proposes meanings; the real runtime must qualify, settle and
retain every source. The existing first-generation fixture is reused unchanged
unless its optional continuation hook is supplied.
"""
from copy import deepcopy
import unittest
import test_m1_ruh_repeated_mediation as baseline
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.historical_formation import historical_form_standing


class RecursiveContinuation:
    def __init__(self,case,mode):
        self.case=case;self.mode=mode;self.stage=None

    def propose(self,task,p,phase):
        if self.stage is None:return None
        if task=='actor_attempt':
            if self.stage=='elect':
                options=[(o,q) for o in p['practical_options']
                         for q in o.get('historical_form_exercise_choices',[])
                         if o['operation']=='EAT' and q['source_form_ref']=='symbolic-meal']
                self.case.assertEqual(len(options),1)
                o,q=options[0]
                out={'task':task,'practical_option_id':o['option_id']}
                if self.mode!='omit':out['historical_form_exercise_ref']=q['id']
                return out
            return {'task':task,'action':'REST' if self.stage=='receive' else 'WAIT'}
        if task!='development':return None
        e=p['experience'];candidates=[]
        if self.stage=='address' and e.get('status')=='OBSERVED':
            choices=[(q,t) for q in p.get('historically_possible_symbolic_recognitions',[])
                     for t in q['targets'] if t['form_ref']=='symbolic-meal']
            self.case.assertEqual(len(choices),1)
            q,t=choices[0]
            self.case.assertEqual(q['received_words'],phase['words'])
            self.case.assertEqual(t['source_kind'],'ACTUALLY_FORMED_SYMBOLIC_PARTICIPATION')
            self.case.assertEqual(t['prior_symbolic_participation']['target_ref'],'recurrent-tension')
            if self.mode!='decline':
                candidates=[{'kind':'ADD_FORM',
                    'form':{'id':'articulation-two','kind':'MEDIATOR','content':'Sustenance can open ordinary possibilities.',
                            'cues':['speech'],'scope':{'locations':['home']},'enables':[],'access':'articulated'},
                    'source_links':[{'source_form_ref':'symbolic-meal','relation':'RECRUITS','direction':'FROM_NEW_FORM'}],
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],
                         'prior_episode_refs':[t['origin_episode_ref']],'source_form_refs':['symbolic-meal'],
                         'retain_current_receipt_witness':True,'symbolic_recognition_basis_ref':q['id']}}]
        if self.stage=='receive':
            choices=[q for q in p.get('historically_possible_symbolic_participations',[])
                     if q['mediator_ref']=='articulation-two' and q['target_ref']=='symbolic-meal']
            self.case.assertEqual(len(choices),0 if self.mode=='omit' else 1)
            if choices:
                q=choices[0]
                self.case.assertEqual((q['source_operation'],q['receiving_operation']),('EAT','REST'))
                candidates=[{'kind':'ADD_FORM',
                    'form':{'id':'symbolic-rest-two','kind':'TENSION','content':'Rest belongs within ordinary sustenance.',
                            'cues':['performed_rest'],'scope':{'locations':['home']},'enables':['REST'],
                            'tendencies':[{'action':'REST','polarity':'APPROACH'}]},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':q['current_sign_refs'],
                         'prior_episode_refs':[q['source_episode_ref']],
                         'source_form_refs':[q['mediator_ref'],q['target_ref']],
                         'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True,
                         'symbolic_participation_basis_ref':q['id']}}]
        return {'task':task,'candidates':candidates}

    def run(self,r,phase):
        def state():
            a=r.ledger.actor('a')[1];w=r.ledger.world()[1]
            return a,{q['id'] for q in compose(materialize(a,w),actor_access(a,w)).recruited}
        phase.update(speech=False,participation=None)
        self.stage='washout'
        for _ in range(8):
            q=r.step('a',requested_action='WAIT')
            self.case.assertEqual((q['attempt'],q['status']),('WAIT','PERFORMED'))
        a,reached=state()
        self.case.assertTrue(historical_form_standing(a,a['forms']['symbolic-meal']))
        self.case.assertNotIn('symbolic-meal',reached)
        self.stage='address'
        phase.update(speech=True,words='Feeding ourselves can open room for attention.')
        self.case.assertEqual(r.step('b')['status'],'PERFORMED')
        a,reached=state()
        admitted=self.mode!='decline'
        self.case.assertEqual('articulation-two' in a['forms'],admitted)
        self.case.assertEqual('symbolic-meal' in reached,admitted)
        self.case.assertNotIn('articulation',reached)
        if not admitted:
            self.case.assertTrue(r.verify()['valid']);return
        self.case.assertTrue(historical_form_standing(a,a['forms']['articulation-two']))
        phase['speech']=False;self.stage='elect'
        q=r.step('a');self.case.assertEqual((q['attempt'],q['status']),('EAT','PERFORMED'))
        self.stage='receive'
        q=r.step('a');self.case.assertEqual((q['attempt'],q['status']),('REST','PERFORMED'))
        a,reached=state()
        formed=self.mode!='omit'
        self.case.assertEqual('symbolic-rest-two' in a['forms'],formed)
        if formed:
            f=a['forms']['symbolic-rest-two'];b=f['historical_formation']['symbolic_participation_basis']
            self.case.assertTrue(historical_form_standing(a,f))
            self.case.assertEqual((b['mediator_ref'],b['target_ref']),('articulation-two','symbolic-meal'))
            cut=deepcopy(a)
            next(p for p in cut['evidence_paths'] if p['event']==b['source_event_ref']).pop(
                'pre_world_operative_policy_witness_analytic_only')
            self.case.assertFalse(historical_form_standing(cut,f))
            self.case.assertTrue(historical_form_standing(cut,cut['forms']['symbolic-meal']))
            self.case.assertTrue(historical_form_standing(a,f))
        self.case.assertTrue(r.verify()['valid'])


class RecursiveSymbolicLife(unittest.TestCase):
    def test_distinct_articulation_and_further_actual_formation(self):
        for mode in ('admit','decline','omit'):
            with self.subTest(mode=mode):
                baseline.RepeatedConfiguration().arm('APPROACH','admit',symbolic_mode='admit',
                    participation_mode='admit',continuation=RecursiveContinuation(self,mode))


if __name__=='__main__':unittest.main()
