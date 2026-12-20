"""Time-varying independent material site conditions on the existing clock."""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
import test_h36_m2_ordinary_material_life as owner
from um_sorok_organism.types import canonical
from um_sorok_organism.world import site_environment_at,site_environment_interval,effective_site_sensory_conditions
from um_sorok_organism.continuity_clock import next_discontinuity
from um_sorok_organism.material_objects import ordinary_surface
from neighbor_runtime import NeighborEncounter
from um_sorok_organism.runtime import ConstitutiveRuntime
import mii

class IndependentEnvironment(unittest.TestCase):
    def test_world_light_sound_and_actual_time(self):
        original=owner.habitat
        def habitat():
            w=original();w['sites']['home']['ordinary_environment']={
                'source_ref':'home-independent-light-sound','origin_clock':0,'phases':[
                    {'ticks':4,'light':'lit','sound_path':'audible'},
                    {'ticks':3,'light':'dark','sound_path':'blocked'},
                    {'ticks':2,'light':'dark','sound_path':'audible'}]}
            return w
        owner.habitat=habitat
        try:
            with tempfile.TemporaryDirectory() as d:
                db=Path(d)/'life';r,n=owner.build(db)
                try:
                    w=r.ledger.world()[1];self.assertEqual(w['clock'],2)
                    self.assertEqual(site_environment_at(w,'home')['light'],'lit')
                    out=n.contribute('turn','TURN_OBJECT',target_object_ref='tile');self.assertEqual(out['status'],'PERFORMED')
                    self.assertEqual(len(out['potential_actor_evidence']),2)
                    self.assertEqual(site_environment_at(r.ledger.world()[1],'home')['phase_index'],0)
                    n.contribute('rest-turn','WAIT') # clock 4: dark and sound obstructed
                    self.assertEqual(r.ledger.world()[1]['clock'],4)
                    view=n.private_surface(n.new_private_profile());self.assertNotIn('tile',view.get('available_objects',[]));self.assertFalse(any(x['kind']=='CO_PRESENT_ACTOR' for x in view['mandatory']))
                    self.assertEqual(n.contribute('blocked-turn','TURN_OBJECT',target_object_ref='tile')['status'],'BLOCKED')
                    result=r.step('a',requested_action='TURN_OBJECT',object_ref='tile');self.assertEqual(result['status'],'BLOCKED')
                    self.assertEqual(r.ledger.world()[1]['clock'],6)
                    # Sound produced at the new, audible phase; sight remains blocked.
                    words=n.contribute('heard','SAY',text='The room is dark.')
                    self.assertEqual(r.ledger.world()[1]['clock'],7)
                    self.assertEqual({x['modality'] for x in words['potential_actor_evidence']},{'auditory'})
                    self.assertTrue(all(x['basis']=='visitor_speech' for x in words['potential_actor_evidence']))
                    w=r.ledger.world()[1];self.assertFalse(any(c.get('visitor_ref') for c in w['cues'] if c['id'] in {e['cue_ref'] for e in words['potential_actor_evidence']}))
                    # Independent boundary can be reached without inventing an actor act.
                    self.assertEqual(site_environment_at(w,'home')['next_boundary'],9)
                    self.assertEqual(next_discontinuity(w,r.ledger.actors(),5)['at'],8) # transient sign expires first
                    e0=len([e for e in r.ledger.events() if e['kind']=='ACTOR_LIFE_TRANSITION'])
                    r.advance_to_discontinuity(5,processes=[])
                    x=r.advance_to_discontinuity(5,processes=[])
                    self.assertEqual(x['historical_discontinuity']['kind'],'ORDINARY_ENVIRONMENT_TRANSITION')
                    self.assertIsNone(x['high_resolution_actor_event']);self.assertEqual(r.ledger.world()[1]['clock'],9)
                    self.assertEqual(len([e for e in r.ledger.events() if e['kind']=='ACTOR_LIFE_TRANSITION']),e0)
                    n.contribute('look','LOOK',target_object_ref='tile');self.assertIn('striped',canonical(n.private_surface(n.new_private_profile(),command='look',target='tile')))
                    n.contribute('leave','LEAVE');w=r.ledger.world()[1];start=w['clock'];e0=len(r.ledger.events());p=r.background(90,processes=[])['period'];self.assertEqual(len(r.ledger.events()),e0+1)
                    self.assertEqual(p['ordinary_environment_durations'],site_environment_interval(w,start,start+90))
                    self.assertEqual([x['ticks'] for x in p['ordinary_environment_durations'][0]['phase_durations']],[40,30,20])
                    self.assertEqual(len(owner.obj(r)['ordinary_handling_history']),1)
                    r.close();r=ConstitutiveRuntime(str(db),semantic=owner.service(owner.neutral));n=NeighborEncounter(r,'visitor',mii_module=mii)
                    self.assertTrue(r.verify()['valid']);self.assertEqual(ordinary_surface(r.ledger.world()[1],owner.obj(r))['hue'],'blue')
                    self.assertFalse(r.ledger.world()[1]['neighbor_users']['visitor']['present']);print('ENVIRONMENT: finite independent sensory conditions; present boundary no actor step; 90-tick absent compression 40/30/20',flush=True)
                finally:r.close()
        finally:owner.habitat=original
    def test_phase_arithmetic_and_no_promotion(self):
        w=owner.habitat();w['sites']['home']['ordinary_environment']={'source_ref':'test','origin_clock':5,'phases':[{'ticks':2,'light':'lit','sound_path':'audible'},{'ticks':3,'light':'dark','sound_path':'unknown'}]}
        for start,end in ((0,3),(0,8),(6,7),(7,30),(0,9999),(111,10003)):
            rows=site_environment_interval(w,start,end)
            if end<=5:self.assertEqual(rows,[]);continue
            count=[0,0];before=0
            for t in range(start,end):
                s=site_environment_at(w,'home',t)
                if s is None:before+=1
                else:count[s['phase_index']]+=1
            self.assertEqual([r['ticks'] for r in rows[0]['phase_durations']],count);self.assertEqual(rows[0]['unmodeled_ticks'],before)
        w['clock']=5;self.assertEqual(effective_site_sensory_conditions(w,'home',{'light':'dark','sound_path':'blocked'}),{'light':'dark','sound_path':'blocked'})
        bad=deepcopy(w);bad['sites']['home']['ordinary_environment']['phases'][0]['ticks']=0
        with self.assertRaises(ValueError):site_environment_at(bad,'home')
