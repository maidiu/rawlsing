"""H36 fixture projection: only habitat, service and build, no unrelated bootstrap."""
import mii
from neighbor_runtime import NeighborEncounter
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world,GRADE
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
