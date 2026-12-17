"""Controlled owner boundary court; actual C91/C92 court separate."""
from dataclasses import dataclass,replace,asdict,is_dataclass
from hashlib import sha256
from types import SimpleNamespace,ModuleType
import json,sys
import pytest
import B151_HISTORICAL_CONTINUATION as m
from B149_HISTORICAL_SCIENCE import ScienceHold,project
from B150_HISTORICAL_MEANING import QualifiedInquiry
from test_B149_HISTORICAL_SCIENCE import fixture,packet
from test_B150_HISTORICAL_MEANING import root

@dataclass(frozen=True)
class Offer:
    cut: int
    key: str

@dataclass(frozen=True)
class Inquiry:
    targets: tuple
    offers: tuple
    trajectories: str='initial'

@dataclass(frozen=True)
class Plan:
    inquiry: Inquiry

@dataclass(frozen=True)
class Answer:
    offer: Offer
    values: tuple | None

@dataclass(frozen=True)
class Batch:
    original: Plan
    answers: tuple

@dataclass(frozen=True)
class Prepared:
    batch: Batch
    prior: object | None

@dataclass(frozen=True)
class Revision:
    prepared: Prepared
    before: str
    after: str


def controlled(monkeypatch):
    q,ad=root();g,t,o,read=fixture();offers=tuple(Offer(*x) for x in o)
    i=Inquiry(q.inquiry.targets,offers);q=replace(q,inquiry=i);ad=(*ad,i,*offers,q)
    p=Plan(i);s=project((g,),t,o,read);ad=(*ad,p)
    owner={'support':s,'reads':0,'revision':{}}
    def read_owner(i,*,admitted,**kw):
        owner['reads']+=1
        if i not in admitted:raise ScienceHold('revoked owner')
        return p,owner['support']
    def project_owner(i,t,*,offers,**kw):
        base=owner['revision'][t];ix=tuple(base.offers.index((o.cut,o.key)) for o in offers)
        return replace(base,offers=tuple((o.cut,o.key) for o in offers),rows=tuple((v,tuple(a[k] for k in ix),w) for v,a,w in base.rows))
    monkeypatch.setattr(m,'read_owner',read_owner);monkeypatch.setattr(m,'_project_owner',project_owner)
    # Controlled C92 replay boundary; actual implementation not replaced in production.
    c=ModuleType('C92_JOINT_HISTORY_REVISION');c.Revision=Revision
    c.dependencies=lambda r:(r,r.after,r.prepared,r.prepared.batch,*r.prepared.batch.answers)
    def receive(x,*,admitted,**kw):
        return next(r for r in admitted if type(r) is Revision and r.prepared==x)
    c.receive=receive;monkeypatch.setitem(sys.modules,c.__name__,c)
    # Local wire test doubles, not full incumbent B125/B133 import execution.
    b=ModuleType('B125_SEMANTIC_ORIGINATION');b.decode_proposal=json.loads
    b.digest=lambda x:sha256(json.dumps(x,sort_keys=True,default=lambda v:asdict(v) if is_dataclass(v) else str(v)).encode()).hexdigest()
    monkeypatch.setitem(sys.modules,b.__name__,b)
    b=ModuleType('B133_SEMANTIC_MODEL_PROPOSER');b.receipt_for=lambda p,x,y:dict(status='CALLBACK_RESPONSE_UNATTRIBUTED',packet_sha256=m._hash(x),response_sha256=m._hash(y),empirical_authority=False,world_write=False)
    monkeypatch.setitem(sys.modules,b.__name__,b)
    calls=[]
    def propose(raw):calls.append(json.loads(raw));return json.dumps(packet())
    def revision(old,answers,name,rows):
        b=Batch(p,tuple(answers));prep=Prepared(b,old.revision);r=Revision(prep,'initial',name)
        owner['revision'][name]=replace(s,rows=tuple(rows),state='COMPLETE_BOUNDED_SUPPORT' if rows else 'ALL_MODELED_HISTORIES_DEFEATED')
        return r,(r,name,prep,b,*answers)
    return q,ad,p,s,owner,calls,propose,revision


def test_source_receipt_revises_rivals_without_model_call(monkeypatch):
    q,ad,p,s,o,calls,propose,revision=controlled(monkeypatch)
    a=m.start(q,propose,admitted=ad);assert len(calls)==1
    assert json.loads(a.assessment)['truth_vectors']==[[False,True],[True,False]]
    answers=(Answer(q.inquiry.offers[0],(1,)),Answer(q.inquiry.offers[1],None))
    r,added=revision(a,answers,'contracted',[x for x in s.rows if x[0][0]==1]);ad=(*ad,*added)
    b=m.advance(a,r,admitted=ad)
    assert b.parent==a.record_id and b.answer==a.answer and len(calls)==1
    assert json.loads(b.assessment)['truth_vectors']==[[False,True]]
    assert {k for _,k in b.support.offers}=={'late','transition'}
    assert m.replay_chain((a,b),admitted=ad)==b
    c=m.revise_conjectures(b,propose,admitted=ad)
    assert len(calls)==2 and calls[-1]['prior']['record_id']==b.record_id
    assert m.replay_chain((a,b,c),admitted=ad)==c
    with pytest.raises(ScienceHold):m.replay_chain((a,c),admitted=ad)


def test_revoked_or_forged_receipts_are_not_reopened(monkeypatch):
    q,ad,p,s,o,calls,propose,revision=controlled(monkeypatch)
    a=m.start(q,propose,admitted=ad)
    with pytest.raises(ScienceHold):m.replay(replace(a,assessment='{}'),admitted=ad)
    with pytest.raises(ScienceHold):m.replay(a,admitted=tuple(x for x in ad if x!=q.meanings[0]))
    r,added=revision(a,(Answer(q.inquiry.offers[0],(0,)),),'contracted',[x for x in s.rows if x[0][0]==0]);ad=(*ad,*added)
    b=m.advance(a,r,admitted=ad)
    with pytest.raises(ScienceHold):m.advance(b,r,admitted=ad)
    with pytest.raises(ScienceHold):m.replay(b,admitted=tuple(x for x in ad if x!=r))


def test_changed_owner_during_model_callback_refused(monkeypatch):
    q,ad,p,s,o,calls,propose,revision=controlled(monkeypatch)
    def mutator(raw):o['support']=replace(s,rows=s.rows[:-1]);return propose(raw)
    with pytest.raises(ScienceHold,match='changed during'):m.start(q,mutator,admitted=ad)


def test_all_modeled_histories_defeated_is_not_vacuous_truth(monkeypatch):
    q,ad,p,s,o,calls,propose,revision=controlled(monkeypatch)
    a=m.start(q,propose,admitted=ad)
    r,added=revision(a,(Answer(q.inquiry.offers[0],(9,)),),'defeated',());ad=(*ad,*added)
    b=m.advance(a,r,admitted=ad)
    assert json.loads(b.assessment)['state']=='ALL_MODELED_HISTORIES_DEFEATED'
    assert not json.loads(b.assessment)['rivals']
    with pytest.raises(ScienceHold):m.revise_conjectures(b,propose,admitted=ad)


def test_expanded_joint_support_on_admitted_receipt_refused(monkeypatch):
    q,ad,p,s,o,calls,propose,revision=controlled(monkeypatch)
    a=m.start(q,propose,admitted=ad)
    r,added=revision(a,(),'bad',(*s.rows,((1,0),s.rows[0][1],s.rows[0][2])));ad=(*ad,*added)
    with pytest.raises(ScienceHold,match='expanded'):m.advance(a,r,admitted=ad)
