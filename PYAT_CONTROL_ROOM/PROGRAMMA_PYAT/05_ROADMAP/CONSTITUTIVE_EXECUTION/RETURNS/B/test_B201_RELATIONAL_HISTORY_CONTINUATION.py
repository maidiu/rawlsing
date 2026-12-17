"""Actual compressed/epoch history, continuation and acquisition on dated graphs."""
from dataclasses import replace
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import Bundle,observe,canonical
from B155_OBSERVATION_SCIENCE import ScienceHold
from B156_OBSERVATION_CONTINUATION import Change
from B158_OBSERVATION_ACQUISITION import Cell,Outcome,Offer,Receipt
from B169_TEMPORAL_MECHANISMS import abduct as exhaustive
from B170_TEMPORAL_QUOTIENT import abduct as compressed
from B171_TEMPORAL_CONTINUATION import start,advance,revise,replay
from B172_TEMPORAL_ACQUISITION import plan,receive
from B173_EPOCH_MECHANISMS import Epoch,EpochInquiry
from test_B200_RELATIONAL_TIMELINE import fixture


def packet(q):
    def model(n,change):
        return dict(name=n,account='generated historical rival',parameters=[],drivers=[],states=[dict(name=k,meaning='hypothetical relation condition',domain=[False,True],initial=[True]) for k in ('x','y','z')],updates={k:(['const',False] if change and k!='y' else ['state',k]) for k in ('x','y','z')},outputs={b.name:['state',('x','y','z')[int(b.local[-1])]] for b in q.bindings})
    return dict(reason='Relational change versus reproduction',rivals=[model('change',True),model('persist',False)])


def counts(r):return tuple(json.loads(x)['compatible'] for x in r.assessment.candidates)


def test_actual_compressed_history_and_source_reopening():
    q,f,ad,late=fixture();p=packet(q)
    assert compressed(q,f,p,admitted=ad).candidates==exhaustive(q,f,p,admitted=ad).candidates
    calls=[]
    def model(raw):calls.append(json.loads(raw));return canonical(p)
    r=start(q,f,model,admitted=ad);assert counts(r)==(1,0) and len(calls)==1
    h=(r,);frames=((f,ad),)
    for row in (late[0],late[2]):
        g=f.revoke(row.id);ch=Change(f.snapshot_digest,g.snapshot_digest,'REVOKE',row.id,None,'independent correction');ad=(*ad,ch)
        r=advance(h,frames,g,ch,admitted=ad);h=(*h,r);frames=(*frames,(g,ad));f=g
    assert counts(r)==(1,1) and len(calls)==1 and replay(h,frames)==r
    assert calls[0]['observations']['slices'][0][0]=='early'
    s=revise(h,frames,lambda _:canonical({'decline':'Retain alternatives'}));assert s.assessment==r.assessment


def test_actual_epoch_changed_state_domains_and_graph_probe_binding():
    t,f,ad,late=fixture();epochs=(Epoch('before',('early',),'qualified era'),Epoch('after',('late',),'qualified era'));q=EpochInquiry(t,epochs,'qualified era boundary');ad=(*ad,*epochs,q)
    p=packet(t);before=[];after=[];bridges=[]
    for r in p['rivals']:
        n=r['name'];before.append(dict(r,outputs={k:v for k,v in r['outputs'].items() if k.startswith('early')}))
        names=('u','v','w');after.append(dict(r,states=[dict(name=k,meaning='new organization',domain=[False,True],initial=[False,True]) for k in names],updates={k:['state',k] for k in names},outputs={'late p'+str(i):['state',k] for i,k in enumerate(names)}))
        bridges.append(dict(name=n,account='explicit reconstitution',drivers=[],parameters={},states={k:(['const',False] if n=='change' and k!='v' else ['state',old]) for k,old in zip(names,('x','y','z'))}))
    model=dict(reason='Changing organization',epochs=[dict(key='before',rivals=before),dict(key='after',rivals=after)],bridges=[{'from':'before','to':'after','rivals':bridges}])
    r=start(q,f,lambda _:canonical(model),admitted=ad);assert counts(r)==(1,0)
    assert replay((r,),((f,ad),))==r
    witness=json.loads(r.assessment.candidates[0])['joint_predictions'][0][2]
    assert set(dict(witness[0][2]))=={'x','y','z'} and set(dict(witness[1][2]))=={'u','v','w'}


def test_actual_dated_relational_acquisition_routes_by_cut_and_replays():
    q,f,ad,late=fixture();f=f.revoke(late[0].id).revoke(late[2].id)
    l=q.slices[1].inquiry.inquiry.operands[0].lenses[0];early=q.slices[0].inquiry.inquiry.operands[0].lenses[0]
    offers=tuple(Offer(key,(lens,),(Outcome('yes',(Cell(lens,'ASSERTED','true'),)),Outcome('no',(Cell(lens,'DENIED','true'),)),Outcome('unavailable',None)),'qualified archive access') for key,lens in (('early',early),('late',l)))
    ad=(*ad,*offers);calls=[]
    def model(raw):calls.append(raw);return canonical(packet(q))
    r=start(q,f,model,admitted=ad);assert counts(r)==(1,1)
    h=(r,);frames=((f,ad),);p=plan(h,frames,offers)
    assert p.minimal_discriminating==(('late',),)
    scenario=next(e for names,_,rows in p.candidates if names==('late',) for e in rows if e[0]==('yes',))
    assert dict(scenario[1])['early p2']=='SUPPORTED_ONLY' and dict(scenario[1])['late p2']=='SUPPORTED_ONLY' and scenario[2]==(('change',0),('persist',1))
    with pytest.raises(ScienceHold,match='relational acquisition work'):plan(h,frames,offers,check_cap=100)
    b=Bundle('actual generated reply',l.source,(observe(l.predicate,l.subject,True,l.source,'new reply',at=l.at,mode=l.mode),));g=f.admit(b);ch=Change(r.snapshot,g.snapshot_digest,'ADMIT',None,b,'independent answer');rc=Receipt(p.identity,r.identity,offers[1],offers[1].outcomes[0],r.snapshot,g.snapshot_digest,b.id,'independent receipt');new=(*ad,b,ch,rc)
    got=receive(h,frames,p,rc,g,ch,admitted=new);s=got.record
    assert counts(s)==(0,1) and len(calls)==1 and replay((r,s),((f,ad),(g,new)))==s
    later=plan((r,s),((f,ad),(g,new)),offers,attempted=got.attempted)
    assert all('late' not in x[0] for x in later.candidates)
