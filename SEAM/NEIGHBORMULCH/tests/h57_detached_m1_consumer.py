"""Shared cultural time has an independent, changeable material referent."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from test_h36_m2_ordinary_material_life import habitat,service,mii,NeighborEncounter
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,canonical
from um_sorok_organism.ordinary_occasions import POLICY,OFFER,ACCEPT,history,preproject_occasion_alternatives
from um_sorok_organism.constitution import actor_access

class MaterialOccasion(unittest.TestCase):
    def test_shared_object_not_shared_experience(self):
        chosen={};received=[]
        def cb(task,p):
            if task=='actor_attempt':
                for q in p['practical_options']:
                    if q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION' and q['operation']==chosen.get(p['actor']['id']):
                        return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                received.extend(deepcopy(p['experience'].get('perceived_cues',[])));return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            for movement in ('TURN_OBJECT','CARRY_OBJECT'):
                chosen.clear();received.clear();r=ConstitutiveRuntime(str(Path(d)/movement),semantic=service(cb))
                try:
                    w=habitat();w['ordinary_occasion_charters']={'exhibition':{'id':'exhibition','policy':POLICY,'source_ref':'private-exhibition','site':'home','activity':'INSPECT','activity_object_ref':'tile','participants':['a','b'],'places':1,'start':10,'end':20}}
                    r.ledger.initialize(w,[adult('a','A'),adult('b','B')]);n=NeighborEncounter(r,'visitor',mii_module=mii)
                    n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY','user_conditions':{'home':{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'}},'actor_conditions':{a:{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for a in ('a','b')}},request_id='geometry')
                    n.contribute('entry','MOVE',destination='home')
                    self.assertEqual(r.step('a',requested_action=OFFER,target='b',object_ref='exhibition')['status'],'PERFORMED')
                    w=r.ledger.world()[1];o=w['ordinary_occasion_history'][-1];ref=o['id'];self.assertEqual(o['activity_object_ref'],'tile')
                    b=r.ledger.actor('b')[1];rows=preproject_occasion_alternatives(w,b,actor_access(b,w),ACCEPT);self.assertEqual(rows[0]['occasion_terms']['activity_object_ref'],'tile')
                    chosen['b']=ACCEPT;self.assertEqual(r.step('b')['status'],'PERFORMED')
                    w=r.ledger.world()[1];r.background(10-w['clock'],[]);chosen.update(a='INSPECT',b='INSPECT')
                    self.assertEqual(r.step('a')['status'],'PERFORMED');w=r.ledger.world()[1]
                    first=[c for c in w['cues'] if c.get('kind')=='performed_inspect' and c.get('source_actor')=='a'][-1]
                    self.assertEqual(first['material_surface_features']['hue'],'red');self.assertEqual(first['private_to'],'a')
                    self.assertFalse(any(c['id']==first['id'] for c in actor_access(r.ledger.actor('b')[1],w).cues))
                    kwargs={'destination':'workshop'} if movement=='CARRY_OBJECT' else {}
                    self.assertEqual(n.contribute('change',movement,target_object_ref='tile',**kwargs)['status'],'PERFORMED')
                    w=r.ledger.world()[1];b=r.ledger.actor('b')[1];rows=preproject_occasion_alternatives(w,b,actor_access(b,w),'INSPECT')
                    if movement=='TURN_OBJECT':
                        self.assertEqual(len(rows),1);self.assertEqual(r.step('b')['status'],'PERFORMED')
                        w=r.ledger.world()[1];second=[c for c in w['cues'] if c.get('kind')=='performed_inspect' and c.get('source_actor')=='b'][-1]
                        self.assertEqual(second['material_surface_features']['hue'],'blue');self.assertEqual(second['private_to'],'b')
                    else:
                        self.assertEqual(rows,[]);self.assertEqual(r.step('b',requested_action='INSPECT',object_ref=ref)['status'],'BLOCKED')
                    w=r.ledger.world()[1];r.background(20-w['clock'],[]);w=r.ledger.world()[1];_,_,_,closed,acts=history(w)
                    self.assertEqual(set(acts[ref]),{'a','b'} if movement=='TURN_OBJECT' else {'a'});self.assertEqual(closed[ref]['unrepresented_participants'],[] if movement=='TURN_OBJECT' else ['b'])
                    self.assertNotIn('private-exhibition',canonical(received));self.assertTrue(r.verify()['valid'])
                    bad=deepcopy(w);next(e for e in bad['public_history'] if e.get('ordinary_occasion_ref')==acts[ref]['a']['id'])['inspected_material_object_ref']='other'
                    with self.assertRaisesRegex(ValueError,'OCCASION_INSPECTED_OBJECT_DIVERGENCE'):history(bad)
                finally:r.close()
