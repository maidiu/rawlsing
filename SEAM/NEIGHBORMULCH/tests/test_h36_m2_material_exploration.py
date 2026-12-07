"""Ordinary object exploration, finite surfaces and optional personal history."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
import test_h34_m2_quiet_company as bootstrap
import mii
from neighbor_runtime import NeighborEncounter,_public_material_projection
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world,GRADE,canonical
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_objects import ordinary_surface

SECRET='Private ownership/history cannot become a visible quality.'
PREFERENCE='The sight of blue rounded things has become interesting in itself.'

def world_fixture():
    w=blank_world()
    for ref,loc,hue,pattern in [('first','home','blue','striped'),('second','workshop','blue','spotted'),('contrast','workshop','red','striped')]:
        w['material_objects'][ref]={'id':ref,'kind':'ORDINARY_MATERIAL_OBJECT','location':loc,'visible':True,'grade':GRADE,'condition':.96,'owner':'private-owner','private_history':SECRET,'surface_features':{'hue':hue,'contour':'round','pattern':pattern}}
    return w

def build(db,cb,*,actor_visible=True,visitor_visible=True):
    sem=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(str(db),semantic=sem)
    a=adult('a','A');b=adult('b','B');r.ledger.initialize(world_fixture(),[a,b]);n=NeighborEncounter(r,'visitor',mii_module=mii)
    n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY','user_conditions':{loc:{'light':'lit' if visitor_visible else 'dark','sightline':'unobstructed' if visitor_visible else 'blocked','hearing':True,'sound_path':'audible','legibility':'readable'} for loc in ('home','workshop')},'actor_conditions':{who:{'facing':'entrance','visual':actor_visible if who=='a' else True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for who in ('a','b')}},request_id='geometry')
    n.contribute('enter','MOVE',destination='home');return r,n,sem

class MaterialExploration(unittest.TestCase):
    def test_shared_object_different_private_access(self):
        for visible in (True,False):
            with self.subTest(visible=visible),tempfile.TemporaryDirectory() as d:
                def cb(task,p):
                    if task=='actor_attempt':
                        choices=[q for q in p['practical_options'] if q['operation']=='INSPECT' and q['world_request'].get('material_object_ref')=='first']
                        return {'task':task,'practical_option_id':choices[0]['option_id']} if choices else {'task':task,'action':'WAIT'}
                    if task=='development':return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                r,n,sem=build(Path(d)/'life',cb,actor_visible=visible)
                try:
                    profile=n.new_private_profile();w=r.ledger.world()[1];projection=_public_material_projection(w,'home')['first'];self.assertIn('blue',projection['public_glance']);self.assertNotIn('striped',projection['public_glance']);self.assertIn('striped',projection['public_close']);self.assertNotIn(SECRET,canonical(projection))
                    before=n.private_surface(profile,command='look',target='first');self.assertNotIn('striped',canonical(before))
                    n.contribute('look','LOOK',target_object_ref='first');after=n.private_surface(profile,command='look',target='first');self.assertIn('striped',canonical(after));self.assertNotIn(SECRET,canonical(after));self.assertNotIn('private-owner',canonical(after))
                    prior=deepcopy(r.ledger.world()[1]['material_objects']);result=n.independent_actor_beat('a');print('H36 actor',visible,result['attempt'],result['status'],result['objective_outcome'],flush=True)
                    if visible:self.assertEqual((result['attempt'],result['status']),('INSPECT','PERFORMED'))
                    else:self.assertIn((result['attempt'],result['status']),(('INSPECT','PARTIAL'),('WAIT','PERFORMED')))
                    cues=[c for c in r.ledger.world()[1]['cues'] if c.get('source_actor')=='a' and c.get('kind')=='performed_inspect'];self.assertEqual(bool(cues and cues[-1].get('material_surface_features')),visible)
                    if visible:self.assertEqual(cues[-1]['material_surface_features'],{'hue':'blue','contour':'round','pattern':'striped'});self.assertEqual(cues[-1]['private_to'],'a')
                    self.assertEqual(prior,r.ledger.world()[1]['material_objects']);self.assertEqual(r.ledger.actor('a')[1]['projects'],[]);self.assertTrue(r.verify()['valid'])
                finally:r.close()
    def test_invalid_surface_and_identity(self):
        w=world_fixture();o=w['material_objects']['first'];self.assertEqual(ordinary_surface(w,o),{'hue':'blue','contour':'round'})
        fake=deepcopy(o);fake['surface_features']['hue']='red'
        with self.assertRaisesRegex(ValueError,'INVALID_ORDINARY_MATERIAL_SURFACE'):ordinary_surface(w,fake)
        o['surface_features']['meaning']='beautiful'
        with self.assertRaisesRegex(ValueError,'INVALID_ORDINARY_MATERIAL_SURFACE'):ordinary_surface(w,o)
