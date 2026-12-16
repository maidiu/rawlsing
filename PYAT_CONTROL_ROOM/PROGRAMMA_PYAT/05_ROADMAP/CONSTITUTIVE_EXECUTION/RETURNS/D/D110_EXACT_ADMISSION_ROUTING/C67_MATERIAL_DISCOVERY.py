"""Backward discovery of bounded material reproduction recipes, not a new Field solver.
All hypotheses are conditional; ledger observations must be independently admitted.
"""
from dataclasses import dataclass, asdict, is_dataclass
from hashlib import sha256
from itertools import product
from json import dumps


class DiscoveryHold(ValueError):
    pass


def _digest_value(x):
    if is_dataclass(x) and not isinstance(x, type):
        return {k: _digest_value(v) for k, v in asdict(x).items()}
    if isinstance(x, (tuple, list)):
        return [_digest_value(v) for v in x]
    if isinstance(x, dict):
        return {k: _digest_value(v) for k, v in x.items()}
    return x


# Exact source-native frozen records with ordinary immutable descendants.
# Anything outside this narrow ABI uses the incumbent asdict/deepcopy path.
_DIGEST_RECORDS = {
    'C67_MATERIAL_DISCOVERY': frozenset(('Resource','RecipeDomain','Ledger','Premise','Recipe','Discovery','Opportunity','Schedule')),
    'C69_CONTROL_CONSTITUTION': frozenset(('GatePremise','Decision','GateRule','GateDiscovery','GateBinding','Filing','FilingMenu','Constitution')),
    'C72_HISTORICAL_FORMATION': frozenset(('GateEvidence','Epoch','Lineage','Continuity','TransitionShape','HistoryIntent','State','Formation')),
    'C73_RELATIONAL_POSITIONS': frozenset(('TerminalIntent','LineageTerminalIntent','LineageOrigin','Claim')),
    'C74_INTERPENETRATION': frozenset(('IdentityMap','Component','SharedAuthority','OriginChoice','JointOrigin','HistoricalCompatibility','JoinIntent')),
    'C86_LINEAGE_DISCOVERY': frozenset(('Menu','Member','GroupFact','BoundaryFact','Adjacent','Search','Prepared','Family')),
    'C89_JOINT_HISTORY_DISCOVERY': frozenset(('Feature','Evidence','Search','Prepared')),
    'C93_SITUATED_OPPORTUNITIES': frozenset(('Template','Window','Access','RoleMenu','Constraint','Collision','Search','Assignment','Prepared')),
    'C94_SITUATED_REPRODUCTION': frozenset(('Stage','Continuity','Need','Search','Prepared')),
    'C95_SITUATED_ACCESS_REVISION': frozenset(('Answer','Batch','Prepared','Revision')),
    'C96_CONDITIONAL_REFORM': frozenset(('Reform','Plan','Prepared')),
    'C99_INTERINSTITUTIONAL_REPRODUCTION': frozenset(('Stage','Need','Search')),
}


class _DigestFallback(Exception):
    pass


def _immutable_digest_value(x):
    """Detach one exact immutable material graph, without redundant copies.

    Sharing is confined to this invocation's private JSON preimage. JSON
    still emits every occurrence; no digest or admission survives the call.
    """
    from dataclasses import fields
    from sys import modules
    shapes = {}
    memo = {}
    def visit(v):
        cls = type(v)
        if v is None or cls in (str, bool, int, float):
            return v
        ident = id(v)
        old = memo.get(ident)
        if old is not None and old[0] is v:
            return old[1]
        if cls is tuple:
            out = tuple(visit(item) for item in v)
        else:
            if cls not in shapes:
                if (type(cls) is not type or cls.__bases__ != (object,)
                        or cls.__getattribute__ is not object.__getattribute__
                        or hasattr(cls, '__getattr__')
                        or cls.__name__ not in _DIGEST_RECORDS.get(cls.__module__, ())
                        or cls.__module__ not in modules
                        or vars(modules[cls.__module__]).get(cls.__name__) is not cls
                        or not is_dataclass(cls) or not cls.__dataclass_params__.frozen):
                    raise _DigestFallback
                names = tuple(f.name for f in fields(cls))
                if any(hasattr(type(vars(cls).get(k)), '__get__') for k in names):
                    raise _DigestFallback
                shapes[cls] = names
            data = vars(v)
            if type(data) is not dict or any(k not in data for k in shapes[cls]):
                raise _DigestFallback
            out = {k: visit(data[k]) for k in shapes[cls]}
        if len(memo) < 32768:
            memo[ident] = (v, out)
        return out
    return visit(x)


# Do not pay graph-normalization setup for small assignments and rules.
_DIGEST_ROOT_NAMES = frozenset(('Discovery','GateDiscovery','GateBinding','FilingMenu',
    'Constitution','HistoryIntent','Formation','TerminalIntent','LineageTerminalIntent',
    'Family','Search','Prepared','Revision','Schedule','Adjacent','JoinIntent'))


class _LocalDigest:
    """Only completed pure-record digests, private to one owner invocation."""
    def __init__(self):
        self.memo = {}

    def __call__(self, x):
        key = id(x)
        old = self.memo.get(key)
        if old is not None and old[0] is x:
            return old[1]
        if len(self.memo) >= 4096:
            return digest(x)
        try:
            value = _immutable_digest_value(x)
        except (_DigestFallback, RecursionError):
            return sha256(dumps(_digest_value(x), sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        token = sha256(dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        self.memo[key] = (x, token)
        return token


def digest(x):
    cls = type(x)
    if type(cls) is type and cls.__name__ in _DIGEST_ROOT_NAMES and cls.__module__ in _DIGEST_RECORDS:
        try:
            value = _immutable_digest_value(x)
        except (_DigestFallback, RecursionError):
            value = _digest_value(x)
    else:
        value = _digest_value(x)
    return sha256(dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
def _admission_contains(admitted):
    """Exact local membership routing, never a new admission set.

    The audited native dataclasses' generated equality is class-strict.
    For a native query skip only other such classes; preserve all foreign
    entries and same-class comparisons in incumbent order. No hash, digest,
    prior positive result or authority is used to answer membership.
    """
    if type(admitted) is not tuple or not 64<=len(admitted)<=131072:
        return lambda value:value in admitted
    from sys import modules
    from types import FunctionType
    classes={};groups={};foreign=[];merged={};ready=False;used=0
    def ordinary(cls):
        if type(cls) is not type:return False
        if cls not in classes:
            eq=vars(cls).get('__eq__')
            safe=(cls.__bases__==(object,)
                and cls.__getattribute__ is object.__getattribute__ and not hasattr(cls,'__getattr__')
                and '__class__' not in vars(cls)
                and cls.__name__ in _DIGEST_RECORDS.get(cls.__module__,())
                and cls.__module__ in modules and vars(modules[cls.__module__]).get(cls.__name__) is cls
                and is_dataclass(cls) and cls.__dataclass_params__.frozen and cls.__dataclass_params__.eq
                and type(eq) is FunctionType and eq.__code__.co_filename=='<string>'
                and eq.__qualname__==cls.__qualname__+'.__eq__')
            classes[cls]=safe
        return classes[cls]
    def contains(value):
        nonlocal ready,used
        cls=type(value)
        if not ordinary(cls):return value in admitted
        if not ready:
            for i,item in enumerate(admitted):
                if ordinary(type(item)):groups.setdefault(type(item),[]).append((i,item))
                else:foreign.append((i,item))
            ready=True
        rows=merged.get(cls)
        if rows is None:
            local=groups.get(cls,())
            if not foreign:rows=tuple(x for _,x in local)
            else:rows=tuple(x for _,x in sorted((*local,*foreign),key=lambda pair:pair[0]))
            if len(merged)<128 and used+len(rows)<=262144:
                merged[cls]=rows;used+=len(rows)
        return value in rows
    return contains


def _nat(x):
    return type(x) is int and x >= 0


@dataclass(frozen=True)
class Resource:
    key: str
    unit: str
    account: str


@dataclass(frozen=True)
class RecipeDomain:
    practice: str
    resource: str
    uses: tuple[int, int]
    yields: tuple[int, int]
    warrant: str


@dataclass(frozen=True)
class Ledger:
    key: str
    regime: str
    tick: int
    resource: str
    occurrences: tuple[tuple[str, int], ...]
    opening: int | None
    after_debit: int | None
    closing: int | None
    external_debit: tuple[int, int]
    external_credit: tuple[int, int]
    receipt: str
    coverage: str  # complete occurrence census for this account and tick


@dataclass(frozen=True)
class Premise:
    site: str
    regime: str
    as_of: int
    resources: tuple[Resource, ...]
    domains: tuple[RecipeDomain, ...]
    warrant: str


@dataclass(frozen=True)
class Recipe:
    practice: str
    resource: str
    uses: int
    yields: int


@dataclass(frozen=True)
class Discovery:
    premise: Premise
    evidence: tuple[Ledger, ...]
    alternatives: tuple[tuple[Recipe, ...], ...]
    state: str
    visited: int
    # No probabilities, no assertion of the true institution.


def _interval(v):
    return type(v) is tuple and len(v) == 2 and all(_nat(x) for x in v) and v[0] <= v[1]


def _validate(p, rows, admitted):
    if (type(p) is not Premise or p not in admitted or not all((p.site, p.regime, p.warrant))
            or type(p.as_of) is not int or not p.resources or not p.domains):
        raise DiscoveryHold('unadmitted material discovery premise')
    rs = {r.key: r for r in p.resources}
    if len(rs) != len(p.resources) or any(type(r) is not Resource or r not in admitted
            or not all((r.key, r.unit, r.account)) for r in p.resources):
        raise DiscoveryHold('unadmitted or duplicate resource identity')
    ds = {(d.practice, d.resource): d for d in p.domains}
    practices = {d.practice for d in p.domains}
    if (len(ds) != len(p.domains) or set(ds) != set(product(practices, rs))
            or any(type(d) is not RecipeDomain or d not in admitted or not d.practice or not d.warrant
                   or not _interval(d.uses) or not _interval(d.yields) for d in p.domains)):
        raise DiscoveryHold('incomplete or unadmitted recipe domain; no inferred zero')
    seen = set()
    for row in rows:
        if (type(row) is not Ledger or row not in admitted or row.key in seen or not row.key
                or row.regime != p.regime or type(row.tick) is not int or row.tick > p.as_of
                or row.resource not in rs or not row.receipt or not row.coverage
                or not _interval(row.external_debit) or not _interval(row.external_credit)
                or any(v is not None and not _nat(v) for v in (row.opening, row.after_debit, row.closing))
                or all(v is None for v in (row.opening, row.after_debit, row.closing))
                or len(dict(row.occurrences)) != len(row.occurrences)
                or any(k not in practices or not _nat(n) for k, n in row.occurrences)):
            raise DiscoveryHold('unadmitted, duplicate, incomplete or out-of-regime ledger')
        seen.add(row.key)
    return ds


def _possible(row, u0, u1, y0, y1):
    """Exact for a completed recipe; safe interval relaxation for a partial one.
    External debit and credit are independent bounded nuisance quantities.
    If opening is missing, solve existence of a nonnegative opening stock.
    """
    debit = (u0 + row.external_debit[0], u1 + row.external_debit[1])
    gain = (y0 + row.external_credit[0], y1 + row.external_credit[1])
    lo, hi = 0, None
    if row.opening is not None:
        lo, hi = max(lo, row.opening - debit[1]), row.opening - debit[0]
    if row.after_debit is not None:
        lo = max(lo, row.after_debit)
        hi = row.after_debit if hi is None else min(hi, row.after_debit)
    if row.closing is not None:
        lo = max(lo, row.closing - gain[1])
        bound = row.closing - gain[0]
        hi = bound if hi is None else min(hi, bound)
    return hi is None or lo <= hi


def discover(p, evidence, *, admitted, budget=100000, alternative_budget=4096):
    """Enumerate all bounded compatible gross recipes with sound pruning.
    Budgets count search nodes and completed joint recipes, not data rows.
    Incomplete search returns witnesses, never identified rules or absence.
    """
    rows = tuple(evidence)
    ds = _validate(p, rows, admitted)
    if not _nat(budget) or not budget or not _nat(alternative_budget) or not alternative_budget:
        raise DiscoveryHold('positive finite search budgets required')
    keys = tuple(sorted(ds, key=lambda k: ((ds[k].uses[1]-ds[k].uses[0]+1)*
                                         (ds[k].yields[1]-ds[k].yields[0]+1), k)))
    # Sparse exact ledger incidence, with reversible interval contributions.
    # At a compatible prefix, assigning one coefficient pair can change only
    # the rows that actually observe that practice and resource. Unaffected
    # rows retain their previous exact relaxation. No authority or result
    # survives this one independently validated discovery invocation.
    incidence = {key: [] for key in keys}
    totals = []
    for j, row in enumerate(rows):
        total = [0, 0, 0, 0]
        for k, n in row.occurrences:
            if not n:
                continue
            key = (k, row.resource)
            dom = ds[key]
            values = (n*dom.uses[0], n*dom.uses[1], n*dom.yields[0], n*dom.yields[1])
            for a, v in enumerate(values):
                total[a] += v
            incidence[key].append((j, n, values))
        totals.append(tuple(total))
    assigned, out = {}, []
    visited = 0
    truncated = False
    ordered = tuple(sorted(keys))

    def visit(i, compatible):
        nonlocal visited, truncated
        if visited >= budget:
            truncated = True
            return
        visited += 1
        if not compatible:
            return
        if i == len(keys):
            if len(out) >= alternative_budget:
                truncated = True
                return
            out.append(tuple(Recipe(*k, *assigned[k]) for k in ordered))
            return
        key = keys[i]; dom = ds[key]
        affected = tuple((j, n, base, totals[j]) for j, n, base in incidence[key])
        for u in range(dom.uses[0], dom.uses[1]+1):
            for y in range(dom.yields[0], dom.yields[1]+1):
                assigned[key] = (u, y)
                if visited >= budget:
                    truncated = True
                    break
                # Compute each child's relaxed interval from the parent's
                # exact total. Restore after recursion, including cutoffs.
                # A failed row needs no further changed-row tests.
                ok = True
                for j, n, base, old in affected:
                    a,b,c,d = old
                    t = (a-base[0]+n*u,b-base[1]+n*u,c-base[2]+n*y,d-base[3]+n*y)
                    totals[j] = t
                    if not _possible(rows[j], *t):
                        ok = False
                        break
                visit(i+1, ok)
                for j, _, _, old in affected:
                    totals[j] = old
                if truncated:
                    break
            if truncated:
                break
        del assigned[key]

    visit(0, all(_possible(row, *total) for row, total in zip(rows, totals)))
    state = ('UNSEARCHED' if truncated else 'INCONSISTENT_WITHIN_BOUNDS' if not out
             else 'IDENTIFIED_WITHIN_BOUNDS' if len(out) == 1 else 'PLURAL_WITHIN_BOUNDS')
    return Discovery(p, rows, tuple(out), state, visited)


def revise(old, additional, *, admitted, **limits):
    """Replay from admitted premises. Retain full rival history; never edit a trace."""
    if type(old) is not Discovery or old not in admitted:
        raise DiscoveryHold('unadmitted prior discovery')
    before = discover(old.premise, old.evidence, admitted=admitted, **limits)
    if before != old:
        raise DiscoveryHold('prior discovery cannot be reproduced at supplied budgets')
    after = discover(old.premise, (*old.evidence, *additional), admitted=admitted, **limits)
    if before.state != 'UNSEARCHED' and not set(after.alternatives) <= set(before.alternatives):
        raise DiscoveryHold('revision expanded an unchanged bounded hypothesis space')
    return before, after


@dataclass(frozen=True)
class Opportunity:
    key: str
    practice: str
    tick: int
    parties: tuple[str, ...]
    veto: tuple[str, ...]
    receipt: str
    admitted: bool | None = True
    excludes: tuple[str, ...] = ()
    requires: tuple[tuple[str, int], ...] = ()
    burdens: tuple[tuple[str, int], ...] = ()


@dataclass(frozen=True)
class Schedule:
    premise: Premise
    edition: str
    stocks: tuple[tuple[str, int], ...]
    opportunities: tuple[Opportunity, ...]
    warrant: str


def field_family(result, schedule, *, admitted, budget=100000, alternative_budget=4096):
    """Compile complete rivals to actual incumbent Field objects; no new solver.
    The caller must supply independently warranted opportunity/control/stock
    correspondence. Inconsistent schedule alternatives remain explicit.
    """
    from mastra.field import Activity, Field
    if (type(result) is not Discovery or result not in admitted
            or result != discover(result.premise, result.evidence, admitted=admitted,
                                  budget=budget, alternative_budget=alternative_budget)
            or result.state == 'UNSEARCHED'):
        raise DiscoveryHold('changed or incomplete material discovery')
    p = result.premise
    if (type(schedule) is not Schedule or schedule not in admitted or schedule.premise != p
            or not schedule.edition or not schedule.warrant or not schedule.opportunities
            or len(dict(schedule.stocks)) != len(schedule.stocks)
            or set(dict(schedule.stocks)) != {r.key for r in p.resources}
            or not all(_nat(v) for _, v in schedule.stocks)):
        raise DiscoveryHold('unadmitted schedule or unbound stock')
    keys = {o.key for o in schedule.opportunities}
    practices = {d.practice for d in p.domains}
    if len(keys) != len(schedule.opportunities):
        raise DiscoveryHold('duplicate opportunity')
    for o in schedule.opportunities:
        if (type(o) is not Opportunity or o not in admitted or not o.key or not o.receipt
                or o.practice not in practices or type(o.tick) is not int
                or not o.parties or not all(o.parties) or len(set(o.parties)) != len(o.parties)
                or not all(o.veto) or not set(o.excludes) <= keys or o.key in o.excludes
                or (o.admitted is not None and type(o.admitted) is not bool)
                or len(dict(o.requires)) != len(o.requires) or len(dict(o.burdens)) != len(o.burdens)
                or not set(dict(o.requires)) <= set(dict(schedule.stocks))
                or not all(_nat(v) for _, v in (*o.requires, *o.burdens))):
            raise DiscoveryHold('unadmitted or invalid opportunity')
    # Source provenance depends on the exact admitted discovery and schedule,
    # not on which compatible recipe is being compiled. Compute it once per
    # opportunity, lazily in the same first-alternative order. No cross-call
    # authorization/result cache and no reused Field solver.
    out = []; source_prefix = None; sources = {}
    for recipes in result.alternatives:
        activities = []
        for o in schedule.opportunities:
            rules = [r for r in recipes if r.practice == o.practice]
            if o.key not in sources:
                if source_prefix is None:
                    source_prefix = digest(result) + ':' + digest(schedule) + ':'
                sources[o.key] = source_prefix + digest(o)
            source = sources[o.key]
            activities.append(Activity(o.key, o.tick, o.parties, source,
                uses={r.resource:r.uses for r in rules if r.uses},
                yields={r.resource:r.yields for r in rules if r.yields},
                requires=dict(o.requires), burdens=dict(o.burdens), veto=o.veto,
                admitted=o.admitted, admission_known_at=p.as_of, excludes=o.excludes))
        field = Field(p.site, schedule.edition, p.as_of, dict(schedule.stocks), activities)
        out.append((recipes, field))
    return tuple(out)
