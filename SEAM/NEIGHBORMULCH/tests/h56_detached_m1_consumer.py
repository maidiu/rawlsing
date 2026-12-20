"""Actual independent sensory conditions and preverbal optional orientation."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from test_h34_m2_quiet_company import mii,NeighborEncounter
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,newborn,blank_world,canonical
from um_sorok_organism.world import site_environment_interval
from um_sorok_organism.ambient_sensory import ambient_rows,actor_ambient_access
from um_sorok_organism.constitution import actor_access

class AmbientLife(unittest.TestCase):
    def test_nonverbal_orientation_in_independently_changing_world(self):
        choice={'mode':None};received=[]
        def cb(task,p):
            if task=='actor_attempt':
                for q in p['practical_options']:
                    if q.get('grounds_status')=='ACTOR_ACCESSIBLE_AMBIENT_ORIENTATION' and q['modality']==choice['mode']:
                        return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':
                received.extend(deepcopy(p['experience'].get('perceived_cues',[])));return {'task':task,'candidates':[]}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'w');r=ConstitutiveRuntime(db,semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
            try:
                w=blank_world();w['sites']['home']['ordinary_environment']={'source_ref':'private-rain-cycle','origin_clock':0,'phases':[
                    {'ticks':6,'light':'lit','sound_path':'audible','ambient_features':[
                        {'id':'rain','modality':'auditory','quality':'Rain tapping softly','threshold':.2},
                        {'id':'cool','modality':'tactile','quality':'Cool moving air','threshold':.1}]},
                    {'ticks':5,'light':'dark','sound_path':'blocked','ambient_features':[
                        {'id':'warm','modality':'tactile','quality':'Warm still air','threshold':.1},
                        {'id':'hidden','modality':'visual','quality':'Bright red cloth','threshold':.1}]}]}
                p=[adult('father','Father'),newborn('nadia','Nadia')];r.ledger.initialize(w,p)
                w=r.ledger.world()[1];child=r.ledger.actor('nadia')[1];self.assertEqual(child['body']['language'],0)
                rows=actor_ambient_access(w,child,'home');self.assertEqual({q['modality'] for q in rows},{'auditory','tactile'})
                ref=next(q['ambient_feature_ref'] for q in rows if q['modality']=='auditory')
                bad=deepcopy(child);bad['body']['sensor']=.15;self.assertEqual({q['modality'] for q in actor_ambient_access(w,bad,'home')},{'tactile'})
                self.assertFalse(any(q.get('ambient_feature_ref')==ref for q in child['evidence_paths']))
                choice['mode']='auditory';x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('ORIENT','PERFORMED'))
                self.assertTrue(any(q.get('ambient_feature_ref')==ref and q['kind']=='performed_orient' for q in received))
                self.assertFalse(r.ledger.actor('nadia')[1]['projects'])
                n=NeighborEncounter(r,'visitor',mii_module=mii)
                n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY','user_conditions':{'home':{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'}},'actor_conditions':{a:{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for a in ('father','nadia')}},request_id='geometry')
                n.contribute('enter','MOVE',destination='home');surf=canonical(n.private_surface(n.new_private_profile()));self.assertIn('Rain tapping softly',surf);self.assertNotIn('Cool moving air',surf);self.assertNotIn('private-rain-cycle',surf)
                n.contribute('leave','LEAVE');w=r.ledger.world()[1];r.background(5-w['clock'],[])
                x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('ORIENT','BLOCKED')) # boundary intervenes
                w=r.ledger.world()[1];self.assertEqual([q['ambient_quality'] for q in ambient_rows(w,'home')],['Warm still air'])
                choice['mode']='tactile';self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                self.assertTrue(any(q.get('ambient_quality')=='Warm still air' for q in received))
                w=r.ledger.world()[1];p0=len(w['public_history']);start=w['clock'];out=r.background(22,[])
                w=r.ledger.world()[1];self.assertEqual(len(w['public_history']),p0)
                rows=out['period']['ordinary_environment_durations'][0]['phase_durations'];self.assertEqual(sum(x['ticks'] for x in rows),22);self.assertEqual([x['ticks'] for x in rows],[12,10]);self.assertIn('ambient_features',rows[0])
                self.assertEqual(out['period']['ordinary_environment_durations'],site_environment_interval(w,start,start+22))
                self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
            try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
            finally:r.close()
