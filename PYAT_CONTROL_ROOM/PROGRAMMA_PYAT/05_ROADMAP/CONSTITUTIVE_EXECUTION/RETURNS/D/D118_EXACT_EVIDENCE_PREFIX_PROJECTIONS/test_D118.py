from dataclasses import replace
from itertools import product
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter
from types import SimpleNamespace as N
import gc
import test_D117 as d
P=Path(__file__).parent
# Exact class universe from the already executed D117 harness; C89 owner
# declarations and _value are exact in both variants. C73/Field remain controlled.
c=d.c;g=d.g;h=d.h;m=d.m;t=d.t;c.origin_domains=d.ns_pre['origin_domains']
def permits(self, available):
    have = set(available)
    return any(set(c) <= have for c in self.coalitions)
g.GateRule.permits=permits
source=(P/'c89_pre.py').read_text();prefix,tail=source.split('def _search(',1)
module=d.c89;exec(prefix,module.__dict__)
versions={}
for ver in ('pre','post'):
    ns=dict(module.__dict__);exec('def _search('+(P/f'c89_{ver}.py').read_text().split('def _search(',1)[1],ns);versions[ver]=ns
Feature,Evidence,Search=module.Feature,module.Evidence,module.Search
foreign=[]
class ForeignInt(int):
    def __eq__(self,other):foreign.append(('eq-int',int(self),int(other)));return int.__eq__(self,other)
    def __hash__(self):foreign.append(('hash-int',int(self)));return int.__hash__(self)
class ForeignRow(tuple):
    def __getitem__(self,j):foreign.append(('row-get',j));return tuple.__getitem__(self,j)
    __hash__=tuple.__hash__


def fixture(n,partners=4,scopes=1,seed=0,*,multiple=False,mode='native'):
    root,ad,fs=d.fixture(n,2,scopes,seed,plural=False)
    # Add the exact historical gate premise used by _value's authorization.
    components=[];newfs={};newad=[]
    for i,comp in enumerate(root.components):
        term=replace(comp.terminal,formation=N(intent=N(epochs=(N(gates=(N(premise=N(gate='gate',actors=tuple(str(v) for v in range(7)))),)),))))
        comp=replace(comp,terminal=term);components.append(comp);newad.extend((term,comp.identities,comp));rows=fs[id(root.components[i].terminal)]
        if mode=='foreign_int' and i==0:
            local,hist=rows[0];state=hist[0];recipe=state.recipes[0];state=replace(state,recipes=(replace(recipe,uses=ForeignInt(recipe.uses)),));rows=((local,(state,*hist[1:])),*rows[1:])
        newfs[id(term)]=rows
    root=replace(root,components=tuple(components),historical_compatibility=None)
    newad.extend(root.conjunctions)
    a=Feature('work','gross-use',('task','water'),'independent feature');b=Feature('care','gross-use',('task','water'),'independent feature')
    allowed=tuple((i,(i*13+j)%n) for i in range(n) for j in range(min(partners,n)))
    if mode=='foreign_row':allowed=tuple(ForeignRow(row) for row in allowed)
    if mode=='list_rows':allowed=list(allowed)
    if mode=='empty':allowed=()
    evidence=[Evidence('joint',(a,b),allowed,'receipt','independent relation')]
    if multiple:
        y=Feature('work','gross-yield',('task','water'),'independent feature')
        z=Feature('care','authorization',('gate',('0','1','2')),'independent feature')
        # Non-prefix column order, two features on one component, and a
        # distinct independent relation. Only some allowed pairs survive.
        rows=tuple((j,0,i,int(j%7<3)) for i,j in allowed if (i+j)%3!=0)
        evidence.append(Evidence('additional',(b,y,a,z),rows,'receipt2','independent relation'))
    search=Search(tuple(components),tuple(evidence),'search');newad.extend((search,*(e for e in evidence),*(f for e in evidence for f in e.features)))
    return root,search,tuple(newad),newfs


def lineage_fixture(n=16):
    root,ad,fs=d.fixture(n,2,1,plural=True)
    # Keep the same vocabulary but use alternative co-lineage groupings.
    newfs={}
    for comp in root.components:
        local,hist=fs[id(comp.terminal)][0];new=[]
        for i,o in enumerate(hist):
            pairs=((('left',),('right',)),(('other',),('other-right',))) if i%2 else ((('left',),('other-right',)),(('other',),('right',)))
            lineage=((0,1,(('resources',pairs),('identity',(((str(i),),('after',)),)))),)
            state=replace(o.terminal_states[0],recipes=(m.Recipe('task','water',i,0),));new.append(t.LineageOrigin(lineage,(state,)))
        newfs[id(comp.terminal)]=((local,tuple(new)),)
    a=Feature('work','co-lineage',(0,1,'resources','left','right'),'dated feature');b=Feature('care','gross-use',('task','water'),'gross feature')
    e=Evidence('joint',(b,a),tuple((i,i%2) for i in range(n)),'receipt','relation');s=Search(root.components,(e,),'search')
    return root,s,(*ad,s,e,a,b),newfs


def three_fixture(n=12):
    root,s,ad,fs=fixture(n,3,2,multiple=True)
    old=root.components[0];term=replace(old.terminal)
    identity=replace(old.identities,component='school',activities=(('task','school'),))
    comp=c.Component(term,identity);rows=[]
    for local,hist in fs[id(old.terminal)]:
        local=local.field
        new=d.Field('school','local',1,local.initial,tuple(replace(a,source='school') for a in local.rules.values()));new.scope=('school',*local.scope[1:]);rows.append((N(field=new),hist))
    fs[id(term)]=tuple(rows)
    f=Feature('school','gross-use',('task','water'),'school feature');a=s.evidence[0].features[0]
    e=Evidence('third',(f,a),tuple(((i+j)%n,i) for i in range(n) for j in (0,1)),'receipt3','independent nonadjacent relation')
    cs=(*root.components,comp);root=replace(root,components=cs);s=replace(s,components=cs,evidence=(*s.evidence,e))
    return root,s,(*ad,term,identity,comp,f,e,s),fs


def run(ver,fx,*,pipeline=False,node_budget=100000,row_budget=65536,join_version=None):
    root,s,ad,fs=fx;ns=versions[ver];foreign.clear();counts={'fields':0,'value':0,'search':0}
    def fields(terminal,*,admitted,**kw):
        counts['fields']+=1
        if terminal not in admitted:raise d.DiscoveryHold('unadmitted controlled terminal')
        return fs[id(terminal)]
    def val(*args):counts['value']+=1;return module._value(*args)
    def search(*args,**kw):counts['search']+=1;return ns['_actual_search'](*args,**kw)
    ns['fields']=fields;ns['_value']=val;ns['_search']=search
    try:
        p=ns['prepare'](s,admitted=ad,node_budget=node_budget,row_budget=row_budget)
        result=p
        if pipeline and p.state=='COMPLETE_BOUNDED_JOINT_SUPPORT':
            ad=(*ad,*module.dependencies(p));rel=ns['receive'](p,admitted=ad,warrant='independent receiving');r=replace(root,historical_compatibility=rel);ad=(*ad,rel,r)
            # Actual C89 verification and dependency closure in actual C74.
            module.verify=ns['verify'];module.relation_dependencies=ns['relation_dependencies']
            join_ver=join_version or ver
            join_ns=d.ns_pre if join_ver=='pre' else d.ns_post;join_ns['fields']=fields;join_ns['_normalized']=c._normalized
            if join_ver=='post':join_ns['_origin_membership_domains']=join_ns['_original_index']
            joined=join_ns['compose'](r,admitted=ad)
            result=(p,rel,joined)
    except d.DiscoveryHold as e:result=('held',str(e))
    return result,counts,tuple(foreign)
for ns in versions.values():ns['_actual_search']=ns['_search']


def compare(fx,**kw):
    a=run('pre',fx,**kw);b=run('post',fx,**kw);assert a==b,(a,b);return b


def court():
    count=0
    for seed in range(24):
        n=4+seed%10
        for multiple in (False,True):
            fx=fixture(n,1+seed%4,1+seed%3,seed,multiple=multiple)
            p,_,_=compare(fx);assert p.state=='COMPLETE_BOUNDED_JOINT_SUPPORT'
            expected=set(tuple(x) for x in fx[1].evidence[0].allowed)
            if multiple:expected={x for x in expected if sum(x)%3!=0}
            actual=tuple(tuple(q.terminal_state.recipes[0].uses for q in r.choices) for r in p.rows)
            assert len(actual)==len(expected) and set(actual)==expected
            count+=1
            for node_budget in (1,2,max(1,p.visited-1),p.visited,p.visited+1):
                compare(fx,node_budget=node_budget);count+=1
            for row_budget in (1,max(1,len(p.rows)-1),max(1,len(p.rows)),max(1,len(p.rows)+1)):
                compare(fx,row_budget=row_budget);count+=1
    for mode in ('empty','foreign_int','foreign_row','list_rows'):
        result=compare(fixture(12,4,2,mode=mode));count+=1
        if mode.startswith('foreign'):assert result[2]
    fx=lineage_fixture();p,_,_=compare(fx);assert len(p.rows)==128;count+=1
    for cut in (1,20,100,300):compare(fx,node_budget=cut);count+=1
    # Validation must still inspect later evidence even after earlier empty
    # constraint. Admission revocation must not be cached by compiled rows.
    root,s,ad,fs=fixture(12,4,2,multiple=True)
    for drop in (s,*s.evidence,*s.evidence[0].features):
        p,_,_=compare((root,s,tuple(x for x in ad if x is not drop),fs));assert p[0]=='held';count+=1
    e=replace(s.evidence[1],features=(replace(s.evidence[1].features[0],kind='unknown'),*s.evidence[1].features[1:]));s2=replace(s,evidence=(replace(s.evidence[0],allowed=()),e));p,_,_=compare((root,s2,(*ad,s2,*s2.evidence,*e.features),fs));assert p[0]=='held';count+=1
    for allowed in (((0,0),(0,0)),((True,0),),((-1,0),),((0,),)):
        e=replace(s.evidence[0],allowed=allowed);s2=replace(s,evidence=(e,));p,_,_=compare((root,s2,(*ad,e,s2),fs));assert p[0]=='held';count+=1
    # The large projection is deliberately refused by the engineering memory
    # cap, while the logical node limit still belongs to the original search.
    root,s,ad,fs=fixture(4,1)
    features=tuple(replace(s.evidence[0].features[0],warrant='feature:'+str(i)) for i in range(64))
    e=Evidence('large',features,tuple((i,)+(0,)*63 for i in range(17000)),'receipt','large finite relation');s=replace(s,evidence=(e,))
    cap=compare((root,s,(*ad,s,e,*features),fs),node_budget=2)[0];assert cap.state=='UNSEARCHED' and cap.visited==2;count+=1
    print(count,'actual C89 prepare/search differential cases; exact outputs, visited nodes, caps, value/replay calls and foreign effects')
    for n in (8,16,24):
        for multiple in (False,True):
            out,counts,_=compare(fixture(n,4,2,multiple=multiple),pipeline=True)
            p,rel,joined=out;assert counts['search']==3 and counts['fields']==6
            assert set(rel.rows)=={r for row in joined.cases for r in row.origins}
    for n in (8,12,16):
        fx=three_fixture(n);out,counts,_=compare(fx,pipeline=True);p,rel,j=out
        a=set(fx[1].evidence[0].allowed);a={x for x in a if sum(x)%3!=0}
        expected={(i,k,(i+v)%n) for i,k in a for v in (0,1)}
        actual={tuple(q.terminal_state.recipes[0].uses for q in row.choices) for row in p.rows}
        assert actual==expected and len(p.rows)==len(expected) and counts['fields']==9 and counts['search']==3
        assert set(rel.rows)=={r for case in j.cases for r in case.origins}
    print('9 actual C89 prepare/receive/verify plus C74 compose differential cases (including 3 components); exact received rows and all physical cases')


def bench():
    for n,partners in ((32,8),(80,12)):
        fx=fixture(n,partners,4);expected=compare(fx,pipeline=True)
        times=[[],[]]
        for trial in range(4):
            for i in ((0,1) if trial%2==0 else (1,0)):
                gc.collect();start=perf_counter();out=run(('pre','post')[i],fx,pipeline=True);times[i].append(perf_counter()-start);assert out==expected
        p,rel,j=expected[0];print(n,'origins each,',len(rel.rows),'rows,',p.visited,'logical visits per search,',len(j.cases),'physical cases; balanced 4 full C89/C74 pipeline trials',*[round(median(t),6) for t in times],'raw',times)
def isolated():
    fx=fixture(80,12,4);expected=run('pre',fx,pipeline=False);times=[[],[]]
    for trial in range(4):
        for i in ((0,1) if trial%2==0 else (1,0)):
            gc.collect();start=perf_counter();out=run(('pre','post')[i],fx,pipeline=False);times[i].append(perf_counter()-start);assert out==expected
    print('80 origins each, 960 rows, isolated full C89 prepare, balanced 4 trials',*[round(median(t),6) for t in times],'raw',times)
    expected=run('pre',fx,pipeline=True);times=[[],[],[]]
    for order in ((0,1,2),(1,2,0),(2,0,1)):
        for i in order:
            gc.collect();start=perf_counter();out=run(('pre','pre','post')[i],fx,pipeline=True,join_version=('pre','post','post')[i]);times[i].append(perf_counter()-start);assert out==expected
    print('80 origins each, full pipeline incumbent / D117 only / D117+D118, rotating 3 trials',*[round(median(t),6) for t in times],'raw',times)
if __name__=='__main__':court();bench();isolated()
