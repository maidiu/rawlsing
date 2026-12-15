"""C26: explicit conjunction of independently formed material views.

A common concrete act/stock exists only under an admitted identity map.
Same names do not join. Reuse mastra.field.Field; no new feasibility solver.
Point-in-time, root fields only; no original evidence or actor authority.
"""
from dataclasses import dataclass, asdict
from collections import defaultdict


@dataclass(frozen=True)
class Binding:
    scope: tuple
    stocks: tuple
    activities: tuple
    parties: tuple
    burdens: tuple
    warrant: str


@dataclass(frozen=True)
class Conjunction:
    site: str
    edition: str
    as_of: int
    bindings: tuple[Binding, ...]
    warrant: str


@dataclass(frozen=True)
class Act:
    key: str
    at: int
    parties: tuple
    sources: tuple
    uses: tuple
    yields: tuple
    requires: tuple
    burdens: tuple
    veto: tuple
    admitted: bool | None
    excludes: tuple


@dataclass(frozen=True)
class Plan:
    premise: Conjunction
    stocks: tuple
    acts: tuple[Act, ...]
    committed: tuple
    stock_sources: tuple


def _mapping(pairs, keys):
    d = dict(pairs)
    if (len(d)!=len(pairs) or d.keys()!=set(keys)
            or len(set(d.values()))!=len(d) or not all(type(v) is str and v for v in d.values())):
        raise ValueError('incomplete, duplicate or collapsing identity map')
    return d


def _agree(dest, key, value):
    if key in dest and dest[key]!=value:
        raise ValueError('conflicting assertions on shared identity: '+key)
    dest[key]=value


def plan(fields, premise, *, admitted):
    """Compile a single conjunctive model at an explicitly warranted cut.

    Complete local resource and burden maps define their asserted zeroes.
    Shared stock values and overlapping same-act contributions must agree,
    not add. Nonoverlapping contributions compose. Same-act parties must
    agree. All independently required vetoes/permissions constrain the act.
    Source scopes and per-act origins remain available; no historical rewrite.
    """
    fields,admitted=tuple(fields),frozenset(admitted)
    if (type(premise) is not Conjunction or premise not in admitted or not premise.warrant
            or not premise.site or not premise.edition or type(premise.as_of) is not int
            or len(fields)!=len(premise.bindings) or len(fields)<2
            or len({b.scope for b in premise.bindings})!=len(fields)):
        raise ValueError('unadmitted or non-distinct conjunction')
    stocks,stock_sources,rows,commit={},defaultdict(list),defaultdict(list),set()
    for f,b in zip(fields,premise.bindings):
        if (b not in admitted or not b.warrant or f.scope!=b.scope
                or f.scope[2]!=premise.as_of or f.prefix is not None):
            raise ValueError('wrong source cut, unbound mapping or settled prefix')
        R=_mapping(b.stocks,f.initial)
        A=_mapping(b.activities,f.rules)
        P=_mapping(b.parties,{v for a in f.rules.values() for v in (*a.parties,*a.veto)})
        B=_mapping(b.burdens,{v for a in f.rules.values() for v in a.burdens})
        for k,n in f.initial.items():
            _agree(stocks,R[k],n)
            stock_sources[R[k]].append((f.scope,k))
        for k,a in f.rules.items():
            # Missing key = zero only within the local model's named domain.
            # This is not a claim that the original world has no other effects.
            attrs=tuple({m[v]:getattr(a,n).get(v,0) for v in m}
                        for n,m in (('uses',R),('yields',R),('requires',R),('burdens',B)))
            known=(a.admitted if a.admission_known_at<=premise.as_of else None)
            rows[A[k]].append((a.at,tuple(sorted(P[v] for v in a.parties)),
                (f.scope,k,a.source,b.warrant),attrs,tuple(P[v] for v in a.veto),
                known,tuple(A[v] for v in a.excludes)))
        commit.update(A[k] for k in f.committed)
    out=[]
    for k,parts in sorted(rows.items()):
        times={v[0] for v in parts}; parties={v[1] for v in parts}
        if len(times)!=1 or len(parties)!=1:
            raise ValueError('shared act has conflicting date or parties: '+k)
        merged=[{} for _ in range(4)]
        for v in parts:
            for target,attrs in zip(merged,v[3]):
                for n,x in attrs.items():
                    _agree(target,n,x)
        states={v[5] for v in parts}
        state=False if False in states else None if None in states else True
        if k in commit and state is False:
            raise ValueError('committed act independently forbidden: '+k)
        out.append(Act(k,next(iter(times)),next(iter(parties)),tuple(v[2] for v in parts),
             *(tuple(sorted((n,x) for n,x in m.items() if x)) for m in merged),
             tuple(sorted({n for v in parts for n in v[4]})),state,
             tuple(sorted({n for v in parts for n in v[6]}))))
    return Plan(premise,tuple(sorted(stocks.items())),tuple(out),tuple(sorted(commit)),
                tuple((k,tuple(v)) for k,v in sorted(stock_sources.items())))


def compose(fields,premise,*,admitted):
    """Actual incumbent Field performs feasibility, joint use and withdrawal.

    Output remains a supplied conjunctive scenario, not a scientific issuer.
    A previously settled prefix is intentionally refused by plan().
    """
    from mastra.field import Activity,Field
    from hashlib import sha256
    from json import dumps
    p=plan(fields,premise,admitted=admitted)
    acts=[]
    for a in p.acts:
        source=sha256(dumps((asdict(p.premise),a.sources),sort_keys=True).encode()).hexdigest()
        acts.append(Activity(a.key,a.at,a.parties,source,uses=dict(a.uses),
            yields=dict(a.yields),requires=dict(a.requires),burdens=dict(a.burdens),
            veto=a.veto,admitted=a.admitted,admission_known_at=p.premise.as_of,excludes=a.excludes))
    return p,Field(p.premise.site,p.premise.edition,p.premise.as_of,
                   dict(p.stocks),acts,committed=p.committed)


def _fixture(actual=False):
    if actual:
        from mastra.field import Activity,Field
    else:
        from types import SimpleNamespace
        def Activity(key,at,parties,source,**kw):
            defaults=dict(uses={},yields={},requires={},burdens={},veto=(),admitted=True,
                          admission_known_at=0,excludes=())
            defaults.update(kw)
            return SimpleNamespace(key=key,at=at,parties=parties,source=source,**defaults)
        def Field(site,edition,as_of,stocks,acts,committed=()):
            return SimpleNamespace(scope=(site,edition,as_of,site),initial=stocks,
                rules={a.key:a for a in acts},committed=frozenset(committed),prefix=None)
    a=Field('work','one',2,{'hours':1,'income':0},(
        Activity('shift',1,('p','office'),'work shift',uses={'hours':1},yields={'income':1}),
        Activity('training',1,('p','office'),'paid study',uses={'hours':1},yields={'income':1},veto=('office','manager'))))
    b=Field('care','one',2,{'time':1,'standing':0},(
        Activity('care',1,('person','house'),'care',uses={'time':1}),
        Activity('course',1,('person','school'),'recognized study',uses={'time':1},yields={'standing':1},veto=('school','director'))))
    x=Binding(a.scope,(('hours','person-hour'),('income','income')),
              (('shift','shift'),('training','study')),(('p','p'),('office','provider'),('manager','manager')),(),'work map')
    y=Binding(b.scope,(('time','person-hour'),('standing','standing')),
              (('care','care'),('course','study')),(('person','p'),('house','house'),('school','provider'),('director','director')),(),'care map')
    c=Conjunction('joint','one',2,(x,y),'same actual hour and same study act; conjunctive permissions')
    return a,b,c,(c,x,y)


def test_planned_overlap_deduplicates_act_and_stock():
    a,b,c,admitted=_fixture()
    p=plan((a,b),c,admitted=admitted)
    assert dict(p.stocks)=={'person-hour':1,'income':0,'standing':0}
    assert len(p.acts)==3
    study=next(x for x in p.acts if x.key=='study')
    assert dict(study.uses)=={'person-hour':1}
    assert dict(study.yields)=={'income':1,'standing':1}
    assert len(study.sources)==2 and study.veto==('director','manager','provider')


def test_planned_conflicting_identity_refused():
    import pytest
    a,b,c,admitted=_fixture()
    b.initial['time']=2
    with pytest.raises(ValueError,match='conflicting assertions'):
        plan((a,b),c,admitted=admitted)
    b.initial['time']=1
    b.rules['course'].uses={}
    with pytest.raises(ValueError,match='conflicting assertions'):
        plan((a,b),c,admitted=admitted)
    with pytest.raises(ValueError,match='unadmitted'):
        plan((a,b),c,admitted=())


def test_actual_joint_field_not_two_independent_worlds():
    a,b,c,admitted=_fixture(actual=True)
    assert a.options(('shift',)).state==b.options(('care',)).state=='FEASIBLE'
    p,f=compose((a,b),c,admitted=admitted)
    assert f.options(('shift','care')).state=='BLOCKED_IN_MODEL'
    assert f.options(('study',)).state=='FEASIBLE'
    for controller in ('provider','manager','director'):
        assert f.options(('study',),withdrawn=(controller,)).state=='BLOCKED_IN_MODEL'


def test_independent_permissions_at_cut():
    a,b,c,admitted=_fixture()
    b.rules['course'].admission_known_at=3
    p=plan((a,b),c,admitted=admitted)
    assert next(x for x in p.acts if x.key=='study').admitted is None
    a.rules['training'].admitted=False
    p=plan((a,b),c,admitted=admitted)
    assert next(x for x in p.acts if x.key=='study').admitted is False
    a.committed=frozenset(('training',))
    import pytest
    with pytest.raises(ValueError,match='committed act'):
        plan((a,b),c,admitted=admitted)
