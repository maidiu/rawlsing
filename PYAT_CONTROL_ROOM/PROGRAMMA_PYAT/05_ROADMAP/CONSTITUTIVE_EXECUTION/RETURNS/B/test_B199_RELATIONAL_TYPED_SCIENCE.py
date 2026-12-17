"""Actual U01/U07/B162/B179/B193/B194/B197 joined scientific execution."""
from dataclasses import asdict,replace
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B155_OBSERVATION_SCIENCE import ScienceHold
from B156_OBSERVATION_CONTINUATION import Change
from B158_OBSERVATION_ACQUISITION import Cell,Outcome,Offer,Receipt
from B179_COMMON_STRUCTURAL_BRIDGE import Binding,Scope,assess,verify
from B193_TYPED_MECHANISM_ORIGINATION import nominate
from B194_TYPED_MECHANISM_CONTINUATION import start,advance,replay,propose_revision,revise
from B197_TYPED_MECHANISM_ACQUISITION import plan,receive
from test_B198_RELATIONAL_SCIENCE import fixture


def setup(empty=False):
    q,f,ad,bundle,rows=fixture()
    if empty:
        for b in rows:f=f.revoke(b.id)
    def model(n,table):
        return dict(name=n,account='generated relational mechanism',variables=[dict(name=k,meaning='hypothetical relational condition',domain=[False,True]) for k in ('x','y','z')],equations=[dict(target='z',parents=['x','y'],table=[[[x,y],table(x,y)] for x in (False,True) for y in (False,True)])])
    p=dict(reason='Dependence or independent organization',rivals=[model('composition',lambda x,y:x and y),model('independent',lambda x,y:False)])
    names=('composition','independent');bs=tuple(Binding(n,'p'+str(i),k,('true',),'independently qualified mapping') for n in names for i,k in enumerate(('x','y','z')))
    s=Scope(digest(p),digest(asdict(q)),bs,'qualified mechanism interpretation');ad=(*ad,*bs,s)
    body=dict(packet=p,interpretations=[dict(rival=b.rival,probe=b.probe,variable=b.variable,values=[True],explanation='provisional relation interpretation') for b in bs])
    calls=[]
    def callback(raw):calls.append(json.loads(raw));return canonical(body)
    offers=tuple(Offer('register '+a.name,(l,),(Outcome('yes',(Cell(l,'ASSERTED','true'),)),Outcome('no',(Cell(l,'DENIED','true'),)),Outcome('unavailable',None)),'independently qualified relational access') for a in q.inquiry.operands[:2] for l in a.lenses)
    ad=(*ad,*offers);c=nominate(q,f,callback,admitted=ad);r=start(c,f,s,admitted=ad)
    return r,f,ad,bundle,rows,offers,calls,body


def counts(r):return tuple(json.loads(x)['compatible'] for x in r.assessment.candidates)


def test_relational_mechanism_origin_and_conflict_revision():
    r,f,ad,bundle,rows,offers,calls,body=setup();assert counts(r)==(1,0)
    assert verify(r.assessment,f,admitted=ad)==r.assessment
    assert len(calls)==1 and calls[0]['observation']['closure']['derivations']
    den=bundle(0,'DENIED',tag='contrary');g=f.admit(den);ch=Change(r.snapshot,g.snapshot_digest,'ADMIT',None,den,'independent denial');new=(*ad,den,ch)
    s=advance((r,),((f,ad),),g,ch,admitted=new)
    assert counts(s)==(2,2) and len(calls)==1
    assert dict(s.assessment.labels)=={'p0':'CONFLICTED','p1':'SUPPORTED_ONLY','p2':'UNRESOLVED'}
    c=propose_revision((r,s),((f,ad),(g,new)),lambda raw:canonical({'decline':'Contested relation; retain rivals'}))
    t=revise((r,s),((f,ad),(g,new)),c,admitted=new);assert t.assessment==s.assessment
    assert replay((r,s,t),((f,ad),(g,new),(g,new)))==t
    with pytest.raises(ScienceHold):verify(r.assessment,f,admitted=tuple(x for x in ad if x!=r.inquiry.rules[0]))


def test_relational_joint_acquisition_reassesses_without_model():
    r,f,ad,bundle,rows,offers,calls,body=setup(True);assert counts(r)==(4,4)
    h=(r,);frames=((f,ad),);p=plan(h,frames,offers)
    assert p.minimal_discriminating==((offers[0].key,offers[1].key),)
    assert p.candidates[0][1][0]==1 and p.candidates[0][1][1]==0
    attempted=()
    for i in range(2):
        o=offers[i];b=bundle(i,tag='actual received');g=f.admit(b);ch=Change(r.snapshot,g.snapshot_digest,'ADMIT',None,b,'independent acquisition')
        rc=Receipt(p.identity,r.identity,o,o.outcomes[0],r.snapshot,g.snapshot_digest,b.id,'independent receipt');new=(*ad,b,ch,rc)
        got=receive(h,frames,p,rc,g,ch,admitted=new);r=got.record;attempted=got.attempted
        h=(*h,r);frames=(*frames,(g,new));f,ad=g,new
        p=plan(h,frames,offers,attempted=attempted)
        assert counts(r)==((2,2) if i==0 else (1,0))
    assert len(calls)==1 and not p.candidates and replay(h,frames)==r


def test_relational_prediction_changes_are_scoped_and_budgeted():
    r,f,ad,bundle,rows,offers,calls,body=setup(True)
    with pytest.raises(ScienceHold,match='work budget'):plan((r,),((f,ad),),offers,work_cap=1)
    q=r.inquiry;wrong=replace(q,at='1901');s=replace(r.assessment.scope,inquiry_pin=digest(asdict(wrong)))
    with pytest.raises(ScienceHold,match='cross-cut'):assess(wrong,f,body['packet'],s,admitted=(*ad,wrong,s))
