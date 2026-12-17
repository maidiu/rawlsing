"""Actual Horizon policies over historically learned, stable filing universes.
Knowledge is a separately warranted local notice, not the modeler's law.
"""
from dataclasses import dataclass
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat
from C73_RELATIONAL_POSITIONS import TerminalIntent, LineageTerminalIntent, Claim, fields
from C74_INTERPENETRATION import JoinIntent, compose


@dataclass(frozen=True)
class Scenario:
    scope: tuple
    origins: tuple


@dataclass(frozen=True)
class Prepared:
    root: object
    scenarios: tuple[Scenario, ...]
    jurisdiction: tuple[tuple[str,int], ...]
    grade: str = 'DERIVED_CONSTITUTIVE_SCENARIOS__EXTERNAL_ADMISSION_REQUIRED'


@dataclass(frozen=True)
class Office:
    activity: str
    office: str
    warrant: str


@dataclass(frozen=True)
class News:
    key: str
    at: int
    audience: str
    contents: tuple[tuple[tuple,str], ...]  # exact pre-expansion field scope -> content
    via: tuple[str, ...]
    warrant: str


@dataclass(frozen=True)
class Inquiry:
    prepared: Prepared
    records: tuple
    offices: tuple[Office, ...]
    notices: tuple[News, ...]
    claims: tuple[Claim, ...]
    withdrawals: tuple[tuple[str, ...], ...]
    warrant: str
    claim_derivation: object | None = None


@dataclass(frozen=True)
class Reading:
    inquiry: Inquiry
    prospects: tuple  # withdrawn, actual owner Prospects
    grade: str = 'MODELED_LOCAL_INFORMATION_AND_MATERIAL_SECURITY'
    selected_history: None = None
    executed_strategy: None = None


def _prepare(root,admitted,limits):
    if root not in admitted:raise DiscoveryHold('unadmitted horizon root')
    if type(root) in (TerminalIntent,LineageTerminalIntent):
        rows=tuple((c.field,(c.recipes,c.rules,h)) for c,h in fields(root,admitted=admitted,**limits))
    elif type(root) is JoinIntent:
        j=compose(root,admitted=admitted,**limits)
        if j.state!='COMPLETE_BOUNDED_INTERPENETRATION':raise DiscoveryHold('incomplete joint horizon family')
        rows=tuple((c.field,c.origins) for c in j.cases)
    else:raise DiscoveryHold('unknown constitutive horizon root')
    if not rows or len({f.scope for f,_ in rows})!=len(rows):
        raise DiscoveryHold('empty or aliased horizon scenario')
    fs=tuple(f for f,_ in rows);first=fs[0]
    identity=lambda f:tuple(sorted((k,a.at,tuple(sorted(a.parties))) for k,a in f.rules.items()))
    if any(f.unknown or f.obligations!=first.obligations or identity(f)!=identity(first)
           or f.scope[2]!=first.scope[2] or f.prefix is not None for f in fs):
        raise DiscoveryHold('unmatched or unresolved activity universe; use admitted stable filing menus')
    p=Prepared(root,tuple(Scenario(f.scope,o) for f,o in rows),
               tuple(sorted((k,a.at) for k,a in first.rules.items() if k not in first.obligations)))
    return p,fs


def prepare(root,*,admitted,**limits):
    return _prepare(root,admitted,limits)[0]


def _inputs(inquiry,admitted,root_limits):
    """One independently validated input boundary for all incumbent Horizon consumers."""
    from mastra.field import Record
    from mastra.horizon import Notice
    if (type(inquiry) is not Inquiry or inquiry not in admitted or not inquiry.warrant
            or inquiry.prepared not in admitted or not inquiry.claims or not inquiry.withdrawals
            or () not in inquiry.withdrawals or len({frozenset(w) for w in inquiry.withdrawals})!=len(inquiry.withdrawals)):
        raise DiscoveryHold('unadmitted horizon inquiry')
    p,fs=_prepare(inquiry.prepared.root,admitted,root_limits or {})
    if p!=inquiry.prepared:raise DiscoveryHold('changed prepared horizon')
    scopes=tuple(f.scope for f in fs);first=fs[0];keys=first.rules.keys();at=dict(p.jurisdiction)
    records={r.scope:r for r in inquiry.records}
    if (len(records)!=len(inquiry.records) or set(records)!=set(scopes) or
            len({r.through for r in records.values()})!=1 or any(type(r) is not Record or r not in admitted
            or not r.source or type(r.through) is not int or r.through>first.scope[2] for r in records.values())):
        raise DiscoveryHold('unadmitted or unmatched dated record')
    ordered=tuple(records[s] for s in scopes)
    offices={o.activity:o.office for o in inquiry.offices}
    if (len(offices)!=len(inquiry.offices) or set(offices)!=set(at) or any(type(o) is not Office
            or o not in admitted or not o.office or not o.warrant for o in inquiry.offices)):
        raise DiscoveryHold('unadmitted or incomplete local jurisdiction')
    news=[];seen=set()
    for n in inquiry.notices:
        if (type(n) is not News or n not in admitted or not n.key or n.key in seen or not n.warrant
                or type(n.at) is not int or n.audience not in offices.values()
                or len(dict(n.contents))!=len(n.contents) or set(dict(n.contents))!=set(scopes)
                or any(type(v) is not str or not v for _,v in n.contents)
                or len(set(n.via))!=len(n.via) or any(k not in keys or first.rules[k].at>=n.at for k in n.via)):
            raise DiscoveryHold('unadmitted or mismatched local notice')
        seen.add(n.key);tokens=dict(n.contents)
        news.append(Notice(n.at,n.audience,n.key+':'+n.warrant,tuple(tokens[s] for s in scopes),n.via))
    if inquiry.claim_derivation is not None:
        from C94_SITUATED_REPRODUCTION import verify
        limits=root_limits or {}
        verify(inquiry.claim_derivation,p.root,inquiry.claims,admitted=admitted,
               history_limits=limits.get("history_limits"),lineage_limits=limits.get("lineage_limits"))
    demands={c.key:c.alternatives for c in inquiry.claims}
    if (len(demands)!=len(inquiry.claims) or any(type(c) is not Claim or c not in admitted or not c.key
            or not c.bearer or not c.warrant or not c.alternatives or any(not path or not set(path)<=keys
            or not any(c.bearer in first.rules[k].parties for k in path) for path in c.alternatives)
            for c in inquiry.claims)):
        raise DiscoveryHold('unadmitted situated claim')
    controls={v for f in fs for a in f.rules.values() for v in a.veto}
    if any(len(set(w))!=len(w) or not set(w)<=controls for w in inquiry.withdrawals):
        raise DiscoveryHold('unbound withdrawal vocabulary')
    return p,fs,offices,tuple(news),demands,ordered


def _still_admitted(inquiry,admitted,root_limits):
    p=inquiry.prepared
    if inquiry.claim_derivation is not None:
        from C94_SITUATED_REPRODUCTION import dependencies
        if any(x not in admitted for x in dependencies(inquiry.claim_derivation)):
            raise DiscoveryHold("situated need admission changed during horizon read")
    if (inquiry not in admitted or p not in admitted or any(x not in admitted for x in
            (*inquiry.records,*inquiry.offices,*inquiry.notices,*inquiry.claims))
            or _prepare(p.root,admitted,root_limits or {})[0]!=p):
        raise DiscoveryHold('changed local authority or constitution during horizon read')


def read(inquiry,*,admitted,root_limits=None,prefix_budget=128,strategy_budget=64,cut_budget=2048):
    from mastra.horizon import Horizon
    if not all(_nat(n) and n for n in (prefix_budget,strategy_budget,cut_budget)):
        raise DiscoveryHold('invalid horizon budgets')
    p,fs,offices,news,demands,ordered=_inputs(inquiry,admitted,root_limits)
    out=[]
    for w in inquiry.withdrawals:
        result=Horizon.prospects(fs,offices,news,demands,correspondence=inquiry.warrant,
            records=ordered,admitted=admitted,withdrawn=w,budget=prefix_budget,
            strategy_budget=strategy_budget,cut_budget=cut_budget)
        if set(result.origins)!=set(range(len(fs))):raise DiscoveryHold('lost historical scenario in actual Horizon')
        out.append((w,result))
    _still_admitted(inquiry,admitted,root_limits)
    return Reading(inquiry,tuple(out))
