from collections import Counter
from dataclasses import replace
import json,random
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical
from B186_MECHANISM_QUOTIENT import QuotientHold, Cell, _construct
from B188_WEIGHTED_QUOTIENT_SUPPORT import _account
from test_B186_MECHANISM_QUOTIENT import fixture


def make(outputs,probe,retire,labels,cut=2):
    p,bs,d,ad=fixture(outputs,probe,retire)
    parts=tuple(replace(part,cells=tuple(Cell(str(x),canonical('L' if x<cut else 'H'),'qualified uneven fiber') for x in range(4))) for part in d.partitions)
    d=replace(d,partitions=parts);ad=(*parts,*d.probes,*(c for part in parts for c in part.cells),d)
    # Adapt the second probe to the selected partition to keep it saturated.
    bs=tuple(replace(b,values_json=tuple(str(x) for x in range(cut,4))) if b.probe=='second' else b for b in bs)
    q=_construct(p,bs,'parent',d,ad)
    if q.packet is None:return q,None,None
    fine=[];census=[];retained={x.fine:x.coarse for x in d.probes if x.coarse is not None}
    for n in ('a','b'):
        counts=Counter();worlds=[]
        for x,y in enumerate(outputs):
            vec=(('first',x in probe),('second',y>=cut))
            if all(labels[k] not in ('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY') or v==(labels[k]=='SUPPORTED_ONLY') for k,v in vec):counts[vec]+=1
        fine.append(canonical(dict(name=n,worlds=4,compatible=sum(counts.values()),joint_predictions=tuple((v,k,()) for v,k in sorted(counts.items())))))
        for rep in (0,cut):
            vec=(('first',rep in probe),('second',outputs[rep]>=cut))
            worlds.append(((('coarse x',canonical('L' if rep==0 else 'H')),),tuple(sorted((retained[k],v) for k,v in vec if k in retained))))
        census.append((n,tuple(worlds)))
    return q,tuple(fine),tuple(census)


def test_uneven_fibers_do_not_become_uniform_probabilities():
    labels={'first':'UNRESOLVED','second':'UNRESOLVED'}
    q,f,c=make((0,1,2,3),(0,),False,labels,cut=1)
    r=_account(q,f,labels,c)
    assert all(x[1:6]==(2,4,2,4,4) for x in r)
    assert {cell[2] for cell in r[0][-1]}=={1,3}


def test_retired_actual_constraint_retains_support_gap():
    labels={'first':'SUPPORTED_ONLY','second':'UNRESOLVED'}
    q,f,c=make((0,1,2,3),(0,),True,labels)
    r=_account(q,f,labels,c)
    assert all(x[1:7]==(2,4,2,4,1,(('first','SUPPORTED_ONLY'),)) for x in r)
    assert sum(x[-1] for x in r[0][-1])==3
    for grade in ('CONFLICTED','UNRESOLVED'):
        labels={'first':grade,'second':'UNRESOLVED'};q,f,c=make((0,1,2,3),(0,),True,labels)
        assert all(x[4]==x[5] and not x[6] for x in _account(q,f,labels,c))


def test_reject_incomplete_duplicate_and_changed_fine_counts():
    labels={'first':'UNRESOLVED','second':'UNRESOLVED'};q,f,c=make((0,1,2,3),(0,1),False,labels)
    with pytest.raises(QuotientHold):_account(q,f,labels,((c[0][0],c[0][1][:1]),c[1]))
    with pytest.raises(QuotientHold):_account(q,f,labels,((c[0][0],(c[0][1][0],)*2),c[1]))
    with pytest.raises(QuotientHold):_account(q,f,labels,c,world_cap=3)
    wrong=json.loads(f[0]);wrong['worlds']=5
    with pytest.raises(QuotientHold):_account(q,(canonical(wrong),f[1]),labels,c)


def test_200_random_exact_weighted_support_against_fine_world_oracle():
    rng=random.Random(188);grades=('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY','CONFLICTED','UNRESOLVED')
    for _ in range(200):
        cut=rng.randrange(1,4);groups=(tuple(range(cut)),tuple(range(cut,4)))
        target=(rng.choice(groups),rng.choice(groups));outputs=tuple(rng.choice(target[x>=cut]) for x in range(4))
        retire=rng.choice((True,False));probe=tuple(x for x in range(4) if rng.randrange(2)) or (0,) if retire else rng.choice(groups)
        labels={k:rng.choice(grades) for k in ('first','second')};q,f,c=make(outputs,probe,retire,labels,cut)
        assert q.packet
        rows=_account(q,f,labels,c)
        retained=('second',) if retire else ('first','second')
        expected=sum(all(labels[k] not in grades[:2] or v==(labels[k]==grades[0]) for k,v in (('first',x in probe),('second',y>=cut)) if k in retained) for x,y in enumerate(outputs))
        assert all(x[4]==expected and x[5]==json.loads(f[0])['compatible'] for x in rows)
