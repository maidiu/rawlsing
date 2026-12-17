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
