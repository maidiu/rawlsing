from copy import deepcopy as copy
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'B_R88_J32_COURT'))
# Execute exact predecessor court and reuse its controlled reader and fixture.
import court as prior
from proposal import scope_at_unique_event_cut as cut,prior_feeding_basis_with_scope_cut as qualified

a=prior.actor;f=a['forms']['feed'];m=prior.motif

def check(label,x,y):
    if x!=y:raise RuntimeError((label,x,y))
    print(label,repr(x))
def read(owner,event='e1'):
    before=copy(owner)
    out=qualified(owner,m,'feed',event,prior.read,prior.digest)
    if owner!=before:raise RuntimeError('mutation')
    return out
old=prior.basis()
check('unchanged original digest',read(a)==old,True)
q=copy(a);form=q['forms']['feed'];form['prior_scopes']=[{'scope':copy(form['scope']),'event':'e2'}];form['scope']={'locations':['workshop'],'counterpart':'B'}
check('future scope change conserves old historical basis',read(q)==old,True)
check('current scope retained independently',form['scope']['locations'],['workshop'])
check('same event scope cut ambiguous',cut(q,form,'e2'),None)
q['evidence_paths'].append({'event':'e3'});form['prior_scopes'].append({'scope':copy(form['scope']),'event':'e3'});form['scope']={'locations':['market'],'counterpart':'B'}
check('two later revisions conserve old basis',read(q)==old,True)
check('later cut at distinct event',cut(q,form,'e1'),f['scope'])
q['evidence_paths'].append({'event':'e4'});check('after both revisions current scope',cut(q,form,'e4'),form['scope'])
v=copy(q);v['forms']['feed']['prior_scopes'].reverse();check('out of order scope revisions refused',read(v),None)
v=copy(q);v['forms']['feed']['prior_scopes'][0]['event']='missing';check('missing scope event refused',read(v),None)
v=copy(q);v['evidence_paths'].append({'event':'e2'});check('duplicate scope event refused',read(v),None)
v=copy(q);v['forms']['feed']['prior_scopes'][1]['event']='e2';check('same-event double revision refused',read(v),None)
v=copy(q);v['forms']['feed']['content']='changed';check('new meaning not silently conserved',read(v)==old,False)
v=copy(q);v['forms']['feed']['fixture_stands']=False;check('underlying source cut refuses',read(v),None)
v=copy(q);v['evidence_paths'][0]['received_cue_tags']=[];check('earlier personal receipt cut refuses',read(v),None)
