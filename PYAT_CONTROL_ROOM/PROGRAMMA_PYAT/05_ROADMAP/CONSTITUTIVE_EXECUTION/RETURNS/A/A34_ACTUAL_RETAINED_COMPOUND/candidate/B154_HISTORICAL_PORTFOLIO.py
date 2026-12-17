"""Continuing historical scientific questions with conserved inquiry experience.

A portfolio is a sequence of independently received C91 scopes and their
B151 scientific histories. No new source owner, archive right, model authority
or historical selection is introduced. Old attempted archive signatures are
conserved across question changes, not just within each C92 batch.
"""
from dataclasses import dataclass,replace
import json
from B149_HISTORICAL_SCIENCE import ScienceHold
from B151_HISTORICAL_CONTINUATION import replay_chain,advance,revise_conjectures,start
from B153_HISTORICAL_QUESTION import nominate,open_question,verify_open,_signature


@dataclass(frozen=True)
class Episode:
    history: tuple
    catalogue: object | None = None
    nomination: object | None = None


@dataclass(frozen=True)
class Portfolio:
    episodes: tuple


def _attempts(record):
    return () if record.revision is None else tuple(a.offer for a in record.revision.prepared.batch.answers)


def _fresh(catalogue,attempts):
    if any(o.key==a.key or _signature(o)==_signature(a)
           for o in catalogue.inquiry.offers for a in attempts):
        raise ScienceHold('portfolio previously attempted archival offer')


def replay_portfolio(portfolio,*,admitted):
    """Reconstruct all original inquiries and exact independently revised support."""
    if (type(portfolio) is not Portfolio or type(portfolio.episodes) is not tuple
            or not 1<=len(portfolio.episodes)<=64):
        raise ScienceHold('bounded scientific portfolio required')
    attempts=[];seen=set();previous=None;active=None;total=0
    for e in portfolio.episodes:
        if type(e) is not Episode or type(e.history) is not tuple or not e.history:
            raise ScienceHold('invalid scientific portfolio episode')
        total+=len(e.history)
        if total>512:raise ScienceHold('scientific portfolio record cap')
        active=replay_chain(e.history,admitted=admitted)
        ids=tuple(r.record_id for r in e.history)
        if len(set(ids))!=len(ids) or seen.intersection(ids):raise ScienceHold('reused scientific portfolio records')
        seen.update(ids)
        if previous is None:
            if e.catalogue is not None or e.nomination is not None:
                raise ScienceHold('scientific portfolio missing original episode')
            # A root opened through a question nomination may not be presented
            # as a new independent portfolio origin to shed prior experience.
            if json.loads(e.history[0].prompt).get('investigation') is not None:
                raise ScienceHold('nominated question requires its prior portfolio')
        else:
            if e.catalogue is None or e.nomination is None:
                raise ScienceHold('missing scientific question transition')
            _fresh(e.catalogue,attempts)
            verify_open(previous.history,e.catalogue,e.nomination,e.history[0],admitted=admitted)
        # C92 cumulative receipt conservation within each root is replayed above.
        attempts.extend(_attempts(active));previous=e
    return active,tuple(attempts)


def begin(qualified,proposer,*,admitted,**options):
    root=start(qualified,proposer,admitted=admitted,**options)
    p=Portfolio((Episode((root,)),));replay_portfolio(p,admitted=admitted)
    return p


def retain(history,*,admitted):
    """Enter the first retained B151 root; never sever a nominated successor."""
    p=Portfolio((Episode(history),));replay_portfolio(p,admitted=admitted)
    return p


def _append(portfolio,record,admitted):
    e=portfolio.episodes[-1]
    p=Portfolio((*portfolio.episodes[:-1],replace(e,history=(*e.history,record))))
    replay_portfolio(p,admitted=admitted);return p


def _room(portfolio,*,new_episode=False):
    if sum(len(e.history) for e in portfolio.episodes)>=512 or (len(portfolio.episodes)>=64 if new_episode else len(portfolio.episodes[-1].history)>=128):
        raise ScienceHold('scientific portfolio continuation cap')


def advance_current(portfolio,revision,*,admitted):
    active,_=replay_portfolio(portfolio,admitted=admitted)
    _room(portfolio)
    return _append(portfolio,advance(active,revision,admitted=admitted),admitted)


def revise_current(portfolio,proposer,*,admitted):
    active,_=replay_portfolio(portfolio,admitted=admitted)
    _room(portfolio)
    return _append(portfolio,revise_conjectures(active,proposer,admitted=admitted),admitted)


def nominate_next(portfolio,catalogue,proposer,*,admitted):
    _,attempts=replay_portfolio(portfolio,admitted=admitted)
    _room(portfolio,new_episode=True)
    _fresh(catalogue,attempts)
    return nominate(portfolio.episodes[-1].history,catalogue,proposer,admitted=admitted)


def open_next(portfolio,catalogue,nomination,qualified,proposer,*,admitted):
    _,attempts=replay_portfolio(portfolio,admitted=admitted)
    _room(portfolio,new_episode=True)
    _fresh(catalogue,attempts)
    root=open_question(portfolio.episodes[-1].history,catalogue,nomination,qualified,proposer,admitted=admitted)
    p=Portfolio((*portfolio.episodes,Episode((root,),catalogue,nomination)))
    replay_portfolio(p,admitted=admitted);return p
