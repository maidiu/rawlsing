"""Actual departure vs absent state, distinct recipients and independent sensory channels."""
from pathlib import Path
from copy import deepcopy
import tempfile, unittest
import sys
ROOT=Path(__file__).resolve().parents[3]
for path in (ROOT/'SEAM'/'ORACLE'/'UM_SOROK_ORGANISM_R3',
             ROOT/'WORKER_RETURNS'/'SOROK-P6-ONE-LIVING-HOUSE-R1',
             ROOT/'SEAM'/'NEIGHBORMULCH'):
    sys.path.insert(0,str(path))
import mii
from neighbor_runtime import NeighborEncounter, EncounterRefusal
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import actor_access

class Departure(unittest.TestCase):
    def build(self,db):
        def policy(task,p):
            if task=='actor_attempt':return {'task':task,'action':'REST'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        sem=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=sem)
        w=blank_world();w['neighbor_routes']={'home':['workshop'],'workshop':['home']}
        people=[adult('seen','Seen','home'),adult('heard','Heard','home'),adult('neither','Neither','home'),adult('elsewhere','Elsewhere','workshop')]
        r.ledger.initialize(w,people);n=NeighborEncounter(r,'visitor',mii_module=mii)
        n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY','user_conditions':{loc:{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'} for loc in ('home','workshop')},'actor_conditions':{p['id']:{'facing':'away' if p['id']=='heard' else 'entrance','visual':p['id']!='neither','light':'lit','sightline':'unobstructed','hearing':p['id']!='neither','sound_path':'audible'} for p in people}},request_id='geometry')
        return r,n,sem
    def cues(self,r,who):
        w=r.ledger.world()[1];return [c for c in actor_access(r.ledger.actor(who)[1],w).cues if c['kind'].startswith('visitor_departure')]
    def test_departure_distinct_access_and_cold_expiry(self):
        for op in ('MOVE','LEAVE'):
            with self.subTest(op=op), tempfile.TemporaryDirectory() as d:
                db=Path(d)/'life';r,n,sem=self.build(db)
                try:
                    n.contribute('enter','MOVE',destination='home');before=r.ledger.actors()
                    blocked=n.contribute('blocked','MOVE',destination='hall');self.assertEqual(blocked['status'],'BLOCKED');self.assertEqual(self.cues(r,'seen'),[])
                    kwargs={'destination':'workshop'} if op=='MOVE' else {};out=n.contribute('departure',op,**kwargs);self.assertEqual(out['status'],'PERFORMED');self.assertEqual(r.ledger.actors(),before)
                    seen=self.cues(r,'seen');heard=self.cues(r,'heard');self.assertEqual([c['kind'] for c in seen],['visitor_departure_sound','visitor_departure']);self.assertEqual([c['kind'] for c in heard],['visitor_departure_sound']);self.assertEqual(self.cues(r,'neither'),[]);self.assertEqual(self.cues(r,'elsewhere'),[])
                    self.assertEqual(seen[1]['visitor_ref'],'visitor');self.assertNotIn('visitor_ref',seen[0]);self.assertNotIn('visitor_ref',heard[0]);self.assertTrue(all(c['source_actor'] is None and c['visitor_event_ref']==out['event_ref'] and c['location']=='home' for c in seen+heard))
                    self.assertTrue(all('destination' not in c for c in seen+heard));self.assertEqual(n.contribute('departure',op,**kwargs)['receipt'],out['receipt']);self.assertEqual(self.cues(r,'seen'),seen)
                    if op=='MOVE':self.assertTrue(any(c['kind']=='visitor_arrival' for c in actor_access(r.ledger.actor('elsewhere')[1],r.ledger.world()[1]).cues))
                    r.close();r=ConstitutiveRuntime(str(db),semantic=sem);n=NeighborEncounter(r,'visitor',mii_module=mii);self.assertEqual(self.cues(r,'seen'),seen)
                    if op=='LEAVE':
                        # A repeated leave is not a second local departure.
                        n.contribute('again','LEAVE');self.assertEqual(self.cues(r,'seen'),[])
                        self.assertEqual(n.continue_absent_life_until(out['event_ref'],r.ledger.world()[1]['clock']+2)['status'],'AT_OR_PAST_ABSENCE_TARGET')
                    else:n.independent_actor_beat('seen');self.assertEqual(self.cues(r,'seen'),[])
                    self.assertTrue(r.verify()['valid']);print('H33 departure',op,'seen',len(seen),'heard',len(heard),'unavailable 0; expired',flush=True)
                finally:r.close()
    def test_first_absence_opportunity_does_not_depend_on_requested_horizon(self):
        first=[]
        for horizon in (1,4):
            with tempfile.TemporaryDirectory() as d:
                r,n,sem=self.build(Path(d)/'life')
                try:
                    n.contribute('enter','MOVE',destination='home');leave=n.contribute('leave','LEAVE');cut=r.ledger.world()[1]['clock'];events=len(r.ledger.events())
                    result=n.continue_absent_life_until(leave['event_ref'],cut+horizon)
                    tail=r.ledger.events()[events:];self.assertTrue(tail);e=tail[0]
                    self.assertEqual(e['kind'],'ACTOR_LIFE_TRANSITION');self.assertEqual(e['clock'],cut+1)
                    self.assertEqual(e['envelope']['payload']['actual']['action'],'REST');self.assertTrue(e['actor_id'] in r.ledger.actors())
                    self.assertEqual(len([q for q in tail if q['kind']=='NEIGHBOR_USER_CONTRIBUTION']),0)
                    self.assertNotIn('visitor_surface',result);first.append((e['actor_id'],e['envelope']['payload']['actual']['action']))
                    before=r.ledger.world();retry=n.continue_absent_life_until(leave['event_ref'],cut+horizon);self.assertFalse(retry['new_world_events']);self.assertEqual(r.ledger.world(),before)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
        self.assertEqual(first[0],first[1]);print('H33 first independent absence beat conserved across horizons',first,flush=True)

if __name__=='__main__':unittest.main()
