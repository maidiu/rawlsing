import sys, importlib.util, types, dataclasses
from dataclasses import dataclass
from types import SimpleNamespace as N
from fractions import Fraction as F
from pathlib import Path
import pytest
P=Path(__file__).parent
class Hold(Exception):pass
@dataclass(frozen=True)
class Root:
    name:str
@dataclass(frozen=True)
class Situated:
    role:str; scope:tuple; query:object; crosswalk:str; position:tuple; activities:tuple
@dataclass(frozen=True)
class Courses:
    search:object; claims:tuple
@dataclass(frozen=True)
class Claim:
    key:str; bearer:str; alternatives:tuple; warrant:str

def module(name,**attrs):
    m=types.ModuleType(name);m.__dict__.update(attrs);sys.modules[name]=m;return m

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,P/path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m

def setup(version,n=4,scopes=3):
    count={'roots':0,'reads':0,'resolve':0};fields=[];root=Root('same-root');dep=N(name='source-root-dependency')
    study=N(calls=0,positions=('X','W'),refs=dict.fromkeys('XWYZ','ref'),meanings=dict.fromkeys('XWYZ','meaning'))
    finding=N(question=N(axes=tuple('XWYZ')),receipt=N(ref='receipt'))
    module('C67_MATERIAL_DISCOVERY',DiscoveryHold=Hold,_nat=lambda x:type(x)is int and x>=0)
    module('C69_CONTROL_CONSTITUTION',Constitution=Root,compose=None)
    module('C73_RELATIONAL_POSITIONS',TerminalIntent=type('Terminal',(),{}),LineageTerminalIntent=type('Lineage',(),{}),lineage_dependencies=None,fields=None)
    module('C74_INTERPENETRATION',JoinIntent=type('Join',(),{}),compose=None)
    module('C94_SITUATED_REPRODUCTION',Prepared=Courses,dependencies=lambda c:(c,root,dep),verify=lambda *a,**kw:None)
    def resolve(s,f):
        count['resolve']+=1
        if getattr(s,'revoked',False):raise Hold('revoked retained source')
        return None,N(ref='query')
    def refine(s,f,cases,**kw):
        count['reads']+=1;out=[]
        for field,request in cases:
            assert all(field is not old for old in fields);fields.append(field)
            state=('BLOCKED_IN_MODEL' if kw['withdrawn'] else 'FEASIBLE' if request.activities[0]!='a0' else 'CONTINGENT')
            out.append(dict(request=request,material=N(scope=field.scope,state=state),base=kw['slice_ref'],prefix=kw['prefix'],selection=None,route_probability=None,usable_in_model=state=='FEASIBLE',empirical_state='OBSERVED',source='source',source_full_case_law=((('1','1'),F(1)),)))
        return tuple(out)
    r=module('mastra.recipient',_resolve=resolve,Situated=Situated,refine_many=refine);module('mastra',recipient=r)
    a=load('C70_CONSTITUTIVE_RECIPIENT',f'C70_{version}.py')
    def root_fields(r,admitted,limits):
        count['roots']+=1
        return tuple((N(scope=('scope',r.name,i),rules={f'a{j}':N(parties=('worker',)) for j in range(n)}),('recipe',i),('rule',i),((('history',i),),)) for i in range(scopes)),{'company'}
    a._root_fields=root_fields;a._dependencies=lambda i:(i,i.constitution,dep)
    b=load('C98_SITUATED_RETAINED_FAMILY',f'C98_{version}.py')
    c=Courses(N(root=root),(Claim('claim','worker',tuple((f'a{i}',) for i in range(n)),'claim-warrant'),))
    s=b.Search(c,'claim','query','receipt',('0','0'),'crosswalk','slice',(),((),('company',)),'warrant')
    ad=[s,c,root,dep];p=b.prepare(s,admitted=ad);ad.extend(b.dependencies(p))
    return N(a=a,b=b,p=p,ad=ad,study=study,finding=finding,count=count,dep=dep,root=root,fields=fields)

def run(version,n,scopes):
    x=setup(version,n,scopes);b=x.b.bind(x.study,x.finding,x.p,admitted=x.ad);x.ad.extend(x.b.bound_dependencies(b));o=x.b.read(x.study,x.finding,b,admitted=x.ad)
    return dataclasses.asdict(o),x.count

def test_workloads():
    for n in range(1,13):
        for scopes in range(1,5):
            pre,a=run('pre',n,scopes);post,b=run('post',n,scopes)
            assert pre==post
            assert a['roots']==8*n and b['roots']==2*n+3
            assert a['reads']==b['reads']==2*n
    print('48 full family workload comparisons; 1..12 courses x 2 withdrawals x 1..4 fields; exact readings and separate material reads')
    print('24 intents:',run('pre',12,4)[1],run('post',12,4)[1])

def test_adversaries():
    x=setup('post');a=x.a;f=x.finding;s=x.study;ad=x.ad;ints=x.p.intents
    assert a.prepare_many(s,f,(),admitted=ad)==()
    # Equal but distinct roots must not share computation.
    i=dataclasses.replace(ints[0],constitution=Root('same-root'));ad.append(i)
    base=x.count['roots'];a.prepare_many(s,f,(ints[0],i),admitted=ad);assert x.count['roots']==base+2
    for invalid in (dataclasses.replace(ints[1],withdrawn=('unknown',)),dataclasses.replace(ints[1],source_query='wrong'),dataclasses.replace(ints[1],activities=('unknown',))):
        with pytest.raises(Hold):a.prepare_many(s,f,(ints[0],invalid),admitted=(*ad,invalid))
    for kind in ('admission','meaning','revocation','calls'):
        x=setup('post');r=sys.modules['mastra.recipient'];old=r._resolve;calls=0
        def resolve(s,f):
            nonlocal calls
            calls+=1
            if calls==5:
                if kind=='admission':x.ad[:]=[v for v in x.ad if v!=x.dep]
                if kind=='meaning':s.meanings['Y']='changed'
                if kind=='revocation':s.revoked=True
                if kind=='calls':s.calls+=1
            return old(s,f)
        r._resolve=resolve
        with pytest.raises(Hold):x.a.prepare_many(x.study,x.finding,x.p.intents,admitted=x.ad)
    print('7 adverse inputs/changes refused; empty and distinct-equal root controls')
