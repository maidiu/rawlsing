"""C27: translate partial local histories through C26's admitted identities.

Join evidence before historical completion; never merge chosen prefixes.
C26 provides the actual incumbent Field; C23/A23 provides Exposure.
No new issuer, selected biography, or probability over histories.
"""
from dataclasses import dataclass, asdict
from hashlib import sha256
from json import dumps
from C26_INTERPENETRATION import plan, compose


@dataclass(frozen=True)
class ExposurePlan:
    key: str
    role: str
    paths: tuple
    origin: tuple


@dataclass(frozen=True)
class HistoryPlan:
    material: object
    through: int
    decisions: tuple
    origins: tuple
    exposures: tuple[ExposurePlan, ...]


def translate(fields, premise, histories, *, admitted):
    """Pure translation of independently admitted partial records.

    histories follows the exact binding order; each pair is (Record or None,
    tuple of local Exposure). A missing local decision is NOT a false one.
    Joint through is the latest admitted local cut, with only the union of
    actual local decisions. Distinct exposure meanings are never unified.
    """
    fields,histories,admitted=tuple(fields),tuple(histories),frozenset(admitted)
    p=plan(fields,premise,admitted=admitted)
    if len(fields)!=len(histories):
        raise ValueError('unmatched history views')
    known,origins,exposures,dates={},[],[],[]
    acts={a.key:a for a in p.acts}
    for j,(f,b,(r,claims)) in enumerate(zip(fields,premise.bindings,histories)):
        claims=tuple(claims)
        if r is None:
            if claims:
                raise ValueError('exposure without a dated source cut')
            continue
        if (r not in admitted or r.scope!=f.scope or not r.source
                or type(r.through) is not int or r.through>premise.as_of):
            raise ValueError('unadmitted or future history record')
        A,P=dict(b.activities),dict(b.parties)
        decisions=dict(r.decisions)
        if (len(decisions)!=len(r.decisions) or not decisions.keys()<=f.rules.keys()
                or any(type(v) is not bool or f.rules[k].at>r.through for k,v in decisions.items())):
            raise ValueError('invalid or future local decision')
        dates.append(r.through)
        origins.append((f.scope,r.through,r.decisions,r.source,b.warrant))
        for k,v in decisions.items():
            key=A[k]
            if key in known and known[key]!=v:
                raise ValueError('conflicting observations of same concrete act: '+key)
            if (v and acts[key].admitted is False) or (not v and key in p.committed):
                raise ValueError('record contradicts independent material commitment: '+key)
            known[key]=v
        if len({c.key for c in claims})!=len(claims):
            raise ValueError('duplicate local exposure meaning')
        for c in claims:
            if (c not in admitted or c.scope!=f.scope or not c.source or not c.key
                    or c.role not in P or not c.paths):
                raise ValueError('unadmitted local exposure')
            paths=[]
            for path in c.paths:
                if not path or len(set(path))!=len(path) or not set(path)<=f.rules.keys():
                    raise ValueError('unbound exposure path')
                rules=[f.rules[k] for k in path]
                if (any(a.at>r.through for a in rules)
                        or any(a.at>=b.at for a,b in zip(rules,rules[1:]))
                        or c.role not in rules[-1].parties):
                    raise ValueError('exposure beyond its own source cut or wrong recipient')
                paths.append(tuple(A[k] for k in path))
            exposures.append(ExposurePlan(f'{j}:{c.key}',P[c.role],tuple(paths),
                              (f.scope,c.key,c.role,c.paths,c.source,r.source,r.through,b.warrant)))
    if not dates:
        raise ValueError('no admitted historical record')
    return HistoryPlan(p,max(dates),tuple(sorted(known.items())),tuple(origins),tuple(exposures))


@dataclass(frozen=True)
class DerivedHistory:
    plan: HistoryPlan
    field: object
    record: object
    exposures: tuple
    grade: str = 'DERIVED_CONJUNCTIVE_SCENARIO__EXTERNAL_ADMISSION_REQUIRED'


def materialize(fields,premise,histories,*,admitted):
    """Return actual owner Field/Record and A23 Exposure operands.

    The caller must separately supply these derived operands to the existing
    scenario admission route before C23/A23/C24 reading. This routine does
    not add itself to admitted or assert any inferred activity occurred.
    """
    from mastra.field import Record
    from exposure import Exposure
    fields,histories=tuple(fields),tuple((r,tuple(c)) for r,c in histories)
    if any((r is not None and type(r) is not Record) or any(type(x) is not Exposure for x in c)
           for r,c in histories):
        raise ValueError('actual owner operands required')
    h=translate(fields,premise,histories,admitted=admitted)
    p,f=compose(fields,premise,admitted=admitted)
    if p!=h.material:
        raise ValueError('material plan changed during history translation')
    def digest(body): return sha256(dumps(body,sort_keys=True).encode()).hexdigest()
    source=digest((asdict(premise),h.origins,h.through,h.decisions))
    record=Record(f.scope,h.through,h.decisions,source)
    exposures=tuple(Exposure(f.scope,x.key,x.role,x.paths,digest((source,asdict(x)))) for x in h.exposures)
    return DerivedHistory(h,f,record,exposures)


@dataclass(frozen=True)
class LocalRecord:
    scope: tuple
    through: int
    decisions: tuple
    source: str


@dataclass(frozen=True)
class LocalExposure:
    scope: tuple
    key: str
    role: str
    paths: tuple
    source: str


def test_shared_event_partial_records_and_distinct_meanings():
    from C26_INTERPENETRATION import _fixture
    a,b,c,admitted=_fixture()
    r=LocalRecord(a.scope,1,(('training',True),),'work ledger')
    s=LocalRecord(b.scope,1,(),'partial care ledger')
    x=LocalExposure(a.scope,'study','p',(('training',),),'income-side meaning')
    y=LocalExposure(b.scope,'study','person',(('course',),),'standing-side meaning')
    h=translate((a,b),c,((r,(x,)),(s,(y,))),admitted=(*admitted,r,s,x,y))
    assert h.decisions==(('study',True),)
    assert {z.key for z in h.exposures}=={'0:study','1:study'}
    assert all(z.role=='p' and z.paths==(('study',),) for z in h.exposures)
    assert len(h.origins)==2 and h.exposures[0].origin!=h.exposures[1].origin


def test_conflict_and_source_local_clock():
    import pytest
    from C26_INTERPENETRATION import _fixture
    a,b,c,admitted=_fixture()
    r=LocalRecord(a.scope,1,(('training',True),),'work ledger')
    s=LocalRecord(b.scope,1,(('course',False),),'care ledger')
    with pytest.raises(ValueError,match='conflicting observations'):
        translate((a,b),c,((r,()),(s,())),admitted=(*admitted,r,s))
    early=LocalRecord(a.scope,0,(),'earlier ledger')
    x=LocalExposure(a.scope,'study','p',(('training',),),'later practice')
    with pytest.raises(ValueError,match='own source cut'):
        translate((a,b),c,((early,(x,)),(s,())),admitted=(*admitted,early,x,s))
    h=translate((a,b),c,((early,()),(s,())),admitted=(*admitted,early,s))
    assert h.through==1 and h.decisions==(('study',False),)
    h=translate((a,b),c,((r,()),(None,())),admitted=(*admitted,r))
    assert h.decisions==(('study',True),) and len(h.origins)==1


def test_actual_common_history_and_exposure():
    from C26_INTERPENETRATION import _fixture
    from mastra.field import Record
    from exposure import Exposure,project_exposure
    a,b,c,admitted=_fixture(actual=True)
    r=Record(a.scope,1,(('training',True),),'work ledger')
    s=Record(b.scope,1,(),'partial care ledger')
    x=Exposure(a.scope,'study','p',(('training',),),'income-side meaning')
    y=Exposure(b.scope,'study','person',(('course',),),'standing-side meaning')
    h=materialize((a,b),c,((r,(x,)),(s,(y,))),admitted=(*admitted,r,s,x,y))
    q=project_exposure(h.field,h.record,h.exposures,admitted=(h.record,*h.exposures))
    assert q.necessary=={'0:study','1:study'}
    assert all(w.prefix.occurred=={'study'} for w in q.witnesses)
