"""Actual U01/U07 dated graph integration with temporal and trajectory owners."""
from dataclasses import asdict,replace
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import Bundle,EvidenceFabric,observe,canonical,digest
from B155_OBSERVATION_SCIENCE import ScienceHold
from B169_TEMPORAL_MECHANISMS import Cut,abduct,verify,_scope
from B179_COMMON_STRUCTURAL_BRIDGE import Binding as ModelBinding,Scope
from B182_COMMON_TRAJECTORY_BRIDGE import Persistence,TrajectoryScope,assess as trajectory,verify as replay
from B200_RELATIONAL_TIMELINE import Slice,Binding,Timeline
from test_B198_RELATIONAL_SCIENCE import fixture as graph_fixture


def fixture():
    a,f,ad,_,rows=graph_fixture()
    operands=tuple(replace(o,lenses=tuple(replace(l,at='1901') for l in o.lenses)) for o in a.inquiry.operands)
    inquiry=replace(a.inquiry,operands=operands);b=replace(a,inquiry=inquiry,at='1901')
    def bundle(i,status):
        l=operands[i].lenses[0];return Bundle('generated dated record',l.source,(observe(l.predicate,l.subject,True,l.source,'late '+str(i),at=l.at,mode=l.mode,status=status),))
    late=(bundle(0,'DENIED'),bundle(1,'ASSERTED'),bundle(2,'DENIED'))
    for row in late:f=f.admit(row)
    cuts=(Cut('early','1900','qualified order'),Cut('late','1901','qualified order'))
    slices=tuple(Slice(c.key,q,'independent dated graph') for c,q in zip(cuts,(a,b)))
    bindings=tuple(Binding(c.key+' '+p.name,c.key,p.name,'qualified dated proposition') for c,q in zip(cuts,(a,b)) for p in q.probes)
    q=Timeline(cuts,slices,bindings,'independently ordered relational history')
    ad=(*ad,*operands,*(l for o in operands for l in o.lenses),inquiry,b,*late,*cuts,*slices,*bindings,q)
    return q,f,ad,late


def test_actual_dated_graph_scope_no_cross_date_composition():
    q,f,ad,late=fixture();obs,by=_scope(q,f,ad)
    assert dict(obs['concepts'])=={'early p0':'SUPPORTED_ONLY','early p1':'SUPPORTED_ONLY','early p2':'SUPPORTED_ONLY','late p0':'COUNTERSUPPORTED_ONLY','late p1':'SUPPORTED_ONLY','late p2':'COUNTERSUPPORTED_ONLY'}
    assert by=={b.name:i for i,c in enumerate(q.cuts) for b in q.bindings if b.cut==c.key}
    g=f.revoke(late[0].id).revoke(late[2].id);new,_=_scope(q,g,ad)
    assert dict(new['concepts'])['late p0']==dict(new['concepts'])['late p2']=='UNRESOLVED'
    assert dict(new['concepts'])['early p2']=='SUPPORTED_ONLY'
    for item in (q,q.cuts[0],q.slices[0],q.bindings[0],q.slices[0].inquiry):
        with pytest.raises(ScienceHold):_scope(q,f,tuple(x for x in ad if x!=item))
    bad=replace(q.slices[0],inquiry=q.slices[1].inquiry);wrong=replace(q,slices=(bad,q.slices[1]))
    with pytest.raises(ScienceHold,match='cross-date'):_scope(wrong,f,(*ad,bad,wrong))


def test_actual_lagged_mechanisms_on_relational_history():
    q,f,ad,late=fixture()
    def model(n,change):
        return dict(name=n,account='generated temporal conjecture',parameters=[],drivers=[],states=[dict(name=k,meaning='hypothetical relation condition',domain=[False,True],initial=[True]) for k in ('x','y','z')],updates={k:(['const',False] if change and k!='y' else ['state',k]) for k in ('x','y','z')},outputs={b.name:['state',('x','y','z')[int(b.local[-1])]] for b in q.bindings})
    p=dict(reason='Relational change versus reproduction',rivals=[model('change',True),model('persist',False)])
    r=abduct(q,f,p,admitted=ad);assert [json.loads(x)['compatible'] for x in r.candidates]==[1,0]
    assert verify(r,f,admitted=ad)==r
    g=f.revoke(late[0].id).revoke(late[2].id);s=abduct(q,g,p,admitted=ad)
    assert [json.loads(x)['compatible'] for x in s.candidates]==[1,1]
    with pytest.raises(ScienceHold):verify(r,g,admitted=ad)


def test_actual_persistent_background_relational_trajectory():
    q,f,ad,late=fixture();names=('persistent','varying')
    p=dict(reason='Persistent versus varying relation conditions',rivals=[dict(name=n,account='generated rival',variables=[dict(name=k,meaning='hypothetical relation condition',domain=[False,True]) for k in ('x','y','z')],equations=[]) for n in names])
    pin=digest(asdict(q));bs=tuple(ModelBinding(n,b.name,('x','y','z')[int(b.local[-1])],('true',),'qualified dated mapping') for n in names for b in q.bindings)
    s=Scope(digest(p),pin,bs,'qualified structural trajectory');ps=(Persistence('persistent',('x','y','z'),'qualified persistence'),Persistence('varying',(),'qualified variation'))
    ts=TrajectoryScope(pin,s,ps,'qualified historical scope');ad=(*ad,*bs,s,*ps,ts)
    r=trajectory(q,f,p,ts,admitted=ad);assert [json.loads(x)['compatible'] for x in r.candidates]==[0,1]
    assert replay(r,f,admitted=ad)==r
    g=f.revoke(late[0].id).revoke(late[2].id);s=trajectory(q,g,p,ts,admitted=ad)
    assert [json.loads(x)['compatible'] for x in s.candidates]==[1,4]
