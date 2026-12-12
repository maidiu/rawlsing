"""H67 atomic personal sensory receipt and bounded projection."""
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.constitution import actor_access,materialize
from um_sorok_organism.attention_field import situate_attention
from um_sorok_organism.modality_history import FIELD,qualified_modalities,exposure_counter

class SensoryHistory(unittest.TestCase):
    def test_actual_receipt_cold_reopen_and_projection(self):
        def cb(task,p):
            if task=='actor_attempt':
                q=next(q for q in p['practical_options'] if q.get('grounds_status')=='ACTOR_ACCESSIBLE_AMBIENT_ORIENTATION' and q.get('ambient_quality')=='Rain')
                return {'task':task,'practical_option_id':q['option_id']}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':return {'task':task,'candidates':[]}
            raise RuntimeError(task)
        with tempfile.TemporaryDirectory() as td:
            db=str(Path(td)/'life');svc=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(db,semantic=svc)
            try:
                w=blank_world();phase={'ticks':20,'light':'lit','sound_path':'audible','ambient_features':[
                    {'id':'rain','modality':'auditory','quality':'Rain','threshold':.2}]}
                w['sites']['home']['ordinary_environment']={'source_ref':'weather','origin_clock':0,'phases':[phase,{'ticks':phase['ticks'],'light':'dark','sound_path':'blocked','ambient_features':[]}]}
                r.ledger.initialize(w,[adult('a','A')])
                for _ in range(3):
                    x=r.step('a');self.assertEqual((x['attempt'],x['status']),('ORIENT','PERFORMED'))
                self.assertTrue(r.verify()['valid']);r.close();r=ConstitutiveRuntime(db,semantic=svc)
                a=r.ledger.actor('a')[1];w=r.ledger.world()[1];paths=a['evidence_paths']
                auditory=[p for p in paths if 'auditory' in qualified_modalities('a',p)]
                self.assertEqual(len(auditory),3)
                c=materialize(a,w);base=exposure_counter(c,.1);self.assertEqual(base['sensory:auditory'],3)
                dup=deepcopy(c);dup.evidence_paths.append(deepcopy(auditory[0]))
                self.assertEqual(exposure_counter(dup,.1),base)
                for mode in ('source','foreign','tamper'):
                    cut=deepcopy(c);q=next(p for p in cut.evidence_paths if p['event']==auditory[0]['event'])
                    if mode=='source':q['received_cue_refs']=[]
                    if mode=='foreign':q[FIELD]['actor']='other'
                    if mode=='tamper':q[FIELD]['id']='forged'
                    self.assertEqual(exposure_counter(cut,.1)['sensory:auditory'],2)
                # Controlled preverbal reader contrast, not a claim that the
                # adult fixture is an infant or has undergone regression.
                c.body.update(language=.1,rest=.8,comfort=.8,arousal=.5)
                access=actor_access(a,w);aud=next(q for q in access.cues if q['kind']=='ambient_feature_present')
                rows=[{**aud,'id':f'controlled-sound-{i}'} for i in range(7)]
                rows.append({**aud,'id':'controlled-visual','modality':'visual'})
                f=situate_attention(c,replace(access,cues=rows),ceiling=2)['frame']
                self.assertIn('controlled-visual',f['focally_eligible_cue_refs'])
                self.assertEqual(len(f['focally_eligible_cue_refs']),2)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

if __name__=='__main__':unittest.main()
