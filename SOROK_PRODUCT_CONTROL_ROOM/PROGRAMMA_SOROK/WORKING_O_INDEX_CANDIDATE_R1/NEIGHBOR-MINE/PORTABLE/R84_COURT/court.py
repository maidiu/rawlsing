"""Read-only component discriminator using exact immutable HB70 and HA80 Git blobs.
Controlled upstream qualified rows. No native life, no owner code mutation."""
import ast, hashlib, json
from pathlib import Path
from copy import deepcopy
root=Path(__file__).resolve().parent
def need(ok,label):
    if not ok: raise ValueError(label)
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def load(filename,expected,names,env):
    b=(root/filename).read_bytes()
    need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==expected,'exact source blob '+filename)
    tree=ast.parse(b,filename)
    functions=[f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name in names]
    need(set(f.name for f in functions)==set(names),'functions')
    exec(compile(ast.Module(body=functions,type_ignores=[]),filename,'exec'),env)
def row(ref,meaning=None,feature='care',loc='home',actor='other'):
    i={'exercise_received_signs':[{'kind':'address','source_actor':actor,'tags':[feature]}]}
    if meaning is None:i['semantic_substance_at_exercise_status']='UNRECORDED_LEGACY_USE'
    else:i['semantic_substance_at_exercise']={'content':meaning,'kind':'MEDIATOR','not_a_conscious_self_account':True}
    return {'location':loc,'use_kind':'EXPLICIT_PROJECT_FREE_FORM_EXERCISE','operation':'SING','project_ref':None,'episode_ref':ref,'ingredient':i}
env=dict(digest=digest,_receiving_exercise=lambda *a:{'actor_felt_attempt':'SING'},historical_form_standing_reader=lambda a:lambda f:True,_formation_ingredients=lambda a,f,*args,**kw:f['controlled_rows'],_exercise_ingredient_offer=lambda a,f,q:deepcopy(q['ingredient']))
load('HB70.py','d84ebf4dca8a9af0270375ab04967bbb05ec1a37',['_exercise_ingredient_signature','_bounded_formation_ingredient_offers','_formation_ingredient_group_offers','possible_exercised_formation_sources'],env)
def offers(groups):
    actor={'id':'a','forms':{str(i):{'id':str(i),'historical_formation':{'activity_refs':[]},'content':'present hypothesis','controlled_rows':rows} for i,rows in enumerate(groups)}}
    exp={'actor':'a','status':'PERFORMED','participated':True,'own_practical_selection':True,'location':'home','clock':10,'ref':'ex'}
    before=deepcopy((actor,exp))
    ans=env['possible_exercised_formation_sources'](actor,exp,'ev')
    need(before==(actor,exp),'nonmutation')
    return ans
def refs(groups):return [x['prior_episode_ref'] for x in offers(groups)]
a=row('recorded','shared rest');u=row('legacy');b=row('threat','shared rest','threat');c=row('expression','self-expression')
cases={
'R81_fixed':refs([[a,u,b,c]]),
'equivalent_recorded':refs([[a,row('equivalent','shared rest'),b,c]]),
'legacy_first':refs([[u,a,b,c]]),
'uncertainty_retained_when_room':refs([[a,u]]),
'cross_preserved':refs([[a,u,b,c]]+[[row('local'+str(i),'other'+str(i))] for i in range(8)]+[[row('cross','cross',loc='work')]]),
'secondary_context_coverage_uses_two_slots':refs([[a,row('threat_unknown',feature='threat'),b,c]]),
'secondary_context_equivalent_control':refs([[a,row('threat_equivalent','shared rest','threat'),b,c]]),
}
need(cases['R81_fixed']==['recorded','threat','expression'],'R81 repair')
need(cases['equivalent_recorded']==cases['R81_fixed'],'equal control')
need(cases['legacy_first']==cases['R81_fixed'],'legacy-first primary')
need(cases['uncertainty_retained_when_room']==['recorded','legacy'],'legacy retained')
need(len(cases['cross_preserved'])==8 and 'cross' in cases['cross_preserved'],'cross cap')
need(cases['secondary_context_coverage_uses_two_slots']==['recorded','threat_unknown','threat'],'secondary coverage effect')
need(cases['secondary_context_equivalent_control']==['recorded','threat_equivalent','expression'],'secondary control')
# HA80 exact extracted projection; upstream historical standing is stipulated.
e={}
load('HA80.py','0f87e6a1778ceb98f15c8cd134b9076fc630f0e8',['_get','_valid_formed_course_semantic_witness','_exercised_apprehension_ancestry_offer'],e)
project=e['_exercised_apprehension_ancestry_offer']
def use(parent,ref,meaning):
    return {'id':ref,'source_form_ref':parent,'semantic_substance_at_choice':{'content':meaning,'kind':'MEDIATOR','not_a_conscious_self_account':True}}
def node(fid,uses=(),direct=False,associative=()):
    parents=[x['source_form_ref'] for x in uses]
    h={'source_form_refs':parents+list(associative),'exercised_form_source_refs':parents,'exercised_formation_uses':list(uses)}
    if direct:
        h['exercised_cultural_inquiry_source_ref']='inquiry:'+fid
        h['exercised_cultural_inquiry_use']={'id':'inquiry:'+fid,'source_kind':'ACTUALLY_EXERCISED_CROSS_OBJECT_ATTENTION','earlier_object_ref':'chair','object_ref':'song','earlier_received_description':'a'*530,'exercised_received_description':'different object','episode_ref':'ep:'+fid}
    return {'id':fid,'historical_formation':h}
r=node('root',direct=True);left=node('left',[use('root','left_use','company as shared rest')]);right=node('right',[use('root','right_use','solitary rest')]);other=node('unexercised',direct=True)
t=node('top',[use('left','top_left','later left'),use('right','top_right','later right')],associative=['unexercised'])
owner={'forms':{f['id']:f for f in [r,left,right,other,t]}}
before=deepcopy(owner);out=project(owner,t)
need(before==owner,'HA nonmutation')
reverse=node('top',[use('right','top_right','later right'),use('left','top_left','later left')],associative=['unexercised'])
rev=project(owner,reverse)
need([q['acquired_form_ref'] for q in out['sources']]==['root'],'only exercised ancestry')
need(out['alternate_exercised_routes_not_projected'] and rev['alternate_exercised_routes_not_projected'],'alternate flagged')
need(out['sources'][0]['mediating_exercise_ref']=='left_use' and rev['sources'][0]['mediating_exercise_ref']=='right_use','route order')
need(out['sources'][0]['semantic_substance_at_mediation']['content']!=rev['sources'][0]['semantic_substance_at_mediation']['content'],'route content changes')
need(out['sources'][0]['earlier_received_description_excerpt'] and len(out['sources'][0]['earlier_received_description'])==512,'excerpt')
need(out['not_actor_memory_or_complete_ancestry'],'qualified projection')
print(json.dumps({'scope':'exact extracted HB70 and HA80 functions, controlled qualified inputs, no native life','sources':{'HB70':'d84ebf4dca8a9af0270375ab04967bbb05ec1a37','HA80':'0f87e6a1778ceb98f15c8cd134b9076fc630f0e8'},'HB':cases,'HA':{'left_first':out,'right_first':rev}},sort_keys=True))
