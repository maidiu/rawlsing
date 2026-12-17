from dataclasses import dataclass, replace
from itertools import product
import json, random
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical
from B186_MECHANISM_QUOTIENT import Cell, Partition, ProbeMap, Design, QuotientHold, _construct


@dataclass(frozen=True)
class Binding:
    rival: str
    probe: str
    variable: str
    values_json: tuple


def fixture(outputs=(0,1,2,3), probe=(0,1), retire=False):
    values=(0,1,2,3); names=('a','b')
    packet=dict(reason='generated',rivals=[dict(name=n,account='generated rival',variables=[
        dict(name='x',meaning='fine material state',domain=list(values)),
        dict(name='y',meaning='fine manifestation',domain=list(values))],equations=[
        dict(target='y',parents=['x'],table=[[[x],y] for x,y in zip(values,outputs)])]) for n in names])
    bs=tuple(Binding(n,k,v,tuple(canonical(x) for x in vals)) for n in names
             for k,v,vals in [('first','x',probe),('second','y',(2,3))])
    ps=tuple(Partition(n,v,'coarse '+v,'abstracted state',tuple(Cell(canonical(x),canonical('L' if x<2 else 'H'),'qualified cell') for x in values),'qualified partition') for n in names for v in ('x','y'))
    probes=(ProbeMap('first',None if retire else 'new first','qualified disposition'),ProbeMap('second','new second','qualified disposition'))
    d=Design('parent',ps,probes,'qualified abstraction')
    return packet,bs,d,(*ps,*probes,*(c for p in ps for c in p.cells),d)


def run(p,bs,d,ad,**kw):
    return _construct(p,bs,'parent',d,ad,**kw)


def test_exact_nonbijective_quotient_and_fibers():
    p,bs,d,ad=fixture();q=run(p,bs,d,ad)
    assert not q.obstructions and q.packet and len(q.bindings)==4
    assert q.fibers[0][2]==(('"H"',('2','3')),('"L"',('0','1')))
    assert json.loads(q.packet)['rivals'][0]['equations'][0]['table']==[[['H'],'H'],[['L'],'L']]
    assert run(p,bs,d,ad)==q


def test_equation_and_probe_obstructions_not_silent():
    p,bs,d,ad=fixture((0,2,2,3),(0,));q=run(p,bs,d,ad)
    assert q.packet is None and not q.bindings
    assert {x[0] for x in q.obstructions}=={'EQUATION_NOT_CONGRUENT','PROBE_NOT_SATURATED'}
    assert any(x[4:8]==(('0',),'0',('1',),'2') for x in q.obstructions if x[0]=='EQUATION_NOT_CONGRUENT')
    p,bs,d,ad=fixture(probe=(0,),retire=True);q=run(p,bs,d,ad)
    assert q.packet and len(q.retired)==2 and len(q.bindings)==2


def test_exact_admission_and_budget():
    p,bs,d,ad=fixture()
    for x in (d,d.partitions[0],d.partitions[0].cells[0],d.probes[0]):
        with pytest.raises(QuotientHold):run(p,bs,d,tuple(y for y in ad if y!=x))
    with pytest.raises(QuotientHold,match='budget'):run(p,bs,d,ad,row_cap=7)
    with pytest.raises(QuotientHold):run(p,bs,replace(d,probes=d.probes[:1]),ad)


def test_200_random_quotients_against_independent_fine_pairs():
    rng=random.Random(186)
    for _ in range(200):
        ys=tuple(rng.randrange(4) for _ in range(4));probe=tuple(x for x in range(4) if rng.randrange(2)) or (0,)
        p,bs,d,ad=fixture(ys,probe);q=run(p,bs,d,ad)
        eq_ok=all(ys[a]//2==ys[b]//2 for a,b in product(range(4),repeat=2) if a//2==b//2)
        probe_ok=all((a in probe)==(b in probe) for a,b in product(range(4),repeat=2) if a//2==b//2)
        assert bool(q.packet)==(eq_ok and probe_ok)
        if q.packet:
            t={x[0]:y for x,y in json.loads(q.packet)['rivals'][0]['equations'][0]['table']}
            assert all(t['L' if x<2 else 'H']==('L' if ys[x]<2 else 'H') for x in range(4))
