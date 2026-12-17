"""Many-to-one conceptual abstraction of a verified B179 finite mechanism.

A deterministic quotient exists only when every fine equation and every
retained probe is constant on the proposed fibers. Failed abstractions retain
counterexamples, not an invented coarse law. No pooling or causal promotion.
"""
from dataclasses import asdict, dataclass, replace
from itertools import product
from math import prod
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical, digest


class QuotientHold(ValueError):
    pass


@dataclass(frozen=True)
class Cell:
    fine: str
    coarse: str
    warrant: str


@dataclass(frozen=True)
class Partition:
    rival: str
    variable: str
    target: str
    meaning: str
    cells: tuple[Cell, ...]
    warrant: str


@dataclass(frozen=True)
class ProbeMap:
    fine: str
    coarse: str | None
    warrant: str


@dataclass(frozen=True)
class Design:
    predecessor: str
    partitions: tuple[Partition, ...]
    probes: tuple[ProbeMap, ...]
    warrant: str


@dataclass(frozen=True)
class Proposal:
    design: Design
    packet: str | None
    bindings: tuple
    fibers: tuple
    retired: tuple
    obstructions: tuple
    grade: str
    identity: str


def _text(s):
    return type(s) is str and bool(s.strip()) and len(s) <= 4096


def _pin(s):
    if not _text(s):
        raise QuotientHold('canonical typed value required')
    try:
        if canonical(json.loads(s)) != s:
            raise QuotientHold('noncanonical typed value')
    except (ValueError, RecursionError) as e:
        raise QuotientHold('invalid typed value') from e
    return s


def _identity(r):
    return replace(r, identity=digest({k:v for k,v in asdict(r).items() if k != 'identity'}))


def _construct(packet, source_bindings, predecessor, design, admitted, row_cap=65536):
    # Source packet/bindings are from the replayed B179 predecessor.
    if (type(design) is not Design or type(admitted) is not tuple or design not in admitted
            or design.predecessor != predecessor or not _text(design.warrant)
            or type(design.partitions) is not tuple or not 1 <= len(design.partitions) <= 512
            or type(design.probes) is not tuple or not 1 <= len(design.probes) <= 16
            or type(row_cap) is not int or not 1 <= row_cap <= 65536):
        raise QuotientHold('unadmitted or unbounded quotient design')
    domains = {(r['name'],v['name']):tuple(canonical(x) for x in v['domain'])
               for r in packet['rivals'] for v in r['variables']}
    parts = {}; maps = {}; destinations = set()
    for p in design.partitions:
        if (type(p) is not Partition or p not in admitted or not all(_text(x) for x in
                (p.rival,p.variable,p.target,p.meaning,p.warrant)) or p.target.startswith('@probe:')
                or (p.rival,p.variable) not in domains or (p.rival,p.variable) in parts
                or (p.rival,p.target) in destinations or type(p.cells) is not tuple
                or len(p.cells) != len(domains[p.rival,p.variable])):
            raise QuotientHold('unadmitted or duplicate variable partition')
        key = p.rival,p.variable; m = {}
        for c in p.cells:
            if type(c) is not Cell or c not in admitted or not _text(c.warrant):
                raise QuotientHold('unadmitted partition cell')
            a,b = _pin(c.fine),_pin(c.coarse)
            if a in m:
                raise QuotientHold('nonfunctional partition')
            m[a] = b
        if set(m) != set(domains[key]):
            raise QuotientHold('partition does not cover exact fine domain')
        parts[key] = p; maps[key] = m; destinations.add((p.rival,p.target))
    if set(parts) != set(domains):
        raise QuotientHold('incomplete variable partition census')
    old_probes = {b.probe for b in source_bindings}; probes = {}; retained = set()
    for p in design.probes:
        if (type(p) is not ProbeMap or p not in admitted or not _text(p.fine) or p.fine not in old_probes
                or p.fine in probes or not _text(p.warrant)
                or (p.coarse is not None and (not _text(p.coarse) or p.coarse in retained))):
            raise QuotientHold('unadmitted or ambiguous probe disposition')
        probes[p.fine] = p.coarse
        if p.coarse is not None:
            retained.add(p.coarse)
    if set(probes) != old_probes or not retained:
        raise QuotientHold('exact probe census and at least one retained probe required')
    fibers = []; obstructions = []; rivals = []; bindings = []; retired = []; work = 0
    for r in packet['rivals']:
        n = r['name']; variables = []; equations = []; targets = {e['target'] for e in r['equations']}
        for v in r['variables']:
            k = n,v['name']; m = maps[k]; p = parts[k]
            groups = tuple((b,tuple(sorted(a for a,x in m.items() if x == b))) for b in sorted(set(m.values())))
            variables.append(dict(name=p.target,meaning=p.meaning,domain=[json.loads(b) for b,_ in groups]))
            if v['name'] not in targets:
                fibers.append((n,p.target,groups))
        for e in r['equations']:
            k = n,e['target']; parents = tuple((n,x) for x in e['parents']); table = {}
            work += len(e['table'])
            if work > row_cap:
                raise QuotientHold('unsearched mechanism quotient row budget')
            for inputs, output in e['table']:
                a = tuple(canonical(x) for x in inputs); y = canonical(output)
                b = tuple(maps[p][x] for p,x in zip(parents,a)); z = maps[k][y]
                if b in table and table[b][0] != z:
                    old,old_input,old_output = table[b]
                    obstructions.append(('EQUATION_NOT_CONGRUENT',n,e['target'],b,old_input,old_output,a,y,old,z))
                else:
                    table.setdefault(b,(z,a,y))
            expected = prod(len(set(maps[p].values())) for p in parents)
            if len(table) != expected:
                raise QuotientHold('incomplete coarse mechanism table')
            equations.append(dict(target=parts[k].target,parents=[parts[p].target for p in parents],
                table=[[[json.loads(x) for x in b],json.loads(z)] for b,(z,_,_) in sorted(table.items())]))
        rivals.append(dict(name=n,account=r['account'],variables=variables,equations=equations))
    for b in source_bindings:
        k = b.rival,b.variable; m = maps[k]; selected = set(b.values_json)
        if probes[b.probe] is None:
            retired.append((b.rival,b.probe,b.variable,b.values_json))
            continue
        grouped = {}
        for a,c in sorted(m.items()):
            truth = a in selected
            if c in grouped and grouped[c][0] != truth:
                obstructions.append(('PROBE_NOT_SATURATED',b.rival,b.probe,c,grouped[c][1],a,grouped[c][0],truth))
            else:
                grouped.setdefault(c,(truth,a))
        bindings.append((b.rival,probes[b.probe],parts[k].target,tuple(sorted(c for c,(v,_) in grouped.items() if v))))
    q = None if obstructions else canonical(dict(reason=packet['reason'],rivals=rivals))
    grade = 'ABSTRACTION_OBSTRUCTED' if obstructions else 'EXACT_FINITE_QUOTIENT_NOT_EMPIRICAL_OR_CAUSAL_AUTHORITY'
    return _identity(Proposal(design,q,tuple(sorted(bindings)) if q else (),tuple(sorted(fibers)),
                              tuple(sorted(retired)),tuple(sorted(obstructions)),grade,''))


def propose(predecessor, fabric, design, *, source_admitted, admitted, row_cap=65536):
    from B179_COMMON_STRUCTURAL_BRIDGE import verify
    verify(predecessor,fabric,admitted=source_admitted)
    return _construct(json.loads(predecessor.packet),predecessor.scope.bindings,predecessor.identity,
                      design,admitted,row_cap)


def compare(proposal, predecessor, source_fabric, target_inquiry, target_fabric, target_scope,
            *, source_admitted, admitted, row_cap=65536):
    from B179_COMMON_STRUCTURAL_BRIDGE import Scope, assess
    if type(proposal) is not Proposal or proposal != propose(predecessor,source_fabric,proposal.design,
            source_admitted=source_admitted,admitted=admitted,row_cap=row_cap):
        raise QuotientHold('changed abstraction proposal')
    if proposal.packet is None:
        raise QuotientHold('obstructed abstraction cannot become a deterministic theory')
    if type(target_scope) is not Scope or target_scope not in admitted:
        raise QuotientHold('unadmitted receiving abstraction scope')
    got = tuple(sorted((b.rival,b.probe,b.variable,b.values_json) for b in target_scope.bindings))
    if got != proposal.bindings:
        raise QuotientHold('receiving probe meanings differ from exact quotient')
    # B179 independently verifies the receiving source, scope, and bindings.
    # Counts here enumerate coarse worlds, not weighted fine-world frequencies.
    return assess(target_inquiry,target_fabric,json.loads(proposal.packet),target_scope,
                  admitted=admitted,limits=predecessor.limits)
