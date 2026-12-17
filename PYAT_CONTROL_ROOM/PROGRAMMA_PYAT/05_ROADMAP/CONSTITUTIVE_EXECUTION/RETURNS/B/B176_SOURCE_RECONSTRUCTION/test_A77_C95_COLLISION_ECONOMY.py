"""Compare the whole exact C93 prepared result to the incumbent preimage."""
import ast, hashlib, os, random, time, statistics
from pathlib import Path
from dataclasses import replace
import pytest
import C93_SITUATED_OPPORTUNITIES as c
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from test_C93_SITUATED_OPPORTUNITIES import fixture


def baseline():
    data=Path(os.environ['A77_C95_BASELINE']).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()=='6f0421beff9046858a8e74e0a98b549e759295b3'
    node=next(n for n in ast.parse(data).body if isinstance(n,ast.FunctionDef) and n.name=='prepare')
    ns=dict(vars(c));exec(compile(ast.Module(body=[node],type_ignores=[]),'C93 exact preimage','exec'),ns)
    return ns['prepare']


def inventory(n=4,ticks=3,dense=False,cross=False):
    s,ad=fixture(True);worker=tuple(c.Access('w'+str(i),[True,False,None][i%3],'receipt','modeled access') for i in range(n))
    beneficiaries=tuple(c.Access('w'+str(i),True,'receipt','modeled access') for i in range(n)) if cross else (c.Access('dependent',True,'receipt','modeled access'),)
    windows=(replace(s.windows[0],exclusive=dense),*(replace(s.windows[1],tick=7+j,exclusive=dense) for j in range(ticks)))
    menus=(replace(s.menus[0],candidates=worker),*(replace(m,tick=w.tick,candidates=worker if m.role=='worker' else beneficiaries) for w in windows[1:] for m in s.menus[1:]))
    # Overlapping groups and repeated role membership exercise pair deduplication.
    collisions=(c.Collision('worker',(('labor','worker'),('assist','worker')),'modeled collision'),c.Collision('both',(('assist','worker'),('assist','beneficiary')),'modeled collision')) if cross else (c.Collision('worker',(('assist','worker'),),'modeled collision'),)
    t=replace(s,windows=windows,menus=menus,constraints=(),collisions=collisions)
    return t,(*ad,t,*windows,*menus,*worker,*beneficiaries,*collisions)


@pytest.mark.parametrize('dense,cross',[(False,False),(True,False),(False,True),(True,True)])
def test_complete_and_cutoff_exact(dense,cross):
    old=baseline();s,ad=inventory(dense=dense,cross=cross);p=old(s,admitted=ad)
    assert p==c.prepare(s,admitted=ad)
    for budget in (1,p.collision_checks-1,p.collision_checks,p.collision_checks+1):
        assert old(s,admitted=ad,collision_budget=budget)==c.prepare(s,admitted=ad,collision_budget=budget)
    for lim in (dict(node_budget=2),dict(opportunity_budget=2)):
        assert old(s,admitted=ad,**lim)==c.prepare(s,admitted=ad,**lim)
    for _,o in p.assignments:
        assert len(o.excludes)==len(set(o.excludes))
        assert all(o.key in next(x.excludes for _,x in p.assignments if x.key==key) for key in o.excludes)


def test_admission_and_exact_authority():
    s,ad=inventory();old=baseline();p=c.prepare(s,admitted=ad);assert p==old(s,admitted=ad)
    for x in (s.collisions[0],s.menus[0].candidates[0]):
        for fn in (old,c.prepare):
            with pytest.raises(DiscoveryHold):fn(s,admitted=tuple(v for v in ad if v!=x))
    full=(*ad,*c.dependencies(p));root=c.receive(p,admitted=full,warrant='derived independent carry')
    c.verify(root,admitted=(*full,root))


def test_sparse_800_assignment_scan_exact_and_measure():
    s,ad=inventory(40,19);old=baseline();results=[];p=old(s,admitted=ad)
    assert len(p.assignments)==800 and p.collision_checks==319600
    for fn in (old,c.prepare):
        times=[]
        for i in range(3):
            start=time.perf_counter();q=fn(s,admitted=ad);times.append(time.perf_counter()-start);assert q==p
        results.append(statistics.median(times))
    print('A77 C95 D62 800 assignments / 319600 charged pairs, median pre/post',results)
    assert all(not o.excludes for _,o in p.assignments)
