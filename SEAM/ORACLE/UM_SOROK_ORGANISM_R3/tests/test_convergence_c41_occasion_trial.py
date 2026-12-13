"""BG22 actual prospective temporal activity, no preinstalled recipient end."""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from test_h51_m2_ordinary_occasions import fixture,invite
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import OFFER,ACCEPT,DECLINE,FLEX_POLICY,window_request,history
from um_sorok_organism.prospective_horizon import select_bounded_exploratory_trial,received_end_source_standing

class ParticularOccasionTrial(unittest.TestCase):
    def arm(self,mode):
        state={'op':DECLINE};seen=[]
        def cb(task,p):
            a=p.get('actor',{}).get('id')
            if task=='actor_attempt':
                if a!='neighbor':return {'task':task,'action':'WAIT'}
                if state['op']==DECLINE:
                    rows=[q for q in p['practical_options'] if q['operation']==DECLINE and q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION']
                    self.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
                rows=[q for q in p.get('possible_end_trials',[]) if q['operation']==OFFER]
                seen[:]=deepcopy(rows)
                if rows:
                    self.assertGreater(len(rows),1)
                    self.assertTrue(all(q.get('selected_occasion_option_ref') for q in rows))
                    self.assertIsNone(select_bounded_exploratory_trial([o for o in p['options'] if o['action']==OFFER]))
                    chosen=[q for q in rows if q['selected_occasion_terms']=={'activity':'SING','start':10,'end':14}]
                    self.assertEqual(len(chosen),1)
                    if mode!='abstain':return {'task':task,'possible_end_trial_id':'forged_trial' if mode=='forge' else chosen[0]['trial_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                exp=p['experience']
                if a=='neighbor' and exp.get('own_action')==DECLINE and mode!='no_notice':
                    q=[c for c in exp['perceived_cues'] if c.get('source_actor')=='neighbor' and c['kind']=='performed_decline_ordinary_occasion']
                    self.assertEqual(len(q),1)
                    return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','possible_object':'Perhaps a shorter time together.',
                        'possible_means':[OFFER],'cue_terms':['coactor'],'perceived_cue_ref':q[0]['id']}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise RuntimeError(task)
        service=ValidatingSemanticService(CallbackLLMProvider(cb))
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=service)
            try:
                w,p=fixture();w['ordinary_occasion_charters']['song'].update(policy=FLEX_POLICY,start=6,end=30)
                for a in p:a['projects']=[]
                r.ledger.initialize(w,p);prior=invite(r,'father','neighbor',window_request('song',10,26))
                self.assertEqual(r.step('neighbor')['attempt'],DECLINE)
                a=r.ledger.actor('neighbor')[1];ends=a['possible_ends']
                self.assertEqual(len(ends),int(mode!='no_notice'))
                if ends:
                    self.assertTrue(received_end_source_standing(a,ends[0]))
                    for attr in ('evidence_paths','lived_genesis_episodes'):
                        b=deepcopy(a);b[attr]=[]
                        self.assertFalse(received_end_source_standing(b,ends[0]))
                r.close();r=ConstitutiveRuntime(db,semantic=service)
                state['op']='TRIAL';before=(deepcopy(r.ledger.world()),deepcopy(r.ledger.actors()),r.ledger.events())
                if mode=='forge':
                    with self.assertRaisesRegex(ValueError,'UNISSUED_OR_AMBIGUOUS_POSSIBLE_END_TRIAL'):
                        r.step('neighbor')
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                else:
                    x=r.step('neighbor');performed=mode=='accept'
                    self.assertEqual(x['attempt'],OFFER if performed else 'WAIT')
                    w=r.ledger.world()[1];a=r.ledger.actor('neighbor')[1]
                    self.assertFalse(a['projects'])
                    self.assertEqual(sum(len(e.get('trial_history',[])) for e in a['possible_ends']),int(performed))
                    if performed:
                        new=next(o for o in history(w)[1].values() if o.get('counteroffer_of')==prior)
                        self.assertEqual((new['start'],new['end']),(10,14))
                        trial=a['possible_ends'][0]['trial_history'][0]
                        self.assertEqual(trial['selected_occasion_terms'],{'activity':'SING','start':10,'end':14})
                        self.assertEqual(trial['selected_occasion_world_request']['addressed_party_ref'],'father')
                        self.assertNotIn('ordinary_course_basis_ref',trial)
                        self.assertFalse(history(w)[2])
                    self.assertEqual(bool(seen),mode!='no_notice')
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_actual_selected_trial_and_refusals(self):
        for mode in ('accept','abstain','no_notice','forge'):
            with self.subTest(mode=mode):self.arm(mode)
