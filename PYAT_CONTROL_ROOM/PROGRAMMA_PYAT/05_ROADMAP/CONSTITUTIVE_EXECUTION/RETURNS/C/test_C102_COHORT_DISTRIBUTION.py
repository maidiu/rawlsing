from itertools import product
from types import SimpleNamespace as N
import pytest
from C102_COHORT_DISTRIBUTION import Request, LawSupport, _inquiry, _staffing, read


def test_inquiry_retains_joint_information_and_counterexample():
    from mastra.field import minimal_hits
    offers = (('A',), ('B',), ('A','B'))
    x = LawSupport(('law-x',), (('a',), ('b',), ('joint-x',)), ((), (('care',),)))
    y = LawSupport(('law-y',), (('a',), ('b',), ('joint-y',)), ((('work',),), ()))
    assert _inquiry((x,y), offers, 10, 10, minimal_hits) == (
        'COMPLETE_BOUNDED_COHORT_DISTRIBUTION', ((('A','B'),),), None)
    assert _inquiry((x,y), offers, 0, 10, minimal_hits)[0] == 'UNSEARCHED_INQUIRY_BUDGET'
    z = LawSupport(y.focus_counts, x.offer_counts, y.schedules)
    assert _inquiry((x,z), offers, 10, 10, minimal_hits) == ('COMPLETE_NO_SUFFICIENT_OFFER', (), (0,1))
    # Different schedules can realize the same outcome: no demand to identify a choice.
    z = LawSupport(y.focus_counts, y.offer_counts, ((), (('alternative-care',),)))
    assert _inquiry((x,z), offers, 10, 10, minimal_hits)[1] == ((),)


def test_staffing_exact_schedules_same_bearer_and_distinct_slots():
    import z3 as z
    from mastra.families import Held
    keys = ('work','care','second'); choices = {k:z.Bool('C102_'+k) for k in keys}
    rules = {'work':N(parties=('worker',),veto=('company',)), 'care':N(parties=('worker',),veto=()),
             'second':N(parties=('other',),veto=())}
    f = N(scope=('scope',), choices=choices, rules=rules, committed=frozenset(), unknown=set(), solver=z.Solver())
    basis = N(frame='finite'); domains={'A':('0','1'),'B':('0','1')}
    study=N(_roles=lambda axes:None,refs={'A':'rA','B':'rB'},meanings={'A':'mA','B':'mB'})
    def link(k,b,a):return N(activity=k,bearer=b,source='independent',profile=N(axes=(a,),cells=frozenset({('1',)})))
    model=N(scope=f.scope,basis=basis,source='independent',axes=(('A','rA','mA'),('B','rB','mB')),
            links=(link('work','worker','A'),link('care','worker','B'),link('second','other','A')))
    cells=dict.fromkeys(product(('0','1'),repeat=2),0)
    def counts(**kw):return {c:kw.get(''.join(c),0) for c in cells}
    correlated=counts(**{'11':1,'00':1}); opposed=counts(**{'10':1,'01':1})
    support=_staffing(study,f,model,basis,domains,('A','B'),cells,(),100)
    assert support(correlated,('work','care')) and not support(opposed,('work','care'))
    assert not support(correlated,keys) and support(opposed,('care','second'))
    assert support(correlated,()) and not support(correlated,('second','work'))
    denied=_staffing(study,f,model,basis,domains,('A','B'),cells,('company',),100)
    assert not denied(correlated,('work',)) and denied(correlated,('care',))
    f.unknown={'care'}
    with pytest.raises(Held):_staffing(study,f,model,basis,domains,('A','B'),cells,(),100)
    f.unknown=set();f.solver.add(choices['work'],choices['care'])
    # Incompatible profile requirements are a negative support answer, not a material hold.
    model.links=(*model.links,N(activity='care',bearer='worker',source='other source',
                    profile=N(axes=('A',),cells=frozenset({('0',)}))))
    support=_staffing(study,f,model,basis,domains,('A','B'),cells,(),100)
    assert not support(correlated,('work','care')) and not support(opposed,('work','care'))


def test_native_composed_distribution_replays_c100_and_c101r():
    from dataclasses import replace
    from C67_MATERIAL_DISCOVERY import DiscoveryHold
    from C94_SITUATED_REPRODUCTION import receive
    from C80_COMMON_COHORT_CONTRAST import Query,Comparison
    from test_C75_PARTICIPATION_BRIDGE import target
    from test_C100_INTERINSTITUTIONAL_PARTICIPATION import run
    study,_=target();_,p,ad=run(study,True)
    position=receive(p.intent.derivation.search.courses,admitted=ad,withdrawals=p.intent.withdrawals,
                     warrant='independent distribution request')
    qs=(Query('base',('work-care',),1,(),'same cohort baseline'),
        Query('withdrawn',('work-care',),1,('company',),'same cohort withdrawal'))
    c=Comparison(p,qs,'independent common finite law');r=Request(c,position,'joint distribution correspondence')
    ad=(*ad,position,*qs,c,r);out=read(study,r,admitted=ad)
    assert out.state=='COMPLETE_BOUNDED_COHORT_DISTRIBUTION' and out.packages==((('A','B'),),)
    assert out.selected is None and out.probability is None and len(out.material.cases)==2
    assert {any(kept and 'work-care' in o.attained for kept,o in zip(l.schedules,
                    (o for case in out.material.cases for o in case.outcomes))) for l in out.laws}=={False,True}
    for law in out.laws:
        for (scope,w,k),kept in zip(out.labels,law.schedules):
            case=next(x for x in out.material.cases if x.scope==scope and x.withdrawn==w)
            assert set(kept)<=set(case.outcomes[k].schedules)
            if w:assert 'work-care' not in case.outcomes[k].attained
    hold=read(study,r,admitted=ad,check_budget=1)
    assert hold.state=='UNSEARCHED_STAFFING_BUDGET' and not hold.laws
    with pytest.raises(DiscoveryHold):read(study,r,admitted=tuple(x for x in ad if x!=position))
    bad=replace(position,withdrawals=((),));q=replace(r,position=bad)
    with pytest.raises(DiscoveryHold):read(study,q,admitted=(*ad,bad,q))
