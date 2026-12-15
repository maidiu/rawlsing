"""Join a warranted successor regime to a dated, still uncertain past.

Work on original scenario rows, never on role-specific representatives.
The successor supplies rules after the boundary. Its prior simulation
and opening balances are not a second history of the same people.
"""
from dataclasses import asdict, dataclass, replace
from hashlib import sha256
from json import dumps

import z3 as z

from mastra.families import Held
from mastra.field import Field, Record
from mastra.horizon import DatedInquiry, Horizon


def _digest(body):
    return sha256(dumps(body,sort_keys=True).encode()).hexdigest()


def identity(inquiry):
    return _digest([tuple(f.scope for f in inquiry.fields),inquiry.offices,
                    [asdict(n) for n in inquiry.notices],inquiry.correspondence,
                    [asdict(r) for r in inquiry.records]])


@dataclass(frozen=True)
class Transfer:
    channel: int
    audience: str
    at: int
    source: str
    via: tuple = ()


@dataclass(frozen=True)
class Succession:
    before: str
    after: str
    # Explicit disposition of each old prospective act. None means retired.
    practices: tuple
    # Each successor resource names its old account or a fresh zero account.
    accounts: tuple
    transfers: tuple
    source: str


@dataclass(frozen=True)
class Revision:
    inquiry: DatedInquiry
    warrant: Succession
    # Only derived evidence, scoped to this revision.
    admitted: frozenset
    given: tuple
    # For each scenario, one spurious past excluded by inherited constraints,
    # or None when the successor rules alone introduce none.
    excluded: tuple


def _mapping(pairs,domain,targets):
    links = dict(pairs)
    live = [k for k in links.values() if k is not None]
    if (len(links)!=len(pairs) or links.keys()!=domain or len(set(live))!=len(live)
            or not set(live)<=targets):
        raise Held("incomplete or ambiguous succession")
    return links


def _compatible(old, joined, record):
    """Enforce equality of the two domains of extendible pasts.

    A later observation may restrict those pasts. Installing a new suffix
    alone may not. Local Field variable names are reused across editions.
    """
    past = {k:z.FreshBool("past") for k,a in old.rules.items() if a.at<=record.through}

    def domain(f):
        later = {k:z.FreshBool("future") for k in f.rules if k not in past}
        rename = [(f.choices[k],x) for k,x in (past|later).items()]
        body = z.And(*(z.substitute(t,*rename) for t in f.solver.assertions()))
        return z.Exists(list(later.values()),body) if later else body

    a,b = domain(old),domain(joined)
    solver = z.Solver()
    solver.set(timeout=10000)
    solver.add(*(past[k]==v for k,v in record.decisions))

    def possible(condition):
        state = solver.check(condition)
        if state==z.unknown:
            raise Held(solver.reason_unknown())
        if state==z.unsat:
            return None
        m = solver.model()
        return tuple(k for k,x in past.items() if z.is_true(m.eval(x,model_completion=True)))

    if possible(a) is None:
        raise Held("incompatible predecessor record")
    lost = possible(z.And(a,z.Not(b)))
    if lost is not None:
        raise Held(f"lost compatible past {lost}")
    extra = possible(z.And(b,z.Not(a)))
    joined.solver.add(*(joined.choices[k]==v for k,v in record.decisions))
    if extra is not None:
        # The old future is only existential evidence of admissibility.
        # Keep its effect on the past, never its proposed future decisions.
        rename = [(x,joined.choices[k]) for k,x in past.items()]
        joined.solver.add(z.substitute(a,*rename))
    return extra


def _activity(a, conflicts, rename):
    return replace(a,excludes=tuple(sorted(conflicts)),burdens=dict(a.burdens),
                   **{attr:{rename[k]:v for k,v in getattr(a,attr).items()}
                      for attr in ("uses","requires","yields")})


def _splice(old,new,record,change,stamp):
    cut = record.through
    past = {k for k,a in old.rules.items() if a.at<=cut}
    future = {k for k,a in new.rules.items() if a.at>cut}
    if (past & future or new.scope[2]<old.scope[2] or new.obligations-future
            or any((k in future)!=(j in future) for k,a in new.rules.items() for j in a.excludes)):
        raise Held("unmatched successor dates, commitments or conflicts")
    acts = _mapping(change.practices,old.rules.keys()-past,future)
    needed = {r for k in future for d in (new.rules[k].uses,new.rules[k].requires,
                                         new.rules[k].yields) for r in d}
    accounts = _mapping(change.accounts,needed,old.initial.keys())
    initial = dict(old.initial)
    for r,prior in accounts.items():
        if prior is None:
            if r in initial or new.initial[r]:
                raise Held("fresh account requires distinct name and zero initial stock")
            initial[r] = 0
            accounts[r] = r
    # The direction of an exclusion in the input need not follow time.
    bans = {k:set() for k in past}
    for k,a in old.rules.items():
        for j in a.excludes:
            if k in past and j in past:
                bans[k].add(j)
            elif (k in past)!=(j in past):
                left,right = (k,j) if k in past else (j,k)
                if acts[right] is not None:
                    bans[left].add(acts[right])
    keep = {k:k for k in old.initial}
    rules = [_activity(a,bans[k],keep) for k,a in old.rules.items() if k in past]
    suffix = {k:_activity(a,a.excludes,accounts) for k,a in new.rules.items() if k in future}
    for k in old.obligations-past:
        target = acts[k]
        if target not in new.obligations or any(
                getattr(old.rules[k],name)!=getattr(suffix[target],name)
                for name in ("at","uses","requires","yields","burdens")):
            raise Held("outstanding obligation changed")
    try:
        result = Field(new.scope[0],new.scope[1],new.scope[2],initial,[*rules,*suffix.values()],
                       committed=(old.obligations & past)|new.obligations)
    except ValueError as e:
        raise Held("inconsistent successor history") from e
    result.scope = (*result.scope[:3],_digest([stamp,old.scope,asdict(record),new.scope,result.scope]))
    return result,_compatible(old,result,record)


def _check(q,admitted):
    if (not q.fields or len(q.fields)!=len(q.records) or not q.correspondence
            or any(type(r) is not Record for r in q.records)):
        raise Held("unmatched scenario records")
    first = q.fields[0]
    offices = dict(q.offices)
    if offices.keys()!=first.rules.keys()-first.obligations or not all(offices.values()):
        raise Held("unmatched jurisdiction")
    cut = q.records[0].through
    for f,r in zip(q.fields,q.records):
        if (f.prefix or f.unknown or f.rules.keys()!=first.rules.keys()
                or f.obligations!=first.obligations
                or any(f.rules[k].at!=first.rules[k].at for k in first.rules)
                or r.scope!=f.scope or r.through!=cut):
            raise Held("unmatched original histories")
    Horizon._check_archive({f.scope:f for f in q.fields},cut,q.records,admitted)
    for n in q.notices:
        if (not n.source or n.audience not in offices.values() or len(n.contents)!=len(q.fields)
                or not all(type(c) is str and c for c in n.contents)
                or any(k not in first.rules or first.rules[k].at>=n.at for k in n.via)):
            raise Held("unbound historical notice")
    return cut


def revise(before,after,change,*,admitted,given=()):
    """One ordered successor per scenario. Both cuts use activity ticks.

    New common records report only intervening decisions. Old private
    alternatives stay private and are re-expressed on the joined fields.
    """
    admitted,given = frozenset(admitted),tuple(given)
    if (type(change) is not Succession or not change.source or change not in admitted
            or change.before!=identity(before) or change.after!=identity(after)
            or len(before.fields)!=len(after.fields)):
        raise Held("unwarranted succession")
    cut,end = _check(before,admitted),_check(after,admitted)
    if end<=cut or any(f.rules[k].at<=cut for f,r in zip(after.fields,after.records)
                       for k,v in r.decisions):
        raise Held("successor must report only later decisions")
    Horizon._check_archive({f.scope:f for f in before.fields},cut,given,admitted)
    stamp = _digest(asdict(change))
    old,new = before.fields[0],after.fields[0]
    offices = tuple((k,v) for k,v in before.offices if old.rules[k].at<=cut)
    later = tuple((k,v) for k,v in after.offices if new.rules[k].at>cut)
    news = list(after.notices)
    if any(n.at<=cut or any(new.rules[k].at<=cut for k in n.via) for n in news):
        raise Held("historical delivery needs explicit transfer")
    for t in change.transfers:
        if (type(t) is not Transfer or type(t.channel) is not int
                or not 0<=t.channel<len(before.notices) or not t.source
                or t.audience not in dict(later).values() or type(t.at) is not int or t.at<=cut
                or any(k not in new.rules or not cut<new.rules[k].at<t.at for k in t.via)):
            raise Held("unbound notice transfer")
        n = before.notices[t.channel]
        if n.at>cut:
            raise Held("cannot inherit undelivered future news")
        news.append(replace(n,at=t.at,audience=t.audience,source=t.source,via=n.via+t.via))
    fields,records,private,excluded = [],[],[],[]
    for a,b,r,s in zip(before.fields,after.fields,before.records,after.records):
        joined,extra = _splice(a,b,r,change,stamp)
        if not joined._sat(*(joined.choices[k]==v for k,v in s.decisions)):
            raise Held("intervening record incompatible with inherited history")
        excluded.append(extra)
        fields.append(joined)
        records.append(Record(joined.scope,end,r.decisions+s.decisions,stamp))
        private.extend(replace(p,scope=joined.scope,through=end) for p in given if p.scope==a.scope)
    q = DatedInquiry(tuple(fields),offices+later,tuple(news),stamp,tuple(records),after.budget)
    return Revision(q,change,frozenset([*records,*private]),tuple(private),tuple(excluded))


def standing_account(earlier,later,cut,old_name,new_name):
    """Propose a unit-preserving link for an explicitly matched past award.

    A renamed entry may stand for the same dated practice. Its qualification
    and bearer must survive the match. Reissue or conversion needs a new act.
    The resulting pair must still be warranted within the exact succession.
    """
    from mastra.formation import Practice
    def award(formation,key):
        step = dict(formation.transmissions).get(key)
        if type(step) is not Practice or formation.field.rules[key].at>cut:
            raise Held("past practice required")
        token, = formation.field.rules[key].yields
        return token,(step.day,step.provider,step.bearer,step.standing,step.work)
    old,original = award(earlier,old_name)
    new,proposed = award(later,new_name)
    if original!=proposed:
        raise Held("different historical award")
    return new,old


@dataclass(frozen=True)
class HandoverQuestion:
    predecessor: str
    successor: str
    channel: int
    audience: str
    by: int


def handovers(before,after,change,demands,*,admitted,given=(),budget=128):
    """Which old channels, if made available, could secure all roles?

    Reuse the warranted splice once. Hypothetical unconditional access
    preserves the old delivery conditions. No new Transfer is admitted.
    """
    from mastra.predict import monotone_boundary
    if type(budget) is not int or budget<1 or not demands:
        raise ValueError("positive search limit and explicit roles required")
    demands = {r:tuple(map(tuple,paths)) for r,paths in demands.items()}
    result = revise(before,after,change,admitted=admitted,given=given)
    q = result.inquiry
    cut = before.records[0].through
    end = q.records[0].through
    f = q.fields[0]
    menu = {}
    for i,n in enumerate(before.notices):
        if n.at>cut:
            continue
        for k,desk in q.offices:
            at = f.rules[k].at
            if at<=end or any(t.channel==i and t.audience==desk and not t.via and t.at<=at
                              for t in change.transfers):
                continue
            question = HandoverQuestion(change.before,change.after,i,desk,at)
            if question not in menu and len(menu)>=budget:
                raise Held("incomplete handover menu")
            menu[question] = replace(n,at=at,audience=desk,source="hypothetical handover")
    keys = tuple(menu)
    cache = {}
    def trial(indices):
        if indices not in cache:
            if len(cache)>=budget:
                return None
            proposed = replace(q,notices=q.notices+tuple(menu[keys[i]] for i in indices))
            answer = proposed.prospects(demands,given=result.given,
                                        admitted=result.admitted,withdrawn=())
            cache[indices] = answer.security.guaranteed_same
        return cache[indices]
    good,bad,todo = monotone_boundary(tuple(range(len(keys))),trial,lambda n:n==len(demands))
    if todo is not None:
        raise Held("incomplete handover search")
    def questions(rows):
        return tuple(tuple(keys[i] for i in indices) for indices,_ in rows)
    return questions(good),questions(bad)


@dataclass(frozen=True)
class Sponsorship:
    """A proposed alternative payer for one successor expenditure account."""
    account: str
    payer: str


@dataclass(frozen=True)
class FiledDecision:
    scenario: int
    activity: str
    occurred: bool


@dataclass(frozen=True)
class Restoration:
    premises: frozenset
    records: tuple
    warrant: Succession | None
    prospects: object
    held: str | None


@dataclass(frozen=True)
class Restorations:
    minimal: tuple
    sufficient: tuple
    insufficient: tuple
    held: tuple
    untested: int
    unwarranted: int


def restorations(before,after,baseline,demands,*,payers,filings,admitted,
                 given=(),withdrawn=(),budget=128):
    """Compare independently warranted payer and filing alternatives.

    A filing is an ordered tuple of complete successor records extending
    the common record in place. Each tuple is an alternative evidence bundle.
    Search the warranted combinations of account choices and one bundle (or none).
    Never manufacture authority for a combination from its component parts.
    """
    from math import prod

    if not demands or type(budget) is not int or budget<1:
        raise ValueError("roles and positive restoration budget required")
    demands = {r:tuple(map(tuple,paths)) for r,paths in demands.items()}
    given,withdrawn,admitted = tuple(given),tuple(withdrawn),frozenset(admitted)
    if (type(baseline) is not Succession or baseline not in admitted or baseline.before!=identity(before)
            or baseline.after!=identity(after)):
        raise Held("unwarranted restoration baseline")
    cut = _check(before,admitted)
    end = _check(after,admitted)
    accounts = dict(baseline.accounts)
    groups = {}
    for p in payers:
        if (type(p) is not Sponsorship or p.account not in accounts
                or accounts[p.account]==p.payer or not p.payer
                or any(p.payer not in f.initial for f in before.fields)
                or any(not any(a.at>cut and a.uses.get(p.account,0)
                               for a in f.rules.values()) for f in after.fields)):
            raise Held("unknown or unchanged payer")
        options = groups.setdefault(p.account,[None])
        if p in options:
            raise Held("duplicate payer")
        options.append(p)
    bundles = {after.records:frozenset()}
    for records in filings:
        records = tuple(records)
        if len(records)!=len(after.records) or records in bundles:
            raise Held("duplicate or unmatched filing")
        added = set()
        for i,(original,r) in enumerate(zip(after.records,records)):
            if (type(r) is not Record or r.scope!=original.scope or r.through!=end
                    or not set(original.decisions)<=set(r.decisions)):
                raise Held("filing changes historical premises")
            added.update(FiledDecision(i,k,v) for k,v in r.decisions
                         if (k,v) not in original.decisions)
        if not added:
            raise Held("filing adds no decision")
        bundles[records] = frozenset(added)
    # Invert the menu. The full product may be vast, but an admissible
    # combination must have an exact supplied warrant. Compute its position
    # in the original ordering without walking through the missing ones.
    total = len(bundles)*prod(map(len,groups.values()))
    targets = {}
    for index,records in enumerate(bundles):
        target = replace(after,records=records)
        targets[identity(target)] = index,target
    digits = {account:{p.payer:i for i,p in enumerate(options) if p is not None}
              for account,options in groups.items()}
    warrants = {}
    for w in admitted:
        if (type(w) is not Succession or w.before!=baseline.before or not w.source
                or w.practices!=baseline.practices or w.transfers!=baseline.transfers
                or w.after not in targets or tuple(k for k,_ in w.accounts)!=tuple(accounts)):
            continue
        changes = {k:v for k,v in w.accounts if v!=accounts[k]}
        if any(v not in digits.get(k,{}) for k,v in changes.items()):
            continue
        rank = 0
        for k,options in groups.items():
            rank = rank*len(options)+(digits[k][changes[k]] if k in changes else 0)
        index,target = targets[w.after]
        rank = rank*len(bundles)+index
        if rank not in warrants or w.source<warrants[rank][0].source:
            warrants[rank] = w,frozenset(Sponsorship(k,v) for k,v in changes.items())
    warrants[0] = baseline,frozenset()
    yes,no,held = [],[],[]
    for rank in sorted(warrants)[:budget]:
        warrant,selected = warrants[rank]
        _,target = targets[warrant.after]
        records = target.records
        premises = selected|bundles[records]
        try:
            change = revise(before,target,warrant,admitted=admitted,given=given)
            proof = change.inquiry.prospects(demands,given=change.given,
                admitted=change.admitted,withdrawn=withdrawn)
        except Held as exc:
            held.append(Restoration(premises,records,warrant,None,str(exc)))
            continue
        side = yes if proof.security.guaranteed_same==len(demands) else no
        side.append(Restoration(premises,records,warrant,proof,None))
    untested = len(warrants)-len(yes)-len(no)-len(held)
    # Held packages are outside the evaluated domain. No minimality claim
    # on a truncated menu, even if an early package restored the role.
    minimal = None if untested else tuple(
        a for a in yes if not any(b.premises<a.premises for b in yes))
    return Restorations(minimal,tuple(yes),tuple(no),tuple(held),untested,total-len(warrants))


@dataclass(frozen=True)
class PayerNotice:
    account: str
    audience: str
    at: int
    source: str
    via: tuple = ()


@dataclass(frozen=True)
class FundingAlternatives:
    """Matched regimes differing only in sponsorship and the supporting source."""
    warrants: tuple
    circulars: tuple
    correspondence: str


@dataclass(frozen=True)
class JointFunding:
    inquiry: DatedInquiry
    alternatives: FundingAlternatives
    # Each inquiry row identifies the warrant index and original scenario.
    origins: tuple
    admitted: frozenset
    given: tuple


def common_funding(before,after,alternatives,*,admitted,given=()):
    """Keep every rival agreement feasible under one set of office instructions.

    A warranted bulletin reveals only the named payer on that account and
    only upon delivery. A case identifier is never sent to a decision maker.
    """
    from mastra.horizon import Notice

    admitted,given = frozenset(admitted),tuple(given)
    if (type(alternatives) is not FundingAlternatives or alternatives not in admitted
            or not alternatives.correspondence or not alternatives.warrants):
        raise Held("unbound funding alternatives")
    warrants = alternatives.warrants
    if any(type(w) is not Succession for w in warrants):
        raise Held("unmatched funding agreements")
    common = warrants[0]
    changed = set()
    mappings = []
    for w in warrants:
        links = dict(w.accounts)
        if (w.practices!=common.practices or w.transfers!=common.transfers
                or links.keys()!=dict(common.accounts).keys() or links in mappings):
            raise Held("unmatched funding agreements")
        changed.update(k for k,v in w.accounts if v!=dict(common.accounts)[k])
        mappings.append(links)
    cut = before.records[0].through
    for key in changed:
        if any(not any(a.at>cut and a.uses.get(key,0) for a in f.rules.values())
               for f in after.fields):
            raise Held("changed account outside successor expenditure")
    revisions = tuple(revise(before,after,w,admitted=admitted,given=given) for w in warrants)
    if given:
        # The union of scored rows can otherwise look nonempty even when
        # a whole contract conflicts with the historian's private record.
        for index,r in enumerate(revisions):
            if not any(f.scope==p.scope and f._sat(
                    *(f.choices[k]==v for k,v in record.decisions+p.decisions))
                    for f,record in zip(r.inquiry.fields,r.inquiry.records)
                    for p in r.given):
                raise Held(f"no compatible archival case for funding alternative {index}")
    template = revisions[0].inquiry
    origins = tuple((i,j) for i,r in enumerate(revisions) for j in range(len(r.inquiry.fields)))
    notices = [replace(n,contents=n.contents*len(warrants)) for n in template.notices]
    desks = {v for k,v in template.offices if template.fields[0].rules[k].at>cut}
    for c in alternatives.circulars:
        if (type(c) is not PayerNotice or not c.source or c.account not in changed
                or c.audience not in desks or type(c.at) is not int or c.at<=cut
                or any(k not in template.fields[0].rules or not cut<template.fields[0].rules[k].at<c.at
                       for k in c.via)):
            raise Held("unbound payer notice")
        tokens = tuple(mappings[i][c.account] for i,j in origins)
        if not all(type(v) is str and v for v in tokens):
            raise Held("no named payer for notice")
        notices.append(Notice(c.at,c.audience,c.source,tokens,c.via))
    fields = tuple(revisions[i].inquiry.fields[j] for i,j in origins)
    records = tuple(revisions[i].inquiry.records[j] for i,j in origins)
    private = tuple(p for r in revisions for p in r.given)
    evidence = frozenset((*records,*private))
    inquiry = DatedInquiry(fields,template.offices,tuple(notices),
                           _digest(asdict(alternatives)),records,after.budget)
    return JointFunding(inquiry,alternatives,origins,evidence,private)


@dataclass(frozen=True)
class PayerInformation:
    silent: int
    constant: int
    full: int
    # Each solution lists (circular index, payer, payer) distinctions.
    minimal: tuple
    trials: int


def payer_information(joint,demands,*,withdrawn=(),budget=128):
    """Coarsest adequate recodings of the warranted payer circulars.

    Silence removes the channels. A constant message preserves delivery
    and observable absence. All other notices are fixed. These questions
    confer no authority to publish or change an actual bulletin.
    """
    from itertools import combinations
    from mastra.predict import monotone_boundary

    if not demands or type(budget) is not int or budget<1:
        raise ValueError("roles and positive information budget required")
    demands = {r:tuple(map(tuple,paths)) for r,paths in demands.items()}
    withdrawn = tuple(withdrawn)
    q = joint.inquiry
    start = len(q.notices)-len(joint.alternatives.circulars)
    fixed,channels = q.notices[:start],q.notices[start:]
    menu = []
    for i,n in enumerate(channels):
        names = sorted(set(n.contents))
        if len(menu)+len(names)*(len(names)-1)//2>budget:
            raise Held("incomplete payer distinction menu")
        menu.extend((i,a,b) for a,b in combinations(names,2))

    cache = {}
    def score(news):
        if news not in cache:
            if len(cache)>=budget:
                raise Held("incomplete payer information search")
            proof = replace(q,notices=fixed+news).prospects(demands,given=joint.given,
                admitted=joint.admitted,withdrawn=withdrawn)
            cache[news] = proof.security.guaranteed_same
        return cache[news]

    def trial(indices):
        # A forbidden distinction enforces equality. Connected components
        # give the finest permitted local partition. More permissions can
        # only refine it, and a policy can always ignore extra distinctions.
        allowed = set(indices)
        labels = [{x:x for x in n.contents} for n in channels]
        for j,(i,a,b) in enumerate(menu):
            if j in allowed:
                continue
            table = labels[i]
            lo,hi = sorted((table[a],table[b]))
            if lo!=hi:
                for x in table:
                    if table[x]==hi:
                        table[x] = lo
        return score(tuple(replace(n,contents=tuple(table[x] for x in n.contents))
                           for n,table in zip(channels,labels)))

    silent,constant,full = score(()),trial(()),score(channels)
    # An unused permission within a component could be removed without
    # changing the score. Thus minimal passes identify exact partitions.
    good,_,_ = monotone_boundary(tuple(range(len(menu))),trial,lambda n:n==len(demands))
    minimal = tuple(tuple(menu[i] for i in indices) for indices,_ in good)
    return PayerInformation(silent,constant,full,minimal,len(cache))
