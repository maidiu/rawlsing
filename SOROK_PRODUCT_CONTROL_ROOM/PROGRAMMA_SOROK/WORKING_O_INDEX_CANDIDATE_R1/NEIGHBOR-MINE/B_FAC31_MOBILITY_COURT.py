import ast, hashlib, json, sys, types, copy as cp
from pathlib import Path
# This is an isolated source-excerpt court, NOT the native joined runtime.
def canonical(x): return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)
def digest(x): return hashlib.sha256(canonical(x).encode('utf-8')).hexdigest()
def copy(x): return json.loads(canonical(x))
def stable_id(prefix,value): return prefix+'_'+digest(value)[:16]
POLICY='SOURCEFREE_ORDINARY_ROUTE_NETWORK_R1'
def _integer(x):return type(x) is int and x>=0
# Controlled unpriced, no dependent, no lifecycle restriction fixture; omitted owners not adjudicated.
def _fare_terms(world,edge):
    if edge is None or 'fare' not in edge:return None
    raise RuntimeError('fixture excludes fare')
def route_fare_plan(world,participant,edge):
    if _fare_terms(world,edge) is None:return {}
    raise RuntimeError('fixture excludes fare')
def _validate_fare_receipt(world,edge,row):
    if _fare_terms(world,edge) is None:
        if 'fare_settlement' in row:raise ValueError('MOBILITY_FARE_WITHOUT_SOURCE')
        return None
    raise RuntimeError('fixture excludes fare')
mod=types.ModuleType('court_fixture.institutional_lifecycle');mod.entry_allowed=lambda world,site,clock=None: True
sys.modules[mod.__name__]=mod
scope=globals().copy();scope['__package__']='court_fixture'
source=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name('mobility_excerpt.py')).read_text(); tree=ast.parse(source)
expected={'_network':'8db050451cfdec780715b62f336bd7323265c0fc25849b970a7b42bd32c9f309','route_available':'b8bfaaa5d5f5b1c888039d219f2104fdf1b0b8b3c7a80b916a1a02b501e7a24e','record_crossing':'3c4db21def978035f26ab424186257b5f57657df4169e9584a6910fc09f4dd01'}
for name,sha in expected.items():
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name); text=ast.get_source_segment(source,node)
    if hashlib.sha256(text.encode()).hexdigest()!=sha:raise RuntimeError('source mismatch '+name)
    exec(compile(text,'pinned:'+name,'exec'),scope)
route=scope['route_available'];cross=scope['record_crossing']; network=scope['_network']
def edge(id,o,d,first,last):return dict(id=id,origin=o,destination=d,first_clock=first,last_clock=last,modes=['ACTOR'])
def fixture(predeclared=False):
    e=[edge('out','home','studio',0,20),edge('old','studio','home',0,4)]
    if predeclared:e.append(edge('future','studio','home',5,20))
    return {'clock':0,'sites':{'home':{},'studio':{},'market':{}},'ordinary_route_network':{'policy':POLICY,'source_ref':'fictional-network','edges':e}}
def depart(w):
    ok,e=route(w,'home','studio','ACTOR'); check(ok,'outbound available'); cross(w,'a','home','studio','ACTOR',e);w['clock']=5;return w
results={}; checks=0
def check(cond,label):
    global checks
    if not cond:raise AssertionError(label)
    checks+=1
def refusal(w,label):
    before=digest(w)
    try:route(w,'studio','home','ACTOR')
    except ValueError as e:
        check(str(e)=='MOBILITY_NETWORK_CHANGED',label);check(digest(w)==before,'no mutation on refusal');results[label]=str(e);return
    raise AssertionError(label+' did not refuse')
w=depart(fixture());check(not route(w,'studio','home','ACTOR')[0],'expired no return');results['expired']='UNAVAILABLE'
a=copy(w);a['ordinary_route_network']['edges'].append(edge('future','studio','home',5,20));refusal(a,'append_real_future_route_after_prior_crossing')
b=copy(w);b['ordinary_route_network']['edges'].append(edge('unrelated','market','home',5,20));refusal(b,'append_unrelated_future_route_after_prior_crossing')
c=copy(w);c['ordinary_route_network']['edges'].reverse();refusal(c,'reorder_existing_edges')
check(network(w)==w['ordinary_route_network'],'unchanged history accepted');check(not route(w,'studio','home','ACTOR')[0],'original restored')
d=depart(fixture(True));check(route(d,'studio','home','ACTOR')[0],'predeclared future route available');check(route(d,'studio','home','ACTOR')[1]['id']=='future','future route identity');results['predeclared_future']='AVAILABLE'
e=fixture();e['clock']=5;e['ordinary_route_network']['edges'].append(edge('future','studio','home',5,20));check(route(e,'studio','home','ACTOR')[0],'no prior crossing append works');results['future_without_prior_crossing']='AVAILABLE'
print(json.dumps({'checks':checks,'results':results,'grade':'isolated exact source excerpt with controlled unpriced/open/no-dependent fixture; NOT native settlement or integration'},sort_keys=True))
