"""Continuing heterogeneous scientific investigations and acquisition experience.

External frame admissions remain authoritative. Historical assessments are
remembered as dated scientific experience, not recycled as current evidence.
"""
from dataclasses import asdict,dataclass,replace
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B155_OBSERVATION_SCIENCE import ScienceHold,NominatedInquiry
from B156_OBSERVATION_CONTINUATION import replay_chain,advance,revise,Config
from B158_OBSERVATION_ACQUISITION import _attempted,_scope,_offers,plan,receive
from B159_OBSERVATION_DISCOVERY import Nomination,ContinuingNomination,nominate,open_question,verify_open


@dataclass(frozen=True)
class Episode:
    history: tuple
    nomination: Nomination | None = None
    attempted: tuple = ()


@dataclass(frozen=True)
class Portfolio:
    episodes: tuple[Episode,...]


@dataclass(frozen=True)
class PortfolioPlan:
    portfolio_pin: str
    offers: tuple
    excluded: tuple
    inner: object | None
    package_cap: int
    scenario_cap: int
    pair_cap: int


def _experience(episodes):
    rows=[]
    for e in episodes:
        r=e.history[-1]
        result=None if r.assessment is None else json.loads(r.assessment)
        rows.append(dict(question=r.inquiry.question,record=r.identity,snapshot=r.snapshot,
                         history=[v.identity for v in e.history],
                         proposal=None if r.proposal is None else json.loads(r.proposal),
                         rival_labels=None if result is None else result['rivals'],
                         attempts=[dict(key=a.offer.key,scope=sorted(digest(asdict(l)) for l in a.offer.lenses),
                                        outcome=a.outcome.name,receipt_pin=digest(asdict(a)),
                                        returned_bundle=a.bundle_id) for a in e.attempted]))
    return canonical(dict(episodes=rows,grade='HISTORICAL_EXPERIENCE_NOT_CURRENT_EMPIRICAL_TRUTH'))


def _same(a,b):return (a.history,a.active,a.revoked)==(b.history,b.active,b.revoked)


def replay_portfolio(portfolio,frames):
    if type(portfolio) is not Portfolio or type(portfolio.episodes) is not tuple or type(frames) is not tuple or not 1<=len(portfolio.episodes)<=32 or len(portfolio.episodes)!=len(frames):
        raise ScienceHold('bounded scientific portfolio and frame census required')
    scopes=set();keys=set();previous=None;previous_frames=None;prefix=[]
    for e,fs in zip(portfolio.episodes,frames):
        if type(e) is not Episode:raise ScienceHold('invalid scientific episode')
        current=replay_chain(e.history,fs)
        root=e.history[0];fabric,admitted=fs[0]
        if previous is None:
            if e.nomination is None:
                if type(root.inquiry) is NominatedInquiry:raise ScienceHold('missing scientific root nomination')
            else:
                if type(e.nomination) is not Nomination:raise ScienceHold('unbound first scientific nomination')
                verify_open(e.nomination,root,fabric,admitted=admitted)
        else:
            if not _same(previous_frames[-1][0],fabric):raise ScienceHold('unreceived evidence at question transition')
            if type(e.nomination) is not ContinuingNomination or e.nomination.experience!=_experience(tuple(prefix)):
                raise ScienceHold('lost or changed retained scientific experience')
            verify_open(e.nomination,root,fabric,admitted=admitted,history=previous.history,frames=previous_frames)
        s,k=_attempted(e.history,e.attempted,fs[-1][1])
        if scopes&s or keys&k:raise ScienceHold('repeated acquisition across investigations')
        scopes.update(s);keys.update(k);prefix.append(e);previous=e;previous_frames=fs
    return current,scopes,keys


def retain(history,frames,*,nomination=None,attempted=()):
    p=Portfolio((Episode(history,nomination,attempted),));fs=(frames,)
    replay_portfolio(p,fs);return p,fs


def nominate_next(portfolio,frames,proposer,*,admitted,prospective=(),row_cap=100000,slot_cap=256,examples=16):
    replay_portfolio(portfolio,frames)
    if len(portfolio.episodes)>=32:raise ScienceHold('scientific portfolio cap')
    return nominate(frames[-1][-1][0],proposer,admitted=admitted,history=portfolio.episodes[-1].history,
                    frames=frames[-1],prospective=prospective,row_cap=row_cap,slot_cap=slot_cap,
                    examples=examples,experience=_experience(portfolio.episodes))


def open_next(portfolio,frames,n,q,proposer,*,admitted,config=Config()):
    replay_portfolio(portfolio,frames)
    if len(portfolio.episodes)>=32:raise ScienceHold('scientific portfolio cap')
    if type(n) is not ContinuingNomination or n.experience!=_experience(portfolio.episodes):raise ScienceHold('nomination does not conserve scientific experience')
    f=frames[-1][-1][0]
    r=open_question(n,q,f,proposer,admitted=admitted,history=portfolio.episodes[-1].history,frames=frames[-1],config=config)
    p=Portfolio((*portfolio.episodes,Episode((r,),n)));fs=(*frames,((f,admitted),))
    replay_portfolio(p,fs);return p,fs


def _replace_current(p,fs,e,new_frames):
    p=Portfolio((*p.episodes[:-1],e));fs=(*fs[:-1],new_frames)
    replay_portfolio(p,fs);return p,fs


def revise_current(portfolio,frames,proposer):
    replay_portfolio(portfolio,frames);e=portfolio.episodes[-1]
    r=revise(e.history,frames[-1],proposer)
    return _replace_current(portfolio,frames,replace(e,history=(*e.history,r)),(*frames[-1],frames[-1][-1]))


def advance_current(portfolio,frames,after,change,*,admitted):
    replay_portfolio(portfolio,frames);e=portfolio.episodes[-1]
    r=advance(e.history,frames[-1],after,change,admitted=admitted)
    return _replace_current(portfolio,frames,replace(e,history=(*e.history,r)),(*frames[-1],(after,admitted)))


def plan_current(portfolio,frames,offers,*,package_cap=2,scenario_cap=4096,pair_cap=100000):
    r,scopes,keys=replay_portfolio(portfolio,frames);e=portfolio.episodes[-1]
    _offers(r.inquiry,offers,frames[-1][-1][1])
    eligible=tuple(o for o in offers if o.key not in keys and _scope(o) not in scopes)
    excluded=tuple(o.key for o in offers if o not in eligible)
    inner=None if not eligible else plan(e.history,frames[-1],eligible,attempted=e.attempted,package_cap=package_cap,scenario_cap=scenario_cap,pair_cap=pair_cap)
    return PortfolioPlan(digest(asdict(portfolio)),offers,excluded,inner,package_cap,scenario_cap,pair_cap)


def receive_current(portfolio,frames,planned,receipt,after,change,*,admitted):
    if type(planned) is not PortfolioPlan or planned!=plan_current(portfolio,frames,planned.offers,package_cap=planned.package_cap,scenario_cap=planned.scenario_cap,pair_cap=planned.pair_cap) or planned.inner is None:
        raise ScienceHold('changed or exhausted portfolio acquisition plan')
    e=portfolio.episodes[-1]
    got=receive(e.history,frames[-1],planned.inner,receipt,after,change,admitted=admitted)
    if got.record==e.history[-1]:history=e.history;fs=(*frames[-1][:-1],(after,admitted))
    else:history=(*e.history,got.record);fs=(*frames[-1],(after,admitted))
    return _replace_current(portfolio,frames,replace(e,history=history,attempted=got.attempted),fs)
