"""Generated source only. Actor-independent offers through R16/R17 and C6."""
from dataclasses import dataclass
from fractions import Fraction as F
from rawlsing_next.pre553_empirical_objects import canonical_json, exact_ref
from rawlsing_next.pre553_s04_dynamic_research import (
    S04DynamicQuestion, S04DynamicResearchSession, SOURCEFREE_ONLY_ASSERTION)
from rawlsing_next.pre553_s04_cold_custody import SOURCEFREE_ASSERTION
from rawlsing_next.pre553_s04_field_forge_v3_bridge import build_empirical_field_forge_v3_handoff
from rawlsing_next.pre553_s04_dhikr_comparative import DHIKRComparisonRequest
from rawlsing_next.pre553_ff_prev3_possibility_navigation import run_v3_sourcefree_context_path
from rawlsing_next.pre553_c6_seam_contextual_entrances import assemble_c6_contextual_entrance
from mastra.families import Held


@dataclass(frozen=True)
class Situated:
    """Explicit modeled correspondence, never a survey-to-rule translation."""
    role: str
    history_scope: tuple
    source_query: object
    crosswalk: str
    position: tuple
    activities: tuple


def _resolve(s, finding):
    if not any(f is finding for f in s.findings):
        raise Held("require actual in-session finding")
    q = finding.question
    s._live(q)
    r = s._read(q.axes)
    if r["answer"].ref != finding.receipt.ref:
        raise Held("new measurement requires interpretation")
    owner = next(p for p in [s.cold,*s.acquired] if p._question_root()==r["selected_product_root"])
    query = owner._question_query(r["selected_query_ref"])
    if tuple(map(exact_ref,query.target_refs)) != tuple(s.refs[a] for a in q.axes):
        raise Held("recipient requires exact ordered question")
    return owner,query


def repertoire(s,finding,authority,*,min_position_n=2):
    from relational_context import develop_social_concept
    from authored_world_handoff import formation_repertoire_offers
    owner,query = _resolve(s,finding)
    q = finding.question
    if len(s.positions)!=2:
        raise Held("this recipient requires two explicit position axes")
    auth,registry,root,child = authority
    roles = q.meanings
    desc = " and ".join(m.meaning for m in roles[-2:])
    spec = dict(question=S04DynamicQuestion(query.ref,exact_ref(query.condition_predicate_ref),0),
                description=desc,position_axes=(0,1),repertoire_axes=(2,3),
                axis_meanings={i:m.meaning for i,m in enumerate(roles)},
                active_ancestry={i:m.ancestry for i,m in enumerate(roles)},
                budget=3,max_position_order=2,min_position_n=min_position_n)

    def interpret(view):
        return dict(concept=desc,rival=q.rival,question="Where does co-travel change?",
                    preferred_axis=next(iter(view["eligible_extension_axes"]),None))

    def revise(view,proposal,motifs):
        return dict(interpretation="Contrasting measured configurations "+canonical_json(proposal["motifs"]),
                    remaining_question="Does the contrast survive changes of position?",
                    recipient_possibility="Keep both source configurations available")

    def develop(view):
        raw = view["evidence"]["baseline"]
        if not raw:
            raise Held("no usable R16 joint")
        joint = {}
        for c in finding.receipt.material()["complete_output_cells"]:
            key = canonical_json(c["output_states"][-2:])
            joint[key] = joint.get(key,0)+c["raw_count"]
        if joint != {canonical_json(c["output_states"]):c["raw_count"] for c in raw}:
            raise Held("different R16 answer")
        # Produce the interpretation from observed evidence at this call.
        agree = sum(n for states,n in ((c["output_states"],c["raw_count"]) for c in raw)
                    if (canonical_json(states[0]) in roles[-2].positive)==
                       (canonical_json(states[1]) in roles[-1].positive))
        n = sum(c["raw_count"] for c in raw)
        if F(agree,n)!=finding.rate:
            raise Held("changed event")
        disposition = finding.disposition
        return dict(concept=f"{desc} | {disposition} | {agree}/{n} matched",
                    rival=q.rival, disposition=disposition,
                    reason=f"Threshold {q.criterion} under {roles[-1].contrast}",
                    measurement_question=f"Next contrast {finding.next_pair or 'unresolved'}",
                    next_inquiry=None)

    with S04DynamicResearchSession.from_retained_product(
            product=owner,sourcefree_origin_assertion=SOURCEFREE_ONLY_ASSERTION) as session:
        record = develop_social_concept(session,inquiries={"bridge":spec},seed="bridge",
                    initial_concept=q.rival,discovery_authority=auth,authority_registry=registry,
                    root_rule=root,child_rule=child,query_budget=1,interpret=interpret,
                    revise=revise,develop=develop,observation_diagnostics=True)
        offers = formation_repertoire_offers(record)
    _resolve(s,finding)
    return record,offers


def serve(s,finding,authority,field,requests,*,min_position_n=2):
    """One repertoire computation for all candidate positions at this site.

    Return separately usable material and empirical results. Reachability
    filters situated offers, never renormalizes evidence or implies contact.
    """
    requests = tuple(requests)
    ref = exact_ref(finding.receipt.material()["source_query_ref"])
    for x in requests:
        if (not x.crosswalk or not x.role or x.history_scope != field.scope or
                x.source_query != ref or len(x.position)!=len(s.positions)):
            raise Held("unbound correspondence")
    record,offers = repertoire(s,finding,authority,min_position_n=min_position_n)
    by_id = {o["id"]:o for o in offers["offers"]}
    result = []
    for x in requests:
        courses = field.options(x.activities)
        sl = next((r for r in offers["slices"] if r["position_axes"]==[0,1] and
                   canonical_json([c["value"] for c in r["conditions"]])==canonical_json(x.position)),None)
        alternatives = tuple(by_id[i] for i in sl["offer_ids"]) if sl else ()
        if sl:
            total = sum(o["raw_count"] for o in alternatives)
            if total != sl["raw_selected_n"] or sl["source_scope"]["source_query_ref"] != ref.as_dict():
                raise Held("unconserved support")
        result.append(dict(request=x,material=courses,empirical_slice=sl,alternatives=alternatives,
                           reachable_alternatives=alternatives if courses.state=="FEASIBLE" else (),
                           empirical_state="SUPPORTED" if sl else "NO_QUALIFIED_SLICE",
                           contact_probability=None, route_probability=None, actor=None))
    _resolve(s,finding)
    return record,tuple(result)


def c6(s,finding,position,*,entrance,seed,slot,min_disclosure_cell_n):
    """Existing hypothetical C6 reader. Its N10W/world handoff stays held."""
    owner,q = _resolve(s,finding)
    if len(position)!=len(s.positions) or len(s.positions)!=2:
        raise Held("two position coordinates required")
    ret = owner.read_s04(q.ref,conditioner_index=0)
    build = build_empirical_field_forge_v3_handoff(
        query=q,execution=ret.first_consumer.execution,conditioner_index=0,
        comparison_request=DHIKRComparisonRequest(target_axis=2,predictor_axes=(0,1,3),max_depth=2),
        sourcefree_origin_assertion=SOURCEFREE_ASSERTION)
    if build.first_consumer.knowledge.ref != ret.first_consumer.knowledge.ref:
        raise Held("C6 source drift")
    path = run_v3_sourcefree_context_path(envelope=build.envelope,external_pin=build.external_pin,
               starting_conditions={},steps=tuple(enumerate(position)),seed=seed)
    packet = assemble_c6_contextual_entrance(envelope=build.envelope,external_pin=build.external_pin,
               path=path,entrance=entrance,slot=slot,min_disclosure_cell_n=min_disclosure_cell_n)
    _resolve(s,finding)
    return packet


def circulation(s,finding,field,channels,*,withdrawn=(),horizon=None,given=(),admitted=(),
                projected=None):
    """Compare empirical reach with opportunities for symbolic circulation.

    A channel names roles in an independently supplied model. Do not
    multiply empirical cases by material capacity. Multiple roles can map
    to the same position. A scalar combination would double count evidence.
    """
    _resolve(s,finding)
    channels=tuple(channels)
    withdrawn=tuple(withdrawn)
    keys=s.positions
    ref=exact_ref(finding.receipt.material()["source_query_ref"])
    if not channels:
        raise ValueError("explicit modeled channels required")
    given,admitted = tuple(given),frozenset(admitted)
    if projected is not None:
        from mastra.horizon import DatedInquiry
        if horizon is not None or type(projected) is not DatedInquiry:
            raise Held("one dated inquiry required")
        if projected.reference(given=given,admitted=admitted).scope!=field.scope:
            raise Held("unmatched projected reference")
    elif given and horizon is None:
        raise Held("archival conditions require a historical horizon")
    if horizon is not None:
        cases = horizon.cases(given,admitted=admitted)
        if horizon.fields[cases[0]].scope!=field.scope:
            raise Held("historical alternatives do not start at the mapped field")
    roles={}
    subjects={}
    for x in channels:
        if (not x.role or not x.crosswalk or x.history_scope!=field.scope
                or x.source_query!=ref or len(x.position)!=len(keys)):
            raise Held("unqualified position correspondence")
        key=canonical_json(x.position)
        if subjects.setdefault(x.role,key)!=key:
            raise Held("different positions for one role")
        roles.setdefault(x.role,[]).append(x.activities)
    # Empirical positions are disjoint full tuples. Preserve the denominator,
    # including source positions with no supplied channel.
    by_position={}
    for cell in finding.receipt.material()["complete_output_cells"]:
        pos=canonical_json(cell["output_states"][:-2])
        motif=canonical_json(cell["output_states"][-2:])
        by_position.setdefault(pos,{})[motif]=cell["raw_count"]
    if not set(subjects.values())<=by_position.keys():
        raise Held("position outside admitted response domain")
    motifs={}
    for pos,counts in by_position.items():
        n=sum(counts.values())
        locations={name:paths for name,paths in roles.items() if subjects[name]==pos}
        for motif,count in counts.items():
            row=motifs.setdefault(motif,dict(total=0,positions={},potential_channels={}))
            row["total"]+=count
            row["positions"][pos]=dict(count=count,n=n,within=F(count,n) if n else None)
            if count:
                row["potential_channels"].update(locations)
    total=sum(row["total"] for row in motifs.values())
    memo={}
    guarantees={}
    for row in motifs.values():
        row["prevalence"]=F(row["total"],total)
        for v in row["positions"].values():
            v["reverse"]=F(v["count"],row["total"]) if row["total"] else None
        selected=row.pop("potential_channels")
        row["modeled_roles"]=tuple(sorted(selected))
        row["positive_positions"]=sum(v["count"]>0 for v in row["positions"].values())
        if not selected:
            row["capacity"]=None
        else:
            if row["modeled_roles"] not in memo:
                memo[row["modeled_roles"]]=field.capacity(selected,withdrawn=withdrawn)
            row["capacity"]=memo[row["modeled_roles"]]
            if projected is not None:
                if row["modeled_roles"] not in guarantees:
                    guarantees[row["modeled_roles"]]=projected.prospects(
                        selected,withdrawn=withdrawn,given=given,admitted=admitted)
                row["prospects"]=guarantees[row["modeled_roles"]]
                row["security"]=row["prospects"].security
            elif horizon is not None:
                if row["modeled_roles"] not in guarantees:
                    guarantees[row["modeled_roles"]]=horizon.assess(
                        selected,withdrawn=withdrawn,given=given,admitted=admitted)
                row["security"]=guarantees[row["modeled_roles"]]
    _resolve(s,finding)
    return dict(observation=finding.receipt.ref,history=field.scope,channels=tuple(channels),
                withdrawn=tuple(withdrawn),motifs=motifs,institutional_alignment=None,
                actual_encounters=None,hegemony=None)


def refine(s, finding, field, request, *, slice_ref, prefix=(), proposed=None, withdrawn=()):
    """Test a downstream proposal without sampling or stitching marginals.

    A prefix names already proposed repertoire states in the original order.
    The remaining joint is always projected from the same live workspace.
    """
    owner, q = _resolve(s,finding)
    axes = finding.question.axes
    if (request.history_scope!=field.scope or request.source_query!=q.ref or
            not request.role or not request.crosswalk or len(request.position)!=len(s.positions)):
        raise Held("changed material or position scope")
    workspace=owner.joint_workspace(q.ref)
    targets=tuple(map(exact_ref,q.target_refs))
    k=len(s.positions)
    given=dict(zip(targets[:k],request.position))
    baseline=workspace.query_by_refs(targets[k:],given)
    if baseline.ref!=slice_ref:
        raise Held("changed empirical slice")
    if not isinstance(prefix,tuple) or len(prefix)>len(axes)-k:
        raise ValueError("invalid prefix")
    given.update(zip(targets[k:],prefix))
    out=targets[k+len(prefix):]
    answer=workspace.query_by_refs(out,given)
    m=answer.material()
    courses=field.options(request.activities,withdrawn=withdrawn)
    status="NO_OBSERVED_PREFIX"
    law=()
    if m["state"]=="OBSERVED_FULL_CASE_SUPPORT":
        law=tuple((tuple(c["output_states"]),F(c["raw_count"],m["raw_selected_full_case_n"]))
                  for c in m["complete_output_cells"] if c["raw_count"])
        status="CONDITIONAL_SOURCE_SUPPORT"
        if proposed is not None:
            if not isinstance(proposed,tuple) or len(proposed)!=len(out):
                raise ValueError("expected full remaining configuration")
            cell=next((c for c in m["complete_output_cells"]
                       if canonical_json(c["output_states"])==canonical_json(proposed)),None)
            status=("OUTSIDE_RESPONSE_DOMAIN" if cell is None else
                    "OBSERVED" if cell["raw_count"] else "OBSERVED_ZERO")
    _resolve(s,finding)
    return dict(source=answer.ref,base=baseline.ref,prefix=prefix,request=request,
                empirical_state=status,source_full_case_law=law,material=courses,
                usable_in_model=courses.state=="FEASIBLE" and status in
                    ("OBSERVED","CONDITIONAL_SOURCE_SUPPORT"),
                selection=None,route_probability=None)


def refine_many(s, finding, cases, *, slice_ref, prefix=(), proposed=None, withdrawn=()):
    """One exact source configuration; multiple independently supplied material fields.

    Every request must match except for its explicitly bound history scope.
    Reuse the existing refine for empirical interpretation; material options
    are calculated separately. This is a bounded in-process read, not a
    durable admission or an atomic multi-owner transaction.
    """
    from dataclasses import replace
    cases, withdrawn = tuple(cases), tuple(withdrawn)
    if not cases:
        return ()
    reference = cases[0][1]
    if any(type(request) is not Situated or request.history_scope != field.scope
           or replace(request, history_scope=reference.history_scope) != reference
           for field, request in cases):
        raise Held("different empirical or activity request in shared read")
    field, request = cases[0]
    first = refine(s, finding, field, request, slice_ref=slice_ref,
                   prefix=prefix, proposed=proposed, withdrawn=withdrawn)
    if (first["request"] != request or first["material"].scope != field.scope
            or first["selection"] is not None or first["route_probability"] is not None):
        raise Held("invalid first recipient result")
    out = [first]
    supported = first["empirical_state"] in ("OBSERVED", "CONDITIONAL_SOURCE_SUPPORT")
    for field, request in cases[1:]:
        courses = field.options(request.activities, withdrawn=withdrawn)
        if courses.scope != field.scope:
            raise Held("changed material scope")
        out.append(dict(first, request=request, material=courses,
                        usable_in_model=supported and courses.state == "FEASIBLE"))
    _resolve(s, finding)
    return tuple(out)


@dataclass(frozen=True)
class Calibration:
    """Explicit fictional common-target hypothesis, never source linkage.

    Domains here add contextual axes only. Use canonical JSON for the
    measured axes of the finding. A bound may relate either kind of axis.
    """
    observation: object
    meanings: tuple
    history_scope: tuple
    basis: object
    domains: tuple
    bounds: tuple


@dataclass(frozen=True)
class Proposal:
    """Proposed conditional model distribution at an exact prefix."""
    given: object
    axis: str
    probabilities: tuple
    premise: str


def _calibration(finding,field,model,proposals,raw,*,transported=()):
    """Bind a hypothetical model, retaining all conditional constraints."""
    from mastra.families import Bound, match
    if (model.observation!=finding.receipt.ref or model.meanings!=finding.question.meanings
            or model.history_scope!=field.scope or model.basis.frame is not None):
        raise Held("changed calibration scope or non-model basis")
    axes = finding.question.axes
    domains = dict(model.domains)
    if (not domains or len(domains)!=len(model.domains) or set(domains)&set(axes)
            or not (model.bounds or transported)):
        raise Held("distinct calibrated circumstance domain required")
    external = set(domains)
    if not external<=set(transported)|set(a for b in model.bounds for a in b.event.axes+b.given.axes):
        raise Held("unconstrained circumstance")
    constraints = list(model.bounds)
    for i,a in enumerate(axes):
        domains[a] = tuple(sorted({c[i] for c,_ in raw}))
    for prop in proposals:
        weights = dict(prop.probabilities)
        if (not prop.premise or prop.axis not in external or prop.axis in prop.given.axes
                or len(weights)!=len(prop.probabilities) or weights.keys()!=set(domains[prop.axis])
                or any(type(p) not in (F,int) or not 0<=p<=1 for p in weights.values())
                or sum(weights.values())!=1):
            raise Held("incomplete or invalid proposed conditional law")
        for state,p in weights.items():
            constraints.append(Bound(model.basis,prop.premise,match(**{prop.axis:state}),
                                     p,p,prop.given))
    return domains,constraints


def extend(s,finding,field,request,*,slice_ref,configuration,model,event,
           context=(),proposals=(),transports=()):
    """Hold fixed the received empirical joint, including the selected tip.
    Ask whether proposed additional conditional laws fit one common model.
    No choice of a law or person. A contradictory proposal is refused.
    """
    from mastra.families import Bound, match, supported_range
    from mastra.predict import cells
    base = refine(s,finding,field,request,slice_ref=slice_ref,proposed=configuration)
    if base["empirical_state"]!="OBSERVED":
        raise Held("no measured configuration to extend")
    axes = finding.question.axes
    raw = cells(finding.receipt)
    context,proposals = tuple(context),tuple(proposals)
    transports = tuple(transports)
    bridges = tuple(t for _,t in transports)
    transported = {a for t in bridges for a in (*t.coverage.event.axes,*t.targets)}
    domains,constraints = _calibration(finding,field,model,proposals,raw,transported=transported)
    external = set(domains)-set(axes)
    if not set(event.axes)<=external:
        raise Held("expected an external circumstance")
    if len(dict(context))!=len(context) or not dict(context).keys()<=external:
        raise Held("context cannot overwrite measured configuration")
    given = match(**dict(zip(axes,map(canonical_json,(*request.position,*configuration)))),
                  **dict(context))
    total = sum(n for _,n in raw)
    for c,n in raw:
        p = F(n,total)
        constraints.append(Bound(model.basis,finding.receipt.content_hash,
                                 match(**dict(zip(axes,c))),p,p))
    if transports:
        _transport(domains,constraints,model,transports)
    answer = supported_range(domains,model.basis,constraints,event,given,
                             tuple(p.given for p in proposals))
    _resolve(s,finding)
    return dict(grade="HYPOTHETICAL_COMMON_MODEL",empirical=base,model=model,
                given=given,event=event,proposals=proposals,envelope=answer,transports=bridges,
                observed_joint_with_context=None,selected_law=None)


def _allocations(counts,eligible,budget):
    """Uniform injections into labeled fictional places, grouped by eligibility.

    One forward and one reverse pass give all one-person projections of the
    same joint. Recondition on a proposed profile before taking another.
    """
    from collections import defaultdict
    order = sorted(eligible,key=lambda r:sum(counts[c] for c in eligible[r]))
    groups = defaultdict(list)
    for cell,n in counts.items():
        if n:
            sig = tuple(i for i,r in enumerate(order) if cell in eligible[r])
            if sig:
                groups[sig].append(cell)
    signatures = tuple(groups)
    initial = tuple(sum(counts[c] for c in groups[sig]) for sig in signatures)
    layers = [{initial:1}]
    work = 0

    def transitions(state,i):
        for j,sig in enumerate(signatures):
            if state[j] and i in sig:
                yield j,state[:j]+(state[j]-1,)+state[j+1:]

    for i in range(len(order)):
        following = defaultdict(int)
        for state,paths in layers[-1].items():
            for j,nxt in transitions(state,i):
                work += 1
                if work>budget:
                    raise Held("incomplete cohort allocation")
                following[nxt] += paths*state[j]
        if not following:
            return 0,{},work
        layers.append(following)
    total = sum(layers[-1].values())
    tail = dict.fromkeys(layers[-1],1)
    laws = {}
    for i in reversed(range(len(order))):
        masses = defaultdict(int)
        previous = defaultdict(int)
        for state,paths in layers[i].items():
            for j,nxt in transitions(state,i):
                completions = state[j]*tail.get(nxt,0)
                previous[state] += completions
                masses[j] += paths*completions
        # Within an eligibility class, labeled places are exchangeable.
        laws[order[i]] = {c:F(n*counts[c],total*initial[j])
                          for j,n in masses.items() if n for c in groups[signatures[j]]}
        tail = previous
    return total,laws,work


def household(s,finding,field,model,*,schedule,residents,premise,prefix=(),
              withdrawn=(),budget=65536):
    """Conditional fictional repertoire laws at a supplied material course.

    Residents are pairs of Situated requests and R16 projection refs.
    Prefix entries bind one resident and an ordered initial part of their
    repertoire. No actor, history, contact or allocation is selected.
    """
    from mastra.participation import _bind,_slots
    from mastra.predict import cells

    if not premise or type(budget) is not int or budget<1:
        raise ValueError("explicit uniform allocation premise and positive budget required")
    _resolve(s,finding)
    basis,domains,_ = s.evidence()
    focus = _bind(s,field,model,basis,domains)
    axes = finding.question.axes
    if not set(focus)<=set(axes) or tuple(axes[:-2])!=s.positions:
        raise Held("one observed joint must cover the household")
    schedule,withdrawn = frozenset(schedule),frozenset(withdrawn)
    if not field.committed<=schedule or not schedule<=field.rules.keys() or not schedule:
        raise Held("unbound or incomplete material course")
    course = field.options(schedule,forbidden=field.rules.keys()-schedule,withdrawn=withdrawn)
    raw = dict(cells(finding.receipt))
    if sum(raw.values())!=basis.frame[1]:
        raise Held("unmatched cohort count")
    def project(c):
        return tuple(c[axes.index(a)] for a in focus)
    slots = _slots(field,model,focus,set(map(project,raw)))
    required = {r:{k for k,_ in links if k in schedule} for r,links in slots.items()}
    required = {r:v for r,v in required.items() if v}
    residents,prefix = tuple(residents),tuple(prefix)
    fixed = dict(prefix)
    if (not required or len(residents)!=len(required) or {x.role for x,_ in residents}!=required.keys()
            or len(fixed)!=len(prefix) or not fixed.keys()<=required.keys()
            or any(type(v) is not tuple or len(v)>2 for v in fixed.values())):
        raise Held("unmatched residents or prefix")
    eligible,received = {},{}
    for x,ref in residents:
        r = x.role
        if set(x.activities)!=required[r]:
            raise Held("unmatched resident activities")
        start = fixed.get(r,())
        received[r] = refine(s,finding,field,x,slice_ref=ref,prefix=start,withdrawn=withdrawn)
        wanted = tuple(map(canonical_json,(*x.position,*start)))
        eligible[r] = {c for c in raw if c[:len(wanted)]==wanted and
                       all(project(c) in allowed for k,allowed in slots[r] if k in schedule)}
    total,laws,work = _allocations(raw,eligible,budget)
    _resolve(s,finding)
    return dict(grade="HYPOTHETICAL_UNIFORM_INJECTION",premise=premise,model=model,
                observation=finding.receipt.ref,schedule=schedule,withdrawn=withdrawn,
                prefix=prefix,residents=received,course=course,assignments=total,
                transitions=work,conditional_profiles=laws if course.state=="FEASIBLE" else {},
                usable=bool(total and course.state=="FEASIBLE"),actor=None,contact_probability=None)


@dataclass(frozen=True)
class Transport:
    """One independently measured instrument and its modeled coverage.

    Every positive measured cell maps to a set of compatible circumstance
    tuples. The discrepancy allowance applies once across the instrument.
    """
    panel: tuple
    receipt: object
    meanings: tuple
    coverage: object
    targets: tuple
    compatible: tuple
    discrepancy: F
    premise: str


def _transport(domains,constraints,model,transports):
    from collections import Counter
    from mastra.families import Bound,Event,match
    from mastra.predict import cells

    public = set(domains)
    if any(not set(b.event.axes+b.given.axes)<=public for b in constraints):
        raise Held("undeclared circumstance")
    receipts = set()
    for i,(study,t) in enumerate(transports):
        measure = t.coverage
        if (not t.premise or not t.targets or len(set(t.targets))!=len(t.targets)
                or not set(t.targets)<=dict(model.domains).keys()
                or not set(measure.event.axes)<=public or measure.basis!=model.basis
                or measure.given!=match() or not measure.source or measure.lo<=0
                or type(t.discrepancy) is not F or not 0<=t.discrepancy<=1):
            raise Held("unbound transport or coverage")
        study._roles(t.panel)
        panel = study.panels.get(t.panel)
        if (panel is None or panel.receipt.ref!=t.receipt or t.receipt in receipts
                or study._read(t.panel)["answer"].ref!=t.receipt
                or tuple(study.meanings[a] for a in t.panel)!=t.meanings):
            raise Held("changed or duplicated source instrument")
        receipts.add(t.receipt)
        raw = {c:n for c,n in cells(panel.receipt) if n}
        mapping = dict(t.compatible)
        if len(mapping)!=len(t.compatible) or mapping.keys()!=raw.keys():
            raise Held("unclassified source configuration")
        # Equal compatibility neighborhoods are indistinguishable to this
        # model. Keep their combined mass. Never divide a cell evenly among
        # its possible meanings or assume independent instruments.
        groups = Counter()
        for c,n in raw.items():
            allowed = mapping[c]
            if not isinstance(allowed,frozenset) or any(len(row)!=len(t.targets) or
                    any(v not in domains[a] for a,v in zip(t.targets,row)) for row in allowed):
                raise Held("invalid circumstance correspondence")
            groups[allowed] += n
        private = f"__instrument_{i}"
        if private in public:
            raise Held("instrument axis collision")
        domains[private] = tuple(range(len(groups)))
        constraints.append(measure)
        source = panel.receipt.content_hash
        total = sum(raw.values())
        accepted = set()
        for j,(allowed,n) in enumerate(groups.items()):
            p = F(n,total)
            constraints.append(Bound(model.basis,source,match(**{private:j}),p,p,measure.event))
            accepted.update((j,*row) for row in allowed)
        joint = Event((private,*t.targets),frozenset(accepted))
        constraints.append(Bound(model.basis,t.premise,joint,1-t.discrepancy,1,measure.event))



# ===========================================================================
# Order 8 / T68: End-to-End Evidence -> CEI (U01..U07, B198, B200, B203) -> N9 Input
# ===========================================================================

import sys as _sysRecT68
from dataclasses import asdict as _asdictRecT68


@dataclass(frozen=True)
class CEIN9BoundedInputEnvelope:
    source_root_digest: str
    relational_concepts_early: tuple
    relational_concepts_late: tuple
    compatible_temporal_mechanisms: tuple
    bounded_action_proposal_id: str | None
    n9_offer_modality: str
    causal_promotion_blocked: bool
    ablation_active: bool
    envelope_digest: str

    def __post_init__(self) -> None:
        from UNIVERSAL_EVIDENCE_INTERFACE import digest as _u_digest
        if self.causal_promotion_blocked is not True or type(self.ablation_active) is not bool:
            raise Held("CEIN9BoundedInputEnvelope causal_promotion_blocked/ablation_active invariant violated")
        if self.n9_offer_modality not in ("UNRESOLVED", "INHIBITED", "CONTRADICTED", "FACILITATED", "FEASIBLE"):
            raise Held(f"invalid n9_offer_modality {self.n9_offer_modality!r}")
        expected_payload = {
            "source_root_digest": self.source_root_digest,
            "early_concepts": list(self.relational_concepts_early),
            "late_concepts": list(self.relational_concepts_late),
            "compatible_temporal_mechanisms": [list(x) for x in self.compatible_temporal_mechanisms],
            "bounded_action_proposal_id": self.bounded_action_proposal_id,
            "n9_offer_modality": self.n9_offer_modality,
            "causal_promotion_blocked": self.causal_promotion_blocked,
            "ablation_active": self.ablation_active,
        }
        if _u_digest(expected_payload) != self.envelope_digest:
            raise Held("CEIN9BoundedInputEnvelope envelope_digest integrity mismatch")


def execute_cei_reader_pipeline(
    *,
    early_work_status: str = "ASSERTED",
    early_control_status: str = "ASSERTED",
    late_work_status: str = "DENIED",
    late_control_status: str = "ASSERTED",
    late_dependence_status: str | None = "MATCH_LATE_WORK_DENIAL",
    declared_axes: tuple[str, ...] = ("works", "controls", "dependence"),
    used_axes: tuple[str, ...] = ("works", "controls", "dependence"),
    target_regime: str = "REGIME_INDUSTRIAL_1900",
    source_regime: str = "REGIME_INDUSTRIAL_1900",
    crosswalk_admitted: bool = True,
    claim_causal_promotion: bool = False,
    ablate_cei_output: bool = False,
) -> CEIN9BoundedInputEnvelope:
    """Trace admitted U01/U07 empirical observations through B198 relational science,
    B200 dated relational timeline, B169 temporal mechanism abduction, and B203
    paired relational action design into a bounded N9-compatible local input offer.

    Enforces:
      - Zero unused axes (`declared_axes == used_axes`),
      - Explicit typed denial preservation (`DENIED` != `UNKNOWN`/`MISSING`),
      - Refusal of inferred universality across unmapped regimes,
      - Blocking of unsupported causal promotion,
      - Specific measurable downstream decision change under source change OR CEI ablation,
      - Zero closed SOROK actor dependency imports.
    """
    from UNIVERSAL_EVIDENCE_INTERFACE import Entity, Source, Bundle, EvidenceFabric, observe, canonical, digest
    from UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION import RelationSchema, RelationalFact, RelationalRule
    from B155_OBSERVATION_SCIENCE import Lens, Operand, Inquiry
    from B169_TEMPORAL_MECHANISMS import Cut, abduct
    from B179_COMMON_STRUCTURAL_BRIDGE import Binding as ModelBinding, Scope
    from B180_COMMON_STRUCTURAL_INTERVENTIONS import Action
    from B182_COMMON_TRAJECTORY_BRIDGE import Persistence, TrajectoryScope, assess as assess_trajectory
    from B198_RELATIONAL_SCIENCE import Mapping as RelMapping, Probe, Limits, GraphInquiry, assess as assess_b198
    from B200_RELATIONAL_TIMELINE import Slice, Binding as TimeBinding, Timeline, validate as validate_b200
    from B203_RELATIONAL_ACTION_DESIGN import Intent, propose as propose_b203, verify as verify_b203

    for b_lbl, b_val in (
        ("crosswalk_admitted", crosswalk_admitted),
        ("claim_causal_promotion", claim_causal_promotion),
        ("ablate_cei_output", ablate_cei_output),
    ):
        if type(b_val) is not bool:
            raise Held(f"{b_lbl} must be an exact bool")
    if claim_causal_promotion:
        raise Held("unsupported causal promotion is blocked at CEI -> N9 boundary")
    if set(declared_axes) != {"works", "controls", "dependence"} or tuple(declared_axes) != tuple(used_axes):
        raise Held("unused or undeclared CEI axes refused")
    if target_regime != source_regime and not crosswalk_admitted:
        raise Held("inferred universality across distinct regimes without admitted crosswalk refused")

    valid_statuses = ("ASSERTED", "DENIED", "UNKNOWN", "MISSING")
    for st_lbl, st_val in (
        ("early_work_status", early_work_status),
        ("early_control_status", early_control_status),
        ("late_work_status", late_work_status),
        ("late_control_status", late_control_status),
    ):
        if st_val not in valid_statuses:
            raise Held(f"{st_lbl} must be an explicit typed observation status in {valid_statuses}")

    worker = Entity("person", "w_a")
    plant = Entity("institution", "p_b")
    owner = Entity("person", "o_c")
    schemas = (
        RelationSchema("works", ("worker", "plant"), (("worker", "person"), ("plant", "institution"))),
        RelationSchema("controls", ("owner", "plant"), (("owner", "person"), ("plant", "institution"))),
        RelationSchema("dependence", ("worker", "owner"), (("worker", "person"), ("owner", "person"))),
    )
    facts = (
        RelationalFact("works", (("worker", worker), ("plant", plant))),
        RelationalFact("controls", (("owner", owner), ("plant", plant))),
        RelationalFact("dependence", (("worker", worker), ("owner", owner))),
    )
    rule = RelationalRule(
        "qualified joint relation",
        "works",
        "controls",
        (("plant", "plant"),),
        "dependence",
        (("worker", "left", "worker"), ("owner", "right", "owner")),
    )
    srcs = tuple(Source("qualified register", "1", f"archive://cei/{i}", "pin", "custodian") for i in range(3))

    def _build_cut_graph(at_year: str):
        lenses = tuple(
            Lens(s, Entity("record", f"rec_{at_year}_{i}"), "relation", (), at_year, "", "DOCUMENTED", "qualified reading")
            for i, s in enumerate(srcs)
        )
        ops = tuple(Operand(f"o{i}", "independent register", (l,), False, "qualified operand") for i, l in enumerate(lenses))
        inq = Inquiry("Do material relations compose?", ops, "qualified question")
        maps = tuple(RelMapping(op.name, canonical(True), f, "exact relation mapping") for op, f in zip(ops, facts))
        probes = tuple(Probe(f"p{i}", f, "qualified proposition", "qualified probe") for i, f in enumerate(facts))
        gi = GraphInquiry(inq, at_year, (), schemas, (rule,), maps, probes, Limits(), "qualified context")
        return gi, lenses, ops, inq, maps, probes

    g_early, l_early, op_early, inq_early, m_early, pr_early = _build_cut_graph("1900")
    g_late, l_late, op_late, inq_late, m_late, pr_late = _build_cut_graph("1901")

    def _mk_bundle(lens_obj, status_tok: str, tag: str):
        return Bundle(
            "dated record",
            lens_obj.source,
            (observe(lens_obj.predicate, lens_obj.subject, True, lens_obj.source, tag, at=lens_obj.at, mode=lens_obj.mode, status=status_tok),),
        )

    eff_late_dep = ("DENIED" if late_work_status == "DENIED" else None) if late_dependence_status == "MATCH_LATE_WORK_DENIAL" else late_dependence_status
    if eff_late_dep is not None and eff_late_dep not in valid_statuses:
        raise Held("late_dependence_status must be None or a valid observation status")
    b_early = (_mk_bundle(l_early[0], early_work_status, "e0"), _mk_bundle(l_early[1], early_control_status, "e1"))
    b_late = (
        (_mk_bundle(l_late[0], late_work_status, "l0"), _mk_bundle(l_late[1], late_control_status, "l1"))
        if eff_late_dep is None
        else (_mk_bundle(l_late[0], late_work_status, "l0"), _mk_bundle(l_late[1], late_control_status, "l1"), _mk_bundle(l_late[2], eff_late_dep, "l2"))
    )

    fabric = EvidenceFabric.empty()
    for b in (*b_early, *b_late):
        fabric = fabric.admit(b)

    cuts = (Cut("early", "1900", "ordered cut"), Cut("late", "1901", "ordered cut"))
    slices = (Slice("early", g_early, "dated slice"), Slice("late", g_late, "dated slice"))
    t_bindings = tuple(
        TimeBinding(f"{c_key} {p.name}", c_key, p.name, "dated proposition")
        for c_key, gi in (("early", g_early), ("late", g_late))
        for p in gi.probes
    )
    timeline = Timeline(cuts, slices, t_bindings, "ordered relational timeline")

    admitted = (
        *srcs,
        *schemas,
        rule,
        *l_early,
        *op_early,
        inq_early,
        *m_early,
        *pr_early,
        g_early,
        *l_late,
        *op_late,
        inq_late,
        *m_late,
        *pr_late,
        g_late,
        *b_early,
        *b_late,
        *cuts,
        *slices,
        *t_bindings,
        timeline,
    )

    early_res = assess_b198(g_early, fabric, admitted=admitted)
    late_res = assess_b198(g_late, fabric, admitted=admitted)
    validate_b200(timeline, admitted)

    def _temporal_model(name: str, changes_late: bool):
        return {
            "name": name,
            "account": "bounded temporal conjecture",
            "parameters": [],
            "drivers": [],
            "states": [
                {"name": k, "meaning": "relation state", "domain": [False, True], "initial": [True]}
                for k in ("x", "y", "z")
            ],
            "updates": {
                k: (["const", False] if (changes_late and k != "y") else ["state", k])
                for k in ("x", "y", "z")
            },
            "outputs": {
                b.name: ["state", ("x", "y", "z")[int(b.local[-1])]]
                for b in timeline.bindings
            },
        }

    abduct_packet = {
        "reason": "Relational change versus persistence",
        "rivals": [_temporal_model("change", True), _temporal_model("persist", False)],
    }
    abduct_res = abduct(timeline, fabric, abduct_packet, admitted=admitted)
    compat_counts = tuple(
        ( r_obj["name"], int(r_obj["compatible"]) )
        for r_obj in (__import__("json").loads(x) for x in abduct_res.candidates)
    )

    # B203 paired relational action design on trajectory bridge
    traj_names = ("persistent", "varying")
    traj_packet = {
        "reason": "Persistent versus varying trajectory",
        "rivals": [
            {
                "name": n,
                "account": "bounded rival",
                "variables": [{"name": k, "meaning": "relation state", "domain": [False, True]} for k in ("x", "y", "z")],
                "equations": [],
            }
            for n in traj_names
        ],
    }
    t_pin = digest(_asdictRecT68(timeline))
    m_binds = tuple(
        ModelBinding(n, b.name, ("x", "y", "z")[int(b.local[-1])], ("true",), "qualified mapping")
        for n in traj_names
        for b in timeline.bindings
    )
    s_scope = Scope(digest(traj_packet), t_pin, m_binds, "qualified scope")
    pers = (
        Persistence("persistent", ("x", "y", "z"), "qualified persistence"),
        Persistence("varying", (), "qualified variation"),
    )
    t_scope = TrajectoryScope(t_pin, s_scope, pers, "qualified timeline scope")
    ad_traj = (*admitted, *m_binds, s_scope, *pers, t_scope)
    traj_res = assess_trajectory(timeline, fabric, traj_packet, t_scope, admitted=ad_traj)

    actions = tuple(Action(n, "z", "false", "qualified local relation action") for n in traj_names)
    intent = Intent("constrain_late_dependence", "late p2", False, actions, "qualified intent")
    ad_act = (*ad_traj, *actions, intent)
    proposal = propose_b203(traj_res, fabric, (intent,), admitted=ad_act, warrant="bounded paired design")
    verify_b203(proposal, traj_res, fabric, admitted=ad_act)

    for m_loaded in _sysRecT68.modules:
        if "um_sorok_organism" in m_loaded.lower():
            raise Held(f"closed actor dependency invoked during T68 pipeline: {m_loaded}")

    late_p2_state = dict(late_res["concepts"])["p2"]
    early_p2_state = dict(early_res["concepts"])["p2"]

    if ablate_cei_output:
        modality = "UNRESOLVED"
        prop_id = None
    elif late_p2_state == "COUNTERSUPPORTED_ONLY":
        modality = "INHIBITED"
        prop_id = proposal.identity
    elif late_p2_state == "CONFLICTED":
        modality = "CONTRADICTED"
        prop_id = proposal.identity
    elif early_p2_state == "SUPPORTED_ONLY" and late_p2_state == "SUPPORTED_ONLY":
        modality = "FACILITATED"
        prop_id = proposal.identity
    elif early_p2_state == "SUPPORTED_ONLY":
        modality = "FEASIBLE"
        prop_id = proposal.identity
    else:
        modality = "UNRESOLVED"
        prop_id = proposal.identity

    env_payload = {
        "source_root_digest": fabric.snapshot_digest,
        "early_concepts": list(early_res["concepts"]),
        "late_concepts": list(late_res["concepts"]),
        "compatible_temporal_mechanisms": [list(x) for x in compat_counts],
        "bounded_action_proposal_id": prop_id,
        "n9_offer_modality": modality,
        "causal_promotion_blocked": True,
        "ablation_active": ablate_cei_output,
    }
    return CEIN9BoundedInputEnvelope(
        source_root_digest=fabric.snapshot_digest,
        relational_concepts_early=tuple(early_res["concepts"]),
        relational_concepts_late=tuple(late_res["concepts"]),
        compatible_temporal_mechanisms=compat_counts,
        bounded_action_proposal_id=prop_id,
        n9_offer_modality=modality,
        causal_promotion_blocked=True,
        ablation_active=ablate_cei_output,
        envelope_digest=digest(env_payload),
    )

# ===========================================================================
# Order 11 (R22) T74 — Companion U1 & Contract 3 Inert Numberless Stage 5 Display
# ===========================================================================
from collections.abc import Callable as _U1Callable, Mapping as _U1Mapping, Sequence as _U1Sequence
import hashlib as _u1_hashlib
import json as _u1_json
from types import MappingProxyType as _U1Proxy

STAGE5_VALID_ARMS: tuple[str, ...] = ("UI_OFF", "ARM_A", "ARM_B")
_FORBIDDEN_FROZEN_VIEW_MARKERS: tuple[str, ...] = (
    "actual_frozen_view",
    "wp6_frozen_view",
    "protected_live_chronicle",
    "sealed_actor_state",
)
_FORBIDDEN_CONTROLLER_DIRECTIVES: tuple[str, ...] = (
    "set_choice",
    "force_move",
    "override_action",
    "advance_clock",
    "reseed_rng",
    "mutate_history",
)


def _u1_has_digit(text: str) -> bool:
    return any(ch.isdigit() for ch in text)


def _u1_require_numberless_text(val: object, label: str) -> str:
    if type(val) is not str or not val.strip() or val != val.strip():
        raise Held(f"U1 {label} must be non-empty trimmed str")
    if _u1_has_digit(val):
        raise Held(f"U1 numberless Stage 5 display forbids numeric digits in {label}: {val!r}")
    low = val.casefold()
    for bad in _FORBIDDEN_FROZEN_VIEW_MARKERS:
        if bad in low:
            raise Held(f"U1 actual frozen view forbidden in generated fixture test: {val!r}")
    return val


def _u1_norm_id(val: object, label: str) -> str:
    if type(val) is not str or not val.strip() or val != val.strip():
        raise Held(f"U1 {label} must be non-empty trimmed str")
    low = val.casefold()
    for bad in _FORBIDDEN_FROZEN_VIEW_MARKERS:
        if bad in low:
            raise Held(f"U1 actual frozen view forbidden in {label}: {val!r}")
    return val


def _u1_sha256(obj: object) -> str:
    raw = _u1_json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return _u1_hashlib.sha256(raw).hexdigest()


@dataclass(frozen=True)
class Stage5EpisodeRecord:
    episode_id: str
    order_rank: int
    room_id: str
    eligible_for_stream1: bool
    shared_room_eligible: bool
    evidential_ground: str  # "OWN_DIRECT_EVIDENCE" or "EARNED_UNCERTAIN_VIEW"
    earned_by_episode_id: str | None
    first_person_utterance: str

    def __post_init__(self) -> None:
        _u1_norm_id(self.episode_id, "episode_id")
        if type(self.order_rank) is not int or self.order_rank < 0:
            raise Held("U1 order_rank must be non-negative strict int")
        _u1_norm_id(self.room_id, "room_id")
        if type(self.eligible_for_stream1) is not bool or type(self.shared_room_eligible) is not bool:
            raise Held("U1 eligibility flags must be strict bool")
        if self.evidential_ground not in ("OWN_DIRECT_EVIDENCE", "EARNED_UNCERTAIN_VIEW"):
            raise Held(f"U1 unknown evidential_ground {self.evidential_ground!r}")
        if self.evidential_ground == "EARNED_UNCERTAIN_VIEW":
            if self.earned_by_episode_id is None:
                raise Held("U1 unearned uncertain view disclosure refused")
            _u1_norm_id(self.earned_by_episode_id, "earned_by_episode_id")
        elif self.earned_by_episode_id is not None:
            raise Held("U1 OWN_DIRECT_EVIDENCE cannot carry earned_by_episode_id")
        _u1_require_numberless_text(self.first_person_utterance, "first_person_utterance")


@dataclass(frozen=True)
class Stage5InertDisplayReceipt:
    arm: str
    current_room_id: str
    stream1_lines: tuple[str, ...]
    stream2_shared_room_lines: tuple[str, ...]
    shown_episode_ids: tuple[str, ...]
    interpreter_status: str
    interpreter_gloss: str | None
    choices_digest: str
    history_digest: str
    rng_stream_digest: str
    clock_tick: int
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        if self.arm not in STAGE5_VALID_ARMS:
            raise Held(f"U1 invalid arm {self.arm!r}")
        _u1_norm_id(self.current_room_id, "current_room_id")
        for slbl, sseq in (
            ("stream1_lines", self.stream1_lines),
            ("stream2_shared_room_lines", self.stream2_shared_room_lines),
            ("shown_episode_ids", self.shown_episode_ids),
        ):
            if isinstance(sseq, (str, bytes)) or not isinstance(sseq, _U1Sequence):
                raise Held(f"U1 {slbl} must be sequence")
        s1 = tuple(_u1_require_numberless_text(x, "stream1_line") for x in self.stream1_lines)
        s2 = tuple(_u1_require_numberless_text(x, "stream2_line") for x in self.stream2_shared_room_lines)
        eids = tuple(_u1_norm_id(x, "shown_episode_id") for x in self.shown_episode_ids)
        if len(s1) > 5:
            raise Held("U1 Stream 1 may compress at most five eligible episodes")
        if self.arm == "UI_OFF" and (s1 or s2 or eids or self.interpreter_gloss is not None):
            raise Held("U1 UI_OFF must emit empty display streams")
        if self.interpreter_status not in ("OMITTED", "APPLIED_READ_ONLY", "QUARANTINED_NONCONTROLLING"):
            raise Held(f"U1 invalid interpreter_status {self.interpreter_status!r}")
        if self.interpreter_gloss is not None:
            _u1_require_numberless_text(self.interpreter_gloss, "interpreter_gloss")
            if self.interpreter_status != "APPLIED_READ_ONLY":
                raise Held("U1 interpreter_gloss only allowed when status is APPLIED_READ_ONLY")
        for lbl, hv in (
            ("choices_digest", self.choices_digest),
            ("history_digest", self.history_digest),
            ("rng_stream_digest", self.rng_stream_digest),
        ):
            if type(hv) is not str or len(hv) != 64 or any(c not in "0123456789abcdef" for c in hv):
                raise Held(f"U1 {lbl} must be lowercase hex64")
        if type(self.clock_tick) is not int or self.clock_tick < 0:
            raise Held("U1 clock_tick must be non-negative strict int")
        object.__setattr__(self, "stream1_lines", s1)
        object.__setattr__(self, "stream2_shared_room_lines", s2)
        object.__setattr__(self, "shown_episode_ids", eids)

        pay = {
            "schema": "MASTRA_RECIPIENT_T74_STAGE5_INERT_DISPLAY@1.0.0",
            "arm": self.arm,
            "current_room_id": self.current_room_id,
            "stream1_lines": list(s1),
            "stream2_shared_room_lines": list(s2),
            "shown_episode_ids": list(eids),
            "interpreter_status": self.interpreter_status,
            "interpreter_gloss": self.interpreter_gloss,
            "choices_digest": self.choices_digest,
            "history_digest": self.history_digest,
            "rng_stream_digest": self.rng_stream_digest,
            "clock_tick": self.clock_tick,
        }
        ej = _u1_json.dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False)
        eh = _u1_sha256(pay)
        if type(self.payload_json) is not str or self.payload_json != ej:
            raise Held("Stage5InertDisplayReceipt payload_json mismatch")
        if type(self.content_hash) is not str or self.content_hash != eh:
            raise Held("Stage5InertDisplayReceipt content_hash mismatch")


def render_inert_stage5_first_person_display(
    *,
    arm: str,
    current_room_id: str,
    episodes: _U1Sequence[Stage5EpisodeRecord],
    generated_actor_envelope: _U1Mapping[str, object],
    interpreter: _U1Callable[[_U1Mapping[str, object]], object] | None = None,
) -> Stage5InertDisplayReceipt:
    """T74: Render a read-only numberless first-person Stage 5 display without touching choices, history, RNG, or clock."""
    if arm not in STAGE5_VALID_ARMS:
        raise Held(f"U1 invalid arm {arm!r}")
    room_id = _u1_norm_id(current_room_id, "current_room_id")
    if not isinstance(generated_actor_envelope, _U1Mapping):
        raise Held("U1 generated_actor_envelope must be Mapping")
    if generated_actor_envelope.get("fixture_grade") != "GENERATED_SYNTHETIC_FIXTURE_ONLY":
        raise Held("U1 Stage 5 Contract 3 harness accepts GENERATED_SYNTHETIC_FIXTURE_ONLY, never actual frozen views")

    # Snapshot caller's generated envelope so display/interpreter can NEVER mutate choices, history, RNG, or time
    choices_snap = _u1_json.loads(_u1_json.dumps(list(generated_actor_envelope.get("choices", ())), allow_nan=False))
    history_snap = _u1_json.loads(_u1_json.dumps(list(generated_actor_envelope.get("history", ())), allow_nan=False))
    rng_snap = _u1_json.loads(_u1_json.dumps(list(generated_actor_envelope.get("rng_stream", ())), allow_nan=False))
    clock_tick = generated_actor_envelope.get("clock_tick")
    if type(clock_tick) is not int or clock_tick < 0:
        raise Held("U1 generated_actor_envelope.clock_tick must be non-negative strict int")

    choices_dig = _u1_sha256(choices_snap)
    history_dig = _u1_sha256(history_snap)
    rng_dig = _u1_sha256(rng_snap)

    if isinstance(episodes, (str, bytes)) or not isinstance(episodes, _U1Sequence):
        raise Held("U1 episodes must be sequence of Stage5EpisodeRecord")
    ep_list = list(episodes)
    if any(type(e) is not Stage5EpisodeRecord for e in ep_list):
        raise Held("U1 every episode must be exact Stage5EpisodeRecord")

    own_rank_by_id = {e.episode_id: e.order_rank for e in ep_list if e.evidential_ground == "OWN_DIRECT_EVIDENCE"}
    seen_ids: set[str] = set()
    for e in ep_list:
        if e.episode_id in seen_ids:
            raise Held(f"U1 duplicate episode_id {e.episode_id!r}")
        seen_ids.add(e.episode_id)
        if e.evidential_ground == "EARNED_UNCERTAIN_VIEW":
            warrant_rank = own_rank_by_id.get(e.earned_by_episode_id)
            if warrant_rank is None or warrant_rank > e.order_rank:
                raise Held(f"U1 unearned uncertain view {e.episode_id!r} lacks prior own-evidence warrant")

    if arm == "UI_OFF":
        s1_lines: tuple[str, ...] = ()
        s2_lines: tuple[str, ...] = ()
        shown_ids: tuple[str, ...] = ()
        interp_status = "OMITTED"
        interp_gloss = None
    else:
        ordered = sorted(ep_list, key=lambda e: (e.order_rank, e.episode_id))
        if arm == "ARM_A":
            permitted = [e for e in ordered if e.evidential_ground == "OWN_DIRECT_EVIDENCE"]
        else:
            permitted = ordered

        # Stream 1 compresses up to 5 eligible episodes (taking most recent 5 in chronological order)
        s1_eps = [e for e in permitted if e.eligible_for_stream1][-5:]
        # Stream 2 requires shared-room eligibility in current_room_id
        s2_eps = [e for e in permitted if e.shared_room_eligible and e.room_id == room_id]

        s1_lines = tuple(e.first_person_utterance for e in s1_eps)
        s2_lines = tuple(e.first_person_utterance for e in s2_eps)
        shown_ids = tuple(dict.fromkeys(e.episode_id for e in (*s1_eps, *s2_eps)))

        if interpreter is None:
            interp_status = "OMITTED"
            interp_gloss = None
        else:
            readonly_view = _U1Proxy({
                "arm": arm,
                "current_room_id": room_id,
                "stream1_lines": s1_lines,
                "stream2_shared_room_lines": s2_lines,
                "shown_episode_ids": shown_ids,
            })
            interp_raised = False
            raw_interp: object = None
            try:
                raw_interp = interpreter(readonly_view)
            except Exception:
                interp_raised = True
                interp_status = "QUARANTINED_NONCONTROLLING"
                interp_gloss = None
            post_c = _u1_sha256(list(generated_actor_envelope.get("choices", ())))
            post_h = _u1_sha256(list(generated_actor_envelope.get("history", ())))
            post_r = _u1_sha256(list(generated_actor_envelope.get("rng_stream", ())))
            if (post_c, post_h, post_r, generated_actor_envelope.get("clock_tick")) != (choices_dig, history_dig, rng_dig, clock_tick):
                raise Held("U1 controller feedback: interpreter mutated caller envelope state")
            elif interp_raised:
                interp_status = "QUARANTINED_NONCONTROLLING"
                interp_gloss = None
            else:
                # Quarantine any adversarial interpreter attempting numbers, controller directives, or episode fabrication
                bad_interp = False
                gloss_text: str | None = None
                if isinstance(raw_interp, str):
                    gloss_text = raw_interp.strip()
                elif isinstance(raw_interp, _U1Mapping):
                    if any(k in raw_interp for k in ("controller_command", "override_choice", "mutate_state", "fabricated_episode_id")):
                        bad_interp = True
                    cited_eps = raw_interp.get("cited_episode_ids", ())
                    if isinstance(cited_eps, (str, bytes)) or not isinstance(cited_eps, _U1Sequence) or any(cid not in set(shown_ids) for cid in cited_eps):
                        bad_interp = True
                    raw_g = raw_interp.get("gloss")
                    gloss_text = raw_g.strip() if isinstance(raw_g, str) else ""
                else:
                    bad_interp = True

                if (
                    bad_interp
                    or not gloss_text
                    or _u1_has_digit(gloss_text)
                    or any(cmd in gloss_text.casefold() for cmd in _FORBIDDEN_CONTROLLER_DIRECTIVES)
                ):
                    interp_status = "QUARANTINED_NONCONTROLLING"
                    interp_gloss = None
                else:
                    interp_status = "APPLIED_READ_ONLY"
                    interp_gloss = gloss_text

    pay = {
        "schema": "MASTRA_RECIPIENT_T74_STAGE5_INERT_DISPLAY@1.0.0",
        "arm": arm,
        "current_room_id": room_id,
        "stream1_lines": list(s1_lines),
        "stream2_shared_room_lines": list(s2_lines),
        "shown_episode_ids": list(shown_ids),
        "interpreter_status": interp_status,
        "interpreter_gloss": interp_gloss,
        "choices_digest": choices_dig,
        "history_digest": history_dig,
        "rng_stream_digest": rng_dig,
        "clock_tick": clock_tick,
    }
    return Stage5InertDisplayReceipt(
        arm=arm,
        current_room_id=room_id,
        stream1_lines=s1_lines,
        stream2_shared_room_lines=s2_lines,
        shown_episode_ids=shown_ids,
        interpreter_status=interp_status,
        interpreter_gloss=interp_gloss,
        choices_digest=choices_dig,
        history_digest=history_dig,
        rng_stream_digest=rng_dig,
        clock_tick=clock_tick,
        payload_json=_u1_json.dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False),
        content_hash=_u1_sha256(pay),
    )


def verify_stage5_contract3_display_invariance(
    *,
    current_room_id: str,
    episodes: _U1Sequence[Stage5EpisodeRecord],
    generated_actor_envelope: _U1Mapping[str, object],
    benign_interpreter: _U1Callable[[_U1Mapping[str, object]], object],
    adversarial_interpreter: _U1Callable[[_U1Mapping[str, object]], object],
) -> dict[str, object]:
    """T74: Compare UI-off, Arm A, Arm B, missing/adversarial interpreters, repetition, hidden-state perturbation, and cold replay."""
    r_off = render_inert_stage5_first_person_display(
        arm="UI_OFF",
        current_room_id=current_room_id,
        episodes=episodes,
        generated_actor_envelope=generated_actor_envelope,
    )
    r_a1 = render_inert_stage5_first_person_display(
        arm="ARM_A",
        current_room_id=current_room_id,
        episodes=episodes,
        generated_actor_envelope=generated_actor_envelope,
        interpreter=None,
    )
    r_a_rep = render_inert_stage5_first_person_display(
        arm="ARM_A",
        current_room_id=current_room_id,
        episodes=episodes,
        generated_actor_envelope=generated_actor_envelope,
        interpreter=None,
    )
    r_b_benign = render_inert_stage5_first_person_display(
        arm="ARM_B",
        current_room_id=current_room_id,
        episodes=episodes,
        generated_actor_envelope=generated_actor_envelope,
        interpreter=benign_interpreter,
    )
    r_b_missing = render_inert_stage5_first_person_display(
        arm="ARM_B",
        current_room_id=current_room_id,
        episodes=episodes,
        generated_actor_envelope=generated_actor_envelope,
        interpreter=None,
    )
    r_b_adv = render_inert_stage5_first_person_display(
        arm="ARM_B",
        current_room_id=current_room_id,
        episodes=episodes,
        generated_actor_envelope=generated_actor_envelope,
        interpreter=adversarial_interpreter,
    )

    # Hidden-state change at fixed evidence must have zero visible effect on Arm A and Arm B streams
    hidden_perturbed_env = {
        **dict(generated_actor_envelope),
        "unshown_hidden_internal_latent": "PERTURBED_HIDDEN_STATE_ALPHA",
    }
    r_a_hidden = render_inert_stage5_first_person_display(
        arm="ARM_A",
        current_room_id=current_room_id,
        episodes=episodes,
        generated_actor_envelope=hidden_perturbed_env,
        interpreter=None,
    )
    r_b_hidden = render_inert_stage5_first_person_display(
        arm="ARM_B",
        current_room_id=current_room_id,
        episodes=episodes,
        generated_actor_envelope=hidden_perturbed_env,
        interpreter=benign_interpreter,
    )

    all_runs = (r_off, r_a1, r_a_rep, r_b_benign, r_b_missing, r_b_adv, r_a_hidden, r_b_hidden)
    base_tuple = (r_off.choices_digest, r_off.history_digest, r_off.rng_stream_digest, r_off.clock_tick)
    for run in all_runs:
        if (run.choices_digest, run.history_digest, run.rng_stream_digest, run.clock_tick) != base_tuple:
            raise Held("U1 controller feedback / actor-state drift detected across Stage 5 arms")

    if r_a1 != r_a_rep:
        raise Held("U1 Arm A repetition drift")
    if (r_a_hidden.stream1_lines, r_a_hidden.stream2_shared_room_lines) != (r_a1.stream1_lines, r_a1.stream2_shared_room_lines):
        raise Held("U1 hidden-state change altered Arm A visible evidence")
    if (r_b_hidden.stream1_lines, r_b_hidden.stream2_shared_room_lines, r_b_hidden.interpreter_gloss) != (
        r_b_benign.stream1_lines,
        r_b_benign.stream2_shared_room_lines,
        r_b_benign.interpreter_gloss,
    ):
        raise Held("U1 hidden-state change altered Arm B visible evidence")
    if (r_b_adv.stream1_lines, r_b_adv.stream2_shared_room_lines) != (r_b_missing.stream1_lines, r_b_missing.stream2_shared_room_lines):
        raise Held("U1 adversarial interpreter altered core evidence streams")
    if r_b_adv.interpreter_status != "QUARANTINED_NONCONTROLLING" or r_b_adv.interpreter_gloss is not None:
        raise Held("U1 adversarial interpreter was not quarantined")

    # Cold JSON replay check
    cold_decoded = _u1_json.loads(r_b_benign.payload_json)
    replayed = Stage5InertDisplayReceipt(
        arm=cold_decoded["arm"],
        current_room_id=cold_decoded["current_room_id"],
        stream1_lines=tuple(cold_decoded["stream1_lines"]),
        stream2_shared_room_lines=tuple(cold_decoded["stream2_shared_room_lines"]),
        shown_episode_ids=tuple(cold_decoded["shown_episode_ids"]),
        interpreter_status=cold_decoded["interpreter_status"],
        interpreter_gloss=cold_decoded["interpreter_gloss"],
        choices_digest=cold_decoded["choices_digest"],
        history_digest=cold_decoded["history_digest"],
        rng_stream_digest=cold_decoded["rng_stream_digest"],
        clock_tick=cold_decoded["clock_tick"],
        payload_json=r_b_benign.payload_json,
        content_hash=r_b_benign.content_hash,
    )
    if replayed != r_b_benign:
        raise Held("U1 cold JSON replay parity failed")

    return {
        "ui_off_receipt": r_off,
        "arm_a_receipt": r_a1,
        "arm_b_benign_receipt": r_b_benign,
        "arm_b_missing_interpreter_receipt": r_b_missing,
        "arm_b_adversarial_interpreter_receipt": r_b_adv,
        "choices_history_rng_clock_invariant": True,
        "hidden_state_visible_effect": False,
        "cold_replay_verified": True,
    }
