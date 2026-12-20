"""BG23 actual particular ambient genesis and subsequent independent trial."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from dataclasses import asdict
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.constitution import actor_access,materialize,compose

class SensoryAfterlife(unittest.TestCase):
    def arm(self,mode):
        state={'op':'first'};seen=[];origin={}
        def cb(task,p):
            if task=='actor_attempt':
                opts=[q for q in p['practical_options'] if q.get('grounds_status')=='ACTOR_ACCESSIBLE_AMBIENT_ORIENTATION']
                if state['op']=='first':
                    q=next(q for q in opts if q['ambient_quality']=='Rain tapping softly')
                    origin['ref']=q['ambient_feature_ref'];return {'task':task,'practical_option_id':q['option_id']}
                ts=[q for q in p.get('possible_end_trials',[]) if q.get('operation')=='ORIENT'];seen[:]=deepcopy(ts)
                if state['op']=='trial' and ts:
                    self.assertEqual(len(ts),1)
                    return {'task':task,'possible_end_trial_id':ts[0]['trial_id'] if mode!='forge_ticket' else 'forged'}
                return {'task':task,'action':'WAIT'}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':
                if state['op']=='first' and mode!='no_notice' and p.get('actor',{}).get('id')=='father':
                    q=next(q for q in p['experience']['perceived_cues'] if q.get('kind')=='performed_orient' and q.get('ambient_feature_ref')==origin['ref'])
                    return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','possible_object':'Listen to that rain again','possible_means':['ORIENT'],'cue_terms':['ambient_auditory'],'perceived_cue_ref':q['id'],'origin_ambient_feature_ref':origin['ref'] if mode!='forge_origin' else 'ambient_feature_forged'}]}
                return {'task':task,'candidates':[]}
            raise RuntimeError(task)
        with tempfile.TemporaryDirectory() as td:
            db=str(Path(td)/'life');svc=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(db,semantic=svc)
            try:
                w=blank_world();w['sites']['home']['ordinary_environment']={'source_ref':'weather','origin_clock':0,'phases':[
                    {'ticks':6,'light':'lit','sound_path':'audible','ambient_features':[{'id':'rain','modality':'auditory','quality':'Rain tapping softly','threshold':.2},{'id':'fan','modality':'auditory','quality':'Fan hum','threshold':.2}]},
                    {'ticks':5,'light':'lit','sound_path':'audible','ambient_features':[{'id':'bell','modality':'auditory','quality':'Distant bell','threshold':.2}]}]}
                r.ledger.initialize(w,[adult('father','Father'),adult('mother','Mother')]);a='father'
                snap=(deepcopy(r.ledger.world()),deepcopy(r.ledger.actors()),r.ledger.events())
                if mode=='forge_origin':
                    with self.assertRaisesRegex(ValueError,'AMBIENT'):r.step(a)
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap);return
                x=r.step(a);self.assertEqual((x['attempt'],x['status']),('ORIENT','PERFORMED'))
                actor=r.ledger.actor(a)[1];w=r.ledger.world()[1];ends=actor.get('possible_ends',[])
                if mode!='no_notice':
                    self.assertEqual(len(ends),1);self.assertEqual(ends[0].get('origin_ambient_feature_ref'),origin['ref'])
                    e=ends[0]
                    for key,field in [('evidence_paths','event'),('lived_genesis_episodes','event_ref')]:
                        cut=deepcopy(actor);cut[key]=[q for q in cut[key] if q.get(field)!=e['origin_event']]
                        z=asdict(compose(materialize(cut,w),actor_access(cut,w)))
                        self.assertFalse(any(q.get('possible_end_ref')==e['id'] for o in z['candidate_actions'] for q in o.get('possible_end_trials',[])))
                target={'different':6,'boundary':5,'return':11}.get(mode,1)
                if target>w['clock']:r.background(target-w['clock'],[])
                r.close();r=ConstitutiveRuntime(db,semantic=svc)
                state['op']='wait' if mode=='nonselection' else 'trial'
                snap=(deepcopy(r.ledger.world()),deepcopy(r.ledger.actors()),r.ledger.events())
                if mode=='forge_ticket':
                    with self.assertRaisesRegex(ValueError,'UNISSUED_OR_AMBIGUOUS_POSSIBLE_END_TRIAL'):r.step(a)
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap);return
                y=r.step(a);expected='WAIT' if mode in ('different','no_notice','nonselection') else 'ORIENT'
                self.assertEqual(y['attempt'],expected)
                self.assertEqual(len(seen),0 if mode in ('different','no_notice') else 1);actor=r.ledger.actor(a)[1]
                records=[t for e in actor.get('possible_ends',[]) for t in e.get('trial_history',[])];self.assertEqual(len(records),int(expected=='ORIENT'))
                if records:
                    self.assertEqual(records[0]['selected_ambient_feature_ref'],origin['ref'])
                    self.assertEqual(y['status'],'BLOCKED' if mode=='boundary' else 'PERFORMED')
                    self.assertEqual(bool(records[0].get('personally_received_ambient_cue_ref')),mode!='boundary')
                self.assertFalse(actor['projects']);self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_actual_sensory_trials(self):
        for mode in ('same','different','return','boundary','nonselection','no_notice','forge_origin','forge_ticket'):
            with self.subTest(mode=mode):self.arm(mode)
