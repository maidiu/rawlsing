"""Exact fine-support accounting for B186 deterministic abstractions.

Retained-probe transport does not transport evidence to another context.
Weights here count fine assignments within a declared model, not people or
probabilities. Retiring an evidenced probe can enlarge compatible support.
"""
from collections import Counter
from dataclasses import asdict, dataclass, replace
from math import prod
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical, digest
from B186_MECHANISM_QUOTIENT import Proposal, QuotientHold, compare


_EXCLUSIVE = {'SUPPORTED_ONLY': True, 'COUNTERSUPPORTED_ONLY': False}
_GRADES = (*_EXCLUSIVE,'CONFLICTED','UNRESOLVED')


@dataclass(frozen=True)
class Audit:
    source: str
    proposal: str
    target: object
    rows: tuple
    grade: str
    identity: str


def _matches(vector, required):
    return all(dict(vector)[k] == v for k,v in required.items())


def _account(proposal, fine_candidates, source_labels, coarse_census, *, world_cap=32768):
    # Coarse census is the complete unconditioned owner enumeration, not
    # independently observed target support. Fine candidates are replayed.
    if (type(proposal) is not Proposal or proposal.packet is None or type(world_cap) is not int
            or not 1 <= world_cap <= 32768):
        raise QuotientHold('exact bounded deterministic quotient required')
    pm = {p.fine:p.coarse for p in proposal.design.probes if p.coarse is not None}
    retired = {p.fine for p in proposal.design.probes if p.coarse is None}
    if set(source_labels) != set(pm)|retired or any(x not in _GRADES for x in source_labels.values()):
        raise QuotientHold('changed source probe grade census')
    required = {v:_EXCLUSIVE[source_labels[k]] for k,v in pm.items() if source_labels[k] in _EXCLUSIVE}
    lost_constraints = tuple(sorted((k,source_labels[k]) for k in retired if source_labels[k] in _EXCLUSIVE))
    weights = {}
    for n,v,groups in proposal.fibers:
        weights.setdefault(n,{})[v] = {coarse:len(fine) for coarse,fine in groups}
    fine = tuple(map(json.loads,fine_candidates)); names = tuple(x['name'] for x in fine)
    if tuple(n for n,_ in coarse_census) != names or set(weights) != set(names):
        raise QuotientHold('changed quotient rival census')
    out = []; spent = 0
    for row,(name,worlds) in zip(fine,coarse_census):
        domain = weights[name]; expected = prod(len(d) for d in domain.values()); spent += expected
        if spent > world_cap or len(worlds) != expected:
            raise QuotientHold('incomplete or overbudget quotient world census')
        seen = set(); weighted = Counter(); coarse = Counter(); fine_projection = Counter(); total = 0
        for assignment,vector in worlds:
            if (tuple(sorted(assignment)) != assignment or len(assignment) != len(domain)
                    or set(dict(assignment)) != set(domain) or assignment in seen
                    or any(v not in domain[k] for k,v in assignment)
                    or tuple(sorted(vector)) != vector or len(vector) != len(pm)
                    or set(dict(vector)) != set(pm.values()) or any(type(v) is not bool for _,v in vector)):
                raise QuotientHold('invalid or duplicate coarse world')
            seen.add(assignment); multiplicity = prod(domain[k][v] for k,v in assignment); total += multiplicity
            if _matches(vector,required):
                weighted[vector] += multiplicity; coarse[vector] += 1
        if total != row['worlds'] or total != prod(sum(d.values()) for d in domain.values()):
            raise QuotientHold('fine world multiplicity not conserved')
        for vector,n,_ in row['joint_predictions']:
            if set(dict(vector)) != set(source_labels) or len(vector) != len(source_labels) or type(n) is not int or n<1:
                raise QuotientHold('invalid source joint prediction vector')
            key = tuple(sorted((pm[k],v) for k,v in vector if k in pm))
            fine_projection[key] += n
        if sum(fine_projection.values()) != row['compatible']:
            raise QuotientHold('source compatible support not conserved')
        if any(n>weighted[v] for v,n in fine_projection.items()) or (not lost_constraints and fine_projection!=weighted):
            raise QuotientHold('quotient does not conserve fine retained support')
        cells = tuple((v,coarse[v],weighted[v],fine_projection[v],weighted[v]-fine_projection[v])
                      for v in sorted(set(weighted)|set(fine_projection)))
        out.append((name,expected,total,sum(coarse.values()),sum(weighted.values()),
                    sum(fine_projection.values()),lost_constraints,cells))
    return tuple(out)


def _owner_census(proposal, target, admitted):
    from B179_COMMON_STRUCTURAL_BRIDGE import _compile, _unwrap
    from UNIVERSAL_STRUCTURAL_EXPLANATION import abduce, _evaluate
    packet = json.loads(proposal.packet); labels = {k:'UNRESOLVED' for k,_ in target.labels}
    models = _compile(packet,labels,target.scope,target.scope.inquiry_pin,admitted,target.limits)
    out = []
    for name,owner,aliases,_,count in models:
        worlds = abduce(owner,{},max_worlds=count)
        if not worlds.complete or worlds.worlds_checked!=count or len(worlds.compatible_exogenous)!=count:
            raise QuotientHold('incomplete owner quotient background enumeration')
        rows = []
        for world in worlds.compatible_exogenous:
            state = _evaluate(owner,dict(world),{})
            rows.append((tuple(sorted((k,_unwrap(v)) for k,v in world)),
                         tuple((p,state[a]==canonical('yes')) for p,a in aliases)))
        out.append((name,tuple(rows)))
    return tuple(out)


def audit(proposal, predecessor, source_fabric, target_inquiry, target_fabric, target_scope,
          *, source_admitted, admitted, row_cap=65536):
    target = compare(proposal,predecessor,source_fabric,target_inquiry,target_fabric,target_scope,
                     source_admitted=source_admitted,admitted=admitted,row_cap=row_cap)
    rows = _account(proposal,predecessor.candidates,dict(predecessor.labels),
                    _owner_census(proposal,target,admitted),world_cap=predecessor.limits.worlds)
    r = Audit(predecessor.identity,proposal.identity,target,rows,
              'EXACT_FINE_MULTIPLICITY_AUDIT_NOT_POOLED_EMPIRICAL_EVIDENCE_OR_PROBABILITY','')
    return replace(r,identity=digest({k:v for k,v in asdict(r).items() if k!='identity'}))


def verify(r,proposal,predecessor,source_fabric,target_fabric,*,source_admitted,admitted,row_cap=65536):
    if type(r) is not Audit or r!=audit(proposal,predecessor,source_fabric,r.target.inquiry,target_fabric,r.target.scope,
            source_admitted=source_admitted,admitted=admitted,row_cap=row_cap):
        raise QuotientHold('changed weighted abstraction support audit')
    return r
