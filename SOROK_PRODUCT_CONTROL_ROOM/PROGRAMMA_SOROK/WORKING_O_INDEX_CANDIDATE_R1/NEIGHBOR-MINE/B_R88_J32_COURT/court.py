from copy import deepcopy as copy
from pathlib import Path
from types import ModuleType
import hashlib,json,sys

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
pkg=ModuleType('fixture');pkg.__path__=[];sys.modules['fixture']=pkg
m=ModuleType('fixture.historical_formation');m.historical_form_standing=lambda actor,form:form.get('fixture_stands',True);sys.modules[m.__name__]=m
s=Path(__file__).with_name('reader.py').read_text();idx=s.index('def retained_formation_meaning(')
for q,n,h0 in [(s[:idx].strip(),1533,0x1b70ae00),(s[idx:].strip(),1236,0xe4dc48e2)]:
    h=2166136261
    for c in q:h=((h^ord(c))*16777619)&0xffffffff
    if (len(q),h)!=(n,h0):raise RuntimeError((len(q),hex(h)))
ns={'__name__':'fixture.reader','__package__':'fixture','copy':copy,'digest':digest};exec(compile(s,'reader.py','exec'),ns)
read=ns['_prior_feeding_form_basis'];meaning=ns['retained_formation_meaning'];matches=ns['coactivation_form_matches_receipt']
form={'id':'feed','actor':'A','kind':'PRACTICE','origin':['e0'],'evidence':{'experience_ref':'x0'},'enables':['FEED'],'content':'feed this person','scope':{'locations':['home'],'counterpart':'B'},'historical_formation':{'event':'e0'},'strength':.4,'lifecycle':'ACTIVE'}
actor={'id':'A','forms':{'feed':form},'evidence_paths':[{'event':'e0','experience_ref':'x0','own_action':'FEED','purpose_status':'ACTOR_POLICY_SELECTED_PROJECT_COURSE','received_cue_tags':['attempt_not_completed']},{'event':'e1','experience_ref':'x1'},{'event':'e2','experience_ref':'x2'}]};motif={'source_forms':['care','petition']}
def basis(a=actor):
    before=copy(a);v=read(a,motif,'feed','e1')
    if a!=before:raise RuntimeError('mutation')
    return v
old=basis();receipt={'form_origin_digests':{'feed':digest(form['origin'])},'form_meaning_digests':{'feed':meaning(form)}}
def check(label,x,y):
    if x!=y:raise RuntimeError((label,x,y))
    print(label,repr(x))
check('original source qualifies',bool(old),True)
for key,val in [('strength',.9),('lifecycle','DORMANT')]:
    a=copy(actor);a['forms']['feed'][key]=val
    check(key+' change leaves original digest',basis(a)==old,True)
    check(key+' change leaves existing retained meaning witness',matches(a['forms']['feed'],'feed',receipt),True)
a=copy(actor);f=a['forms']['feed'];f['prior_scopes']=[{'scope':copy(f['scope']),'event':'e2'}];f['scope']={'locations':['workshop'],'counterpart':'B'}
check('later scope alone alters historical feeding basis',basis(a)==old,False)
check('same retained meaning witness survives later scope',matches(f,'feed',receipt),True)
check('old scope remains available in ordinary history',f['prior_scopes'][0]['scope'],form['scope'])
a=copy(actor);a['forms']['feed']['content']='different meaning';check('content mutation alters old basis',basis(a)==old,False);check('content mutation cuts meaning witness',matches(a['forms']['feed'],'feed',receipt),False)
a=copy(actor);a['forms']['feed']['fixture_stands']=False;check('unqualified underlying formation refuses',basis(a),None)
a=copy(actor);a['evidence_paths'][0]['received_cue_tags']=[];check('blocked source receipt cut refuses',basis(a),None)
a=copy(actor);a['evidence_paths'].reverse();check('future source refuses',basis(a),None)
a=copy(actor);a['evidence_paths'].append(copy(a['evidence_paths'][0]));check('duplicate prior episode path refuses',basis(a),None)
