"""A shared independent material environment, not a stimulus/story generator."""
from pathlib import Path
import tempfile,unittest
from copy import deepcopy
import test_h34_m2_quiet_company as bootstrap
import mii
from neighbor_runtime import NeighborEncounter,_public_material_projection
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world,GRADE,canonical,Attempt
from um_sorok_organism.material_objects import ordinary_object_state,ordinary_surface
from um_sorok_organism.world import IndependentWorldAuthority
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService

SECRET='this is private objective provenance, not a visible surface'

def habitat():
    w=blank_world()
    w['sites']['home']['ordinary_surfaces']=['table','shelf']
    w['sites']['workshop']['ordinary_surfaces']=['bench','ledge']
    w['sites']['hall']['ordinary_surfaces']=['floor']
    w['neighbor_routes']={'home':['workshop','hall'],'workshop':['home'],'hall':['home']}
    for ref,loc in [('tile','home'),('other','workshop')]:
        start={'location':loc,'surface':w['sites'][loc]['ordinary_surfaces'][0],'face':0}
        w['material_objects'][ref]={'id':ref,'kind':'ORDINARY_MATERIAL_OBJECT','location':loc,
            'visible':True,'grade':GRADE,'condition':.96,'owner':'household',
            'private_history':SECRET,'ordinary_handling':{'source_ref':'material:'+ref,
                'initial':start,'faces':[{'hue':'red','contour':'round','pattern':'plain'},
                   {'hue':'blue','contour':'round','pattern':'striped'}],
                'participants':['a','visitor','child'],'destinations':['home','workshop','hall']}}
    return w

def service(cb):return ValidatingSemanticService(CallbackLLMProvider(cb))
def neutral(task,p):
    if task=='actor_attempt':return {'task':task,'action':'WAIT'}
    if task=='development':return {'task':task,'candidates':[]}
    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
    raise AssertionError(task)

def build(db,cb=neutral,*,visible=True,prehistory_days=0):
    rt=ConstitutiveRuntime(str(db),semantic=service(cb))
    a=adult('a','A');a['body']['rest']=.8
    b=adult('b','B','workshop')
    child=newborn('child','Nadia')
    if not prehistory_days:child['body']['motor']=.25
    else:
        # Explicit provisional adult entrance, not a fabricated genealogy.
        a['projects']=[{'id':'livelihood','object':'earn a living','means':['WORK'],'status':'active'},
                       {'id':'meal','object':'nourish own body','means':['EAT'],'status':'active'}]
    rt.ledger.initialize(habitat(),[a,b,child])
    if prehistory_days:rt.background(prehistory_days,processes=[])
    n=NeighborEncounter(rt,'visitor',mii_module=mii)
    n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY',
        'user_conditions':{loc:{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'} for loc in ('home','workshop','hall')},
        'actor_conditions':{who:{'facing':'entrance','visual':visible if who=='a' else True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for who in ('a','b','child')}},request_id='geometry')
    n.contribute('enter','MOVE',destination='home');return rt,n

def obj(rt,ref='tile'):return rt.ledger.world()[1]['material_objects'][ref]

class OrdinaryMaterialLife(unittest.TestCase):
    def test_actual_human_object_and_independent_actor_history(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'life';r,n=build(db)
            try:
                p=n.new_private_profile()
                self.assertIn('red',canonical(n.private_surface(p)))
                before=deepcopy(r.ledger.actors());turn=n.contribute('turn','TURN_OBJECT',target_object_ref='tile')
                self.assertEqual(turn['status'],'PERFORMED');self.assertEqual(before,r.ledger.actors())
                self.assertEqual({x['actor'] for x in turn['potential_actor_evidence']},{'a','child'})
                self.assertEqual(n.contribute('turn','TURN_OBJECT',target_object_ref='tile')['receipt'],turn['receipt'])
                self.assertEqual(len(obj(r)['ordinary_handling_history']),1)
                p=n.new_private_profile();self.assertIn('blue',canonical(n.private_surface(p)));self.assertNotIn('striped',canonical(n.private_surface(p)))
                n.contribute('look','LOOK',target_object_ref='tile');self.assertIn('striped',canonical(n.private_surface(p,command='look',target='tile')))
                self.assertEqual(n.contribute('place','PLACE_OBJECT',target_object_ref='tile',destination='shelf')['status'],'PERFORMED')
                self.assertEqual(n.contribute('carry','CARRY_OBJECT',target_object_ref='tile',destination='workshop')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['neighbor_users']['visitor']['location'],'workshop')
                self.assertEqual(ordinary_object_state(w,obj(r)),{'location':'workshop','surface':'bench','face':1})
                self.assertNotIn('tile',_public_material_projection(w,'home'));self.assertIn('tile',_public_material_projection(w,'workshop'))
                n.contribute('leave','LEAVE');clock=r.ledger.world()[1]['clock']
                r.step('a',requested_action='MOVE',object_ref='workshop')
                rest=r.ledger.actor('a')[1]['body']['rest'];x=r.step('a',requested_action='TURN_OBJECT',object_ref='tile')
                self.assertEqual(x['status'],'PERFORMED');self.assertLess(r.ledger.actor('a')[1]['body']['rest'],rest)
                # A co-present non-grantee cannot change it. Rights are not access or recognition.
                self.assertEqual(r.step('b',requested_action='PLACE_OBJECT',object_ref='tile',target='ledge')['status'],'BLOCKED')
                self.assertEqual(r.step('a',requested_action='PLACE_OBJECT',object_ref='tile',target='ledge')['status'],'PERFORMED')
                w=r.ledger.world()[1];old=obj(r)['condition'];h=deepcopy(obj(r)['ordinary_handling_history'])
                r.background(4,processes={})
                self.assertLess(obj(r)['condition'],old);self.assertEqual(obj(r)['ordinary_handling_history'],h)
                r.close();r=ConstitutiveRuntime(str(db),semantic=service(neutral));n=NeighborEncounter(r,'visitor',mii_module=mii)
                n.contribute('return','MOVE',destination='workshop');w=r.ledger.world()[1]
                self.assertEqual(ordinary_object_state(w,obj(r)),{'location':'workshop','surface':'ledge','face':0})
                n.contribute('returned-look','LOOK',target_object_ref='tile');surf=canonical(n.private_surface(n.new_private_profile(),command='look',target='tile'));self.assertIn('red',surf);self.assertIn('ledge',surf);self.assertNotIn(SECRET,surf)
                self.assertNotIn('visitor',r.ledger.actors());self.assertEqual(obj(r)['owner'],'household');self.assertTrue(r.verify()['valid'])
                self.assertEqual([row['participant_kind'] for row in h],['HUMAN']*3+['ACTOR']*2)
                # Invalid cache, source severance, duplicate occurrence and contract drift withheld.
                for mode in ('cache','source','duplicate','contract'):
                    bad=deepcopy(w);o=bad['material_objects']['tile']
                    if mode=='cache':o['ordinary_state']['face']=1
                    if mode=='source':bad['public_history']=[e for e in bad['public_history'] if e.get('ordinary_object_act_ref')!=h[-1]['id']]
                    if mode=='duplicate':o['ordinary_handling_history'].append(deepcopy(h[-1]))
                    if mode=='contract':o['ordinary_handling']['participants'].append('b')
                    with self.assertRaises(ValueError):ordinary_object_state(bad,o)
                print('ORDINARY MATERIAL LIFE: human turn/place/carry; actor turn/place; 4-day independent wear; cold return; exact five acts',flush=True)
            finally:r.close()
    def test_world_authority_rights_bodily_limits_and_no_phantom_change(self):
        with tempfile.TemporaryDirectory() as d:
            r,n=build(Path(d)/'life',visible=False)
            try:
                w=r.ledger.world()[1];actors=r.ledger.actors();owner=IndependentWorldAuthority(lambda *args:self.fail('no coactor required'))
                for aid,act,target in [('a','TURN_OBJECT',None),('child','CARRY_OBJECT','workshop'),('child','PLACE_OBJECT','shelf'),('child','TURN_OBJECT','shelf'),('a','CARRY_OBJECT','hall')]:
                    ww,aa=deepcopy(w),deepcopy(actors);old=deepcopy(ww['material_objects']);res,*_=owner.resolve(ww,aa,Attempt(aid,act,target=target,object_ref='tile'))
                    self.assertEqual(res.status,'BLOCKED');self.assertEqual(ww['material_objects'],old)
                self.assertEqual(n.contribute('no-site','CARRY_OBJECT',target_object_ref='tile',destination='hall')['status'],'BLOCKED')
                self.assertEqual(n.contribute('no-surface','PLACE_OBJECT',target_object_ref='tile',destination='fake')['status'],'BLOCKED')
                self.assertEqual(n.contribute('no-change','PLACE_OBJECT',target_object_ref='tile',destination='table')['status'],'BLOCKED')
                self.assertNotIn('ordinary_handling_history',obj(r));self.assertTrue(r.verify()['valid'])
            finally:r.close()

if __name__=='__main__':unittest.main()
