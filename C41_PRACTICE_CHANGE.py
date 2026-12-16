"""Separate composition, practice and reporting changes in qualified model laws.

No causal identification, respondent transport, population inference or native
source issuance. The dated Field record and its hypothetical staffing relation
constrain each law independently. A comparison is not a reconstructed history.
"""
from dataclasses import dataclass, replace
from C35_TARGET_FAMILY import capture, Snapshot
from mastra.families import Event, Held, Inconsistent
from C55_MATERIAL_OVERLAY import FutureOverlay, validate_overlay, restrict_prefix
from C56_WORLD_MATERIAL import WorldMaterialInput, resolve_world_material, check_world_material
from C57_SUCCESSOR_COURSE import PreparedSuccession, resolve_successor, successor_prefix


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
class MaterialOffer:
    arm: int
    activities: tuple[str, ...]
    warrant: str  # independent prospective access to dated occurrence records


@dataclass(frozen=True)
class ParticipantOffer:
    arm: int
    bearer: str
    axes: tuple[str, ...]
    warrant: str  # separately justified local profile inquiry, not a survey join
    through: int | None = None  # explicit earlier activity cut; None = receiving record cut


@dataclass(frozen=True)
class IndependentAnswer:
    """Externally admitted answer to an exact dated offer, not a new issuer.

    OCCURRENCE: Boolean tuple in material offer order.
    ACTIVE_PROFILE: local state tuple in participant offer axis order.
    INACTIVE: explicitly confirmed inactive modeled bearer; empty tuple.
    Unavailable, redacted and unknown are not answers.
    """
    premise: Premise
    offer: object
    state: str
    values: tuple
    receipt: str
    warrant: str


def _offer_arm(o):
    return o.arm if type(o) in (MaterialOffer,ParticipantOffer) else o[0]


@dataclass(frozen=True)
class Continuation:
    """A prospective course in the later field, independently admitted.

    Its modeled bearer profiles and the finite frame are conserved from the
    historical cut only by the explicit same_profile warrant. No actual
    respondent, new institution, or C6 packet is derived.
    """
    premise: Premise
    model: object
    demand: tuple[str, ...]
    withdrawn: tuple[str, ...]
    same_profile: str
    warrant: str
    route_budget: int = 128
    coverage_budget: int = 0  # zero preserves existential-only reader
    material: FutureOverlay | WorldMaterialInput | PreparedSuccession | None = None
    coverage_quotient: bool = False


@dataclass(frozen=True)
class ChoiceInformation:
    """Hypothetical disclosure at the later historical cut, not an acquisition."""
    premise: Premise
    offers: tuple[MaterialOffer | ParticipantOffer, ...]
    available_at: int
    audience: str
    warrant: str
    package_budget: int = 32


@dataclass(frozen=True)
class ContinuationChoice:
    """Disjunction of independently admitted courses under one institution.

    This is a menu of alternatives, not a combined schedule, selected
    outcome, common policy, or permission to choose a world intervention.
    """
    premise: Premise
    courses: tuple[tuple[str, Continuation], ...]
    warrant: str
    route_budget: int = 128
    coverage_budget: int = 0
    information: ChoiceInformation | None = None
    coverage_quotient: bool = False


def _course_members(course):
    return course.courses if type(course) is ContinuationChoice else ((None,course),)


def _validate_continuation(course,premise,admitted):
    if (type(course) not in (Continuation,ContinuationChoice) or course not in admitted
            or course.premise!=premise or not course.warrant
            or type(course.route_budget) is not int or course.route_budget<1
            or type(course.coverage_budget) is not int or course.coverage_budget<0
            or type(course.coverage_quotient) is not bool
            or (course.coverage_quotient and not course.coverage_budget)):
        raise Held('unadmitted prospective continuation')
    if type(course) is ContinuationChoice:
        if (type(course.courses) is not tuple or len(course.courses)<2
                or any(type(row) is not tuple or len(row)!=2 or not isinstance(row[0],str)
                       or not row[0] or type(row[1]) is not Continuation for row in course.courses)
                or len({k for k,_ in course.courses})!=len(course.courses)
                or len({c for _,c in course.courses})!=len(course.courses)):
            raise Held('invalid prospective choice menu')
        for _,member in course.courses: _validate_continuation(member,premise,admitted)
        if len({frozenset(c.withdrawn) for _,c in course.courses})!=1:
            raise Held('choice menu cannot vary independent controller withdrawal')
        if len({c.material for _,c in course.courses})!=1:
            raise Held('choice menu cannot vary independent material overlay')
        spec=course.information
        if spec is not None and (type(spec) is not ChoiceInformation or spec not in admitted
                or spec.premise!=premise or type(spec.available_at) is not int
                or spec.available_at!=premise.arms[1].record.through
                or not spec.audience or not spec.warrant or not course.coverage_budget
                or type(spec.package_budget) is not int or spec.package_budget<1
                or type(spec.offers) is not tuple or len(set(spec.offers))!=len(spec.offers)
                or any(type(o) not in (MaterialOffer,ParticipantOffer) or o.arm!=1
                       or o not in admitted or not o.warrant for o in spec.offers)):
            raise Held('unadmitted predecision choice information')
    elif (course.model not in admitted or not course.same_profile or not course.demand
          or len(set(course.demand))!=len(course.demand)
          or len(set(course.withdrawn))!=len(course.withdrawn)):
        raise Held('unadmitted prospective continuation')


@dataclass(frozen=True)
class ContinuationWitness:
    route: object
    assignment: tuple  # exact hypothetical local bearer/cell pairs
    member: str | None = None  # inquiry-local option, never a chosen outcome


class _CourseUnavailable(Exception):
    pass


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
    continuation: ContinuationWitness | None = None


@dataclass(frozen=True)
class Reading:
    premise: Premise
    alternatives: tuple[Witness, ...]
    packages: tuple
    counterexamples: tuple
    cells: int
    identification: str
    grade: str = 'HYPOTHETICAL_COMPARATIVE_LAWS__NOT_CAUSAL_IDENTIFICATION'
    answers: tuple[IndependentAnswer, ...] = ()


@dataclass(frozen=True)
class Candidate:
    name: str
    model: object
    origin: tuple  # exact immutable hypothesis provenance, not chosen truth


@dataclass(frozen=True)
class Identity:
    before: str
    after: str
    state: str  # SAME or DISTINCT, independently admitted
    warrant: str


@dataclass(frozen=True)
class Menu:
    premise: Premise
    candidates: tuple[tuple[Candidate, ...], tuple[Candidate, ...]]
    identities: tuple[Identity, ...]
    warrant: str


@dataclass(frozen=True)
class Explanation:
    pair: tuple[str, str]
    identity: str
    comparison: Witness


@dataclass(frozen=True)
class SignatureCoverage:
    signature: tuple
    state: str
    # Exact projected hypothetical historical state, never an observed person.
    counterhistory: tuple | None = None


@dataclass(frozen=True)
class ChoiceInformationClass:
    answers: tuple
    common_members: tuple[str, ...]


@dataclass(frozen=True)
class ChoiceInformationPackage:
    offers: tuple
    classes: tuple[ChoiceInformationClass, ...]
    sufficient: bool


@dataclass(frozen=True)
class ChoiceInformationResult:
    minimal: tuple[ChoiceInformationPackage, ...]
    maximal_failures: tuple[ChoiceInformationPackage, ...]
    packages_tested: int
    quantifier: str = 'FORALL_OBSERVATION_CLASSES_EXISTS_MEMBER_FORALL_CLASS_PASTS_EXISTS_ROUTE'
    grade: str = 'HYPOTHETICAL_TIMELY_INFORMATION_NOT_ACQUIRED_OR_COMMON_ROUTE'


def _choice_information(spec,rows):
    """Reuse incumbent monotone boundary over exact observation classes.

    Within a class intersect feasible member sets, not pairwise overlap.
    The selected member may still require a different route per past.
    """
    from mastra.predict import monotone_boundary
    cache={}
    def evaluate(indices):
        if indices in cache: return cache[indices]
        if len(cache)>=spec.package_budget: return None
        classes={}
        for values,members in rows:
            key=tuple(values[i] for i in indices)
            if key in classes: classes[key].intersection_update(members)
            else: classes[key]=set(members)
        result=tuple(ChoiceInformationClass(k,tuple(sorted(v)))
                     for k,v in sorted(classes.items(),key=lambda x:repr(x[0])))
        package=ChoiceInformationPackage(tuple(spec.offers[i] for i in indices),result,
                                         bool(result) and all(c.common_members for c in result))
        cache[indices]=package; return package
    good,bad,pending=monotone_boundary(tuple(range(len(spec.offers))),evaluate,lambda p:p.sufficient)
    if pending is not None: raise Held('incomplete predecision information search')
    return ChoiceInformationResult(tuple(v for _,v in good),tuple(v for _,v in bad),len(cache))


@dataclass(frozen=True)
class CourseCoverage:
    signatures: tuple[SignatureCoverage, ...]
    states_checked: int
    quantifier: str = 'FORALL_COMPATIBLE_PROJECTED_PASTS_EXISTS_CONTINUATION'
    information: ChoiceInformationResult | None = None
    enumeration: str = 'EXACT_PAST_PROJECTIONS'


@dataclass(frozen=True)
class RivalReading:
    menu: Menu
    alternatives: tuple[Explanation, ...]
    disposition: str
    baseline: Witness
    packages: tuple
    counterexamples: tuple
    cells: int
    identification: str
    grade: str = 'HYPOTHETICAL_ADMITTED_RIVALS__NOT_CAUSAL_IDENTIFICATION'
    answers: tuple[IndependentAnswer, ...] = ()
    coverage: CourseCoverage | None = None


def learned_candidates(discovery):
    """Conserve incumbent learned strict and unseen-extension hypotheses.

    The caller must obtain/revalidate the actual PracticeDiscovery and
    independently admit any returned candidate and model before comparing.
    A contradiction is retained as provenance, not used to discard a rival.
    """
    from mastra.participation import PracticeDiscovery
    if type(discovery) is not PracticeDiscovery:
        raise Held('actual owner practice discovery required')
    out=[]
    for i,r in enumerate(discovery.rivals):
        origin=(discovery.analogy,discovery.record,discovery.min_excluded,
                r.predictors,r.counts,r.unseen,r.conclusion)
        out.append(Candidate(f'{i}:observed',r.narrow,(*origin,'observed')))
        if r.broad!=r.narrow:
            out.append(Candidate(f'{i}:unseen-extension',r.broad,(*origin,'unseen-extension')))
    return tuple(out)


def _bounded_product(solver, x, y, limit):
    """Exact integer multiplication with a bounded count factor.

    _system returns nonnegative finite integer counts. Binary decomposition
    keeps the comparison in quantifier-free linear integer arithmetic instead
    of asking an incomplete nonlinear arithmetic solver to compare rates.
    No rounding, enumeration of whole cohort laws, or zero-cell imputation.
    """
    import z3 as z
    if type(limit) is not int or limit < 1:
        raise Held('positive exact comparative cohort size required')
    bits = tuple(z.FreshBool('rate_count_bit') for _ in range(limit.bit_length()))
    weights = tuple(1 << i for i in range(len(bits)))
    solver.add(y >= 0, y <= limit,
               y == z.Sum([z.If(b,w,0) for b,w in zip(bits,weights)]))
    return z.Sum([z.If(b,w*x,0) for b,w in zip(bits,weights)])


def _rate_flags(solver, a, b, d, e, n, m):
    import z3 as z
    cross_left = _bounded_product(solver, a, e, m)
    cross_right = _bounded_product(solver, b, d, n)
    return (z.And(d>0,e>0,cross_left!=cross_right),
            z.Or(z.And(d==0,e>0),z.And(d>0,e==0)))


def compare(studies, fields, premise, *, admitted, offers=(), answers=(), history_budget=128,
            pattern_budget=32, budget=128, cell_budget=65536):
    return _compare(studies,fields,premise,admitted=admitted,offers=offers,
                    history_budget=history_budget,pattern_budget=pattern_budget,
                    budget=budget,cell_budget=cell_budget,menu=None,answers=answers,course=None)


def compare_rivals(studies,fields,menu,*,admitted,offers=(),answers=(),history_budget=128,
                   pattern_budget=128,budget=128,cell_budget=65536):
    if type(menu) is not Menu:
        raise Held('exact comparative rival menu required')
    return _compare(studies,fields,menu.premise,admitted=admitted,offers=offers,
                    history_budget=history_budget,pattern_budget=pattern_budget,
                    budget=budget,cell_budget=cell_budget,menu=menu,answers=answers,course=None)


def _compare(studies,fields,premise,*,admitted,offers,history_budget,
             pattern_budget,budget,cell_budget,menu,answers,course,_replayed_predecessor=None):
    import sys
    import z3 as z
    from mastra.families import _system, separating_sets
    from mastra.participation import _bind, _slots, _assignment, _validate_record, _check, _counts
    studies, fields, admitted = tuple(studies), tuple(fields), frozenset(admitted)
    answers=tuple(answers)
    seen=set()
    for answer in answers:
        if (type(answer) is not IndependentAnswer or answer not in admitted
                or answer.premise!=premise or type(answer.offer) not in (MaterialOffer,ParticipantOffer)
                or answer.offer not in admitted or not isinstance(answer.receipt,str) or not answer.receipt
                or not answer.warrant or type(answer.values) is not tuple):
            raise Held('unadmitted or unmatched independent answer')
        key=(answer.offer,answer.receipt)
        if key in seen: raise Held('duplicate independent answer receipt')
        seen.add(key)
        o=answer.offer
        if type(o) is MaterialOffer:
            if (answer.state!='OCCURRENCE' or len(answer.values)!=len(o.activities)
                    or any(type(v) is not bool for v in answer.values)):
                raise Held('invalid material occurrence answer')
        elif not ((answer.state=='ACTIVE_PROFILE' and len(answer.values)==len(o.axes))
                  or (answer.state=='INACTIVE' and answer.values==())):
            raise Held('invalid independent participant answer')
    # Population projections retain the original (arm, axes) syntax.
    # Independent material/profile record probes are prospective inquiries,
    # not observed answers and not authority to acquire participant data.
    offers = tuple(dict.fromkeys(o if type(o) in (MaterialOffer,ParticipantOffer)
                                 else (o[0],tuple(o[1])) for o in offers))
    probes=tuple(dict.fromkeys((*offers,*(a.offer for a in answers))))
    if any(type(_offer_arm(o)) is not int or _offer_arm(o) not in (0,1) for o in probes):
        raise Held('unbound comparison arm')
    if any(o not in admitted or not o.warrant for o in probes
           if type(o) in (MaterialOffer,ParticipantOffer)):
        raise Held('unadmitted independent record offer')
    if (type(premise) is not Premise or premise not in admitted or not premise.warrant
            or len(premise.arms)!=2 or len(studies)!=2 or len(fields)!=2
            or any(type(a) is not Arm or not a.warrant or type(a.tick) is not int
                   or len(a.axes)!=3 or a.record not in admitted or a.model not in admitted
                   for a in premise.arms)
            or premise.arms[0].tick>=premise.arms[1].tick
            or any(type(n) is not int or n<1 for n in (history_budget,pattern_budget,budget,cell_budget))):
        raise Held('unadmitted dated comparative premise')
    if course is not None: _validate_continuation(course,premise,admitted)
    info=course.information if type(course) is ContinuationChoice else None
    if info is not None: probes=tuple(dict.fromkeys((*probes,*info.offers)))
    relations={}
    if menu is not None:
        if (menu not in admitted or not menu.warrant or len(menu.candidates)!=2
                or any(not xs or len({c.name for c in xs})!=len(xs) or any(
                    type(c) is not Candidate or c not in admitted or c.model not in admitted
                    or not c.name or not c.origin for c in xs) for xs in menu.candidates)):
            raise Held('unadmitted comparative rival menu')
        names=[{c.name for c in xs} for xs in menu.candidates]
        for e in menu.identities:
            key=(e.before,e.after)
            if (type(e) is not Identity or e not in admitted or not e.warrant
                    or e.state not in ('SAME','DISTINCT') or key in relations
                    or e.before not in names[0] or e.after not in names[1]):
                raise Held('unadmitted or conflicting cross-date hypothesis identity')
            relations[key]=e.state
    native=getattr(sys.modules.get('mastra.inquiry'),'Study',None)
    if native is not None and any(isinstance(s,native) for s in studies):
        raise Held('native comparison needs incumbent source qualification; use admitted modeled families')
    contexts=[]; frames=set(); common=None; world_checks=[]
    for i,(s,f,a) in enumerate(zip(studies,fields,premise.arms)):
        if capture(s)!=a.snapshot: raise Held('changed comparative evidence')
        basis,domains,bounds=s.evidence()
        if not basis.frame or basis.frame[0] in frames:
            raise Held('distinct dated frame identities required; no respondent transport')
        frames.add(basis.frame[0])
        _validate_record(f,a.record,admitted)
        focus=_bind(s,f,a.model,basis,domains)
        candidates=() if menu is None else menu.candidates[i]
        if candidates:
            # Alter theory only, never the set of independently modeled
            # participants or the material acts their participation entails.
            incidence={(l.activity,l.bearer) for l in a.model.links}
            rival_incidence={(l.activity,l.bearer) for l in candidates[0].model.links}
            for c in candidates:
                if (not rival_incidence<=incidence or
                        {(l.activity,l.bearer) for l in c.model.links}!=rival_incidence):
                    raise Held('rival changes independently bound participant incidence')
                focus=tuple(dict.fromkeys((*focus,*_bind(s,f,c.model,basis,domains))))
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
        local_offers=tuple(o[1] for o in offers if type(o) is tuple and i==o[0])
        material_offers=tuple(o for o in probes if type(o) is MaterialOffer and o.arm==i)
        participant_offers=tuple(o for o in probes if type(o) is ParticipantOffer and o.arm==i)
        if any(not o.activities or len(set(o.activities))!=len(o.activities)
               or any(k not in f.rules or f.rules[k].at>a.record.through for k in o.activities)
               for o in material_offers):
            raise Held('unbound dated material offer')
        bearers={l.bearer for l in a.model.links}
        for o in participant_offers:
            cut=a.record.through if o.through is None else o.through
            if (o.bearer not in bearers or not o.axes or len(set(o.axes))!=len(o.axes)
                    or not set(o.axes)<=domains.keys() or type(cut) is not int or cut>a.record.through
                    or not any(l.bearer==o.bearer and f.rules[l.activity].at<=cut for l in a.model.links)):
                raise Held('unbound local participant offer')
            s._roles(o.axes)
            focus=tuple(dict.fromkeys((*focus,*o.axes)))
        for q in local_offers:
            s._roles(q)
            if not q or not set(q)<=domains.keys(): raise Held('unbound comparative offer')
        worlds=f.prefixes(a.record,admitted=admitted,budget=history_budget)
        if not worlds: raise Held('record has no independent material alternative')
        future=course if i==1 else None
        alternatives=tuple((w,None,None) for w in worlds); route_field=f
        if future is not None:
            extended=[]; restricted={}
            for key,member in _course_members(future):
                if type(member.material) is PreparedSuccession:
                    if not restricted:
                        route_field=resolve_successor(f,a.record,member.material,admitted,replayed=_replayed_predecessor)
                        restricted={w.scope:successor_prefix(f,w,route_field) for w in worlds}
                elif member.material is not None:
                    if type(member.material) is WorldMaterialInput:
                        overlay,frontier=resolve_world_material(f,a.record,member.material,admitted)
                        if not world_checks: world_checks.append((f,a.record,member.material,frontier))
                    else:
                        overlay=validate_overlay(f,a.record,member.material,admitted)
                    if not restricted:
                        restricted={w.scope:restrict_prefix(f,w,overlay) for w in worlds}
                if (any(k not in route_field.rules or route_field.rules[k].at<=a.record.through for k in member.demand)
                        or any(l.activity not in route_field.rules or route_field.rules[l.activity].at<=a.record.through
                               for l in member.model.links)
                        or not set(member.withdrawn)<={v for rule in route_field.rules.values() for v in rule.veto}):
                    raise Held('unbound prospective activity or controller')
                focus=tuple(dict.fromkeys((*focus,*_bind(s,route_field,member.model,basis,domains))))
                member_routes=0
                # One actual minimal enabling set for one member; never
                # splice schedules from different choice alternatives.
                for w in worlds:
                    active,absent=restricted[w.scope] if member.material is not None else (w,())
                    if active is None: continue
                    options=active.options(member.demand,withdrawn=member.withdrawn,forbidden=absent,
                                          budget=member.route_budget,cut_budget=1)
                    if not options.exhaustive: raise Held('incomplete prospective route search')
                    extended.extend((w,route,key) for route in options.routes)
                    member_routes+=len(options.routes)
                    if member_routes>member.route_budget or len(extended)>future.route_budget:
                        raise Held('incomplete prospective route search')
            alternatives=tuple(extended)
        contexts.append((s,f,a,basis,domains,bounds,names,codes,focus,local_offers,alternatives,candidates,
                         material_offers,participant_offers,future,worlds,route_field))
    size=0; assignments=0
    def compile_pair(solver,include_future=True):
        nonlocal size,assignments
        local=[]; margins={}; selectors=[]
        enable=z.FreshBool('relation_hypotheses') if menu is not None else None
        for i,(_,f,a,basis,domains,bounds,names,codes,focus,qs,alternatives,candidates,material_offers,participant_offers,future,worlds,route_field) in enumerate(contexts):
            if not include_future:
                alternatives=tuple((w,None,None) for w in worlds); future=None
            joint=tuple(dict.fromkeys((*focus,*names)))
            questions=tuple(Event(q,frozenset()) for q in (joint,names,*qs))
            rules,marginal,_,cost,_=_system(domains,basis,bounds,questions,cell_budget-size)
            size+=cost
            table=marginal(joint)
            # Owner Field uses local activity symbol names; never combine those
            # raw assertions across independent arms. Expand actual prefixes
            # separately, then use fresh selectors for their existential choice.
            chosen=tuple(z.FreshBool('history') for _ in alternatives)
            rules.append(z.Sum([z.If(v,1,0) for v in chosen])==1)
            past_choices={k:z.Or(*(v for v,(w,_,_) in zip(chosen,alternatives) if k in w.prefix.occurred))
                          for k in f.rules}
            choices=dict(past_choices)
            if candidates:
                switches=tuple(z.FreshBool('candidate') for c in candidates)
                rules.append(z.Sum([z.If(v,1,0) for v in switches])==1)
                # Baseline contains every independently admitted constraint,
                # even while rival hypotheses are switched off.
                slots={r:[(k,c,True) for k,c in links]
                       for r,links in _slots(f,a.model,joint,table).items()}
                for c,v in zip(candidates,switches):
                    for r,links in _slots(f,c.model,joint,table).items():
                        slots.setdefault(r,[]).extend((k,cells,z.And(enable,v)) for k,cells in links)
                selectors.append(switches)
            else:
                slots={r:[(k,c,True) for k,c in links]
                       for r,links in _slots(f,a.model,joint,table).items()}
            past_active={r:z.Or(*(past_choices[k] for k,_,_ in links)) for r,links in slots.items()}
            # A previously admitted record answer must retain its own dated
            # activity window when a successor extends the receiving record.
            offer_active={o:z.Or(*(past_choices[k] for k,_,_ in slots[o.bearer]
                                  if f.rules[k].at<=(a.record.through if o.through is None else o.through)))
                          for o in participant_offers}
            if future is not None:
                for key,member in _course_members(future):
                    for r,links in _slots(route_field,member.model,joint,table).items():
                        for k,c in links:
                            # Owner assignment activity keys activate bearer
                            # occupancy even when a link's assumption is false.
                            # Use member-local keys, not mere assumption guards,
                            # so unselected alternatives cannot consume slots.
                            tag=(key,k)
                            if tag not in choices:
                                choices[tag]=z.Or(*(v for v,(_,route,which) in zip(chosen,alternatives)
                                                    if which==key and k in route.activities))
                            slots.setdefault(r,[]).append((tag,c,True))
            assignments+=len(slots)*len(table)
            if assignments>cell_budget: raise Held('comparative assignment budget exceeded')
            placed,usage=_assignment(rules,choices,slots,table)
            solver.add(*rules,*(usage[c]<=table[c] for c in table))
            p={tuple(m[v] for m,v in zip(codes,c)):t for c,t in marginal(names).items()}
            # Same historical projection in both base and continuation copies.
            # Keep exact joint counts and the prior activity/occupancy bits;
            # future-only bearers must not alter the historical key.
            state={}
            if course is not None and course.coverage_budget:
                state={('cell',joint,c):v for c,v in table.items()}
                state.update({('activity',k):z.If(v,1,0) for k,v in past_choices.items()})
                state.update({('bearer',r,joint,c):z.If(z.And(v,past_active[r]),1,0)
                              for r in past_active for c,v in placed[r].items()})
            local.append((p,table,chosen,alternatives,placed,past_active,state))
            margins.update(((i,q),marginal(q)) for q in qs)
            for o in material_offers:
                margins[o]={k:past_choices[k] for k in o.activities}
            for o in participant_offers:
                # A one-hot projected local assignment, or all zeros if
                # the modeled bearer is inactive in this completed history.
                # This is a possible observation's value, not a respondent ID.
                idx=tuple(joint.index(k) for k in o.axes)
                buckets={}
                for c,v in placed[o.bearer].items():
                    buckets.setdefault(tuple(c[j] for j in idx),[]).append(z.If(z.And(v,offer_active[o]),1,0))
                margins[o]={k:z.Sum(vs) for k,vs in buckets.items()}
        # These constraints are independent of the selected explanation.
        # Apply them to every law copy, including the no-rival baseline.
        for answer in answers:
            row=margins[answer.offer]
            if type(answer.offer) is MaterialOffer:
                solver.add(*(row[k]==v for k,v in zip(answer.offer.activities,answer.values)))
            else:
                if answer.state=='ACTIVE_PROFILE' and answer.values not in row:
                    raise Held('participant answer outside exact local domain')
                solver.add(*(v==int(answer.state=='ACTIVE_PROFILE' and k==answer.values)
                             for k,v in row.items()))
        return local,margins,tuple(selectors),enable
    def flags(solver,local):
        left,right=(row[0] for row in local)
        def mass(t,where): return z.Sum([v for c,v in t.items() if where(c)])
        n,m=(x[3].frame[1] for x in contexts)
        pos=[]; practice=[]; pm=[]; report=[]; rm=[]
        def contrast(a,b,d,e,changed,unmatched):
            delta,missing=_rate_flags(solver,a,b,d,e,n,m)
            changed.append(delta)
            unmatched.append(missing)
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
        rows=[]; continuation=None
        for p,table,chosen,alternatives,placed,past_active,_ in local:
            actual=[(w.prefix,route,key) for v,(w,route,key) in zip(chosen,alternatives) if truth(model,v)]
            if len(actual)!=1: raise Held('unresolved compatible material prefix')
            prefix,route,key=actual[0]
            assignment={r:c for r,row in placed.items() for c,v in row.items() if truth(model,v)}
            rows.append((_counts(p,model),prefix,{r:c for r,c in assignment.items()
                                                   if r in past_active and truth(model,past_active[r])}))
            if route is not None:
                continuation=ContinuationWitness(route,tuple(sorted(assignment.items())),key)
        return Witness(Pattern(*(truth(model,t) for t in fs)),tuple(rows),continuation)
    def selected(selectors,model):
        pair=[]
        for candidates,switches in zip(menu.candidates,selectors):
            names=[c.name for c,v in zip(candidates,switches) if truth(model,v)]
            if len(names)!=1: raise Held('unresolved candidate identity')
            pair.append(names[0])
        return tuple(pair)
    def explanation(local,fs,selectors,model):
        w=witness(local,fs,model)
        if menu is None: return w
        pair=selected(selectors,model)
        return Explanation(pair,relations.get(pair,'UNRESOLVED'),w)
    def indicators(fs,selectors): return (*fs,*(v for row in selectors for v in row))
    solver=z.Solver(); solver.set(timeout=10000)
    local,margins,selectors,enable=compile_pair(solver); fs=flags(solver,local)
    baseline=None
    if menu is not None:
        if _check(solver,z.Not(enable))!=z.sat:
            if course is not None:
                if any(capture(s)!=a.snapshot for s,a in zip(studies,premise.arms)):
                    raise Held('changed comparative evidence during inquiry')
                for f,r,material,frontier in world_checks: check_world_material(f,r,material,admitted,frontier)
                raise _CourseUnavailable('NO_COMPATIBLE_BASELINE_CONTINUATION')
            raise Inconsistent('independent recorded practice premises incompatible before rival profiles')
        baseline=witness(local,fs,solver.model())
        solver.add(enable)
    alternatives=[]; keys=indicators(fs,selectors)
    # Retain the unblocked exact continuation solver, not one chosen witness.
    future_assertions=tuple(solver.assertions()) if course is not None and course.coverage_budget else ()
    while _check(solver)==z.sat:
        if len(alternatives)>=pattern_budget: raise Held('incomplete comparative pattern search')
        model=solver.model(); alternatives.append(explanation(local,fs,selectors,model))
        solver.add(z.Or(*(t!=truth(model,t) for t in keys)))
    if not alternatives and menu is None:
        raise Inconsistent('no law supports the independent recorded premises')
    packages=(); rejected=()
    if len(alternatives)>1 and offers:
        s=z.Solver(); s.set(timeout=10000)
        u,a,us,ue=compile_pair(s); v,b,vs,ve=compile_pair(s); x,y=flags(s,u),flags(s,v)
        if menu is not None: s.add(ue,ve)
        s.add(z.Or(*(l!=r for l,r in zip(indicators(x,us),indicators(y,vs)))))
        agreed=tuple(z.And(*(a[q][c]==b[q][c] for c in a[q])) for q in offers)
        rejected,sets,_=separating_sets(s,agreed,lambda m:(explanation(u,x,us,m),explanation(v,y,vs,m)),budget)
        if sets is None: raise Held('incomplete comparative observation separation')
        packages=tuple(tuple(offers[i] for i in sorted(keys)) for keys in sets)
    coverage=None
    if future_assertions:
        historical=z.Solver(); historical.set(timeout=10000)
        hist,hmargins,hs,he=compile_pair(historical,include_future=False)
        hf=flags(historical,hist); historical.add(he)
        extension=z.Solver(); extension.set(timeout=10000); extension.add(*future_assertions)
        def projection(rows,switches):
            return {**{(i,*k):v for i,row in enumerate(rows) for k,v in row[-1].items()},
                    **{('candidate',i,j):z.If(v,1,0) for i,row in enumerate(switches) for j,v in enumerate(row)}}
        hp,fp=projection(hist,hs),projection(local,selectors)
        if hp.keys()!=fp.keys(): raise Held('historical projection changed in continuation')
        possible={(w.pair,w.identity,w.comparison.pattern) for w in alternatives}
        checked=0; rows={}; info_rows=[]
        members={}
        if info is not None:
            for key,_ in course.courses:
                members[key]=z.Or(*(v for v,(_,_,which) in zip(local[1][2],local[1][3]) if which==key))
        # Exact equivalence quotient for the continuation, not a coarser
        # empirical law. Retain the right material prefix, assignments of
        # every previously active future bearer, and residual cell capacity
        # capped at the number of distinct future bearers. A route can use
        # no more new slots than this number; existing bearers retain their
        # full cell. Other past occupants affect only residual capacity.
        # Left-arm variables constrain the historical signature, not the
        # continuation; include that signature and any observation class.
        quotient=None
        if course.coverage_quotient:
            future_bearers={l.bearer for _,member in _course_members(course) for l in member.model.links}
            _,table,_,_,placed,active,state=hist[1]
            cap=len(future_bearers)
            quotient=[z.If(t,1,0) for t in indicators(hf,hs)]
            quotient.extend(v for k,v in state.items() if k[0]=='activity'
                            or (k[0]=='bearer' and k[1] in future_bearers))
            for c,v in table.items():
                free=v-z.Sum([z.If(z.And(row[c],active[r]),1,0) for r,row in placed.items()])
                quotient.append(z.If(free<cap,free,cap))
            if info is not None:
                for o in info.offers:
                    quotient.extend(z.If(v,1,0) if type(o) is MaterialOffer else v
                                    for v in hmargins[o].values())
        while _check(historical)==z.sat:
            if checked>=course.coverage_budget:
                raise Held('incomplete historical continuation coverage')
            m=historical.model(); w=explanation(hist,hf,hs,m)
            signature=(w.pair,w.identity,w.comparison.pattern)
            state=tuple((k,m.eval(v,model_completion=True).as_long()) for k,v in hp.items())
            checked+=1
            fixed=tuple(fp[k]==n for k,n in state)
            if info is not None:
                support=frozenset(k for k,v in members.items() if _check(extension,v,*fixed)==z.sat)
                values=tuple(tuple((k,int(truth(m,v)) if type(o) is MaterialOffer
                                      else m.eval(v,model_completion=True).as_long())
                                   for k,v in hmargins[o].items()) for o in info.offers)
                info_rows.append((values,support))
                blocked=not support
            else:
                blocked=signature not in possible or _check(extension,*fixed)==z.unsat
            if blocked:
                rows[signature]=SignatureCoverage(signature,
                    'SOME_PASTS_SUPPORT_CONTINUATION' if signature in possible else 'NO_PAST_SUPPORTS_CONTINUATION',state)
                if info is None:
                    # One counterhistory settles universal failure; an info
                    # inquiry instead needs every compatible projected past.
                    historical.add(z.Or(*(v!=truth(m,v) for v in indicators(hf,hs))))
                    continue
            else:
                rows.setdefault(signature,SignatureCoverage(signature,'EVERY_PAST_SUPPORTS_CONTINUATION'))
            if quotient is None:
                historical.add(z.Or(*(hp[k]!=n for k,n in state)))
            else:
                historical.add(z.Or(*(v!=m.eval(v,model_completion=True) for v in quotient)))
        if not possible<=rows.keys(): raise Held('continuation coverage lost supported signature')
        coverage=CourseCoverage(tuple(rows[k] for k in sorted(rows,key=repr)),checked,
                                information=_choice_information(info,info_rows) if info is not None else None,
                                enumeration='EXACT_CONTINUATION_EQUIVALENCE_CLASSES' if course.coverage_quotient
                                else 'EXACT_PAST_PROJECTIONS')
    if any(capture(s)!=a.snapshot for s,a in zip(studies,premise.arms)):
        raise Held('changed comparative evidence during inquiry')
    for f,r,material,frontier in world_checks: check_world_material(f,r,material,admitted,frontier)
    identification = ('NO_SURVIVING_HYPOTHESIS' if not alternatives else
                      'ALREADY_IDENTIFIED' if len(alternatives)==1 else
                      'SUFFICIENT_OFFERS' if packages else
                      'NO_SUFFICIENT_OFFER' if offers else 'OBSERVATIONS_NOT_REQUESTED')
    if menu is None:
        return Reading(premise,tuple(alternatives),packages,rejected,size,identification,answers=answers)
    identities={w.identity for w in alternatives}
    disposition=('NO_SURVIVING_HYPOTHESIS' if not identities else
                 'SAME_RULE_COMPATIBLE' if 'SAME' in identities else
                 'RULE_CHANGE_REQUIRED_WITHIN_ADMITTED_MENU' if identities=={'DISTINCT'} and 'SAME' in relations.values()
                 else 'CROSS_DATE_IDENTITY_UNRESOLVED')
    return RivalReading(menu,tuple(alternatives),disposition,baseline,packages,rejected,size,identification,answers=answers,coverage=coverage)


@dataclass(frozen=True)
class DiscoverySpec:
    analogy: object
    min_excluded: int
    refinement_budget: int = 0


@dataclass(frozen=True)
class PreparedRivals:
    premise: Premise
    specs: tuple
    candidates: tuple[tuple[Candidate, ...], tuple[Candidate, ...]]
    # Exact owner refinement frontier, in receiving arm and declared origin order.
    frontiers: tuple = ()

    @property
    def disposition(self):
        if any(status == "PARTIAL" for row in self.frontiers
               for status, _, _ in row):
            return "REFINEMENT_FRONTIER_PARTIAL"
        return ('CANDIDATES_FOR_EXTERNAL_ADMISSION' if all(self.candidates)
                else 'NO_LEARNED_CANDIDATE_IN_AT_LEAST_ONE_ARM')


@dataclass(frozen=True)
class OriginSpec:
    origin: int  # index into the supplied source tuple
    discovery: DiscoverySpec


def _origin_plan(sources,specs,admitted):
    # Preserve the original one-origin-per-arm API; explicit nested plans
    # allow both historical origins to confront each receiving history.
    if len(specs)!=2:
        raise Held('two receiving discovery arms required')
    legacy=all(type(x) is DiscoverySpec for x in specs)
    if legacy:
        if len(sources)!=2: raise Held('unmatched discovery origins')
        return tuple((OriginSpec(i,spec),) for i,spec in enumerate(specs)),True
    if any(type(row) is not tuple or not row for row in specs):
        raise Held('explicit origin plan required')
    for row in specs:
        if (any(type(x) is not OriginSpec or x not in admitted
                or type(x.origin) is not int or not 0<=x.origin<len(sources)
                for x in row) or len(set(row))!=len(row)):
            raise Held('unadmitted or duplicate discovery origin')
    return specs,False


def prepare_learned(sources,studies,fields,premise,specs,*,admitted,budget=128,cell_budget=65536):
    """Actual owner discovery, no implicit admission of its outputs.

    The original two DiscoverySpecs route origin i to arm i. An explicit
    tuple of OriginSpecs for each arm permits reciprocal transfer. The
    returned discoveries follow arm order, then declared origin order.
    Source panels must remain readable through the incumbent owner. No
    fresh acquisition occurs here; cross-date hypothesis identity is still
    separately admitted, never inferred from common origin or profile text.
    """
    import sys
    from mastra.participation import PracticeAnalogy, discover_profiles
    sources,studies,fields,specs,admitted=tuple(sources),tuple(studies),tuple(fields),tuple(specs),frozenset(admitted)
    if (type(premise) is not Premise or premise not in admitted or not premise.warrant
            or any(len(v)!=2 for v in (studies,fields,specs,premise.arms))
            or any(type(n) is not int or n<1 for n in (budget,cell_budget))):
        raise Held('unadmitted learned comparative premise')
    plan,legacy=_origin_plan(sources,specs,admitted)
    native=getattr(sys.modules.get('mastra.inquiry'),'Study',None)
    if native is not None and any(isinstance(s,native) for s in studies):
        raise Held('native comparison needs incumbent source qualification; use admitted modeled families')
    candidates=[]; discoveries=[]; frontiers=[]
    for study,field,arm,row in zip(studies,fields,premise.arms,plan):
        if (type(arm) is not Arm or arm.record not in admitted or arm.model not in admitted
                or arm.record.scope!=field.scope):
            raise Held('unadmitted learned practice correspondence')
        if capture(study)!=arm.snapshot: raise Held('changed comparative evidence')
        combined=[]; frontier=[]
        for j,x in enumerate(row):
            source,spec=sources[x.origin],x.discovery
            if (type(spec) is not DiscoverySpec or spec not in admitted
                    or type(spec.analogy) is not PracticeAnalogy or spec.analogy not in admitted
                    or type(spec.min_excluded) is not int or spec.min_excluded<1
                    or type(spec.refinement_budget) is not int or spec.refinement_budget<0
                    or spec.analogy.scope!=field.scope
                    or spec.analogy.basis!=arm.snapshot.basis
                    or not set(spec.analogy.participants)<={(l.activity,l.bearer) for l in arm.model.links}):
                raise Held('unadmitted learned practice correspondence')
            d=discover_profiles(source,study,field,spec.analogy,arm.record,
                                admitted=admitted,min_excluded=spec.min_excluded,
                                budget=budget,cell_budget=cell_budget,
                                refinement_budget=spec.refinement_budget)
            frontier.append((d.refinement_status,d.refinements_visited,d.refinement_next))
            learned=learned_candidates(d)
            combined.extend(learned if legacy else tuple(replace(c,name=f'{x.origin}:{j}:{c.name}') for c in learned))
            discoveries.append(d)
            if capture(study)!=arm.snapshot: raise Held('changed comparative evidence during discovery')
        candidates.append(tuple(combined)); frontiers.append(tuple(frontier))
    return PreparedRivals(premise,specs,tuple(candidates),tuple(frontiers)),tuple(discoveries)


def read_learned(sources,studies,fields,prepared,menu,*,admitted,offers=(),answers=(),
                 history_budget=128,pattern_budget=128,budget=128,cell_budget=65536):
    return _read_learned(sources,studies,fields,prepared,menu,admitted=admitted,offers=offers,
                         answers=answers,history_budget=history_budget,pattern_budget=pattern_budget,
                         budget=budget,cell_budget=cell_budget,course=None)


def _read_learned(sources,studies,fields,prepared,menu,*,admitted,offers=(),answers=(),
                  history_budget=128,pattern_budget=128,budget=128,cell_budget=65536,course=None):
    """Reenter the same owner discovery before reading the admitted menu."""
    sources,studies,fields,admitted=tuple(sources),tuple(studies),tuple(fields),frozenset(admitted)
    if (type(prepared) is not PreparedRivals or prepared not in admitted
            or type(menu) is not Menu or menu not in admitted
            or menu.premise!=prepared.premise or menu.candidates!=prepared.candidates
            or prepared.disposition!='CANDIDATES_FOR_EXTERNAL_ADMISSION'):
        raise Held('independent learned menu admission required')
    current,discoveries=prepare_learned(sources,studies,fields,prepared.premise,prepared.specs,
                                        admitted=admitted,budget=budget,cell_budget=cell_budget)
    if current!=prepared: raise Held('learned comparative hypotheses changed')
    unavailable=None
    try:
        result=_compare(studies,fields,menu.premise,admitted=admitted,offers=offers,
                        history_budget=history_budget,pattern_budget=pattern_budget,budget=budget,
                        cell_budget=cell_budget,menu=menu,answers=answers,course=course)
    except _CourseUnavailable as e:
        unavailable=e
    # Revalidate every exact originating panel after the comparative query.
    plan,_=_origin_plan(sources,prepared.specs,admitted)
    for row in plan:
        for x in row:
            source,a=sources[x.origin],x.discovery.analogy
            if (source._read(a.panel)['answer'].ref!=a.receipt
                    or tuple(source.meanings[k] for k in a.panel)!=a.readings):
                raise Held('changed source practice interpretation')
    if unavailable is not None: raise unavailable
    return result,discoveries


@dataclass(frozen=True)
class Revision:
    before: RivalReading
    after: RivalReading
    eliminated: tuple
    retained: tuple
    grade: str = 'HYPOTHETICAL_RIVAL_REVISION__INDEPENDENT_ANSWER_REQUIRED'


def _revision(read, prior_answers, new_answers):
    prior,new=tuple(prior_answers),tuple(new_answers)
    if not new or any(x in prior for x in new):
        raise Held('new independent answers required')
    before=read(prior); after=read((*prior,*new))
    def keys(r): return {(w.pair,w.identity,w.comparison.pattern) for w in r.alternatives}
    old,current=keys(before),keys(after)
    if not current<=old:
        raise Held('independent answer expanded the compatible hypothesis family')
    return Revision(before,after,tuple(sorted(old-current,key=repr)),tuple(sorted(current,key=repr)))


def revise_rivals(studies,fields,menu,*,admitted,prior_answers=(),new_answers,offers=(),**limits):
    """Recompute both cuts against identical premises; retain prior answer history."""
    studies,fields,admitted,offers=tuple(studies),tuple(fields),tuple(admitted),tuple(offers)
    return _revision(lambda answers:compare_rivals(studies,fields,menu,admitted=admitted,
                        offers=offers,answers=answers,**limits),prior_answers,new_answers)


def revise_learned(sources,studies,fields,prepared,menu,*,admitted,prior_answers=(),new_answers,offers=(),**limits):
    """Keep live origin checks and admitted candidates through the revision."""
    sources,studies,fields=tuple(sources),tuple(studies),tuple(fields)
    admitted,offers=tuple(admitted),tuple(offers)
    return _revision(lambda answers:read_learned(sources,studies,fields,prepared,menu,
                        admitted=admitted,offers=offers,answers=answers,**limits)[0],prior_answers,new_answers)


@dataclass(frozen=True)
class CourseResult:
    course: Continuation | ContinuationChoice
    state: str
    supported: tuple
    unsupported: tuple
    research: RivalReading | None


@dataclass(frozen=True)
class CourseReading:
    historical: RivalReading
    courses: tuple[CourseResult, ...]
    grade: str = 'EXISTENTIAL_MODELED_CONTINUATIONS__NO_WORLD_OR_ACTOR_ISSUANCE'


def _courses(read,courses,*,world=None):
    courses=tuple(courses)
    if (not courses or any(type(c) not in (Continuation,ContinuationChoice) for c in courses)
            or len(set(courses))!=len(courses)):
        raise Held('distinct continuation inquiries required')
    checks=[]
    if world is not None:
        f,r,admitted=world
        materials=tuple(dict.fromkeys(member.material for c in courses for _,member in _course_members(c)
                                    if type(member.material) is WorldMaterialInput))
        for material in materials:
            _,frontier=resolve_world_material(f,r,material,admitted)
            checks.append((material,frontier))
    historical=read(None)
    def keys(r): return {(w.pair,w.identity,w.comparison.pattern) for w in r.alternatives}
    old=keys(historical); results=[]
    for course in courses:
        try: research=read(course)
        except _CourseUnavailable:
            research=None
        current=keys(research) if research is not None else set()
        if not current<=old: raise Held('continuation changed historical explanation support')
        if research is not None and research.coverage is not None:
            if {r.signature for r in research.coverage.signatures}!=old:
                raise Held('continuation coverage changed historical signature domain')
        state=('NO_SURVIVING_HISTORICAL_HYPOTHESIS' if not old else
               'NO_COMPATIBLE_CONTINUATION' if not current else
               'POSSIBLE_FOR_EACH_EXPLANATORY_SIGNATURE' if current==old else
               'POSSIBLE_FOR_SOME_EXPLANATORY_SIGNATURES')
        results.append(CourseResult(course,state,tuple(sorted(current,key=repr)),
                                    tuple(sorted(old-current,key=repr)),research))
    for material,frontier in checks: check_world_material(f,r,material,admitted,frontier)
    return CourseReading(historical,tuple(results))


def project_courses(studies,fields,menu,courses,*,admitted,answers=(),history_budget=128,
                    pattern_budget=128,budget=128,cell_budget=65536,_replayed_predecessor=None):
    """Existential support by historical signature, NOT guarantee for every law."""
    if type(menu) is not Menu: raise Held('exact comparative rival menu required')
    studies,fields,admitted,answers=tuple(studies),tuple(fields),tuple(admitted),tuple(answers)
    if len(fields)!=2 or type(menu.premise) is not Premise or len(menu.premise.arms)!=2:
        raise Held('unadmitted dated comparative premise')
    return _courses(lambda course:_compare(studies,fields,menu.premise,admitted=admitted,offers=(),
        history_budget=history_budget,pattern_budget=pattern_budget,budget=budget,cell_budget=cell_budget,
        menu=menu,answers=answers,course=course,_replayed_predecessor=_replayed_predecessor),courses,
        world=(fields[1],menu.premise.arms[1].record,admitted))


def project_learned_courses(sources,studies,fields,prepared,menu,courses,*,admitted,answers=(),**limits):
    """Live learned-origin validation on both historical and prospective cuts."""
    sources,studies,fields=tuple(sources),tuple(studies),tuple(fields)
    admitted,answers=tuple(admitted),tuple(answers)
    if type(menu) is not Menu or len(fields)!=2 or type(menu.premise) is not Premise or len(menu.premise.arms)!=2:
        raise Held('unadmitted dated comparative premise')
    return _courses(lambda course:_read_learned(sources,studies,fields,prepared,menu,admitted=admitted,
        answers=answers,course=course,**limits)[0],courses,world=(fields[1],menu.premise.arms[1].record,admitted))


@dataclass(frozen=True)
class CourseContextScope:
    """Independently admitted nonissuing projection of one comparative inquiry.

    Course keys identify entries only within this inquiry. They are NOT
    structural-route keys, actor IDs, or crosswalks to empirical proposals.
    """
    name: str
    menu: Menu
    courses: tuple[tuple[str, Continuation | ContinuationChoice], ...]
    answers: tuple[IndependentAnswer, ...] = ()
    prepared: PreparedRivals | None = None


@dataclass(frozen=True)
class CourseContextInput:
    scope: CourseContextScope
    studies: tuple
    fields: tuple
    admitted: tuple
    sources: tuple = ()
    itinerary: object | None = None  # exact independently admitted observed history


def read_modeled_course_context(context):
    """Live compact recipient view; never consume a cached CourseReading.

    Only per-signature course and coverage states leave the research reader.
    No cell counts, bearer assignments, answer contents, or selected witness
    escape this projection. Signature IDs are local to this exact reading.
    """
    if type(context) is not CourseContextInput:
        raise Held('exact modeled course context required')
    scope=context.scope; admitted=context.admitted
    if (type(scope) is not CourseContextScope or scope not in admitted
            or not isinstance(scope.name,str) or not scope.name
            or type(scope.courses) is not tuple or not scope.courses
            or any(type(row) is not tuple or len(row)!=2 or not isinstance(row[0],str)
                   or not row[0] or type(row[1]) not in (Continuation,ContinuationChoice) for row in scope.courses)
            or len({k for k,_ in scope.courses})!=len(scope.courses)):
        raise Held('unadmitted modeled course context scope')
    courses=tuple(c for _,c in scope.courses)
    if context.itinerary is not None:
        from C58_OBSERVED_SUCCESSION import HistoricalItinerary, project_itinerary_courses
        itinerary=context.itinerary
        if (type(itinerary) is not HistoricalItinerary or not itinerary.steps
                or itinerary.steps[-1].menu!=scope.menu):
            raise Held('modeled course context does not bind itinerary conclusion')
        replay=project_itinerary_courses(context.studies,context.fields,itinerary,courses,
                admitted=admitted,answers=scope.answers,sources=context.sources,learned=scope.prepared)
        result=replay.courses
    elif scope.prepared is None:
        if context.sources: raise Held('learned sources require exact prepared inquiry')
        result=project_courses(context.studies,context.fields,scope.menu,courses,
                               admitted=admitted,answers=scope.answers)
    else:
        result=project_learned_courses(context.sources,context.studies,context.fields,
                                       scope.prepared,scope.menu,courses,
                                       admitted=admitted,answers=scope.answers)
    keys=tuple(sorted({(w.pair,w.identity,w.comparison.pattern)
                       for w in result.historical.alternatives},key=repr))
    ids={k:i for i,k in enumerate(keys)}
    rows=[]
    for (name,course),row in zip(scope.courses,result.courses):
        if row.course!=course or set(row.supported)|set(row.unsupported)!=set(keys):
            raise Held('modeled course projection changed inquiry scope')
        coverage=row.research.coverage if row.research is not None else None
        cover={r.signature:r.state for r in coverage.signatures} if coverage is not None else {}
        grades=[]
        for k in keys:
            possible=k in row.supported
            # Exact existential impossibility also rules out every past;
            # a positive witness alone never certifies universal coverage.
            state=cover.get(k,('EXISTENTIAL_ONLY' if possible else 'NO_PAST_SUPPORTS_CONTINUATION'))
            grades.append({'signature':ids[k],'possible':possible,'historical_coverage':state})
        item={'course_key':name,'state':row.state,'signatures':grades,
              **({'alternative_course_keys':[k for k,_ in course.courses]}
                 if type(course) is ContinuationChoice else {})}
        overlay=_course_members(course)[0][1].material
        if type(overlay) is WorldMaterialInput:
            item['material_basis']={'grade':'TEST_ONLY_SELECTED_VALUES_INDEPENDENTLY_MODELED_NOT_NATIVE_CROSSWALK',
                                    'snapshot_hash':overlay.prepared.spec.snapshot_hash,
                                    'overlay_hash':overlay.prepared.overlay.origin}
        elif type(overlay) is PreparedSuccession:
            item['material_basis']={'grade':'OWNER_JOINED_HYPOTHETICAL_INSTITUTIONAL_SUCCESSION',
                                    'joined_scope_hash':overlay.joined_scope[3]}
        elif overlay is not None:
            from hashlib import sha256
            item['material_basis']={'grade':'INDEPENDENTLY_ADMITTED_MODELED_FUTURE_RESTRICTIONS',
                                    'overlay_hash':sha256(repr(overlay).encode()).hexdigest()}
        if type(course) is ContinuationChoice and course.information is not None:
            analysis=coverage.information if coverage is not None else None
            if analysis is None:
                item['choice_information']={'state':'NO_COMPATIBLE_CONTINUATION_OR_HYPOTHESIS'}
            else:
                index={o:i for i,o in enumerate(course.information.offers)}
                item['choice_information']={
                    'state':'SUFFICIENT_PACKAGES' if analysis.minimal else 'NO_SUFFICIENT_PACKAGE',
                    'quantifier':analysis.quantifier,'grade':analysis.grade,
                    'offer_identity_scope':'THIS_INQUIRY_ONLY',
                    'minimal_packages':[[index[o] for o in p.offers] for p in analysis.minimal]}
        rows.append(item)
    return {'grade':'MODELED_COURSE_RESEARCH_CONTEXT_ONLY',
            'inquiry':scope.name,'signature_identity_scope':'THIS_INQUIRY_ONLY',
            'historical_disposition':result.historical.disposition,
            'signatures':[{'signature':ids[k],'identity':k[1],
                           'change_pattern':{a:getattr(k[2],a) for a in (
                               'composition_changed','practice_changed','practice_unmatched',
                               'reporting_changed','reporting_unmatched')}} for k in keys],
            'courses':rows,'course_quantifier':'EXISTS_COMPATIBLE_CONTINUATION_PER_SIGNATURE',
            'coverage_quantifier':'FORALL_COMPATIBLE_PROJECTED_PASTS_EXISTS_CONTINUATION',
            'common_policy':None,'crosswalk':None,'combined_route_eligibility':None,
            'route_probability':None,'actor_state_transition':None,
            'operative_N9':False,'operative_N10W':False}
