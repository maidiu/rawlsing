"""Generated but actual U01/B155/B162/B179/A120/B186–188 integration court."""
from dataclasses import asdict, replace
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import Entity, Source, Bundle, EvidenceFabric, observe, canonical, digest
from B155_OBSERVATION_SCIENCE import Lens, Operand, Inquiry, ScienceHold
from B162_STRUCTURAL_ABDUCTION import Probe, StructuralInquiry
from B179_COMMON_STRUCTURAL_BRIDGE import Binding, Scope, BridgeHold, assess
from B186_MECHANISM_QUOTIENT import Cell, Partition, ProbeMap, Design, QuotientHold, propose, compare
from B187_ABSTRACTION_REFINEMENT import propose as refine, verify as verify_refinement
from B188_WEIGHTED_QUOTIENT_SUPPORT import audit, verify


def evidence(name, readings, expressions):
    src=Source('generated archival record','1','archive://'+name,'fixture','generated custodian')
    entity=Entity('material institution',name)
    keys=tuple(sorted(expressions)); lenses=tuple(Lens(src,entity,k,(),'1900','','DOCUMENTED','qualified coordinate') for k in keys)
    operands=tuple(Operand(k,'recorded '+k,(l,),True,'qualified functional reading') for k,l in zip(keys,lenses))
    q=Inquiry('Independent material inquiry '+name,operands,'qualified generated question')
    probes=tuple(Probe('probe '+k,'recorded proposition',canonical(expressions[k]),'qualified probe') for k in keys)
    s=StructuralInquiry(q,probes,'qualified structural inquiry')
    b=Bundle('generated archive',src,tuple(observe(k,entity,v,src,k,at='1900',mode='DOCUMENTED') for k,v in readings.items()))
    return s,EvidenceFabric.empty().admit(b),(src,*lenses,*operands,q,*probes,s,b)


def fixture(retire=True):
    expr=['eq','x',0] if retire else ['or',['eq','x',0],['eq','x',1]]
    q,f,ad=evidence('source',{'x':0},{'x':expr,'y':['or',['eq','y',2],['eq','y',3]]})
    def model(n,ys):
        return dict(name=n,account='generated rival',variables=[dict(name=k,meaning='material state',domain=[0,1,2,3]) for k in ('x','y')],equations=[dict(target='y',parents=['x'],table=[[[x],y] for x,y in enumerate(ys)])])
    p=dict(reason='competing mechanisms',rivals=[model('same',(0,1,2,3)),model('reverse',(3,2,1,0))])
    bs=tuple(Binding(n,'probe '+k,k,values,'qualified model mapping') for n in ('same','reverse') for k,values in [('x',('0',) if retire else ('0','1')),('y',('2','3'))])
    s=Scope(digest(p),digest(asdict(q)),bs,'qualified scope');ad=(*ad,*bs,s)
    a=assess(q,f,p,s,admitted=ad)
    parts=tuple(Partition(n,k,'coarse '+k,'coarse material distinction',tuple(Cell(str(x),canonical('L' if x<2 else 'H'),'qualified grouping') for x in range(4)),'qualified partition') for n in ('same','reverse') for k in ('x','y'))
    pm=(ProbeMap('probe x',None if retire else 'probe x','explicit disposition'),ProbeMap('probe y','probe y','retained distinction'))
    d=Design(a.identity,parts,pm,'qualified abstraction design');extra=(*parts,*pm,*(c for part in parts for c in part.cells),d)
    prop=propose(a,f,d,source_admitted=ad,admitted=extra)
    expressions={'y':['eq','y','H']}
    if not retire:expressions['x']=['eq','x','L']
    t,g,ga=evidence('target',{'y':'H'},expressions)
    tb=tuple(Binding(n,k,v,vals,'qualified independent receiving mapping') for n,k,v,vals in prop.bindings)
    ts=Scope(digest(json.loads(prop.packet)),digest(asdict(t)),tb,'independently qualified receiving scope');ga=(*ga,*extra,*tb,ts)
    return a,f,ad,d,prop,t,g,ga,ts


def test_actual_retired_constraint_and_separate_receiving_evidence():
    a,f,ad,d,p,t,g,ga,ts=fixture()
    assert dict(a.labels)=={'probe x':'SUPPORTED_ONLY','probe y':'UNRESOLVED'}
    assert [json.loads(x)['compatible'] for x in a.candidates]==[1,1]
    r=audit(p,a,f,t,g,ts,source_admitted=ad,admitted=ga)
    assert r.target.snapshot==g.snapshot_digest!=a.snapshot
    assert dict(r.target.labels)=={'probe y':'SUPPORTED_ONLY'}
    assert [json.loads(x)['compatible'] for x in r.target.candidates]==[1,1]
    assert all(x[1:7]==(2,4,2,4,1,(('probe x','SUPPORTED_ONLY'),)) for x in r.rows)
    assert verify(r,p,a,f,g,source_admitted=ad,admitted=ga)==r
    assert len(f.history)==len(g.history)==1
    with pytest.raises((ScienceHold,BridgeHold,QuotientHold)):audit(p,a,f,t,g,ts,source_admitted=ad[:-1],admitted=ga)
    with pytest.raises((ScienceHold,BridgeHold,QuotientHold)):audit(p,a,f,t,g,ts,source_admitted=ad,admitted=ga[:-1])


def test_actual_exact_retained_support_and_independent_reassessment():
    a,f,ad,d,p,t,g,ga,ts=fixture(False)
    assert [json.loads(x)['compatible'] for x in a.candidates]==[2,2]
    r=audit(p,a,f,t,g,ts,source_admitted=ad,admitted=ga)
    assert all(x[1:7]==(2,4,1,2,2,()) for x in r.rows)
    assert all(cell[-1]==0 for row in r.rows for cell in row[-1])
    assert verify(r,p,a,f,g,source_admitted=ad,admitted=ga)==r
    with pytest.raises((ScienceHold,BridgeHold,QuotientHold)):verify(r,p,a,f,g.revoke(g.history[0].id),source_admitted=ad,admitted=ga)


def test_actual_failed_abstraction_and_stable_refinement():
    a,f,ad,d,p,t,g,ga,ts=fixture()
    # Restore the fine exclusive x probe: its 0/1 fiber is no longer saturated.
    pm=replace(d.probes[0],coarse='probe x');bad=replace(d,probes=(pm,d.probes[1]));extra=(*ga,pm,bad)
    q=propose(a,f,bad,source_admitted=ad,admitted=extra)
    assert not q.packet and {x[0] for x in q.obstructions}=={'PROBE_NOT_SATURATED'}
    r=refine(a,f,bad,source_admitted=ad,admitted=extra)
    assert {row[1] for round in r.rounds for row in round}=={'x'}
    assert verify_refinement(r,a,f,bad,source_admitted=ad,admitted=extra)==r
    with pytest.raises(QuotientHold):compare(q,a,f,t,g,ts,source_admitted=ad,admitted=extra)
    by={(n,v):rows for n,v,rows in r.partitions}
    parts=tuple(replace(part,cells=tuple(Cell(a,canonical(list(group)),'independent generated refined meaning') for _,groups in by[part.rival,part.variable] for group in groups for a in group)) for part in bad.partitions)
    good=replace(bad,partitions=parts);extra=(*extra,*parts,*(c for part in parts for c in part.cells),good)
    assert propose(a,f,good,source_admitted=ad,admitted=extra).packet
