from dataclasses import dataclass
from itertools import combinations, product
import random
import pytest
from B149_HISTORICAL_SCIENCE import project, assess, compile_packet, ScienceHold

@dataclass(frozen=True)
class Graph:
    layers: tuple
    edges: tuple
    path_count: int


def packet():
    return dict(reason='Control and reproduction may diverge',concepts=[dict(name='joint pressure',meaning='simultaneous inequality',expr=['gt',['target','later'],['target','earlier']])],rivals=[dict(name='growth',account='Expansion conjecture',claims=[['concept','joint pressure']]),dict(name='not-growth',account='Counter-tendency',claims=[['not',['concept','joint pressure']]])])


def fixture(edges=None):
    g=Graph(((0,1),(0,1),(0,1)),edges or (((0,0),(0,1),(1,1)),((0,0),(0,1),(1,1))),1)
    targets=((0,'earlier'),(2,'later'));offers=((0,'early'),(1,'middle'),(2,'late'),(2,'transition'))
    def read(gi,k,d,s):
        return ((d,(d,)) if k==0 else ((d,),) if k==1 else (d,(d,),(d-s,)))
    return g,targets,offers,read


def oracle(g,t,o,read):
    paths=[(n,) for n in g.layers[0]]
    for es in g.edges:paths=[(*p,b) for p in paths for a,b in es if p[-1]==a]
    out=set()
    for path in paths:
        vals={}
        for k,n in enumerate(path):
            keys=[x for x in t+o if x[0]==k]
            vals.update(zip(keys,read(0,k,n,path[k-1] if k else None)))
        out.add((tuple(vals[x] for x in t),tuple(vals[x] for x in o)))
    return out


def test_joint_support_no_fabricated_reverse_change():
    g,t,o,reader=fixture();s=project((g,),t,o,reader)
    assert {(a,b) for a,b,_ in s.rows}==oracle(g,t,o,reader)
    assert (1,0) not in {a for a,b,w in s.rows}
    result=assess(s,packet())
    assert result['truth_vectors']==((False,True),(True,False))
    assert result['rivals']==(('growth','POSSIBLE_NOT_NECESSARY'),('not-growth','POSSIBLE_NOT_NECESSARY'))
    rows=[(a,b) for a,b,_ in s.rows]
    minimal=[]
    for n in range(len(o)+1):
        for subset in combinations(range(len(o)),n):
            if any(set(x)<=set(subset) for x in minimal):continue
            if all((a[1]>a[0])==(c[1]>c[0]) or any(b[i]!=d[i] for i in subset) for (a,b),(c,d) in product(rows,repeat=2)):minimal.append(subset)
    assert set(result['packages'])=={tuple(o[i][1] for i in q) for q in minimal}


def test_projection_matches_100_random_full_path_oracles():
    rng=random.Random(149)
    for _ in range(100):
        edges=tuple(tuple((a,b) for a,b in product(range(2),repeat=2) if a==b or rng.randrange(2)) for k in range(2))
        g,t,o,reader=fixture(edges);s=project((g,),t,o,reader)
        assert {(a,b) for a,b,_ in s.rows}==oracle(g,t,o,reader)
        for a,b,(gi,path) in s.rows:
            assert gi==0 and all((x,y) in es for x,y,es in zip(path,path[1:],g.edges))


def test_unsearched_or_defeated_never_vacuous_necessity():
    g,t,o,reader=fixture()
    for s in (project((g,),t,o,reader,budget=1),project((g,),t,o,reader,row_cap=1),project((),t,o,reader)):
        r=assess(s,packet());assert not r['rivals'] and r['packages'] is None
    assert assess(project((g,),t,o,reader),packet(),pair_budget=1)['state']=='UNSEARCHED_PAIR_BUDGET'


def test_unseparated_when_only_middle_archive_available():
    g,t,o,reader=fixture()
    s=project((g,),t,o[1:2],lambda i,k,d,a: (d,) if k in (0,2) else ((d,),))
    r=assess(s,packet());assert r['state']=='UNSEPARATED_BY_OFFERS' and r['counterhistory']


def test_no_source_or_ontology_changes_by_model():
    p=packet();p['concepts'][0]['expr']=['concept','joint pressure']
    with pytest.raises(ScienceHold,match='cyclic'):compile_packet(p,('earlier','later'))
    p=packet();p['rivals'][0]['claims']=[['eq',['target','invented'],['int',0]]]
    with pytest.raises(ScienceHold):compile_packet(p,('earlier','later'))
    p=packet();p['rivals'][0]['claims']=[['eq',['target','earlier'],['int',True]]]
    with pytest.raises(ScienceHold):compile_packet(p,('earlier','later'))
    p=packet();p['rivals'][0]['authority']='invented'
    with pytest.raises(ScienceHold):compile_packet(p,('earlier','later'))


def test_concept_chains_are_operational_not_new_observations():
    p=packet();p['concepts'].append(dict(name='contrary',meaning='negation',expr=['not',['concept','joint pressure']]))
    p['rivals'][1]['claims']=[['concept','contrary']]
    g,t,o,reader=fixture();s=project((g,),t,o,reader)
    r=assess(s,p);assert r['truth_vectors']==((False,True),(True,False))
    assert r['claim_status']==(('growth',('POSSIBLE_NOT_NECESSARY',)),('not-growth',('POSSIBLE_NOT_NECESSARY',)))
