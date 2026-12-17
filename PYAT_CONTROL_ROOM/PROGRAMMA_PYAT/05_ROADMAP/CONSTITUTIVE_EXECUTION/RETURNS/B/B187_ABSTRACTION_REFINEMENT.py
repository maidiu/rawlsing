"""Counterexample-guided conceptual refinement of B186 abstractions.

Compute the coarsest per-variable refinement of admitted finite partitions
that preserves all equations and retained probes. New distinctions are
proposals, not admitted meanings. Retired probes remain retired explicitly.
"""
from dataclasses import asdict, dataclass, replace
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical, digest
from B186_MECHANISM_QUOTIENT import QuotientHold, _construct


@dataclass(frozen=True)
class Refinement:
    proposal: str
    partitions: tuple
    rounds: tuple
    work: int
    grade: str
    identity: str


def _refine(packet, bindings, predecessor, design, admitted, *, work_cap=2000000):
    if type(work_cap) is not int or not 1 <= work_cap <= 10000000:
        raise QuotientHold('invalid refinement work budget')
    proposal = _construct(packet,bindings,predecessor,design,admitted)
    maps = {}; originals = {}; spent = 0; rounds = []
    for p in design.partitions:
        k = p.rival,p.variable; groups = {}
        for c in p.cells:
            groups.setdefault(c.coarse,[]).append(c.fine)
        originals[k] = tuple(sorted((c,tuple(sorted(v))) for c,v in groups.items()))
        maps[k] = {a:group for _,group in originals[k] for a in group}
    retained = {p.fine for p in design.probes if p.coarse is not None}

    def charge(n):
        nonlocal spent
        spent += n
        if spent > work_cap:
            raise QuotientHold('unsearched conceptual refinement work budget')

    while True:
        signatures = {k:{a:{} for a in m} for k,m in maps.items()}
        charge(sum(len(m) for m in maps.values()))
        for b in bindings:
            if b.probe not in retained:
                continue
            k = b.rival,b.variable; selected = set(b.values_json)
            charge(len(maps[k]))
            for a in maps[k]:
                signatures[k][a]['probe',b.probe] = a in selected
        for r in packet['rivals']:
            n = r['name']
            for e in r['equations']:
                target = n,e['target']; parents = tuple((n,p) for p in e['parents'])
                charge(len(e['table'])*(1+len(parents)))
                for inputs,output in e['table']:
                    xs = tuple(canonical(x) for x in inputs); y = maps[target][canonical(output)]
                    for i,k in enumerate(parents):
                        signatures[k][xs[i]]['equation',e['target'],i,xs[:i]+xs[i+1:]] = y
        next_maps = {}; changes = []
        for k,m in sorted(maps.items()):
            groups = {}
            for a,block in sorted(m.items()):
                signature = tuple(sorted(signatures[k][a].items()))
                charge(1+len(signature))
                groups.setdefault(block,{}).setdefault(signature,[]).append(a)
            next_maps[k] = {}
            for block,split in sorted(groups.items()):
                new = tuple(sorted(tuple(sorted(v)) for v in split.values()))
                for group in new:
                    for a in group:
                        next_maps[k][a] = group
                if len(new) > 1:
                    first = new[0][0]; witnesses = []
                    for group in new[1:]:
                        other = group[0]; left = signatures[k][first]; right = signatures[k][other]
                        # Total fine equations give identical signature-key censuses.
                        charge(len(left)+len(right))
                        if set(left) != set(right):
                            raise QuotientHold('incomplete mechanism signature census')
                        reason = next(t for t in sorted(left) if left[t] != right[t])
                        witnesses.append((first,other,reason,left[reason],right[reason]))
                    changes.append((*k,block,new,tuple(witnesses)))
        if not changes:
            break
        rounds.append(tuple(changes)); maps = next_maps
    partitions = tuple((*k,tuple((coarse,tuple(sorted({maps[k][a] for a in group})))
                                  for coarse,group in blocks)) for k,blocks in sorted(originals.items()))
    grade = 'STABLE_REFINEMENT_PROPOSAL_NOT_ADMITTED_CONCEPT_OR_CAUSAL_AUTHORITY'
    r = Refinement(proposal.identity,partitions,tuple(rounds),spent,grade,'')
    return replace(r,identity=digest({k:v for k,v in asdict(r).items() if k!='identity'}))


def propose(predecessor,fabric,design,*,source_admitted,admitted,work_cap=2000000):
    from B179_COMMON_STRUCTURAL_BRIDGE import verify
    verify(predecessor,fabric,admitted=source_admitted)
    return _refine(json.loads(predecessor.packet),predecessor.scope.bindings,predecessor.identity,
                   design,admitted,work_cap=work_cap)


def verify(r,predecessor,fabric,design,*,source_admitted,admitted,work_cap=2000000):
    if type(r) is not Refinement or r!=propose(predecessor,fabric,design,source_admitted=source_admitted,
                                             admitted=admitted,work_cap=work_cap):
        raise QuotientHold('changed refinement proposal')
    return r
