from dataclasses import replace
from itertools import product
import random
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical
from B186_MECHANISM_QUOTIENT import Cell, Partition, ProbeMap, Design, QuotientHold, _construct
from B187_ABSTRACTION_REFINEMENT import _refine
from test_B186_MECHANISM_QUOTIENT import fixture, Binding


def run(p,bs,d,ad,**kw):
    return _refine(p,bs,'parent',d,ad,**kw)


def reconstruct(p,bs,d,r):
    by={(n,v):groups for n,v,groups in r.partitions};parts=[]
    for part in d.partitions:
        cells=tuple(Cell(a,canonical(list(g)),'independently qualified test split')
                    for _,groups in by[part.rival,part.variable] for g in groups for a in g)
        parts.append(replace(part,cells=cells))
    d=replace(d,partitions=tuple(parts));ad=(*parts,*d.probes,*(c for a in parts for c in a.cells),d)
    return _construct(p,bs,'parent',d,ad)


def test_probe_and_equation_refinement_produces_executable_quotient():
    p,bs,d,ad=fixture((0,2,2,3),(0,));r=run(p,bs,d,ad)
    assert r.rounds and r==run(p,bs,d,ad)
    assert reconstruct(p,bs,d,r).packet
    assert any(w[2][0]=='probe' for round in r.rounds for row in round for w in row[-1]) or any(w[2][0]=='equation' for round in r.rounds for row in round for w in row[-1])
    p,bs,d,ad=fixture();assert not run(p,bs,d,ad).rounds
    with pytest.raises(QuotientHold,match='budget'):run(p,bs,d,ad,work_cap=1)


def test_multiround_upstream_refinement_and_retired_probe():
    p,bs,d,ad=fixture(probe=(0,),retire=True)
    for rival in p['rivals']:
        rival['variables'].append(dict(name='z',meaning='downstream',domain=[0,1,2,3]))
        rival['equations'].append(dict(target='z',parents=['y'],table=[[[x],x] for x in range(4)]))
    zparts=tuple(Partition(n,'z','coarse z','final state',tuple(Cell(str(x),str(x),'fine') for x in range(4)),'qualified') for n in ('a','b'))
    d=replace(d,partitions=(*d.partitions,*zparts));ad=(*ad,*zparts,*(c for a in zparts for c in a.cells),d)
    r=run(p,bs,d,ad);assert len(r.rounds)==2
    assert {row[1] for row in r.rounds[0]}=={'y'}
    assert {row[1] for row in r.rounds[1]}=={'x'}
    q=reconstruct(p,bs,d,r);assert q.packet and len(q.retired)==2


def refinements():
    for a,b in product((False,True),repeat=2):
        yield ((0,),(1,)) if a else ((0,1),), ((2,),(3,)) if b else ((2,3),)


def partitions():
    return [a+b for a,b in refinements()]


def lookup(blocks):
    return {a:i for i,g in enumerate(blocks) for a in g}


def test_200_random_refinements_are_coarsest_by_exhaustive_partition_oracle():
    rng=random.Random(187)
    for _ in range(200):
        ys=tuple(rng.randrange(4) for _ in range(4));probe=tuple(x for x in range(4) if rng.randrange(2)) or (0,)
        p,bs,d,ad=fixture(ys,probe);r=run(p,bs,d,ad);assert reconstruct(p,bs,d,r).packet
        got={v:lookup(tuple(tuple(int(x) for x in g) for _,gs in rows for g in gs)) for n,v,rows in r.partitions if n=='a'}
        for px,py in product(partitions(),repeat=2):
            x,y=lookup(px),lookup(py)
            if any(x[a]==x[b] and ((a in probe)!=(b in probe) or y[ys[a]]!=y[ys[b]]) for a,b in product(range(4),repeat=2)):continue
            # second probe is already constant on the original y partition.
            for a,b in product(range(4),repeat=2):
                if x[a]==x[b]:assert got['x'][a]==got['x'][b]
                if y[a]==y[b]:assert got['y'][a]==got['y'][b]
