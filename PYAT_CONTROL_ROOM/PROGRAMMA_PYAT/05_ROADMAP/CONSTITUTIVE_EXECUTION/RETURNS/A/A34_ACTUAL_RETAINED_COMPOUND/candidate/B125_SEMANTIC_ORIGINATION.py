"""B125: originate source-grounded nominal scientific questions.

No new observation owner, no model authority, no binary-only grammar.
The scanner recruits the existing B55 joint-profile fracture calculation.
The semantic compiler accepts hypotheses, not evidence.
"""
from dataclasses import fields, is_dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, islice
from math import comb
import json

from mastra.families import Held


def freeze(x):
    """Canonical JSON-compatible encoding; refuse unknown opaque objects."""
    if x is None or type(x) in (str, int, bool):
        return x
    if type(x) is F:
        return {"$fraction": [x.numerator, x.denominator]}
    if is_dataclass(x) and not isinstance(x, type):
        return {"$record": type(x).__module__ + "." + type(x).__qualname__,
                "fields": [[f.name, freeze(getattr(x, f.name))] for f in fields(x)]}
    if type(x) is dict:
        return {"$map": sorted([[freeze(k), freeze(v)] for k, v in x.items()],
                               key=lambda p: encode(p[0]))}
    if type(x) in (tuple, list):
        return {"$tuple" if type(x) is tuple else "$list": [freeze(v) for v in x]}
    if type(x) in (set, frozenset):
        return {"$set": sorted((freeze(v) for v in x), key=encode)}
    raise TypeError("unserializable evidence identity: " + type(x).__name__)


def encode(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False)


def digest(x):
    return sha256(encode(freeze(x)).encode("utf-8")).hexdigest()


def read_cut(study):
    from mastra.inquiry import Study
    if type(study) is not Study:
        raise Held("incumbent Study required")
    basis, domains, bounds = study.evidence()
    pins = tuple((p.axes, p.receipt.ref, p.product_root, p.components)
                 for p in study.panels.values())
    meanings = {a: digest(study.meanings[a]) for a in domains}
    cut = digest((basis, domains, bounds, pins, meanings))
    return dict(cut=cut, basis=basis, domains=domains, bounds=bounds,
                pins=pins, meanings=meanings)


def _scopes(panel, target_order, context_order):
    for concept in panel:
        other = tuple(a for a in panel if a != concept)
        for targets in combinations(other, target_order):
            for ctx in combinations(tuple(a for a in other if a not in targets),
                                    context_order):
                yield concept, targets, ctx


def _nominal_signal(result,panel,scope,cut):
    """Exact descriptive signal from the incumbent fracture operation."""
    concept,targets,ctx=scope
    roles=(concept,*targets,*ctx)
    rev = result["revision"]
    # Prefer joint-only fractures, then effect magnitude with support.
    ordered = sorted(rev.fractures, key=lambda f: (
        all(v == 0 for _, v in f.marginal_tv),
        f.joint_tv, min(f.n_left, f.n_right)), reverse=True)
    examples = [dict(left=f.left, right=f.right, context=list(f.context),
                     n_left=f.n_left, n_right=f.n_right,
                     joint_tv=str(f.joint_tv),
                     marginal_tv=[[a,str(v)] for a,v in f.marginal_tv])
                for f in ordered[:4]]
    rare = []
    for state, context, profile in rev.profiles:
        den = sum(n for _,n in profile)
        if den:
            rare.extend((F(n,den),state,context,out,n,den)
                        for out,n in profile if n and 4*n <= den)
    rare.sort(key=lambda x: (x[0], -x[-1]))
    evidence = dict(panel=list(panel), scope=list(roles),
        concept=concept, targets=list(targets), contexts=list(ctx),
        cases=rev.cases, fracture_count=len(ordered),
        unresolved_count=len(rev.unresolved_pairs),
        complete_states=list(rev.complete_states),
        examples=examples, excess_brier=str(rev.excess_brier),
        rare=[dict(state=s,context=list(c),outcome=list(o),n=n,den=d)
              for _,s,c,o,n,d in rare[:4]],
        receipt=digest((result["receipt"],result["product_root"],
                        result["components"],result["meanings"])),
        grade="OBSERVED_DESCRIPTIVE_SEARCH_NOT_CAUSAL")
    evidence["id"] = digest((cut["cut"], evidence))
    return evidence


def originate(study, *, budget=24, max_targets=2, max_context=1,
              max_cells=4096, max_comparisons=4096, cursors=None,
              bridge_budget=8, higher_budget=0, max_joint_order=4, face_cap=64,
              allow_qualified_higher_limits=False):
    """Interleave target/context orders and retained panels; count every attempt.

    Single-block grouping is an exploratory stress test, not a declaration
    that all response states constitute one sociological concept.
    """
    target_cap = 8 if allow_qualified_higher_limits is True else 3
    context_cap = 6 if allow_qualified_higher_limits is True else 2
    if (type(allow_qualified_higher_limits) is not bool
            or any(type(x) is not int or x < 0 for x in
                   (budget, max_targets, max_context, max_cells, max_comparisons, bridge_budget,
                    higher_budget))
            or not 1 <= max_targets <= target_cap or max_context > context_cap
            or max_cells < 1):
        raise ValueError("bounded nominal discovery required")
    before = read_cut(study)
    prior=dict(cursors or {})
    if any(type(k) is not str or type(v) is not int or v<0
           for k,v in prior.items()):
        raise ValueError("invalid bounded discovery cursors")
    streams, total, start, keys = {}, {}, {}, {}
    for pin in before["pins"]:
        panel=pin[0]
        # Measurement and interpretation identity, not the changing whole cut.
        for t in range(1, min(max_targets, len(panel)-1)+1):
            for c in range(min(max_context, len(panel)-t-1)+1):
                key = panel, t, c
                identity=digest(("nominal-profile-v2",pin,
                    tuple(before["meanings"][a] for a in panel),t,c,
                    max_cells,max_comparisons))
                total[key] = len(panel)*comb(len(panel)-1,t)*comb(len(panel)-1-t,c)
                offset=prior.get(identity,0)
                if offset>total[key]:
                    raise Held("scientific cursor exceeds search space")
                keys[key],start[key]=identity,offset
                if offset<total[key]:
                    streams[key] = islice(_scopes(panel,t,c),offset,None)
    visited = dict.fromkeys(total, 0)
    signals, held = [], []
    while streams and sum(visited.values()) < budget:
        for key in tuple(streams):
            scope = next(streams[key], None)
            if scope is None:
                del streams[key]
                continue
            visited[key] += 1
            panel = key[0]
            concept, targets, ctx = scope
            roles = (concept, *targets, *ctx)
            domains = {a: before["domains"][a] for a in roles}
            try:
                result = study.discover_concept_fractures(
                    panel, concept, targets, ctx, domains, (domains[concept],),
                    max_cells=max_cells, max_comparisons=max_comparisons)
            except (Held, ValueError) as e:
                held.append((panel, scope, str(e)))
            else:
                signals.append(_nominal_signal(result,panel,scope,before))
            if sum(visited.values()) == budget:
                break
    # Originate unobserved bridges without pretending the marginals are joints.
    # Pairwise front is a bounded starting grammar, not full higher-order coverage.
    bridge, bridge_info = _bridges(study,before,prior,bridge_budget)
    signals.extend(bridge)
    next_cursors={**prior,**{keys[k]:start[k]+visited[k] for k in total},
                  bridge_info["identity"]:bridge_info["offset"]}
    higher_info=[]
    if higher_budget:
        from B131_HIGHER_ORDER_DISCOVERY import scan
        higher,higher_info,higher_cursors=scan(study,before,prior,
            budget=higher_budget,max_order=max_joint_order,face_cap=face_cap)
        signals.extend(higher)
        next_cursors.update(higher_cursors)
    if read_cut(study)["cut"] != before["cut"]:
        raise Held("discovery grounds changed")
    signals.sort(key=lambda s: ({"UNOBSERVED_HIGHER_ORDER_JOINT":2,
                                  "UNOBSERVED_BRIDGE":1}.get(s.get("kind"),0),
        bool(s["examples"]), bool(s["rare"]),
        max((F(e["joint_tv"]) for e in s["examples"]), default=F()),
        s["cases"]), reverse=True)
    return dict(cut=before["cut"], signals=signals, held=held,
                coverage=[(k,visited[k],n-start[k]-visited[k]) for k,n in total.items()],
                attempted=sum(visited.values()),cursors=next_cursors,
                bridge_coverage=bridge_info,
                higher_coverage=higher_info,
                remaining=sum(n-start[k]-visited[k] for k,n in total.items())
                    +bridge_info["remaining"]+sum(v["remaining"] for v in higher_info))


def _bridges(study, cut, prior, budget):
    """Nominal cross-panel missing joint questions, no marginal multiplication."""
    from collections import defaultdict
    axes=tuple(a for a in study.refs if a in cut["domains"])
    panels=tuple(p[0] for p in cut["pins"])
    identity=digest(("nominal-bridge-v1",cut["pins"],cut["meanings"]))
    size=comb(len(axes),2)
    offset=prior.get(identity,0)
    if offset>size:
        raise Held("bridge cursor exceeds measured pair space")
    rows_cache={}
    signals=[]
    attempted=0
    def margin(axis):
        panel=next(p for p in panels if axis in p)
        if panel not in rows_cache:
            rows_cache[panel]=study._scientific_panel(panel)
        pin,rows=rows_cache[panel]
        counts=defaultdict(int)
        i=panel.index(axis)
        for row,n in rows:
            counts[row[i]]+=n
        return dict(axis=axis,states=sorted(counts.items()),
                    panel=list(panel),receipt=digest(pin))
    for pair in islice(combinations(axes,2),offset,offset+budget):
        attempted+=1
        if any(set(pair)<=set(p) for p in panels):
            continue
        left,right=map(margin,pair)
        if len(cut["domains"][pair[0]])<2 or len(cut["domains"][pair[1]])<2:
            continue
        e=dict(kind="UNOBSERVED_BRIDGE",panel=[],scope=list(pair),
            concept=pair[0],targets=[pair[1]],contexts=[],
            cases=cut["basis"].frame[1],examples=[],rare=[],
            observed_margins=[left,right],
            common_contexts=sorted(set(left["panel"]) & set(right["panel"])),
            grade="TWO_RETAINED_MARGINS_JOINT_NOT_OBSERVED_OR_IDENTIFIED")
        e["id"]=digest((cut["cut"],e))
        signals.append(e)
    return signals,dict(identity=identity,attempted=attempted,
        offset=offset+attempted,remaining=size-offset-attempted)


def _object(x, keys):
    if type(x) is not dict or set(x) != set(keys):
        raise ValueError("unexpected or missing hypothesis fields")


def _text(x, cap):
    if type(x) is not str or not x.strip() or len(x) > cap:
        raise ValueError("bounded nonempty semantic text required")
    return x.strip()


def _event(x, domains, *, empty=False):
    _object(x, ("axes", "cells"))
    a, c = x["axes"], x["cells"]
    if (type(a) is not list or not all(type(v) is str for v in a)
            or len(set(a)) != len(a) or not set(a) <= set(domains)
            or (not a and not empty) or type(c) is not list
            or not 1 <= len(c) <= 256):
        raise ValueError("unbound nominal event")
    if any(type(r) is not list or len(r) != len(a)
           or any(type(v) is not str or v not in domains[k]
                  for k,v in zip(a,r)) for r in c):
        raise ValueError("unbound response cell")
    if len({tuple(r) for r in c}) != len(c):
        raise ValueError("duplicate event cells")
    order = sorted(range(len(a)), key=a.__getitem__)
    return dict(axes=[a[i] for i in order],
                cells=sorted([[r[i] for i in order] for r in c]))


def _prob(x):
    if type(x) is not str or len(x) > 32:
        raise ValueError("exact probability string required")
    try:
        q = F(x)
    except (ValueError, ZeroDivisionError) as e:
        raise ValueError("invalid exact probability") from e
    if not 0 <= q <= 1:
        raise ValueError("probability outside unit interval")
    return str(q)


def compile_rivals(packet, domains, signals, *, cap=8, claim_cap=24):
    """Bind model-created accounts to finite observable consequences.

    No source/evidence/authority field is accepted. Thresholds are predictions.
    Free semantic accounts may posit unmeasured relations but cannot assert
    those relations as observed or silently bind new survey meanings.
    """
    if type(packet) is dict and 'concepts' in packet:
        from B144_CONCEPTUAL_ABSTRACTION import compile_concepts
        return compile_concepts(packet,domains,signals,compile_rivals,cap=cap,claim_cap=claim_cap)
    _object(packet, ("rivals", "reason"))
    reason = _text(packet["reason"], 2000)
    raw = packet["rivals"]
    if type(raw) is not list or len(raw) > cap or len(raw) == 1:
        raise ValueError("zero or at least two bounded operational rivals")
    byid = {s["id"]:s for s in signals}
    out, signatures, names = [], set(), set()
    count = 0
    for r in raw:
        _object(r, ("name","account","grounds","claims","unmeasured"))
        name, account = _text(r["name"],200), _text(r["account"],3000)
        if name in names:
            raise ValueError("duplicate rival name")
        names.add(name)
        g = r["grounds"]
        if (type(g) is not list or not g or not all(type(v) is str for v in g)
                or len(set(g)) != len(g) or not set(g) <= set(byid)):
            raise ValueError("unbound discovery grounds")
        u = r["unmeasured"]
        if type(u) is not list or len(u)>8:
            raise ValueError("bounded unmeasured mechanisms required")
        u = [_text(v,500) for v in u]
        if type(r["claims"]) is not list or not r["claims"]:
            raise ValueError("testable consequences required")
        claims, used = [], set()
        for v in r["claims"]:
            count += 1
            if count > claim_cap:
                raise ValueError("claim budget exceeded")
            _object(v, ("event","given","lo","hi","min_n"))
            e, c = _event(v["event"],domains), _event(v["given"],domains,empty=True)
            lo, hi = _prob(v["lo"]), _prob(v["hi"])
            n = v["min_n"]
            if F(lo)>F(hi) or type(n) is not int or n<1:
                raise ValueError("invalid predicted interval or support")
            if F(lo)==0 and F(hi)==1:
                raise ValueError("vacuous probability prediction")
            used.update(e["axes"]+c["axes"])
            claims.append(dict(event=e,given=c,lo=lo,hi=hi,min_n=n))
        claims.sort(key=encode)
        if len({encode(c) for c in claims}) != len(claims):
            raise ValueError("duplicate operational consequence")
        if any(not used.intersection(byid[x]["scope"]) for x in g):
            raise ValueError("rival disconnected from cited configuration")
        sig = digest(claims)
        if sig in signatures:
            raise ValueError("semantic variants with identical discriminants")
        signatures.add(sig)
        row = dict(name=name,account=account,grounds=sorted(g),claims=claims,
                   unmeasured=u)
        out.append(dict(row,id=digest(row),operational_signature=sig))
    return dict(rivals=out,reason=reason)


def decode_proposal(raw, *, byte_cap=65536):
    if type(raw) is not str or len(raw.encode("utf-8")) > byte_cap:
        raise ValueError("bounded JSON model response required")
    def unique(pairs):
        d = dict(pairs)
        if len(d)!=len(pairs):
            raise ValueError("duplicate JSON key")
        return d
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda s: (_ for _ in ()).throw(ValueError(s)))
