"""Lift exact material distributions onto one retained finite cohort law.
No respondent join, frequency, selection, or realization is inferred.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Request:
    comparison: object  # independently admitted C80 finite-law question
    position: object    # independently admitted C94/C101R material question
    warrant: str


@dataclass(frozen=True)
class LawSupport:
    focus_counts: tuple
    offer_counts: tuple
    schedules: tuple  # exact supported schedules per material outcome label

    @property
    def outcomes(self):
        return tuple(bool(s) for s in self.schedules)


@dataclass(frozen=True)
class Reading:
    request: Request
    material: object
    labels: tuple
    laws: tuple[LawSupport, ...]
    packages: tuple | None
    unresolved_pair: tuple | None
    checks: int
    state: str
    selected: None = None
    probability: None = None


def _inquiry(laws, offers, pair_budget, package_budget, minimal_hits):
    """Distinguish outcome availability, not which schedule will be chosen."""
    from C80_COMMON_COHORT_CONTRAST import _different_outcome_pairs
    # Intern availability vectors once. The C80 traversal preserves the
    # original lexicographic pair order, skipping equal-vector runs.
    ids = {}; vectors = tuple(ids.setdefault(law.outcomes, len(ids)) for law in laws)
    edges = set(); tested = 0
    for a, b in _different_outcome_pairs(vectors):
        x, y = laws[a], laws[b]
        if tested >= pair_budget:
            return 'UNSEARCHED_INQUIRY_BUDGET', None, None
        tested += 1
        edge = frozenset(k for k, (u, v) in enumerate(zip(x.offer_counts, y.offer_counts)) if u != v)
        if not edge:
            return 'COMPLETE_NO_SUFFICIENT_OFFER', (), (a, b)
        edges.add(edge)
    packages = minimal_hits(edges, package_budget)
    if packages is None:
        return 'UNSEARCHED_INQUIRY_BUDGET', None, None
    return 'COMPLETE_BOUNDED_COHORT_DISTRIBUTION', tuple(tuple(offers[k] for k in sorted(s)) for s in packages), None



def _threshold_masks(labels, outcomes, cohort_labels, queries):
    """Exact threshold qualification on the material label positions."""
    grouped = {}
    for j, ((scope, withdrawn, _), outcome) in enumerate(zip(labels, outcomes)):
        grouped.setdefault((scope, withdrawn), []).append((j, frozenset(outcome.attained)))
    masks = []
    for scope, key in cohort_labels:
        q = queries[key]; claims = frozenset(q.claims); mask = 0
        for j, attained in grouped.get((scope, q.withdrawn), ()):
            if len(claims & attained) >= q.minimum:
                mask |= 1 << j
        masks.append(mask)
    return tuple(masks)


def _threshold_answers(masks, schedules):
    supported = 0
    for j, kept in enumerate(schedules):
        if kept:
            supported |= 1 << j
    return tuple(bool(supported & mask) for mask in masks)


def _staffing_family(study, field, model, basis, domains, focus, cells, withdrawals, cell_budget):
    """Compile one incumbent assignment system per exact field/model.

    Each withdrawal still has a material consistency check. With every
    activity bit fixed, a withdrawal is redundant when no banned activity
    is selected. Reuse only exact completed support answers within this
    family and a single count vector; never cache an owner hold.
    """
    import z3 as z
    from mastra.families import Held
    from mastra.participation import _bind, _slots, _assignment, _check
    if _bind(study, field, model, basis, domains) != focus:
        raise Held('changed distribution focus')
    slots = _slots(field, model, focus, cells)
    if len(slots) * len(cells) > cell_budget:
        raise Held('distribution assignment budget')
    solver = z.Solver(); solver.set(timeout=10000); solver.add(*field.solver.assertions())
    restrictions = {}
    for withdrawn in withdrawals:
        revoked = frozenset(k for k, a in field.rules.items()
                            if k not in field.committed and set(withdrawn) & set(a.veto))
        denied = tuple(z.Not(field.choices[k]) for k in field.rules if k in revoked)
        if _check(solver, *denied) != z.sat:
            raise Held('inconsistent material withdrawal')
        restrictions[withdrawn] = (revoked, denied)
    guarded = {r: [(k, c, True) for k, c in links] for r, links in slots.items()}
    assignment = []
    _, usage = _assignment(assignment, field.choices, guarded, cells)
    solver.add(*assignment)
    cache = {}; prior = None

    def for_withdrawal(revoked, denied):
        def supports(counts, schedule):
            nonlocal prior
            chosen = frozenset(schedule)
            if counts.keys() != cells.keys() or not chosen <= field.choices.keys():
                raise Held('unbound schedule or profile cells')
            signature = tuple(counts[c] for c in cells)
            reusable = chosen.isdisjoint(revoked) and all(type(n) is int and n >= 0 for n in signature)
            if reusable:
                if signature != prior:
                    cache.clear(); prior = signature
                if chosen in cache:
                    return cache[chosen]
            result = _check(solver, *denied, *(field.choices[k] == (k in chosen) for k in field.choices),
                            *(usage[c] <= n for c, n in counts.items())) == z.sat
            if reusable:
                if len(cache) >= 4096:cache.clear()
                cache[chosen] = result
            return result
        return supports
    return {w: for_withdrawal(*restriction) for w, restriction in restrictions.items()}


def _staffing(study, field, model, basis, domains, focus, cells, withdrawn, cell_budget):
    """Existing single-withdrawal entrance to the shared assignment owner."""
    withdrawn = tuple(withdrawn)
    return _staffing_family(study, field, model, basis, domains, focus, cells,
                            (withdrawn,), cell_budget)[withdrawn]


def read(study, request, *, admitted, join_limits=None, schedule_budget=4096,
         table_budget=4096, case_budget=4096, cell_budget=65536, check_budget=65536,
         pair_budget=65536, package_budget=2048):
    from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat
    from C73_RELATIONAL_POSITIONS import PositionIntent
    from C75_PARTICIPATION_BRIDGE import Prepared, _prepare
    from C97_SITUATED_PARTICIPATION import Prepared as Situated
    from C80_COMMON_COHORT_CONTRAST import Comparison, read as cohort_read
    from C101R_JOINT_DISTRIBUTION import read as material_read
    from mastra.families import Held
    from mastra.field import minimal_hits
    budgets = (schedule_budget, table_budget, case_budget, cell_budget, check_budget, pair_budget, package_budget)
    if (type(request) is not Request or request not in admitted or not request.warrant
            or type(request.comparison) is not Comparison or request.comparison not in admitted
            or type(request.comparison.prepared) is not Prepared
            or type(request.position) is not PositionIntent or request.position not in admitted
            or not all(_nat(n) and n for n in budgets)):
        raise DiscoveryHold('unadmitted cohort distribution request')
    c, p = request.comparison, request.position
    i = c.prepared.intent; limits = join_limits or {}
    if (set(limits) - {'history_limits', 'lineage_limits'} or type(i.derivation) is not Situated
            or p.terminal != i.joined or p.claims != i.claims or p.withdrawals != i.withdrawals
            or p.derivation != i.derivation.search.courses):
        raise DiscoveryHold('nonidentical reproductive or historical scope')

    def live():
        actual, pairs = _prepare(study, i, admitted, limits)
        if (actual != c.prepared or any(x not in admitted for x in (request, c, p, c.prepared, *c.queries))
                or any(m not in admitted for _, m in pairs)):
            raise DiscoveryHold('changed cohort distribution source or admission')
        return pairs

    pairs = live()
    material = material_read(p, admitted=admitted, schedule_budget=schedule_budget, **limits)
    if material.state != 'COMPLETE_BOUNDED_JOINT_DISTRIBUTION':
        live()
        return Reading(request, material, (), (), None, None, 0, 'UNSEARCHED_MATERIAL')
    labels = tuple((case.scope, case.withdrawn, k) for case in material.cases for k in range(len(case.outcomes)))
    checks = 0

    def finish(state, laws=(), packages=None, unresolved=None):
        fresh = live()
        if tuple((x.field.scope, x.origins) for x, _ in fresh) != tuple((x.field.scope, x.origins) for x, _ in pairs):
            raise DiscoveryHold('changed distribution constitution')
        return Reading(request, material, labels, tuple(laws), packages, unresolved, checks, state)

    index = {x.field.scope: (x, m) for x, m in pairs}
    if (len(index) != len(pairs) or len(material.cases) != len(pairs) * len(i.withdrawals)
            or {(x.scope, x.withdrawn) for x in material.cases} != {(s, w) for s in index for w in i.withdrawals}
            or any(x.origins != index[x.scope][0].origins for x in material.cases)):
        raise DiscoveryHold('material/cohort constitution identity mismatch')
    # Incumbent _bind refuses unresolved access. Do not reinterpret contingent
    # material opportunities as known scientific participation.
    if any(x.field.unknown for x, _ in pairs):
        return finish('UNSEARCHED_UNRESOLVED_ACCESS')
    if len(labels) > case_budget:
        return finish('UNSEARCHED_OUTCOME_BUDGET')
    cohort = cohort_read(study, c, admitted=admitted, join_limits=limits, table_budget=table_budget,
                         case_budget=case_budget, cell_budget=cell_budget, pair_budget=pair_budget,
                         package_budget=package_budget)
    if cohort.state not in ('COMPLETE_BOUNDED_COMMON_COHORT_SUPPORT', 'COMPLETE_NO_SUFFICIENT_OFFER'):
        return finish('UNSEARCHED_COHORT_PROJECTION')
    if not cohort.witnesses:
        raise DiscoveryHold('empty complete cohort projection')
    s = i.snapshot; focus = tuple(a for a, _, _ in pairs[0][1].axes)
    domains = {a.name: a.states for a in s.axes}
    cells = dict(cohort.witnesses[0].focus_counts)
    cache = {}; laws = []
    try:
        withdrawals_by_scope = {}
        for case in material.cases:
            withdrawals_by_scope.setdefault(case.scope, []).append(case.withdrawn)
        families = {}
        for scope, withdrawals in withdrawals_by_scope.items():
            x, model = index[scope]
            families[scope] = _staffing_family(study, x.field, model, s.basis, domains, focus,
                                               cells, withdrawals, cell_budget)
        compiled = tuple(families[case.scope][case.withdrawn] for case in material.cases)
        for row in cohort.witnesses:
            if row.focus_counts not in cache:
                supported = []; counts = dict(row.focus_counts)
                for case, supports in zip(material.cases, compiled):
                    for outcome in case.outcomes:
                        kept = []
                        for schedule in outcome.schedules:
                            if checks >= check_budget:
                                return finish('UNSEARCHED_STAFFING_BUDGET')
                            checks += 1
                            if supports(counts, schedule):
                                kept.append(schedule)
                        supported.append(tuple(kept))
                cache[row.focus_counts] = tuple(supported)
            laws.append(LawSupport(row.focus_counts, row.offer_counts, cache[row.focus_counts]))
    except Held:
        return finish('UNSEARCHED_STAFFING_OWNER_HOLD')
    # Every existing C80 threshold answer must be recoverable from supported
    # exact schedules under the *same* compatible focus law and withdrawal.
    outcomes = tuple(o for case in material.cases for o in case.outcomes)
    queries = {q.key: q for q in c.queries}
    masks = _threshold_masks(labels, outcomes, cohort.labels, queries)
    for row, law in zip(cohort.witnesses, laws):
        if _threshold_answers(masks, law.schedules) != row.outcomes:
            raise DiscoveryHold('exact distribution contradicts common cohort threshold owner')
    state, packages, unresolved = _inquiry(laws, i.offers, pair_budget, package_budget, minimal_hits)
    return finish(state, laws, packages, unresolved)


def _same_inquiry(current, expected):
    """Compare one complete bounded inquiry independent of witness order."""
    from collections import Counter
    return (type(current) is Reading and type(expected) is Reading
            and current.request == expected.request
            and current.material == expected.material
            and current.labels == expected.labels
            and len(current.laws) == len(expected.laws)
            and Counter(current.laws) == Counter(expected.laws)
            and current.packages == expected.packages
            and current.unresolved_pair == expected.unresolved_pair
            and current.checks == expected.checks
            and current.state == expected.state
            and current.selected is None and current.probability is None
            and expected.selected is None and expected.probability is None)


def receive_offer(study, request, expected, offer, *, admitted, issuer=None,
                  jobs=0, **limits):
    """Acquire one admitted material-outcome discriminant through Study.

    Mirrors the C80 custody pattern: replay the complete prior inquiry before
    dispatch, bind the exact admitted offer and source, prefer retained
    evidence, and verify the owner after-state. No source issuer is created;
    no revised comparison is automatically admitted.
    """
    from C67_MATERIAL_DISCOVERY import DiscoveryHold
    from C80_COMMON_COHORT_CONTRAST import AcquisitionOffer, AcquisitionReceipt
    from mastra.inquiry import Study
    from mastra.rivals import _receive
    from C35_TARGET_FAMILY import capture
    if (type(study) is not Study or type(request) is not Request
            or type(expected) is not Reading or expected.request != request
            or type(offer) is not AcquisitionOffer
            or request not in admitted or expected not in admitted
            or offer not in admitted or not offer.warrant
            or type(jobs) is not int or jobs not in (0, 1)
            or (issuer is not None and not callable(issuer))
            or expected.state != 'COMPLETE_BOUNDED_COHORT_DISTRIBUTION'
            or not expected.packages or not expected.laws
            or not offer.focus or type(offer.focus) is not tuple
            or type(offer.request) is not tuple
            or not any(offer.focus in package for package in expected.packages)
            or not set(offer.focus) <= set(offer.request)):
        raise DiscoveryHold('unadmitted or invalid cohort distribution acquisition offer')
    study._roles(offer.request)
    if offer.request in study.panels:
        raise DiscoveryHold('cohort distribution acquisition already retained')
    current = read(study, request, admitted=admitted, **limits)
    if not _same_inquiry(current, expected):
        raise DiscoveryHold('changed cohort distribution inquiry')
    prior = capture(study)
    if prior != request.comparison.prepared.intent.snapshot:
        raise DiscoveryHold('changed cohort distribution evidence')
    refs, meanings = dict(study.refs), dict(study.meanings)
    positions, basis_ref = study.positions, study.basis_ref
    panels = dict(study.panels)
    calls, products, cold = study.calls, tuple(study.acquired), study.cold
    admission_before = tuple(admitted)
    from mastra.custody import local_transaction
    with local_transaction(study):
        received,fresh=_receive(study,offer.request,issuer if jobs else None,custody_hold=DiscoveryHold)
        if (study.cold is not cold or study.basis_ref != basis_ref
                or study.refs != refs or study.meanings != meanings
                or study.positions != positions
                or any(study.panels.get(k) != p for k, p in panels.items())
                or study.calls != calls + fresh
                or len(study.acquired) != len(products) + fresh
                or any(p is not q for p, q in zip(products, study.acquired))):
            raise DiscoveryHold('changed Study custody during cohort acquisition')
        after = capture(study)
        if (tuple(admitted) != admission_before
                or after.basis != prior.basis or after.axes != prior.axes
                or after.bounds[:len(prior.bounds)] != prior.bounds):
            raise DiscoveryHold('changed admitted evidence during cohort acquisition')
        if not received:
            if fresh or after != prior or study.panels != panels:
                raise DiscoveryHold('unexpected unreceived cohort evidence')
            return AcquisitionReceipt(expected, offer, 'NO_ISSUER_OR_BUDGET',
                                      prior, None, None, 0)
        panel = study.panels.get(offer.request)
        if (panel is None or set(study.panels) != set(panels) | {offer.request}
                or after == prior or fresh > jobs):
            raise DiscoveryHold('incomplete cohort distribution acquisition')
        return AcquisitionReceipt(expected, offer, 'RETAINED_CONSEQUENCE_EVIDENCE',
                                  after, panel.receipt.ref, panel.product_root, fresh)
