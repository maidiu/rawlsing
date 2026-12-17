from dataclasses import replace
from types import SimpleNamespace
import json
import pytest
import B154_HISTORICAL_PORTFOLIO as p
from B149_HISTORICAL_SCIENCE import ScienceHold
from test_B153_HISTORICAL_QUESTION import scenario
from test_B151_HISTORICAL_CONTINUATION import controlled,Answer


def test_portfolio_origin_question_and_theoretical_continuation(monkeypatch):
    old,ad,cat,selected,calls,question,theory,_=scenario(monkeypatch)
    first=p.retain((old,),admitted=ad)
    n=p.nominate_next(first,cat,question,admitted=ad)
    expanded=p.open_next(first,cat,n,selected,theory,admitted=ad)
    assert len(first.episodes)==1 and len(expanded.episodes)==2
    assert expanded.episodes[0]==first.episodes[0]
    active,attempts=p.replay_portfolio(expanded,admitted=ad)
    assert not attempts and active==expanded.episodes[1].history[0]
    third=p.revise_current(expanded,theory,admitted=ad)
    assert third.episodes[1].history[-1].parent==active.record_id
    assert third.episodes[0]==expanded.episodes[0]
    assert p.replay_portfolio(third,admitted=ad)[0]==third.episodes[1].history[-1]
    for bad in (p.Portfolio((p.Episode((active,)),)),p.Portfolio((expanded.episodes[0],p.Episode((active,))))):
        with pytest.raises(ScienceHold):p.replay_portfolio(bad,admitted=ad)


def test_active_receipt_through_portfolio_without_model_call(monkeypatch):
    q,ad,plan,s,o,calls,propose,revision=controlled(monkeypatch)
    first=p.begin(q,propose,admitted=ad);a=first.episodes[0].history[0]
    r,extra=revision(a,(Answer(q.inquiry.offers[0],(1,)),),'contracted',[x for x in s.rows if x[0][0]==1])
    revised=p.advance_current(first,r,admitted=(*ad,*extra))
    b,attempts=p.replay_portfolio(revised,admitted=(*ad,*extra))
    assert b.answer==a.answer and len(calls)==1 and attempts==(q.inquiry.offers[0],)
    with pytest.raises(ScienceHold):p.replay_portfolio(revised,admitted=ad)


def test_prior_nomination_and_qualification_cannot_be_discarded(monkeypatch):
    old,ad,cat,selected,calls,question,theory,_=scenario(monkeypatch)
    first=p.retain((old,),admitted=ad);n=p.nominate_next(first,cat,question,admitted=ad)
    full=p.open_next(first,cat,n,selected,theory,admitted=ad)
    e=full.episodes[1]
    for changed in (replace(e,nomination=replace(n,answer='{}')),replace(e,catalogue=None)):
        with pytest.raises(ScienceHold):p.replay_portfolio(p.Portfolio((full.episodes[0],changed)),admitted=ad)
    with pytest.raises(ScienceHold):p.replay_portfolio(full,admitted=tuple(x for x in ad if x!=cat))


def test_earlier_attempt_cannot_return_after_intervening_question(monkeypatch):
    # Controlled already-replayed episode boundary, including the original
    # attempted feature and a distinct intervening question with no attempts.
    old,ad,cat,selected,calls,question,theory,_=scenario(monkeypatch)
    offer=cat.inquiry.offers[0]
    alias=replace(offer,key='renamed',features=tuple(replace(f,warrant='other text') for f in offer.features))
    first=SimpleNamespace(record_id='first',prompt='{}',revision=SimpleNamespace(prepared=SimpleNamespace(batch=SimpleNamespace(answers=(Answer(offer,None),)))))
    middle=SimpleNamespace(record_id='middle',prompt='{}',revision=None)
    clean=replace(cat,inquiry=replace(cat.inquiry,offers=()))
    former=p.Portfolio((p.Episode((first,)),p.Episode((middle,),clean,'verified transition')))
    monkeypatch.setattr(p,'replay_chain',lambda history,**kw:history[-1])
    monkeypatch.setattr(p,'verify_open',lambda *a,**kw:None)
    assert p.replay_portfolio(former,admitted=ad)==(middle,(offer,))
    bad=replace(cat,inquiry=replace(cat.inquiry,offers=(alias,)))
    with pytest.raises(ScienceHold,match='previously attempted'):p.nominate_next(former,bad,question,admitted=ad)
    with pytest.raises(ScienceHold,match='previously attempted'):p.open_next(former,bad,None,selected,theory,admitted=ad)
    last=SimpleNamespace(record_id='last',prompt='{}',revision=None)
    with pytest.raises(ScienceHold,match='previously attempted'):p.replay_portfolio(p.Portfolio((*former.episodes,p.Episode((last,),bad,'transition'))),admitted=ad)


def test_portfolio_duplicate_records_and_pre_callback_cap(monkeypatch):
    old,ad,cat,selected,calls,question,theory,_=scenario(monkeypatch)
    monkeypatch.setattr(p,'replay_chain',lambda h,**kw:h[-1])
    monkeypatch.setattr(p,'verify_open',lambda *a,**kw:None)
    with pytest.raises(ScienceHold,match='reused'):p.replay_portfolio(p.Portfolio((p.Episode((old,)),p.Episode((old,),cat,'transition'))),admitted=ad)
    full=p.Portfolio(tuple(p.Episode((replace(old,record_id=str(i)),),None if i==0 else cat,None if i==0 else 'transition') for i in range(64)))
    with pytest.raises(ScienceHold,match='cap'):p.nominate_next(full,cat,question,admitted=ad)
    assert len(calls)==1
