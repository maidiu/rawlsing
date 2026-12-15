"""Independent finite count-law oracle; exercise exact C25 reader with owner doubles."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
from types import ModuleType, SimpleNamespace as N
import sys
import pytest
from C25_CONTRAST_PROFILE import Standard, discriminate


class Held(RuntimeError): pass


@pytest.fixture
def setup(monkeypatch):
    axes=('G','Y','L'); cells=tuple(product((0,1),repeat=3))
    pairs=tuple(combinations(axes,2))
    def marginal(table,q):
        c=Counter()
        for row,n in table.items():
            c[tuple(row[axes.index(k)] for k in q)]+=n
        return tuple(sorted(c.items()))
    laws=tuple(dict(Counter(rows)) for rows in combinations_with_replacement(cells,4)
               if all(marginal(Counter(rows),q)==tuple((k,1) for k in product((0,1),repeat=2))
                      for q in pairs))
    assert len(laws)==2
    margin=N(axes=('G','L'),receipt=N(ref='measured-pair'))
    panels={margin.axes:margin}
    study=N(positions=('G',),panels=panels,meanings=dict(zip(axes,axes)),
            evidence=lambda:('basis',dict.fromkeys(axes,(0,1)),('all-pair-margins',)),
            _roles=lambda q:None,_read=lambda q:{'answer':panels[q].receipt})
    lens=N(referent='role',period='wave',warrant='explicit fixture',axis='L',excluded=())
    standard=(Standard('balanced',((0,F(1,2)),(1,F(1,2)))),)
    calls=[]
    def separate_each(domains,basis,bounds,focus,decisions,offers,*,package_budget,cell_budget):
        assert tuple(focus)==axes
        vector=tuple(decisions(t) for t in laws)
        calls.append(vector)
        choices=((),*(((q,) for q in offers) if package_budget is None else
                      (q for n in range(1,len(offers)+1) for q in combinations(offers,n))))
        def sufficient(j,bundle):
            for u,v in combinations(range(len(laws)),2):
                if vector[u][j]!=vector[v][j] and all(marginal(laws[u],q)==marginal(laws[v],q) for q in bundle):
                    return False
            return True
        out=[]
        for j in range(len(vector[0])):
            chosen=next((q for q in choices if sufficient(j,q)),None)
            selected=chosen[0] if package_budget is None and chosen else chosen
            out.append(N(example=laws[0],selected=selected))
        return tuple(out)
    fam,rv,pred,z=map(ModuleType,('mastra.families','mastra.rivals','mastra.predict','z3'))
    fam.Held,fam.separate_each=Held,separate_each
    rv._denominators=lambda *a:((0,1,1),(1,1,1))
    pred.cells=lambda receipt:receipt.raw
    z.If=lambda b,a,c:a if b else c
    for mod in (fam,rv,pred,z): monkeypatch.setitem(sys.modules,mod.__name__,mod)
    monkeypatch.setitem(sys.modules,'mastra',ModuleType('mastra'))
    def read(**kw):
        offers=kw.pop('offers',(*pairs,axes))
        return discriminate(study,lens,(('G',1),),'Y',1,standards=standard,offers=offers,**kw)
    return read,calls,laws,study


def test_joint_unresolved_but_components_identified(setup):
    read,calls,laws,_=setup
    result=read()
    assert result['identified'] is None
    rows=result['components']
    assert [r['label'] for r in rows]==[('pooled',None),('within',0),('within',1),('standard','balanced')]
    assert [r['identified'] for r in rows]==[0,None,None,0]
    assert [r['request_kind'] for r in rows]==['IDENTIFIED','SINGLE_PROJECTION','SINGLE_PROJECTION','IDENTIFIED']
    assert result['requested_measurements']==(('G','Y','L'),)
    assert len(calls)==1 and all(len(x)==5 for x in calls[0])
    assert {r['witness'] for r in rows[1:3]}=={-1,1}


def test_no_sufficient_joint_offer_does_not_erase_fixed_parts(setup):
    read,calls,_,_=setup
    result=read(offers=(('G','Y'),('G','L'),('Y','L')))
    assert result['request_kind']=='NO_SUFFICIENT_OFFER' and not result['requested_measurements']
    assert [r['identified'] for r in result['components']]==[0,None,None,0]
    assert result['components'][1]['request_kind']=='NO_SUFFICIENT_OFFER'


def test_package_shape_explicit(setup):
    read,*_=setup
    r=read(package_budget=10)
    assert r['request_kind']=='PACKAGE' and r['requested_measurements']==(('G','Y','L'),)
    assert r['components'][1]['request_kind']=='PACKAGE'
    assert r['components'][0]['request_kind']=='IDENTIFIED'
