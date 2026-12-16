from dataclasses import dataclass, replace
from fractions import Fraction as F
from itertools import product
from types import SimpleNamespace as N
import pytest
from mastra.families import Basis, Bound, match, Held
from mastra.field import Activity, Field, minimal_hits
from C102_COHORT_DISTRIBUTION import LawSupport, Request as Distribution, _staffing, _inquiry
from C103_CONDITIONAL_COHORT import Request, Reading, _conditional_field, _project, evaluate, query_bounds


@dataclass(frozen=True)
class Model:
    basis: object
    scope: tuple
    axes: tuple
    links: tuple
    source: str = 'independent hypothetical profile correspondence'


def fixture():
    acts=(Activity('work',1,('worker',),'work',yields={'cash':1},veto=('firm',)),
          Activity('care',2,('worker',),'care',uses={'cash':1},admitted=None),
          Activity('second',2,('other',),'second',uses={'cash':1},admitted=False,admission_known_at=4),
          Activity('denied',2,('worker',),'denied',admitted=False))
    f=Field('site','edition',3,{'cash':0},acts)
    b=Basis('target','date','count','alignment',('cohort',2));axes=tuple(N(name=k,states=('0','1')) for k in ('A','B'))
    bounds=tuple(Bound(b,k,match(**{k:'1'}),F(1,2),F(1,2)) for k in ('A','B'))
    s=N(basis=b,axes=axes,bounds=bounds)
    study=N(_roles=lambda a:None,refs={'A':'rA','B':'rB'},meanings={'A':'mA','B':'mB'})
    links=tuple(N(activity=k,bearer=r,source='independent',profile=match(**{a:'1'}))
                for k,r,a in (('work','worker','A'),('care','worker','B'),('second','other','B')))
    m=Model(b,f.scope,(('A','rA','mA'),('B','rB','mB')),links)
    return f,m,s,study


def test_actual_field_and_projected_laws_preserve_conditional_support():
    f,m,s,study=fixture();view,model=_conditional_field(f,m)
    assert f.unknown=={'care','second'} and not view.unknown and model.scope==view.scope!=f.scope
    assert not f.rules['second'].admitted and not view.rules['denied'].admitted
    def sat(field,selected):return field._sat(*(v==(k in selected) for k,v in field.choices.items()))
    for bits in product((False,True),repeat=len(f.rules)):
        selected=tuple(k for k,b in zip(f.rules,bits) if b)
        assert sat(f,selected)==sat(view,selected)
    assert not sat(view,('work','care','second'))
    assert not sat(view,('care',)) and not sat(view,('denied',))
    offers=(('A',),('B',),('A','B'));rows=_project(s,('A','B'),offers,10,100)
    assert len(rows)==2 and len({r[1][:2] for r in rows})==1
    domains={a.name:a.states for a in s.axes};cells=dict(rows[0][0]);support=_staffing(study,view,model,s.basis,domains,('A','B'),cells,(),100)
    denied=_staffing(study,view,model,s.basis,domains,('A','B'),cells,('firm',),100)
    for counts,off in rows:
        t=dict(counts);correlated=t[('1','1')]==1
        assert support(t,('work','care'))==correlated
        assert support(t,('work','second'))!=correlated
        assert not denied(t,('work','care'))
        assert not support(t,('work','care','second'))
    with pytest.raises(Held):_project(s,('A','B'),offers,1,100)
    with pytest.raises(Held):_project(s,('A','B'),offers,10,1)
    f.prefix=N(record='historical')
    with pytest.raises(Held):_conditional_field(f,m)


def test_factored_partial_access_does_not_issue_or_merge_grants():
    f,m,s,study=fixture();view,model=_conditional_field(f,m);scope=f.scope
    offers=(('A',),('B',),('A','B'));rows=_project(s,('A','B'),offers,10,100)
    compiled=_staffing(study,view,model,s.basis,{a.name:a.states for a in s.axes},('A','B'),dict(rows[0][0]),(),100)
    schedules=(('work',),('work','care'),('work','second'))
    outcomes=tuple(N(attained=(k,),unresolved=keys) for k,keys in (('work',()),('care',('care',)),('care',('second',))))
    case=N(scope=scope,withdrawn=(),outcomes=outcomes);material=N(cases=(case,))
    laws=tuple(LawSupport(c,o,tuple((t,) if compiled(dict(c),t) else () for t in schedules)) for c,o in rows)
    q=N(key='care',claims=('care',),minimum=1,withdrawn=());request=Request(Distribution(N(queries=(q,)),None,'base'),'conditional')
    state,packages,pair=_inquiry(laws,offers,10,10,minimal_hits)
    assert packages==((('A','B'),),)
    r=Reading(request,material,tuple((scope,(),k) for k in range(3)),((scope,view.scope,('care','second')),),laws,packages,pair,6,'COMPLETE_BOUNDED_CONDITIONAL_COHORT')
    for i,l in enumerate(laws):
        assert query_bounds(r,i)==((scope,'care',False,True),)
        grant='care' if l.schedules[1] else 'second';other='second' if grant=='care' else 'care'
        assert query_bounds(r,i,((scope,grant,True),))==((scope,'care',True,True),)
        assert query_bounds(r,i,((scope,grant,False),))==((scope,'care',False,False),)
        assert query_bounds(r,i,((scope,other,True),))==((scope,'care',False,True),)
        assert evaluate(r,i)[0]==(True,True)
        with pytest.raises(ValueError):evaluate(r,i,((view.scope,grant,True),))
        with pytest.raises(ValueError):evaluate(r,i,((scope,'work',True),))
        with pytest.raises(ValueError):evaluate(r,i,((scope,grant,True),(scope,grant,False)))
    assert r.selected is None and r.probability is None and f.unknown=={'care','second'}


def test_composed_situated_unknown_access_and_resolved_replay():
    from C67_MATERIAL_DISCOVERY import DiscoveryHold
    from C35_TARGET_FAMILY import capture
    from C94_SITUATED_REPRODUCTION import prepare as courses,receive as position_receive,dependencies as course_dependencies
    from C97_SITUATED_PARTICIPATION import Condition,Search,prepare,receive,dependencies
    from C75_PARTICIPATION_BRIDGE import prepare as bridge_prepare
    from C80_COMMON_COHORT_CONTRAST import Query,Comparison
    from C102_COHORT_DISTRIBUTION import read as resolved_read
    from C103_CONDITIONAL_COHORT import read
    from test_C94_SITUATED_REPRODUCTION import fixture as course_fixture
    from test_C75_PARTICIPATION_BRIDGE import target
    for available in (None,True):
        study,_=target();s,ad=course_fixture(available);s=replace(s,needs=s.needs[2:3]);ad=(*ad,s)
        p=courses(s,admitted=ad);ad=(*ad,*course_dependencies(p));snapshot=capture(study)
        axes={a.name:a for a in snapshot.axes}
        conditions=tuple(Condition(k,'assist',role,7,7,(bearer,),match(**{axis:'1'}),
                         ((axis,axes[axis].ref,axes[axis].reading),),'independent role requirement')
                         for k,role,bearer,axis in (('elder','beneficiary','elder','B'),('other','worker','other','A')))
        s=Search(p,snapshot,conditions,1,(('A',),('B',),('A','B')),((),('company',)),'finite frame')
        ad=(*ad,snapshot,*conditions,s);prepared=prepare(study,s,admitted=ad);ad=(*ad,*dependencies(prepared))
        i=receive(study,prepared,admitted=ad,warrant='independent source correspondence');ad=(*ad,i)
        bridge=bridge_prepare(study,i,admitted=ad);ad=(*ad,bridge,*(m for _,_,m in bridge.correspondence))
        pos=position_receive(p,admitted=ad,withdrawals=i.withdrawals,warrant='material inquiry');ad=(*ad,pos)
        qs=tuple(Query(k,('elder-care',),1,w,'independent query') for k,w in (('base',()),('withdrawn',('company',))))
        c=Comparison(bridge,qs,'one cohort');base=Distribution(c,pos,'joined support');r=Request(base,'fixed constitution, hypothetical positive access')
        ad=(*ad,*qs,c,base,r);out=read(study,r,admitted=ad)
        assert out.state in ('COMPLETE_BOUNDED_CONDITIONAL_COHORT','COMPLETE_NO_SUFFICIENT_OFFER')
        assert out.laws and out.selected is None and out.probability is None
        if available is None:
            assert any(keys for _,_,keys in out.views)
            assert any(any(upper and not lower for lower,upper in evaluate(out,k)) for k in range(len(out.laws)))
            grants=tuple((scope,key,True) for scope,_,keys in out.views for key in keys)
            for k in range(len(out.laws)):
                assert all(lower==upper for lower,upper in evaluate(out,k,grants))
            assert resolved_read(study,base,admitted=ad).state=='UNSEARCHED_UNRESOLVED_ACCESS'
        else:
            old=resolved_read(study,base,admitted=ad)
            assert { (l.focus_counts,l.offer_counts,l.schedules) for l in out.laws }=={ (l.focus_counts,l.offer_counts,l.schedules) for l in old.laws }
        with pytest.raises(DiscoveryHold):read(study,r,admitted=tuple(x for x in ad if x!=conditions[0]))
        hold=read(study,r,admitted=ad,check_budget=1)
        assert hold.state=='UNSEARCHED_STAFFING_BUDGET' and not hold.laws
