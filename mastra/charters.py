"""Joint charter inference from complete rulings and records of recognition.

Only the one-item register regime is compiled here. The record of approval
of a joint submission can leave the responsible credential unidentified.
"""
from dataclasses import asdict, dataclass, replace
from hashlib import sha256
import json
import z3 as z

from mastra.families import Held
from mastra.field import Field, minimal_hits
from mastra.formation import Recognition, Interpretation, Tally, constitute, _cases
from mastra.horizon import Horizon, Notice


@dataclass(frozen=True)
class Histories:
    laws: tuple
    # Boolean rows index laws in that order and correspond 1:1 to worlds.
    rows: tuple
    worlds: tuple
    dockets: tuple
    tallies: tuple
    basis: str


def reconstruct(documents, readings, *, admitted, site, edition, as_of, stocks,
                demands, dockets, tallies=(), committed=(), budget=128):
    """Invert one or more registers, then resolve all uses of a law together.

    Positive decisions require at least one item to suffice by itself.
    Negative decisions exclude every presented item. A separate Tally
    can couple item recognitions. The enumerated vocabulary consists of
    items actually named in the registers or tallies.
    """
    documents,readings = list(documents),list(readings)
    dockets,tallies,admitted = tuple(dockets),tuple(tallies),frozenset(admitted)
    demands = tuple(dict.fromkeys(demands))
    if not dockets or not demands or type(budget) is not int or budget<1:
        raise Held("demand, decision evidence and finite history budget required")
    by_ref = {}
    def locate(d):
        if d.ref in by_ref and by_ref[d.ref]!=d:
            raise Held("conflicting documentary identity")
        by_ref[d.ref] = d
    for d in documents:
        locate(d)
    solver = z.Solver()
    solver.set(timeout=10000)
    bits,origins,registers = {},{},{}
    def bit(h,key,d,r):
        law = Recognition(h.office,h.slot,*key,h.day,h.day+1,h.veto)
        if law not in bits:
            bits[law] = z.FreshBool("recognition")
            origins[law] = d,r
        return bits[law]

    for docket in dockets:
        h = docket.register
        key = h.office,h.slot,h.day
        if key in registers or h.max_size!=1 or type(h.day) is not int:
            raise Held("one common one-item regime per office, slot and day required")
        registers[key] = h
        _cases(docket,admitted,site,edition,as_of,*key)
        for d,r in docket.cases:
            locate(d)
            grant = z.Or(*(bit(h,item,d,r) for item in r.term.presented))
            solver.add(grant==r.term.accepted)

    for d,r in tallies:
        locate(d)
        t = r.term
        if (type(t) is not Tally or (d,r) not in admitted or not d.ref
                or d.ref!=r.document or not r.origin or not r.excerpt.strip()
                or r.excerpt not in d.text or d.site!=site or d.published>as_of
                or not t.items or not t.totals or len(set(t.items))!=len(t.items)
                or any(type(pair) is not tuple or len(pair)!=2 or not all(pair) for pair in t.items)
                or any(type(n) is not int or not 0<=n<=len(t.items) for n in t.totals)):
            raise Held("unqualified tally")
        h = registers.get((t.office,t.slot,t.day))
        if h is None:
            raise Held("tally outside the register")
        count = z.Sum(*(z.If(bit(h,item,d,r),1,0) for item in t.items))
        solver.add(z.Or(*(count==n for n in t.totals)))
    if not bits:
        raise Held("no named recognitions")

    # Do not add a second version of an already documented live law.
    # An independent confirmed observation also constrains the same bit.
    bound = {}
    for r in readings:
        t = r.term
        if type(t) is not Recognition:
            continue
        d = by_ref.get(r.document)
        if d is None or d.site!=site or d.published>as_of:
            continue
        for law,x in bits.items():
            if ((t.office,t.slot,t.issuer,t.standing)==(law.office,law.slot,law.issuer,law.standing)
                    and t.start<=law.start<t.end):
                if t.work or t.veto!=law.veto or law in bound or (d,r) not in admitted:
                    raise Held("resolve overlapping charter scopes")
                solver.add(x)
                bound[law] = t

    basis = sha256(json.dumps([[asdict(dk) for dk in dockets],
                  [[asdict(d),asdict(r)] for d,r in tallies]],sort_keys=True).encode()).hexdigest()
    for law,(d,r) in origins.items():
        if law not in bound:
            if d not in documents:
                documents.append(d)
            readings.append(Interpretation(d.ref,r.excerpt,"conditional on charter "+basis,law))
    base = constitute(documents,readings,site=site,edition=edition,as_of=as_of,
                      stocks=stocks,demand=demands[0],include=demands[1:],
                      admitted=admitted,committed=committed)
    if base.open_slots:
        raise Held("unlocated mandatory slot")
    edges = {key:step[1] for key,step in base.transmissions if key in base.field.unknown}
    if set(edges)!=base.field.unknown or not set(edges.values())<=bits.keys():
        raise Held("unresolved premise outside registers")
    # A recognition is one public relation, however many holders use it.
    rows = []
    while True:
        state = solver.check()
        if state==z.unsat:
            break
        if state==z.unknown or len(rows)>=budget:
            raise Held("incomplete charter family")
        model = solver.model()
        row = tuple(z.is_true(model.eval(x,model_completion=True)) for x in bits.values())
        rows.append(row)
        solver.add(z.Or(*(x!=b for x,b in zip(bits.values(),row))))
    if not rows:
        raise Held("inconsistent decision evidence")
    worlds = []
    for row in sorted(rows):
        assignment = dict(zip(bits,row))
        actions = [replace(a,admitted=assignment[edges[k]] if k in edges else a.admitted,
                           **{attr:dict(getattr(a,attr)) for attr in ("requires","uses","yields","burdens")})
                   for k,a in base.field.rules.items()]
        field = Field(site,edition,as_of,dict(base.initial),actions,committed=base.field.committed)
        worlds.append(replace(base,field=field))
    return Histories(tuple(bits),tuple(sorted(rows)),tuple(worlds),dockets,tallies,basis)


@dataclass(frozen=True)
class Filing:
    register: object
    items: tuple

    def answers(self, family):
        h = self.register
        if (not any(h==d.register for d in family.dockets) or not self.items
                or len(set(self.items))!=len(self.items)):
            raise Held("unknown filing scope")
        ix = []
        for pair in self.items:
            law = Recognition(h.office,h.slot,*pair,h.day,h.day+1,h.veto)
            if law not in family.laws:
                raise Held("unknown credential")
            ix.append(family.laws.index(law))
        return tuple(any(row[i] for i in ix) for row in family.rows)


@dataclass(frozen=True)
class Separation:
    basis: str
    scopes: tuple
    filings: tuple
    outcomes: tuple
    # World pairs and the indices of all available questions separating each.
    disagreements: tuple
    # () means impossible with this menu. (frozenset(),) needs no evidence.
    minimal: tuple | None


def diagnose(family, demands, *, width=1, withdrawn=(), budget=512):
    """Minimal sets of register lookups settling exact simultaneous capacity.

    A filing asks how the named office ruled on that exact presentation.
    A menu entry does not assert an accessible file or an actual application.
    """
    from itertools import combinations
    if type(width) is not int or width<1 or type(budget) is not int or budget<1:
        raise Held("positive filing width and search bound required")
    withdrawn = frozenset(withdrawn)
    outcomes = tuple(w.field.capacity(demands,withdrawn=withdrawn)[0] for w in family.worlds)
    menu = []
    for docket in family.dockets:
        h = docket.register
        items = tuple((a.issuer,a.standing) for a in family.laws
                      if (a.office,a.slot,a.start)==(h.office,h.slot,h.day))
        for size in range(1,min(width,len(items))+1):
            for bundle in combinations(items,size):
                if len(menu)>=budget:
                    raise Held("incomplete filing search")
                menu.append(Filing(h,bundle))
    predictions = [q.answers(family) for q in menu]
    pairs = tuple((i,j,frozenset(k for k,v in enumerate(predictions) if v[i]!=v[j]))
                  for i,j in combinations(range(len(outcomes)),2) if outcomes[i]!=outcomes[j])
    sets = minimal_hits([edge for i,j,edge in pairs],budget)
    return Separation(family.basis,tuple(w.field.scope for w in family.worlds),
                      tuple(menu),outcomes,pairs,sets)


@dataclass(frozen=True)
class Disclosure:
    question: Filing
    at: int
    audience: str
    source: str
    via: tuple = ()


@dataclass(frozen=True)
class Provision:
    disclosures: tuple
    sufficient: tuple
    insufficient: tuple
    unfinished: tuple | None
    assessed: int


def provision(family, demands, *, offices, correspondence, disclosures,
              withdrawn=(), budget=64):
    """Minimal packages enabling one common policy for all requested roles.

    Channels are optional, truthful and costless to make available. Required
    deliveries can still consume means through the named via activities.
    """
    from mastra.predict import monotone_boundary
    if type(budget) is not int or budget<1 or not correspondence:
        raise Held("bounded, matched historical inquiry required")
    disclosures = tuple(disclosures)
    notices = tuple(Notice(d.at,d.audience,d.source,
                    tuple("granted" if v else "denied" for v in d.question.answers(family)),d.via)
                    for d in disclosures)
    fields = tuple(w.field for w in family.worlds)
    withdrawn = frozenset(withdrawn)
    demands = {r:tuple(map(tuple,paths)) for r,paths in demands.items()}
    cache = {}
    def assess(keys):
        if keys not in cache:
            if len(cache)>=budget:
                return None
            h = Horizon(fields,offices,tuple(notices[i] for i in keys),
                        correspondence=correspondence)
            cache[keys] = h.assess(demands,withdrawn=withdrawn)
        return cache[keys]
    good,bad,todo = monotone_boundary(tuple(range(len(disclosures))),assess,
                                       lambda s:s.guaranteed_same==len(demands))
    return Provision(disclosures,good,bad,todo,len(cache))
