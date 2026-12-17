from dataclasses import dataclass,replace
import json
import pytest
import B151_HISTORICAL_CONTINUATION as m
import B153_HISTORICAL_QUESTION as n
from B149_HISTORICAL_SCIENCE import ScienceHold,Support
from B150_HISTORICAL_MEANING import Meaning,Correspondence
from test_B151_HISTORICAL_CONTINUATION import controlled,Plan,Answer


@dataclass(frozen=True)
class Offer:
    key: str
    cut: int
    features: tuple


def scenario(monkeypatch):
    q,ad,p,s,o,calls,propose,revision=controlled(monkeypatch)
    old=m.start(q,propose,admitted=ad)
    early,later=q.inquiry.targets
    third=replace(later,key='third',cut=1,feature=replace(later.feature,kind='gross-yield'))
    meaning=Meaning(third,'hours','Midpoint gross yield','independent qualified scale')
    link=Correspondence(early,third,'same independently qualified gross unit')
    offer=Offer('new',1,(third.feature,))
    cat_i=replace(q.inquiry,targets=(early,later,third),offers=(offer,))
    cat=replace(q,inquiry=cat_i,meanings=(*q.meanings,meaning),correspondences=(*q.correspondences,link))
    selected_i=replace(cat_i,targets=(early,third));selected=replace(cat,inquiry=selected_i,meanings=(q.meanings[0],meaning),correspondences=(link,))
    ad=(*ad,early.feature,later.feature,third.feature,third,meaning,link,offer,cat_i,cat,selected_i,selected)
    p2=Plan(selected_i)
    projected=Support(((0,'earlier'),(1,'third')),((1,'new'),),tuple(sorted(set(((v[0],w[1][1]),( (w[1][1],), ),w) for v,a,w in s.rows))),s.state,s.visits)
    base=m.read_owner
    def read(i,*,admitted,**kw):
        if i==selected_i:return p2,projected
        return base(i,admitted=admitted,**kw)
    monkeypatch.setattr(m,'read_owner',read)
    def question(raw):
        calls.append(json.loads(raw))
        return json.dumps(dict(question='Does midpoint yield exceed initial use?',significance='Reproduction versus original control',targets=['third','earlier'],offers=['new']))
    def theory(raw):
        calls.append(json.loads(raw));v=json.loads(propose(raw));v['concepts'][0]['expr'][1]=['target','third'];return json.dumps(v)
    return old,ad,cat,selected,calls,question,theory,revision


def test_nomination_opens_new_independently_received_question(monkeypatch):
    old,ad,cat,selected,calls,question,theory,_=scenario(monkeypatch)
    receipt=n.nominate((old,),cat,question,admitted=ad)
    assert len(calls)==2 and calls[-1]['prior']['record_id']==old.record_id
    root=n.open_question((old,),cat,receipt,selected,theory,admitted=ad)
    assert root.parent is None and root.qualified.inquiry.targets==selected.inquiry.targets
    assert json.loads(root.prompt)['investigation']['nomination']==receipt.identity
    assert n.verify_open((old,),cat,receipt,root,admitted=ad)==root
    assert n.verify_open((old,),cat,receipt,root,admitted=ad)==root


def test_nomination_cannot_admit_or_change_selected_question(monkeypatch):
    old,ad,cat,selected,calls,question,theory,_=scenario(monkeypatch)
    receipt=n.nominate((old,),cat,question,admitted=ad)
    for bad_ad in (tuple(x for x in ad if x!=selected),tuple(x for x in ad if x!=cat.inquiry.offers[0]),tuple(x for x in ad if x!=cat.meanings[-1])):
        with pytest.raises(ScienceHold):n.open_question((old,),cat,receipt,selected,theory,admitted=bad_ad)
    with pytest.raises(ScienceHold):n.open_question((old,),cat,receipt,cat,theory,admitted=ad)
    assert len(calls)==2


def test_unbound_or_promoted_nomination_refused(monkeypatch):
    old,ad,cat,selected,calls,question,theory,_=scenario(monkeypatch)
    for k,v in (('targets',['invented']),('offers',['new','new']),('authority','admitted'),('question','')):
        def bad(raw):
            b=json.loads(question(raw));b[k]=v;return json.dumps(b)
        with pytest.raises(ScienceHold):n.nominate((old,),cat,bad,admitted=ad)


def test_constrained_history_cannot_be_reset_or_offer_relabelled(monkeypatch):
    old,ad,cat,selected,calls,question,theory,revision=scenario(monkeypatch)
    # Exact controlled prior revision object: test the prospective catalogue
    # boundary independently of full C92 path replay.
    original=cat.inquiry.offers[0];r,extra=revision(old,(Answer(original,None),),'contracted',old.support.rows)
    prior=replace(old,revision=r)
    monkeypatch.setattr(n,'replay_chain',lambda history,**kw:prior)
    with pytest.raises(ScienceHold,match='trajectory'):n.nominate((prior,),cat,question,admitted=ad)
    alias=replace(original,key='alias');ci=replace(cat.inquiry,trajectories=r.after,offers=(alias,));c=replace(cat,inquiry=ci)
    with pytest.raises(ScienceHold,match='attempted'):n.nominate((prior,),c,question,admitted=(*ad,*extra,alias,ci,c))


def test_nomination_receipt_and_successor_motivation_bound(monkeypatch):
    old,ad,cat,selected,calls,question,theory,_=scenario(monkeypatch)
    receipt=n.nominate((old,),cat,question,admitted=ad)
    with pytest.raises(ScienceHold):n.open_question((old,),cat,replace(receipt,answer='{}'),selected,theory,admitted=ad)
    root=n.open_question((old,),cat,receipt,selected,theory,admitted=ad)
    # Self-consistent but foreign root record still lacks the exact nomination.
    plain=m.start(selected,theory,admitted=ad)
    with pytest.raises(ScienceHold,match='successor'):n.verify_open((old,),cat,receipt,plain,admitted=ad)
