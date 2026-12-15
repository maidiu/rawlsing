"""Separate composition, practice and reporting changes in qualified model laws.

No causal identification, respondent transport, population inference or native
source issuance. The dated Field record and its hypothetical staffing relation
constrain each law independently. A comparison is not a reconstructed history.
"""
from dataclasses import dataclass
from itertools import product
from C35_TARGET_FAMILY import capture, Snapshot
from mastra.families import Event, Held, Inconsistent


@dataclass(frozen=True)
class AxisMap:
    local: str
    values: tuple
    warrant: str


@dataclass(frozen=True)
class Arm:
    snapshot: Snapshot
    record: object
    model: object
    tick: int
    axes: tuple[AxisMap, ...]  # position, practice, report, in this order
    warrant: str


@dataclass(frozen=True)
class Premise:
    arms: tuple[Arm, Arm]
    warrant: str  # explicit comparative hypothesis; no actual respondent join


@dataclass(frozen=True)
class Pattern:
    composition_changed: bool
    practice_changed: bool
    practice_unmatched: bool
    reporting_changed: bool
    reporting_unmatched: bool


@dataclass(frozen=True)
class Witness:
    pattern: Pattern
    arms: tuple  # compatible local count projection, prefix, assignment


@dataclass(frozen=True)
class Reading:
    premise: Premise
    alternatives: tuple[Witness, ...]
    packages: tuple
    counterexamples: tuple
    cells: int
    identification: str
    grade: str = 'HYPOTHETICAL_COMPARATIVE_LAWS__NOT_CAUSAL_IDENTIFICATION'


def compare(studies, fields, premise, *, admitted, offers=(), history_budget=128,
            pattern_budget=32, budget=128, cell_budget=65536):
    import sys
    import z3 as z
    from mastra.families import _system, separating_sets
    from mastra.participation import _bind, _slots, _assignment, _validate_record, _check, _counts
    studies, fields, admitted = tuple(studies), tuple(fields), frozenset(admitted)
    offers = tuple(dict.fromkeys((i, tuple(q)) for i,q in offers))
    if (type(premise) is not Premise or premise not in admitted or not premise.warrant
            or len(premise.arms)!=2 or len(studies)!=2 or len(fields)!=2
            or any(type(a) is not Arm or not a.warrant or type(a.tick) is not int
                   or len(a.axes)!=3 or a.record not in admitted or a.model not in admitted
                   for a in premise.arms)
            or premise.arms[0].tick>=premise.arms[1].tick
            or any(type(n) is not int or n<1 for n in (history_budget,pattern_budget,budget,cell_budget))):
        raise Held('unadmitted dated comparative premise')
    native=getattr(sys.modules.get('mastra.inquiry'),'Study',None)
    if native is not None and any(isinstance(s,native) for s in studies):
        raise Held('native comparison needs incumbent source qualification; use admitted modeled families')
    contexts=[]; frames=set(); common=None
    for i,(s,f,a) in enumerate(zip(studies,fields,premise.arms)):
        if capture(s)!=a.snapshot: raise Held('changed comparative evidence')
        basis,domains,bounds=s.evidence()
        if not basis.frame or basis.frame[0] in frames:
            raise Held('distinct dated frame identities required; no respondent transport')
        frames.add(basis.frame[0])
        _validate_record(f,a.record,admitted)
        focus=_bind(s,f,a.model,basis,domains)
        if any(f.rules[l.activity].at>a.record.through for l in a.model.links):
            raise Held('prospective link cannot constrain a recorded comparison')
        names=tuple(m.local for m in a.axes)
        if len(set(names))!=3 or not set(names)<=domains.keys():
            raise Held('unbound comparison axis')
        codes=[]
        for m in a.axes:
            values=dict(m.values)
            if (type(m) is not AxisMap or not m.warrant or len(values)!=len(m.values)
                    or set(values)!=set(domains[m.local]) or len(set(values.values()))!=len(values)):
                raise Held('comparison requires exact bijective coding')
            codes.append(values)
        target=tuple(frozenset(m.values()) for m in codes)
        if common is None: common=target
        if target!=common or target[1:]!=(frozenset({0,1}),frozenset({0,1})):
            raise Held('unmatched comparison domains; binary practice and report required')
        local_offers=tuple(q for j,q in offers if i==j)
        for q in local_offers:
            s._roles(q)
            if not q or not set(q)<=domains.keys(): raise Held('unbound comparative offer')
        worlds=f.prefixes(a.record,admitted=admitted,budget=history_budget)
        if not worlds: raise Held('record has no independent material alternative')
        contexts.append((s,f,a,basis,domains,bounds,names,codes,focus,local_offers,worlds))
    if any(type(i) is not int or i not in (0,1) for i,_ in offers): raise Held('unbound comparison arm')
    size=0; assignments=0
    def compile_pair(solver):
        nonlocal size,assignments
        local=[]; margins={}
        for i,(_,f,a,basis,domains,bounds,names,codes,focus,qs,worlds) in enumerate(contexts):
            joint=tuple(dict.fromkeys((*focus,*names)))
            questions=tuple(Event(q,frozenset()) for q in (joint,names,*qs))
            rules,marginal,_,cost,_=_system(domains,basis,bounds,questions,cell_budget-size)
            size+=cost
            table=marginal(joint)
            # Owner Field uses local activity symbol names; never combine those
            # raw assertions across independent arms. Expand actual prefixes
            # separately, then use fresh selectors for their existential choice.
            chosen=tuple(z.FreshBool('history') for _ in worlds)
            rules.append(z.Sum([z.If(v,1,0) for v in chosen])==1)
            choices={k:z.Or(*(v for v,w in zip(chosen,worlds) if k in w.prefix.occurred))
                     for k in f.rules}
            slots=_slots(f,a.model,joint,table)
            assignments+=len(slots)*len(table)
            if assignments>cell_budget: raise Held('comparative assignment budget exceeded')
            placed,usage=_assignment(rules,choices,{r:[(k,c,True) for k,c in links]
                                                  for r,links in slots.items()},table)
            solver.add(*rules,*(usage[c]<=table[c] for c in table))
            p={tuple(m[v] for m,v in zip(codes,c)):t for c,t in marginal(names).items()}
            local.append((p,table,chosen,worlds,placed))
            margins.update(((i,q),marginal(q)) for q in qs)
        return local,margins
    def flags(local):
        left,right=(row[0] for row in local)
        def mass(t,where): return z.Sum([v for c,v in t.items() if where(c)])
        n,m=(x[3].frame[1] for x in contexts)
        pos=[]; practice=[]; pm=[]; report=[]; rm=[]
        def contrast(a,b,d,e,changed,unmatched):
            changed.append(z.And(d>0,e>0,a*e!=b*d))
            unmatched.append(z.Or(z.And(d==0,e>0),z.And(d>0,e==0)))
        for k in sorted(common[0],key=repr):
            d=mass(left,lambda c:c[0]==k); e=mass(right,lambda c:c[0]==k)
            pos.append(d*m!=e*n)
            contrast(mass(left,lambda c:c[:2]==(k,1)),mass(right,lambda c:c[:2]==(k,1)),d,e,practice,pm)
            for a in (0,1):
                d=mass(left,lambda c:c[:2]==(k,a)); e=mass(right,lambda c:c[:2]==(k,a))
                contrast(left[k,a,1],right[k,a,1],d,e,report,rm)
        return tuple(z.Or(*x) for x in (pos,practice,pm,report,rm))
    def truth(model,t): return z.is_true(model.eval(t,model_completion=True))
    def witness(local,fs,model):
        rows=[]
        for p,table,chosen,worlds,placed in local:
            actual=[w.prefix for v,w in zip(chosen,worlds) if truth(model,v)]
            if len(actual)!=1: raise Held('unresolved compatible material prefix')
            rows.append((_counts(p,model),actual[0],{r:c for r,row in placed.items()
                                                   for c,v in row.items() if truth(model,v)}))
        return Witness(Pattern(*(truth(model,t) for t in fs)),tuple(rows))
    solver=z.Solver(); solver.set(timeout=10000)
    local,margins=compile_pair(solver); fs=flags(local)
    alternatives=[]
    while _check(solver)==z.sat:
        if len(alternatives)>=pattern_budget: raise Held('incomplete comparative pattern search')
        model=solver.model(); w=witness(local,fs,model); alternatives.append(w)
        solver.add(z.Or(*(t!=truth(model,t) for t in fs)))
    if not alternatives: raise Inconsistent('no law supports the independent recorded premises')
    packages=(); rejected=()
    if len(alternatives)>1 and offers:
        s=z.Solver(); s.set(timeout=10000)
        u,a=compile_pair(s); v,b=compile_pair(s); x,y=flags(u),flags(v)
        s.add(z.Or(*(l!=r for l,r in zip(x,y))))
        agreed=tuple(z.And(*(a[q][c]==b[q][c] for c in a[q])) for q in offers)
        rejected,sets,_=separating_sets(s,agreed,lambda m:(witness(u,x,m),witness(v,y,m)),budget)
        if sets is None: raise Held('incomplete comparative observation separation')
        packages=tuple(tuple(offers[i] for i in sorted(keys)) for keys in sets)
    if any(capture(s)!=a.snapshot for s,a in zip(studies,premise.arms)):
        raise Held('changed comparative evidence during inquiry')
    identification = ('ALREADY_IDENTIFIED' if len(alternatives)==1 else
                      'SUFFICIENT_OFFERS' if packages else
                      'NO_SUFFICIENT_OFFER' if offers else 'OBSERVATIONS_NOT_REQUESTED')
    return Reading(premise,tuple(alternatives),packages,rejected,size,identification)
