"""Execute actual C105/C108/C109/C110 coordinators against controlled owner cuts.
This is NOT a native Field, historical construction or solver acceptance test.
"""
from dataclasses import dataclass, replace
from types import SimpleNamespace as N, ModuleType
import importlib.util
from pathlib import Path
import sys
import pytest
from C105_CORRELATED_ACCESS import Relation
from C110_JOINT_REGENERATION import Plan, JointHold, advance


def fixture(monkeypatch):
    def module(name, **attrs):
        m = ModuleType(name); m.__dict__.update(attrs)
        monkeypatch.setitem(sys.modules, name, m)
        return m
    def load(name):
        spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name+'.py'))
        m = importlib.util.module_from_spec(spec)
        monkeypatch.setitem(sys.modules, name, m); spec.loader.exec_module(m)
        return m
    class AccessHold(RuntimeError): pass
    class Inconsistent(ValueError): pass
    @dataclass(frozen=True)
    class Snapshot:
        basis: object
        axes: tuple
        bounds: tuple
    @dataclass(frozen=True)
    class Question:
        key: str
        kind: str
        target: tuple
        warrant: str = 'qualified'
    @dataclass(frozen=True)
    class Inquiry:
        base: object
        questions: tuple
        warrant: str
    @dataclass(frozen=True)
    class Receipt:
        inquiry: object
        question: object
        value: object
        source: str = 'independent evidence'
        warrant: str = 'qualified answer'
    @dataclass(frozen=True)
    class Distribution:
        comparison: object
        position: object
        warrant: str
    @dataclass(frozen=True)
    class Conditional:
        base: object
        warrant: str
    @dataclass(frozen=True)
    class CourseSearch:
        root: object
    @dataclass(frozen=True)
    class ProfileSearch:
        courses: object
        snapshot: object
    @dataclass(frozen=True)
    class Comparison:
        prepared: object
        queries: tuple
        warrant: str = 'qualified'
    @dataclass(frozen=True)
    class Prepared:
        inquiry: object
        relations: tuple
        state: str = 'COMPLETE_BOUNDED_ROLE_RELATIONS'
    @dataclass(frozen=True)
    class JoinedPrepared(Prepared): pass
    @dataclass(frozen=True)
    class JoinIntent: pass
    @dataclass(frozen=True)
    class LineageTerminalIntent: pass
    @dataclass(frozen=True)
    class Activity:
        key: str
        source: str
        admitted: object
        admission_known_at: int = 4
    # Bounded controlled world: two unresolved acts, a received denial of a,
    # two compatible scientific laws, then one new empirical constraint.
    scope=('site','edition',4,'old'); successor=(*scope[:3],'new')
    a=Activity('a','old',None); b=Activity('b','old',None)
    f=N(scope=scope,initial={'stock':1},obligations=(),rules={'a':a,'b':b},unknown={'a','b'})
    g=N(scope=successor,initial=f.initial,obligations=(),rules={'a':replace(a,source='new',admitted=False),'b':replace(b,source='new')},unknown={'b'})
    def root(field):
        return N(field=field,warrant='received root')
    oldroot,newroot=root(f),root(g)
    basis=N(frame=('cohort',2)); bound=N(basis=basis,source='marginal'); added=N(basis=basis,source='joint')
    oldsnap=Snapshot(basis,('A','B'),(bound,)); newsnap=replace(oldsnap,bounds=(bound,added))
    oldstudy=N(snapshot=oldsnap); newstudy=N(snapshot=newsnap)
    claim=N(key='need',bearer='worker',alternatives=(('a',),('b',)))
    def courses(s,*,admitted,**kw):
        assert s in admitted
        return N(search=s,claims=(claim,),absent=(),node_budget=100,course_budget=100,state='COMPLETE_BOUNDED_REPRODUCTIVE_COURSES')
    def deps(p):return p,p.search
    def position(p,*,admitted,withdrawals,warrant,**kw):
        assert all(x in admitted for x in deps(p))
        return N(terminal=p.search.root,claims=p.claims,withdrawals=withdrawals,derivation=p,warrant=warrant)
    def science(study,s,*,admitted,**kw):
        assert s in admitted and s.snapshot==study.snapshot
        return N(search=s,links=('same role correspondence',),link_budget=100,state='COMPLETE_BOUNDED_SITUATED_PROFILE_CORRESPONDENCE')
    def participation(study,q,*,admitted,warrant,**kw):
        assert all(x in admitted for x in deps(q))
        return N(joined=q.search.courses.search.root,snapshot=q.search.snapshot,derivation=q,links=q.links,
                 claims=q.search.courses.claims,offers=(('A',),('A','B')),withdrawals=((),),warrant=warrant)
    def bridge(study,i,admitted,limits):
        assert i in admitted and i.snapshot==study.snapshot
        field=i.joined.field; case=N(field=field,identity=(field.scope,),origins=('same origin',))
        model=('model',field.scope,i.warrant)
        return N(intent=i,correspondence=((case.identity,case.origins,model),)),((case,model),)
    def fields(r,*,admitted,**kw):
        assert r in admitted
        return ((N(field=r.field,recipes=('same recipe',),rules=('same gate law',)),('same origin',)),)
    def scope_transport(old,new):
        (a,h),=old; (b,g),=new
        assert (a.recipes,a.rules,h)==(b.recipes,b.rules,g)
        return {a.field.scope:b.field.scope}
    def role_prepare(study,inquiry,*,admitted,**kw):
        assert inquiry in admitted
        sc=inquiry.base.base.position.terminal.field.scope
        keys=((sc,'a'),(sc,'b')) if sc==scope else ((sc,'b'),)
        rows=((False,False),(False,True)) if sc==scope else ((False,),(True,))
        rel=Relation(inquiry,'role-cells',(),keys,tuple(((),v) for v in rows),'qualified role records','exact allowed rows')
        return Prepared(inquiry,(rel,))
    def reconstruct(study,p,after,*,admitted,warrant,**kw):
        assert p in admitted and after in admitted and evidence in admitted
        assert after==newroot
        return after
    def count_row(v):
        if (type(v) is not tuple or any(type(x) is not tuple or len(x)!=2 or type(x[0]) is not tuple
                or type(x[1]) is not int or x[1]<0 for x in v) or len(dict(v))!=len(v)):
            raise ValueError('invalid count')
        return frozenset(v)
    def minimal_hits(edges,budget):
        # Incumbent algorithm, exact body from the pinned Field source.
        candidates = {frozenset()}
        for edge in sorted(set(edges), key=len):
            next_sets = set()
            for c in candidates:
                additions = (c,) if c & edge else (c | {v} for v in edge)
                for a in additions:
                    if any(k <= a for k in next_sets):
                        continue
                    next_sets = {k for k in next_sets if not a < k}
                    next_sets.add(a)
                    if len(next_sets) > budget:
                        return None
            candidates = next_sets
        return tuple(sorted(candidates, key=lambda c: (len(c), sorted(c))))
    marginal=((('0',),1),(('1',),1))
    def conditional(study,request,*,admitted,**kw):
        assert request in admitted
        field=request.base.position.terminal.field
        keys=tuple(sorted(field.unknown)); schedules=((),('a',),('b',)) if field.scope==scope else ((),('b',))
        def outcome(s):return N(schedules=(s,),attained=('need',) if s else (),gross=(),burdens=(),controllers=(),unresolved=tuple(k for k in s if k in keys))
        cases=(N(scope=field.scope,withdrawn=(),outcomes=tuple(map(outcome,schedules))),)
        def law(j):
            joint=tuple((c,n) for c,n in zip((('0','0'),('0','1'),('1','0'),('1','1')),(j,1-j,1-j,j)))
            return N(focus_counts=joint,offer_counts=(marginal,joint),schedules=tuple((s,) if not s or s==('b',) and j or s==('a',) and not j else () for s in schedules))
        if getattr(study,'inconsistent',False):raise Inconsistent('contradictory counts')
        return N(request=request,material=N(cases=cases),labels=schedules,views=((field.scope,('hyp',field.scope),keys),),
                 laws=tuple(law(j) for j in ((1,) if study.snapshot==newsnap else (0,1))),state='COMPLETE_BOUNDED_CONDITIONAL_COHORT')
    module('C35_TARGET_FAMILY',Snapshot=Snapshot,capture=lambda s:s.snapshot)
    module('C104_JOINT_INQUIRY',Question=Question,Inquiry=Inquiry,Receipt=Receipt,_count_row=count_row)
    module('C102_COHORT_DISTRIBUTION',Request=Distribution)
    module('C103_CONDITIONAL_COHORT',Request=Conditional,read=conditional)
    module('C106_ROLE_ACCESS_RELATIONS',AccessHold=AccessHold,Prepared=Prepared,reconstruct=reconstruct,prepare=role_prepare)
    module('C107_JOINED_ACCESS',Prepared=JoinedPrepared,recompose=lambda *a,**k:None,prepare=role_prepare,_scope_transport=scope_transport)
    module('C94_SITUATED_REPRODUCTION',prepare=courses,dependencies=deps,receive=position)
    module('C97_SITUATED_PARTICIPATION',prepare=science,dependencies=deps,receive=participation)
    module('C75_PARTICIPATION_BRIDGE',_prepare=bridge)
    module('C74_INTERPENETRATION',JoinIntent=JoinIntent)
    module('C73_RELATIONAL_POSITIONS',LineageTerminalIntent=LineageTerminalIntent,fields=fields)
    module('mastra.field',minimal_hits=minimal_hits)
    module('mastra.families',Inconsistent=Inconsistent)
    access=load('C108_RECONSTRUCTION')
    evidence=('dated denial','a'); cs=CourseSearch(oldroot); ad=(oldroot,newroot,oldsnap,newsnap,evidence,cs)
    p=courses(cs,admitted=ad);ad=(*ad,*deps(p));pos=position(p,admitted=ad,withdrawals=((),),warrant='original')
    ps=ProfileSearch(p,oldsnap);ad=(*ad,pos,ps);q=science(oldstudy,ps,admitted=ad);ad=(*ad,*deps(q));i=participation(oldstudy,q,admitted=ad,warrant='original')
    ad=(*ad,i);bp,pairs=bridge(oldstudy,i,ad,{})
    comp=Comparison(bp,(N(key='need',claims=('need',),minimum=1,withdrawn=()),));base=Conditional(Distribution(comp,pos,'original'),'original')
    questions=(Question('count','empirical',('A',)),Question('joint','empirical',('A','B')),Question('a','access',(scope,'a')),Question('b','access',(scope,'b')))
    inquiry=Inquiry(base,questions,'original');ad=(*ad,bp,*(m for _,m in pairs),comp,*comp.queries,base.base,base,*questions,inquiry)
    source=role_prepare(oldstudy,inquiry,admitted=ad);ap=access.Plan(source,(newroot,),newroot,'revision')
    receipts=(Receipt(inquiry,questions[0],marginal),Receipt(inquiry,questions[2],False),Receipt(inquiry,questions[3],True))
    plan=Plan(ap,newsnap,receipts,'joint revision');ad=(*ad,source,ap,*receipts,plan)
    return N(old=oldstudy,new=newstudy,plan=plan,ad=ad,evidence=evidence,scope=scope,successor=successor)


def drive(f,plan=None,ad=None,**budgets):
    plan=plan or f.plan; ad=f.ad if ad is None else ad; states=[]
    for _ in range(30):
        step=advance(f.old,f.new,plan,admitted=ad,**budgets)
        if not step.pending:return step,ad,states
        assert step.state not in states and all(x not in ad for x in step.pending)
        states.append(step.state);ad=(*ad,*step.pending)
    pytest.fail('staged coordinator failed to converge')


def test_controlled_coordinators_replay_with_receipts_and_joint_evidence(monkeypatch):
    f=fixture(monkeypatch);step,ad,states=drive(f)
    assert step.state=='COMPLETE_BOUNDED_CORRELATED_INQUIRY'
    assert step.audit==((3,2,2,4,3),(2,2,2),(2,2,1,3,2),(2,1,1))
    assert step.discharged==((f.plan.receipts[1],False),) and len(step.carried)==2
    assert step.empirical_step.result.query_bounds==((f.successor,'need',True,True),)
    assert len(states)>=12 and 'AWAIT_TRANSPORTED_RECEIPTS_AND_RELATIONS' in states
    assert step.empirical_step.result.selected is None
    with pytest.raises(JointHold):advance(f.old,f.new,f.plan,admitted=tuple(x for x in ad if x!=f.plan.receipts[0]))


def test_controlled_conflicting_receipt_stops_before_empirical_replay(monkeypatch):
    f=fixture(monkeypatch);wrong=replace(f.plan.receipts[1],value=True)
    plan=replace(f.plan,receipts=(f.plan.receipts[0],wrong,f.plan.receipts[2]))
    step,_,_=drive(f,plan,(*f.ad,wrong,plan))
    assert step.state=='INCONSISTENT_ACCESS_RECEIPT' and step.conflicts==((wrong,False),)
    assert step.empirical_step is None


def test_controlled_inconsistent_empirical_evidence_and_budget_are_not_completion(monkeypatch):
    f=fixture(monkeypatch);f.new.inconsistent=True
    step,_,_=drive(f)
    assert step.state=='EMPIRICAL:INCONSISTENT_ADDITIVE_EMPIRICAL_EVIDENCE'
    f.new.inconsistent=False
    step,_,_=drive(f,join_budget=1)
    assert step.state=='ACCESS:UNSEARCHED_RELATIONAL_JOIN'
    assert step.empirical_step is None
