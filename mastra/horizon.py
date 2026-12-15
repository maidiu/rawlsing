"""Practical security under different histories and unequal access to news.

The alternatives, decision jurisdictions and means of learning are supplied
premises. Solve for possibility across them, without probabilities or actors.
"""
from dataclasses import dataclass, replace
import z3 as z
from mastra.families import Held
from mastra.field import Record, minimal_hits


@dataclass(frozen=True)
class Notice:
    at: int
    audience: str
    source: str
    # One public content token per history, in declared history order.
    contents: tuple[str,...]
    # Earlier activities required for delivery. Absence at the deadline
    # is itself observable to the specified audience.
    via: tuple[str,...] = ()


@dataclass(frozen=True)
class Strategy:
    controllers: frozenset
    # One feasible contingent implementation per minimal set of controllers.
    # Each row lists its active keys and their original sources.
    branches: tuple


@dataclass(frozen=True)
class Security:
    scope: tuple
    withdrawn: frozenset
    demands: tuple
    # Reach if each history were perfectly known, worst-case count with
    # actual information, then count of the SAME roles secure in every case.
    retrospective: tuple
    guaranteed_count: int
    guaranteed_same: int
    strategies: tuple
    exhaustive: bool
    cuts: tuple | None
    # Performance and retrospective capacities use these rows. The policy
    # witnesses and feasibility constraints still cover the whole horizon.
    cases: tuple
    given: tuple


@dataclass(frozen=True)
class Instruction:
    office: str
    at: int
    key: str
    channels: tuple
    table: tuple

    def decide(self, messages):
        """Local notice indices mapped to tokens, with None for known absence."""
        if set(messages)!=set(self.channels):
            raise Held("incomplete or extraneous local transcript")
        tokens = tuple(messages[i] for i in self.channels)
        for transcript,action in self.table:
            if transcript==tokens:
                return action
        raise Held("unreachable local transcript")


def _instructions(horizon, strategy):
    _,offices,news,_ = horizon.scope
    past = horizon.fields[0].prefix.record.through
    branches = tuple(dict(b) for b in strategy.branches)
    rules = []
    for key,office in offices:
        at = horizon.fields[0].rules[key].at
        if at<=past:
            continue
        channels = tuple(i for i,n in enumerate(news) if n.audience==office and n.at<=at)
        table = {}
        for j,branch in enumerate(branches):
            tokens = tuple(news[i].contents[j] if all(k in branch for k in news[i].via)
                           else None for i in channels)
            if table.setdefault(tokens,key in branch)!=(key in branch):
                raise Held("inconsistent local decisions")
        rules.append(Instruction(office,at,key,channels,tuple(table.items())))
    return tuple(sorted(rules,key=lambda rule:(rule.at,rule.key)))


def _certify(fields, records, news, security, strategy, rules):
    """Seek a defeating past in the original unprojected material theory."""
    offices = dict(security.scope[1])
    future = {k for k in offices if fields[0].rules[k].at>records[0].through}
    if len(rules)!=len(future) or {r.key for r in rules}!=future:
        raise Held("incomplete future jurisdiction")
    for rule in rules:
        channels = tuple(j for j,n in enumerate(news)
                         if n.audience==rule.office and n.at<=rule.at)
        if (rule.office!=offices[rule.key] or rule.at!=fields[0].rules[rule.key].at
                or rule.channels!=channels or len(dict(rule.table))!=len(rule.table)):
            raise Held("unmatched local instruction")
    for i,(f,record) in enumerate(zip(fields,records,strict=True)):
        solver = z.Solver()
        solver.set(timeout=10000)
        # The old future variables witness that the prefix has SOME feasible
        # completion. Test the actual policy by simultaneous substitution.
        material = f.solver.assertions()
        solver.add(*material,*(f.choices[k]==v for k,v in record.decisions))
        x = {k:v for k,v in f.choices.items() if f.rules[k].at<=record.through}
        x.update({k:z.BoolVal(True) for k in f.obligations if k not in x})
        valid = []
        for rule in rules:
            hits,take = [],[]
            for tokens,action in rule.table:
                tests = []
                for j,value in zip(rule.channels,tokens,strict=True):
                    n = news[j]
                    delivered = z.And(*(x[k] for k in n.via))
                    tests.append(z.Not(delivered) if value is None else
                                 z.And(delivered,n.contents[i]==value))
                hit = z.And(*tests)
                hits.append(hit)
                if action:
                    take.append(hit)
            valid.append(z.Or(*hits))
            x[rule.key] = z.Or(*take)
            if not set(f.rules[rule.key].veto)<=strategy.controllers-security.withdrawn:
                valid.append(z.Not(x[rule.key]))
        rename = [(v,x[k]) for k,v in f.choices.items()]
        valid.extend(z.substitute(t,*rename) for t in material)
        scored = z.Or(*(z.And(*(x[k]==v for k,v in r.decisions))
                        for r in security.given if r.scope==f.scope)) if security.given else True
        for _,paths in security.demands:
            hit = z.Or(*(z.And(*(x[k] for k in path)) for path in paths))
            valid.append(z.Implies(scored,hit))
        solver.add(z.Not(z.And(*valid)))
        state = solver.check()
        if state==z.unknown:
            raise Held(solver.reason_unknown())
        if state==z.sat:
            model = solver.model()
            past = tuple(k for k,v in f.choices.items()
                         if f.rules[k].at<=record.through and z.is_true(model.eval(v,model_completion=True)))
            raise Held(f"local implementation fails in scenario {i} after {past}")


@dataclass(frozen=True)
class Prospects:
    """One witness per relevant past state. No assertion of multiplicities."""
    origins: tuple
    witnesses: tuple
    security: Security
    # One certified set of office instructions per successful strategy.
    instructions: tuple


class Horizon:
    """Matched scenarios of the same decision problem.

    Under the supplied correspondence the same choice key has the same
    date, meaning and deciding office in every history. The offices can
    coordinate before uncertainty resolves, then act on local notices only.
    Each Field encodes resolved material constraints, NOT local knowledge.
    """
    @classmethod
    def resume(cls, fields, offices, notices, *, correspondence, records, admitted,
               budget=128):
        """Continue every supplied scenario from independently admitted evidence.

        Notices index the original scenarios. Missing past decisions expand
        uncertainty without creating office knowledge. Delivery via an earlier
        action follows its value in each completion. No source row is dropped.
        """
        return cls._expand(fields,offices,notices,correspondence,records,admitted,budget,None)[0]

    @classmethod
    def prospects(cls, fields, offices, notices, demands, *, correspondence, records,
                  admitted, given=(), withdrawn=(), budget=128, strategy_budget=64,
                  cut_budget=2048):
        """Assess one fixed question without enumerating redundant pasts."""
        fields,records = tuple(fields),tuple(records)
        notices,given,admitted = tuple(notices),tuple(given),frozenset(admitted)
        demands = {r:tuple(map(tuple,paths)) for r,paths in demands.items()}
        retain = {k for paths in demands.values() for path in paths for k in path}
        retain.update(k for n in notices for k in n.via)
        retain.update(k for r in given if type(r) is Record for k,v in r.decisions)
        h,origins = cls._expand(fields,offices,notices,correspondence,records,admitted,budget,retain)
        security = h.assess(demands,given=given,admitted=admitted,withdrawn=withdrawn,
                            budget=strategy_budget,cut_budget=cut_budget)
        instructions = []
        for strategy in security.strategies:
            rules = _instructions(h,strategy)
            _certify(fields,records,notices,security,strategy,rules)
            instructions.append(rules)
        return Prospects(origins,tuple(f.prefix for f in h.fields),security,tuple(instructions))

    @classmethod
    def _expand(cls,fields,offices,notices,correspondence,records,admitted,budget,retain):
        fields,records,notices = tuple(fields),tuple(records),tuple(notices)
        admitted = frozenset(admitted)
        if (not fields or len(fields)!=len(records) or type(budget) is not int
                or any(len(n.contents)!=len(fields) for n in notices)):
            raise Held("unmatched evidence or notice rows")
        expanded,origins = [],[]
        for i,(f,record) in enumerate(zip(fields,records)):
            branches = f._prefixes(record,admitted,budget-len(expanded),retain)
            expanded.extend(branches)
            origins.extend([i]*len(branches))
        news = tuple(replace(n,contents=tuple(n.contents[i] for i in origins)) for n in notices)
        return cls(expanded,offices,news,correspondence=correspondence),tuple(origins)

    def __init__(self, fields, offices, notices, *, correspondence):
        fields,notices = tuple(fields),tuple(notices)
        if not fields or not correspondence:
            raise Held("explicit historical alternatives and correspondence required")
        first = fields[0]
        keys = first.rules.keys()
        # Keep the original jurisdiction for old notices. Past choices are
        # evidence, outside the prospective policy and its withdrawal cuts.
        through = first.prefix.record.through if first.prefix else None
        jurisdiction = keys-first.obligations
        free = {k for k in jurisdiction if through is None or first.rules[k].at>through}
        if set(offices)!=jurisdiction or not all(offices.values()):
            raise Held("decision jurisdiction required")
        for f in fields:
            if (f.unknown or f.obligations!=first.obligations or f.rules.keys()!=keys
                    or (f.prefix.record.through if f.prefix else None)!=through
                    or any(f.rules[k].at!=first.rules[k].at for k in keys)):
                raise Held("unmatched choices, commitments or unresolved history")
        for n in notices:
            if (not n.source or n.audience not in offices.values() or
                    len(n.contents)!=len(fields) or not all(type(c) is str and c for c in n.contents)
                    or any(k not in keys or first.rules[k].at>=n.at for k in n.via)):
                raise Held("unbound notice or delivery too late")
        self.fields = fields
        self.scope = (tuple(f.scope for f in fields),tuple(sorted(offices.items())),
                      notices,correspondence)
        self.solver = z.Solver()
        self.solver.set(timeout=10000)
        self.rows = []
        self.controls = {}
        for f in fields:
            # Reuse the actual joint resource, timing and admission constraints.
            x = {k:z.FreshBool("course") for k in keys}
            rename = [(f.choices[k],x[k]) for k in keys]
            self.solver.add(*(z.substitute(t,*rename) for t in f.solver.assertions()))
            self.rows.append(x)
            for k in free:
                for v in f.rules[k].veto:
                    self.controls.setdefault(v,[]).append(x[k])
        self.controls = {v:z.Or(*xs) for v,xs in self.controls.items()}
        # One shared decision function per activity. Congruence forces
        # equal choices on equal local transcripts, including nondelivery.
        # A finite assignment satisfying pairwise agreement extends to such
        # a function by assigning arbitrary values on unreachable inputs.
        messages = []
        for n in notices:
            codes = {token:i+1 for i,token in enumerate(dict.fromkeys(n.contents))}
            messages.append(tuple(
                z.If(z.And(*(row[a] for a in n.via)),codes[token],0)
                if n.via else z.IntVal(codes[token])
                for row,token in zip(self.rows,n.contents)))
        for k in free:
            known = [column for n,column in zip(notices,messages)
                     if n.audience==offices[k] and n.at<=first.rules[k].at]
            if not known:
                self.solver.add(*(row[k]==self.rows[0][k] for row in self.rows[1:]))
                continue
            decide = z.FreshFunction(*([z.IntSort()]*len(known)),z.BoolSort())
            self.solver.add(*(row[k]==decide(*(column[i] for column in known))
                              for i,row in enumerate(self.rows)))
        if not self._sat():
            raise Held("incompatible historical premises")

    def _sat(self,*args):
        result = self.solver.check(*args)
        if result==z.unknown:
            raise Held(self.solver.reason_unknown())
        return result==z.sat

    @staticmethod
    def _check_archive(fields,through,given,admitted):
        for r in given:
            if (type(r) is not Record or r.scope not in fields or not r.source
                    or type(r.through) is not int or r.through!=through
                    or r not in admitted):
                raise Held("unbound archival condition")
            f = fields[r.scope]
            if (len(dict(r.decisions))!=len(r.decisions)
                    or any(k not in f.rules or f.rules[k].at>r.through or type(v) is not bool
                           for k,v in r.decisions)):
                raise Held("invalid archival decision")

    def cases(self, given=(), *, admitted=()):
        """Rows compatible with any listed archival alternative at this cut.

        This restricts the question scored, never the policy's information.
        Each Record refers to its original Field before prefix expansion.
        """
        given = tuple(given)
        if not given:
            return tuple(range(len(self.fields)))
        fields = {f.prefix.record.scope:f for f in self.fields if f.prefix}
        if not fields:
            raise Held("unbound archival condition")
        self._check_archive(fields,self.fields[0].prefix.record.through,given,admitted)
        selected = set()
        for r in given:
            selected.update(i for i,a in enumerate(self.fields) if a.prefix.record.scope==r.scope
                            and all((k in a.prefix.occurred)==v for k,v in r.decisions))
        if not selected:
            raise Held("no compatible archival case")
        return tuple(sorted(selected))

    def assess(self, demands, *, withdrawn=(), budget=64, cut_budget=2048,
               given=(), admitted=()):
        """Each role has alternative conjunctions as in Field.capacity.
        Cuts here defeat the joint guarantee, not necessarily each role.
        """
        if not demands or type(budget) is not int or budget<1:
            raise ValueError("roles and positive strategy budget required")
        demands = {r:tuple(tuple(path) for path in paths) for r,paths in demands.items()}
        withdrawn = frozenset(withdrawn)
        given = tuple(given)
        cases = self.cases(given,admitted=frozenset(admitted))
        known = tuple(self.fields[i].capacity(demands,withdrawn=withdrawn)[0] for i in cases)
        rows = [tuple(z.Or(*(z.And(*(x[k] for k in path)) for path in paths))
                      for paths in demands.values()) for x in (self.rows[i] for i in cases)]
        same = tuple(z.And(*column) for column in zip(*rows))

        def maximum(groups):
            lo,hi = 0,min(known)
            while lo<hi:
                n = (lo+hi+1)//2
                if self._sat(*(z.AtLeast(*group,n) for group in groups)):
                    lo = n
                else:
                    hi = n-1
            return lo

        def deny(names):
            return [z.Not(self.controls[v]) for v in names if v in self.controls]
        def used():
            m = self.solver.model()
            return frozenset(v for v,expr in self.controls.items()
                             if z.is_true(m.eval(expr,model_completion=True)))

        self.solver.push()
        try:
            self.solver.add(*deny(withdrawn))
            if not self._sat():
                raise Held("inconsistent withdrawal premise")
            count = maximum(rows)
            stable = maximum([same]) if count else 0
            strategies = []
            complete = True
            cuts = None
            if stable==len(demands):
                self.solver.add(*same)
                while self._sat():
                    if len(strategies)>=budget:
                        complete = False
                        break
                    # Remove entire controllers, allowing a different policy.
                    # Minimize dependence, not activity count or cost.
                    keep = used()
                    for v in sorted(keep):
                        if self._sat(*deny((self.controls.keys()-keep)|{v})):
                            keep = used()
                    if not self._sat(*deny(self.controls.keys()-keep)):
                        raise Held("lost strategy witness")
                    model = self.solver.model()
                    branches = tuple(tuple((k,f.rules[k].source) for k,t in x.items()
                                     if z.is_true(model.eval(t,model_completion=True)))
                                     for f,x in zip(self.fields,self.rows))
                    strategies.append(Strategy(keep,branches))
                    self.solver.add(z.Or(*deny(keep)))
                if complete:
                    cuts = minimal_hits([s.controllers for s in strategies],cut_budget)
            return Security(self.scope,withdrawn,tuple(demands.items()),known,count,stable,
                            tuple(strategies),complete,cuts,cases,given)
        finally:
            self.solver.pop()


@dataclass(frozen=True)
class DatedInquiry:
    """Inputs for separate role projections with a common reference past."""
    fields: tuple
    offices: tuple
    notices: tuple
    correspondence: str
    records: tuple
    budget: int = 128

    def __post_init__(self):
        if len(dict(self.offices))!=len(self.offices):
            raise Held("duplicate office jurisdiction")

    def reference(self, *, given=(), admitted):
        """First scored past in full expansion order, independent of roles."""
        given,admitted = tuple(given),frozenset(admitted)
        if (not self.fields or len(self.fields)!=len(self.records)
                or any(type(r) is not Record or r.through!=self.records[0].through
                       or r.scope!=f.scope or r not in admitted
                       for f,r in zip(self.fields,self.records))):
            raise Held("unmatched history records")
        Horizon._check_archive({f.scope:f for f in self.fields},self.records[0].through,
                               given,admitted)
        for f,r in zip(self.fields,self.records):
            alternatives = [a.decisions for a in given if a.scope==f.scope] if given else [()]
            if alternatives:
                rows = f._prefixes(r,admitted,1,None,first_matching=alternatives)
                if rows:
                    return rows[0]
        raise Held("no compatible archival case")

    def prospects(self, demands, *, given, admitted, withdrawn):
        return Horizon.prospects(self.fields,dict(self.offices),self.notices,demands,
                                 correspondence=self.correspondence,records=self.records,
                                 admitted=admitted,given=given,withdrawn=withdrawn,budget=self.budget)
