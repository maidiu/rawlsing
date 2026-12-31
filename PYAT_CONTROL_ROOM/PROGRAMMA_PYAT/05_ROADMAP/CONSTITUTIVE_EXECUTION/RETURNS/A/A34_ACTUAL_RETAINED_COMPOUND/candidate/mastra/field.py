"""Historical alternatives under supplied, independent, finite institution rules.

All results are conditional on the supplied opportunity set. A course is a
conjunction of dated activities. There is no propensity or encounter model.
"""
from collections import Counter
from copy import copy
from dataclasses import asdict, dataclass, field, replace
from hashlib import sha256
from json import dumps
from time import perf_counter
from types import MappingProxyType
from itertools import chain, islice, product
from typing import Mapping
import math
import z3 as z
from mastra.families import Held


@dataclass(frozen=True)
class Activity:
    key: str
    at: int
    parties: tuple[str, ...]
    source: str
    uses: Mapping[str, int] = field(default_factory=dict)
    yields: Mapping[str, int] = field(default_factory=dict)
    requires: Mapping[str, int] = field(default_factory=dict)
    burdens: Mapping[str, int] = field(default_factory=dict)
    veto: tuple[str, ...] = ()
    # One controller can withhold this activity. A legally protected route
    # need have no veto, even if the same institution supplies it.
    admitted: bool | None = True
    admission_known_at: int = 0
    excludes: tuple[str, ...] = ()


@dataclass(frozen=True)
class Record:
    """Evidence about particular decisions through an inclusive activity tick."""
    scope: tuple
    through: int
    decisions: tuple[tuple[str, bool], ...]
    source: str


@dataclass(frozen=True)
class Prefix:
    record: Record
    # A compatible completion, not an assertion of unobserved events.
    occurred: frozenset
    remaining: tuple


@dataclass(frozen=True)
class Route:
    activities: frozenset
    burdens: dict
    vetoes: frozenset
    unresolved: frozenset
    dependencies: tuple


@dataclass(frozen=True)
class Options:
    state: str
    routes: tuple[Route, ...]
    exhaustive: bool
    # Minimal coalitions whose joint withdrawal cuts ALL optimistic routes.
    cuts: tuple | None
    scope: tuple


@dataclass(frozen=True)
class VetoCutCursor:
    """Deterministic continuation cursor over canonical (cardinality, sorted(cut)) order."""
    scope_digest: str
    edge_signature: str
    cardinality: int
    last_cut: tuple[str, ...] | None
    emitted: int

    def __post_init__(self):
        if (type(self.scope_digest) is not str or len(self.scope_digest) != 64
                or type(self.edge_signature) is not str or len(self.edge_signature) != 64
                or type(self.cardinality) is not int or self.cardinality < 0
                or type(self.emitted) is not int or self.emitted < 0):
            raise ValueError("invalid veto cut cursor header")
        if self.last_cut is not None:
            if (type(self.last_cut) is not tuple
                    or len(self.last_cut) != self.cardinality
                    or any(type(v) is not str or not v for v in self.last_cut)
                    or tuple(sorted(set(self.last_cut))) != self.last_cut):
                raise ValueError("cursor last_cut must be canonical sorted tuple matching cardinality")

    def as_dict(self) -> dict:
        return {
            "scope_digest": self.scope_digest,
            "edge_signature": self.edge_signature,
            "cardinality": self.cardinality,
            "last_cut": list(self.last_cut) if self.last_cut is not None else None,
            "emitted": self.emitted,
        }

    @classmethod
    def from_dict(cls, data: Mapping) -> "VetoCutCursor":
        if not isinstance(data, Mapping):
            raise ValueError("cursor mapping required")
        raw_last = data.get("last_cut")
        last = tuple(raw_last) if isinstance(raw_last, (list, tuple)) else None
        if raw_last is not None and last is None:
            raise ValueError("invalid cursor last_cut")
        return cls(
            scope_digest=data["scope_digest"],
            edge_signature=data["edge_signature"],
            cardinality=data["cardinality"],
            last_cut=last,
            emitted=data["emitted"],
        )


@dataclass(frozen=True)
class VetoCutReport:
    """Explicit veto-cut contract separating route completeness from cut completeness."""
    route_state: str
    route_complete: bool
    has_guaranteed_routes: bool
    has_unresolved_routes: bool
    routes: tuple[Route, ...]
    cut_status: str
    cut_complete: bool
    cuts: tuple[frozenset[str], ...] | None
    certified_optimum_cut: frozenset[str] | None
    certified_min_cardinality: int | None
    exact_total_cuts: int | None
    lower_bound_total_cuts: int | None
    next_cursor: VetoCutCursor | None
    solver_method: str
    scope: tuple


def _reduce_hyperedges(edges):
    """Deduplicate edges and drop strict supersets; return (has_empty, tuple_of_sorted_tuples)."""
    distinct = {frozenset(e) for e in edges}
    if frozenset() in distinct:
        return True, ()
    ordered = sorted(distinct, key=lambda s: (len(s), tuple(sorted(s))))
    reduced = []
    for e in ordered:
        if any(prev <= e for prev in reduced):
            continue
        reduced.append(e)
    return False, tuple(tuple(sorted(e)) for e in reduced)


def _edge_signature(reduced_edges) -> str:
    return sha256(dumps([list(e) for e in reduced_edges], separators=(",", ":")).encode()).hexdigest()


def _berge_bitmask_masks(reduced_edges, budget):
    """Exact minimal transversal over pure integer MSB-bitmasks.

    Assigning universe[i] -> 1 << (U - 1 - i) guarantees that for equal
    popcount, sorted(A) < sorted(B) iff -mask(A) < -mask(B).
    Returns (universe, sorted_masks) or None if budget is exceeded.
    """
    if not reduced_edges:
        return (), (0,)
    universe = tuple(sorted({v for e in reduced_edges for v in e}))
    u_len = len(universe)
    bit_of = {v: 1 << (u_len - 1 - i) for i, v in enumerate(universe)}
    edge_specs = []
    for e in reduced_edges:
        mask = 0
        ebits = []
        for v in e:
            b = bit_of[v]
            mask |= b
            ebits.append(b)
        edge_specs.append((mask, tuple(ebits)))

    candidates = [0]
    union_mask = 0
    any_hitting = False
    for emask, ebits in edge_specs:
        if (union_mask & emask) == 0:
            if len(candidates) * len(ebits) > budget:
                return None
            candidates = [m | b for m in candidates for b in ebits]
            union_mask |= emask
            continue
        hitting = []
        missing = []
        single_hit_buckets = {b: [] for b in ebits}
        for cmask in candidates:
            inter = cmask & emask
            if inter:
                hitting.append(cmask)
                if (inter & (inter - 1)) == 0:
                    single_hit_buckets[inter].append(cmask ^ inter)
            else:
                missing.append(cmask)
        if not missing:
            any_hitting = True
            candidates = hitting
            if len(candidates) > budget:
                return None
            continue
        if not hitting:
            if len(missing) * len(ebits) > budget:
                return None
            candidates = [m | b for m in missing for b in ebits]
            union_mask |= emask
            continue
        any_hitting = True
        next_cands = list(hitting)
        for m in missing:
            not_m = ~m
            for b in ebits:
                guards = single_hit_buckets[b]
                if guards and any((g & not_m) == 0 for g in guards):
                    continue
                next_cands.append(m | b)
                if len(next_cands) > budget:
                    return None
        candidates = next_cands
        union_mask |= emask

    if any_hitting:
        full_bits = (1 << u_len) - 1
        candidates.sort(key=lambda m: (m.bit_count() << u_len) | (full_bits ^ m))
    return universe, tuple(candidates)


def _masks_to_fsets(universe, masks):
    u_len = len(universe)
    if u_len == 0:
        return tuple(frozenset() for _ in masks)
    chunks = []
    for offset in range(0, u_len, 8):
        width = min(8, u_len - offset)
        size = 1 << width
        tbl = [()] * size
        for byte_val in range(1, size):
            tbl[byte_val] = tuple(
                universe[u_len - 1 - (offset + b)]
                for b in range(width - 1, -1, -1)
                if byte_val & (1 << b)
            )
        chunks.append((offset, tbl))
    if len(chunks) == 1:
        t0 = chunks[0][1]
        return tuple(frozenset(t0[m]) for m in masks)
    if len(chunks) == 2:
        t0, t1 = chunks[0][1], chunks[1][1]
        return tuple(frozenset(chain(t1[m >> 8], t0[m & 255])) for m in masks)
    if len(chunks) == 3:
        t0, t1, t2 = chunks[0][1], chunks[1][1], chunks[2][1]
        return tuple(frozenset(chain(t2[m >> 16], t1[(m >> 8) & 255], t0[m & 255])) for m in masks)
    rev_chunks = tuple(reversed(chunks))
    return tuple(
        frozenset(v for sh, tbl in rev_chunks for v in tbl[(m >> sh) & 255])
        for m in masks
    )


def _berge_bitmask_fsets(reduced_edges, budget):
    res = _berge_bitmask_masks(reduced_edges, budget)
    if res is None:
        return None
    universe, masks = res
    fsets = _masks_to_fsets(universe, masks)
    return universe, tuple(zip(masks, fsets))


def _berge_bitmask_transversal(reduced_edges, budget):
    res = _berge_bitmask_fsets(reduced_edges, budget)
    if res is None:
        return None
    _, pairs = res
    return tuple(tuple(sorted(fs)) for _, fs in pairs)


def minimal_hits(edges, budget):
    """Incremental transversal with subsumption. Empty edge is immune."""
    if type(budget) is not int or budget < 0:
        return None
    edge_list = list(edges)
    if not edge_list:
        return () if budget < 1 else (frozenset(),)
    has_empty, reduced = _reduce_hyperedges(edge_list)
    if has_empty:
        return ()
    res = _berge_bitmask_fsets(reduced, budget)
    if res is None:
        return None
    _, pairs = res
    return tuple(fs for _, fs in pairs)


def _connected_components(reduced_edges):
    """Partition reduced hyperedges into vertex-disjoint connected components."""
    if not reduced_edges:
        return ()
    adj = {}
    for idx, e in enumerate(reduced_edges):
        for v in e:
            adj.setdefault(v, []).append(idx)
    visited = [False] * len(reduced_edges)
    comps = []
    for i in range(len(reduced_edges)):
        if visited[i]:
            continue
        stack = [i]
        visited[i] = True
        comp_indices = []
        while stack:
            cur = stack.pop()
            comp_indices.append(cur)
            for v in reduced_edges[cur]:
                for nxt in adj[v]:
                    if not visited[nxt]:
                        visited[nxt] = True
                        stack.append(nxt)
        comp_edges = tuple(reduced_edges[j] for j in sorted(comp_indices))
        comps.append(comp_edges)
    return tuple(comps)


def _z3_certified_min_cut(reduced_edges):
    """Certify minimum-cardinality hitting set via Z3 Optimize (incremental MaxSAT)."""
    if not reduced_edges:
        return ()
    universe = tuple(sorted({v for e in reduced_edges for v in e}))
    bvars = {v: z.Bool(f"veto_{i}") for i, v in enumerate(universe)}
    opt = z.Optimize()
    opt.set(timeout=10000)
    for e in reduced_edges:
        opt.add(z.Or(*(bvars[v] for v in e)))
    for v in universe:
        opt.add_soft(z.Not(bvars[v]), 1)
    state = opt.check()
    if state != z.sat:
        raise Held("veto MaxSAT optimum unresolved")
    model = opt.model()
    k_min = sum(1 for v in universe if z.is_true(model.eval(bvars[v], model_completion=True)))

    solver = z.Solver()
    solver.set(timeout=10000)
    for e in reduced_edges:
        solver.add(z.Or(*(bvars[v] for v in e)))
    solver.add(z.AtMost(*bvars.values(), k_min))
    chosen = []
    for i, v in enumerate(universe):
        if len(chosen) == k_min:
            solver.add(z.Not(bvars[v]))
            continue
        rem_after = len(universe) - i - 1
        if len(chosen) + rem_after < k_min:
            solver.add(bvars[v])
            chosen.append(v)
            continue
        st = solver.check(bvars[v])
        if st == z.unknown:
            raise Held(solver.reason_unknown())
        if st == z.sat:
            solver.add(bvars[v])
            chosen.append(v)
        else:
            solver.add(z.Not(bvars[v]))
    return tuple(chosen)


def _iter_lex_minimal_cuts_of_size(reduced_edges, universe, bit_of, edge_masks, edges_with_v,
                                   k, after_cut=None, limit=None):
    """Yield minimal hitting sets of exact cardinality k in canonical sorted(cut) order."""
    n = len(universe)
    m = len(edge_masks)
    if k < 0 or k > n or (limit is not None and limit <= 0):
        return
    all_edges_mask = (1 << m) - 1

    edge_hit_by_var = [0] * n
    for e_idx, emask in enumerate(edge_masks):
        ebit = 1 << e_idx
        for i in range(n):
            if emask & (1 << i):
                edge_hit_by_var[i] |= ebit
    suffix_cover = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        suffix_cover[i] = suffix_cover[i + 1] | edge_hit_by_var[i]

    after_indices = None
    if after_cut is not None:
        idx_map = {v: i for i, v in enumerate(universe)}
        after_indices = tuple(idx_map[v] for v in after_cut)

    yielded = 0
    picked_indices = []

    def all_have_private_edge(sel_mask: int) -> bool:
        for idx in picked_indices:
            vbit = 1 << idx
            ok = False
            for emask in edges_with_v[idx]:
                if (emask & sel_mask) == vbit:
                    ok = True
                    break
            if not ok:
                return False
        return True

    def can_keep_private_edges(sel_mask: int) -> bool:
        for idx in picked_indices:
            vbit = 1 << idx
            if not any((emask & sel_mask) == vbit for emask in edges_with_v[idx]):
                return False
        return True

    def dfs(pos: int, needed: int, covered_edges: int, sel_mask: int, tight_prefix: bool):
        nonlocal yielded
        if limit is not None and yielded >= limit:
            return
        if needed == 0:
            if covered_edges == all_edges_mask and (not tight_prefix) and all_have_private_edge(sel_mask):
                yield tuple(universe[i] for i in picked_indices)
                yielded += 1
            return
        if n - pos < needed:
            return
        if (covered_edges | suffix_cover[pos]) != all_edges_mask:
            return
        depth = k - needed
        min_idx = after_indices[depth] if (tight_prefix and after_indices is not None) else pos
        if min_idx < pos:
            min_idx = pos
        max_idx = n - needed
        for idx in range(min_idx, max_idx + 1):
            if limit is not None and yielded >= limit:
                return
            next_tight = tight_prefix and (after_indices is not None) and (idx == after_indices[depth])
            next_sel = sel_mask | (1 << idx)
            picked_indices.append(idx)
            if can_keep_private_edges(next_sel):
                yield from dfs(
                    idx + 1,
                    needed - 1,
                    covered_edges | edge_hit_by_var[idx],
                    next_sel,
                    next_tight,
                )
            picked_indices.pop()

    yield from dfs(0, k, 0, 0, after_indices is not None)


def _z3_after_cut_constraint(universe: tuple[str, ...], bvar_list: tuple, after_cut: tuple[str, ...]):
    """Z3 constraint selecting k-subsets strictly after `after_cut` in sorted-tuple lexicographic order."""
    after_set = set(after_cut)
    c_vec = [v in after_set for v in universe]
    disjuncts = []
    for j, cj in enumerate(c_vec):
        if not cj:
            continue
        prefix_eq = [bvar_list[i] if c_vec[i] else z.Not(bvar_list[i]) for i in range(j)]
        disjuncts.append(z.And(*prefix_eq, z.Not(bvar_list[j])))
    return z.Or(*disjuncts) if disjuncts else z.BoolVal(False)


def _z3_lex_first_cut_from_model(solver, universe: tuple[str, ...], bvar_list: tuple, model, k: int) -> tuple[str, ...]:
    """Refine a satisfying Z3 k-cut model to the lexicographically smallest sorted k-tuple."""
    n = len(universe)
    assumptions = []
    ones_fixed = 0
    cur_model = model
    for i in range(n):
        if ones_fixed >= k:
            break
        if n - i == k - ones_fixed:
            for rem_i in range(i, n):
                assumptions.append(bvar_list[rem_i])
            ones_fixed = k
            break
        bv = bvar_list[i]
        if z.is_true(cur_model.eval(bv, model_completion=True)):
            assumptions.append(bv)
            ones_fixed += 1
        else:
            st = solver.check(*assumptions, bv)
            if st == z.sat:
                cur_model = solver.model()
                assumptions.append(bv)
                ones_fixed += 1
            elif st == z.unsat:
                assumptions.append(z.Not(bv))
            else:
                raise Held(solver.reason_unknown())
    picked = []
    for i, term in enumerate(assumptions):
        if z.eq(term, bvar_list[i]):
            picked.append(universe[i])
    return tuple(picked)


def _z3_mus_marco_minimal_cuts(reduced_edges, *, budget: int, cursor: VetoCutCursor | None = None):
    """Reference Z3 incremental MARCO/MUS-dual minimal hitting-set enumerator in canonical lex order."""
    if not reduced_edges:
        if cursor is not None and (cursor.cardinality > 0 or cursor.last_cut is not None):
            return (), True, ()
        return ((),), True, ()
    universe = tuple(sorted({v for e in reduced_edges for v in e}))
    bvar_list = tuple(z.Bool(f"mus_v_{i}") for i in range(len(universe)))
    bvars = {v: bvar_list[i] for i, v in enumerate(universe)}
    solver = z.Solver()
    solver.set(timeout=10000)
    for e in reduced_edges:
        solver.add(z.Or(*(bvars[v] for v in e)))
    for v in universe:
        incident = [e for e in reduced_edges if v in e]
        witnesses = [
            z.And(*(z.Not(bvars[w]) for w in e if w != v)) if len(e) > 1 else z.BoolVal(True)
            for e in incident
        ]
        solver.add(z.Implies(bvars[v], z.Or(*witnesses)))

    opt_tuple = _z3_certified_min_cut(reduced_edges)
    k_min = len(opt_tuple)
    k_max = min(len(universe), sum(1 for _ in reduced_edges))
    start_k = max(k_min, cursor.cardinality) if cursor is not None else k_min
    need = budget + 1
    collected = []
    for k in range(start_k, k_max + 1):
        if len(collected) >= need:
            break
        solver.push()
        try:
            solver.add(z.AtMost(*bvar_list, k))
            solver.add(z.AtLeast(*bvar_list, k))
            if cursor is not None and k == cursor.cardinality and cursor.last_cut is not None:
                solver.add(_z3_after_cut_constraint(universe, bvar_list, cursor.last_cut))
            while len(collected) < need:
                st = solver.check()
                if st == z.unsat:
                    break
                if st == z.unknown:
                    raise Held(solver.reason_unknown())
                cut = _z3_lex_first_cut_from_model(solver, universe, bvar_list, solver.model(), k)
                collected.append(cut)
                solver.add(_z3_after_cut_constraint(universe, bvar_list, cut))
        finally:
            solver.pop()
    complete = len(collected) < need
    return tuple(collected[:budget]), complete, opt_tuple


def solve_veto_cuts(
    edges,
    *,
    scope: tuple,
    route_state: str = "FEASIBLE",
    route_complete: bool = True,
    has_guaranteed_routes: bool = True,
    has_unresolved_routes: bool = False,
    routes: tuple[Route, ...] = (),
    cut_budget: int = 2048,
    cursor: VetoCutCursor | None = None,
    method: str = "BERGE_LEXICOGRAPHIC_WITH_Z3_MAXSAT",
) -> VetoCutReport:
    """Compute certified optimum veto cut and bounded/resumable minimal cuts."""
    if type(cut_budget) is not int or cut_budget < 1:
        raise ValueError("positive integer cut_budget required")
    if method not in ("BERGE_LEXICOGRAPHIC_WITH_Z3_MAXSAT", "Z3_MUS_MARCO_INCREMENTAL"):
        raise ValueError("unsupported veto cut solver method")
    if cursor is not None and type(cursor) is not VetoCutCursor:
        raise ValueError("typed VetoCutCursor required")

    scope_digest = sha256('|'.join(map(str, scope)).encode()).hexdigest()

    if not route_complete:
        if cursor is not None:
            raise ValueError("cannot resume cut cursor on incomplete route search")
        return VetoCutReport(
            route_state=route_state,
            route_complete=False,
            has_guaranteed_routes=has_guaranteed_routes,
            has_unresolved_routes=has_unresolved_routes,
            routes=routes,
            cut_status="HELD_INCOMPLETE_ROUTE_SEARCH",
            cut_complete=False,
            cuts=None,
            certified_optimum_cut=None,
            certified_min_cardinality=None,
            exact_total_cuts=None,
            lower_bound_total_cuts=None,
            next_cursor=None,
            solver_method=method,
            scope=scope,
        )

    edge_list = list(edges)
    if not edge_list:
        if has_unresolved_routes and not has_guaranteed_routes:
            return VetoCutReport(
                route_state=route_state,
                route_complete=True,
                has_guaranteed_routes=False,
                has_unresolved_routes=True,
                routes=routes,
                cut_status="HELD_UNRESOLVED_CONTINGENT_EDGES",
                cut_complete=False,
                cuts=None,
                certified_optimum_cut=None,
                certified_min_cardinality=None,
                exact_total_cuts=None,
                lower_bound_total_cuts=None,
                next_cursor=None,
                solver_method=method,
                scope=scope,
            )
        return VetoCutReport(
            route_state=route_state,
            route_complete=True,
            has_guaranteed_routes=False,
            has_unresolved_routes=has_unresolved_routes,
            routes=routes,
            cut_status="PROVEN_EMPTY_CUT_NO_FEASIBLE_ROUTES",
            cut_complete=True,
            cuts=(frozenset(),),
            certified_optimum_cut=frozenset(),
            certified_min_cardinality=0,
            exact_total_cuts=1,
            lower_bound_total_cuts=1,
            next_cursor=None,
            solver_method=method,
            scope=scope,
        )

    if not has_guaranteed_routes and has_unresolved_routes:
        return VetoCutReport(
            route_state=route_state,
            route_complete=True,
            has_guaranteed_routes=False,
            has_unresolved_routes=True,
            routes=routes,
            cut_status="HELD_UNRESOLVED_CONTINGENT_EDGES",
            cut_complete=False,
            cuts=None,
            certified_optimum_cut=None,
            certified_min_cardinality=None,
            exact_total_cuts=None,
            lower_bound_total_cuts=None,
            next_cursor=None,
            solver_method=method,
            scope=scope,
        )

    has_empty, reduced = _reduce_hyperedges(edge_list)
    if has_empty:
        return VetoCutReport(
            route_state=route_state,
            route_complete=True,
            has_guaranteed_routes=has_guaranteed_routes,
            has_unresolved_routes=has_unresolved_routes,
            routes=routes,
            cut_status="IMMUNE_PROTECTED_ROUTE_NO_CUT",
            cut_complete=True,
            cuts=(),
            certified_optimum_cut=None,
            certified_min_cardinality=None,
            exact_total_cuts=0,
            lower_bound_total_cuts=0,
            next_cursor=None,
            solver_method=method,
            scope=scope,
        )

    sig = _edge_signature(reduced)
    if cursor is not None and (cursor.scope_digest != scope_digest or cursor.edge_signature != sig):
        raise ValueError("cursor scope or edge signature mismatch")
    if cursor is not None and cursor.last_cut is not None:
        known_controllers = {v for e in reduced for v in e}
        if any(v not in known_controllers for v in cursor.last_cut):
            raise ValueError("cursor last_cut contains unknown veto controller")

    if method == "Z3_MUS_MARCO_INCREMENTAL":
        raw_cuts, is_complete, z3_opt_tuple = _z3_mus_marco_minimal_cuts(
            reduced, budget=cut_budget, cursor=cursor
        )
        cut_objs = tuple(frozenset(c) for c in raw_cuts)
        opt_cut = cut_objs[0] if (cursor is None and cut_objs) else frozenset(z3_opt_tuple)
        prev_emitted = cursor.emitted if cursor is not None else 0
        total_emitted = prev_emitted + len(cut_objs)
        nxt = None
        if not is_complete and raw_cuts:
            last = raw_cuts[-1]
            nxt = VetoCutCursor(scope_digest, sig, len(last), last, total_emitted)
        return VetoCutReport(
            route_state=route_state,
            route_complete=True,
            has_guaranteed_routes=has_guaranteed_routes,
            has_unresolved_routes=has_unresolved_routes,
            routes=routes,
            cut_status="EXHAUSTIVE_MINIMAL_CUTS" if is_complete else "BOUNDED_CUT_ENUMERATION",
            cut_complete=is_complete,
            cuts=cut_objs,
            certified_optimum_cut=opt_cut,
            certified_min_cardinality=len(opt_cut),
            exact_total_cuts=len(cut_objs) if (cursor is None and is_complete) else None,
            lower_bound_total_cuts=total_emitted if is_complete else (total_emitted + 1),
            next_cursor=nxt,
            solver_method=method,
            scope=scope,
        )

    # Fast path 0: strictly separated vertex-disjoint hyperedges.
    # When sorted edges e_0, ..., e_{m-1} satisfy e_i[-1] < e_{i+1}[0], they are 100% vertex-disjoint
    # and product(*edges_by_min) already enumerates every minimal hitting set in canonical
    # (cardinality=m, sorted(cut)) order in C with O(m) mixed-radix cursor seek and zero bitmask overhead.
    edges_by_min = tuple(sorted(reduced, key=lambda e: e[0]))
    if len(edges_by_min) >= 1 and all(
        edges_by_min[i][-1] < edges_by_min[i + 1][0] for i in range(len(edges_by_min) - 1)
    ):
        m_card = len(edges_by_min)
        total_prod = math.prod(len(e) for e in edges_by_min)
        start_rank = 0
        if cursor is not None:
            if cursor.cardinality < m_card:
                start_rank = 0
            elif cursor.cardinality > m_card:
                start_rank = total_prod
            elif cursor.last_cut is None:
                start_rank = 0
            else:
                # Locate smallest rank strictly greater than cursor.last_cut in mixed radix
                rank = 0
                exact_match = True
                exceeded = False
                for pos_idx, e_tup in enumerate(edges_by_min):
                    cv = cursor.last_cut[pos_idx]
                    # Find first element >= cv in e_tup
                    found_ge = None
                    for choice_i, ev in enumerate(e_tup):
                        if ev >= cv:
                            found_ge = (choice_i, ev == cv)
                            break
                    if found_ge is None:
                        # cv > all elements in e_tup -> increment prefix and zero suffix
                        rank = (rank + 1) * math.prod(len(x) for x in edges_by_min[pos_idx:])
                        exact_match = False
                        exceeded = True
                        break
                    choice_i, is_eq = found_ge
                    if is_eq:
                        rank = rank * len(e_tup) + choice_i
                    else:
                        # ev > cv -> first valid cut after cursor has choice_i here and 0 in all suffix positions
                        rank = (rank * len(e_tup) + choice_i) * math.prod(
                            len(x) for x in edges_by_min[pos_idx + 1:]
                        )
                        exact_match = False
                        exceeded = True
                        break
                start_rank = (rank + 1) if (exact_match and not exceeded) else rank

        end_rank = min(total_prod, start_rank + cut_budget)
        is_complete = end_rank >= total_prod
        if start_rank == 0 and end_rank == total_prod:
            page_fsets = tuple(map(frozenset, product(*edges_by_min)))
            last_tup = None
        elif start_rank >= total_prod:
            page_fsets = ()
            last_tup = None
        else:
            sliced_tuples = tuple(islice(product(*edges_by_min), start_rank, end_rank))
            page_fsets = tuple(map(frozenset, sliced_tuples))
            last_tup = sliced_tuples[-1] if (not is_complete and sliced_tuples) else None

        nxt = None
        if not is_complete and last_tup is not None:
            prev_emitted = cursor.emitted if cursor is not None else 0
            nxt = VetoCutCursor(scope_digest, sig, m_card, last_tup, prev_emitted + len(page_fsets))
        opt_fset = (
            page_fsets[0]
            if (start_rank == 0 and page_fsets)
            else frozenset(e[0] for e in edges_by_min)
        )
        return VetoCutReport(
            route_state=route_state,
            route_complete=True,
            has_guaranteed_routes=has_guaranteed_routes,
            has_unresolved_routes=has_unresolved_routes,
            routes=routes,
            cut_status="EXHAUSTIVE_MINIMAL_CUTS" if is_complete else "BOUNDED_CUT_ENUMERATION",
            cut_complete=is_complete,
            cuts=page_fsets,
            certified_optimum_cut=opt_fset,
            certified_min_cardinality=m_card,
            exact_total_cuts=total_prod,
            lower_bound_total_cuts=total_prod,
            next_cursor=nxt,
            solver_method=method,
            scope=scope,
        )

    # Fast path 1: pure-int MSB-bitmask transversal when total minimal cuts <= max(cut_budget, 4096).
    # Aborts in <0.25 ms if cut count exceeds direct_cap (e.g. 30 pairs = 2^30), and only materializes
    # frozensets for the requested page slice!
    direct_cap = max(cut_budget, 4096)
    direct_masks_res = _berge_bitmask_masks(reduced, direct_cap)
    if direct_masks_res is not None:
        u_direct, masks = direct_masks_res
        start_idx = 0
        if cursor is not None:
            if cursor.last_cut is not None:
                u_len = len(u_direct)
                bit_of_d = {v: 1 << (u_len - 1 - i) for i, v in enumerate(u_direct)}
                if any(v not in bit_of_d for v in cursor.last_cut):
                    raise ValueError("cursor last_cut contains unknown veto controller")
                cur_mask = 0
                for v in cursor.last_cut:
                    cur_mask |= bit_of_d[v]
                cur_key = (cursor.cardinality, -cur_mask)
            else:
                cur_key = (cursor.cardinality, -(1 << (len(u_direct) + 1)))
            lo, hi = 0, len(masks)
            while lo < hi:
                mid = (lo + hi) // 2
                m_mid = masks[mid]
                if (m_mid.bit_count(), -m_mid) <= cur_key:
                    lo = mid + 1
                else:
                    hi = mid
            start_idx = lo

        page_masks = masks[start_idx:start_idx + cut_budget]
        page_fsets = _masks_to_fsets(u_direct, page_masks)
        is_complete = (start_idx + len(page_masks)) >= len(masks)
        nxt = None
        if not is_complete and page_fsets:
            last_tup = tuple(sorted(page_fsets[-1]))
            prev_emitted = cursor.emitted if cursor is not None else 0
            nxt = VetoCutCursor(scope_digest, sig, len(last_tup), last_tup, prev_emitted + len(page_fsets))
        opt_mask = masks[0]
        opt_fset = page_fsets[0] if start_idx == 0 and page_fsets else _masks_to_fsets(u_direct, (opt_mask,))[0]
        return VetoCutReport(
            route_state=route_state,
            route_complete=True,
            has_guaranteed_routes=has_guaranteed_routes,
            has_unresolved_routes=has_unresolved_routes,
            routes=routes,
            cut_status="EXHAUSTIVE_MINIMAL_CUTS" if is_complete else "BOUNDED_CUT_ENUMERATION",
            cut_complete=is_complete,
            cuts=page_fsets,
            certified_optimum_cut=opt_fset,
            certified_min_cardinality=opt_mask.bit_count(),
            exact_total_cuts=len(masks),
            lower_bound_total_cuts=len(masks),
            next_cursor=nxt,
            solver_method=method,
            scope=scope,
        )

    # Fast path 2: large combinatorial cut spaces (> direct_cap, e.g. 30 pairs = 2^30)
    components = _connected_components(reduced)
    comp_cuts = []
    exact_total = 1
    lower_bound_total = 1
    comp_min_sum = 0
    comp_max_sum = 0
    all_components_exact = True
    for comp in components:
        c_res = _berge_bitmask_transversal(comp, 4096)
        if c_res is not None:
            comp_cuts.append(c_res)
            cnt = len(c_res)
            exact_total *= cnt
            lower_bound_total *= cnt
            comp_min_sum += len(c_res[0])
            comp_max_sum += len(c_res[-1])
        else:
            all_components_exact = False
            comp_cuts.append(None)
            c_opt = _z3_certified_min_cut(comp)
            comp_min_sum += len(c_opt)
            comp_max_sum += min(len({v for e in comp for v in e}), len(comp))
            lower_bound_total *= 4097

    if all_components_exact:
        opt_cut = frozenset(v for c_res in comp_cuts for v in c_res[0])
        k_min = comp_min_sum
        k_max = comp_max_sum
    else:
        exact_total = None
        z3_opt = _z3_certified_min_cut(reduced)
        opt_cut = frozenset(z3_opt)
        k_min = len(z3_opt)
        k_max = comp_max_sum


    # Fast path 2: lazy lexicographic stream for large spaces (e.g. 2^30)
    universe = tuple(sorted({v for e in reduced for v in e}))
    bit_of = {v: 1 << i for i, v in enumerate(universe)}
    edge_masks = []
    edges_with_v = [[] for _ in range(len(universe))]
    idx_of = {v: i for i, v in enumerate(universe)}
    for e in reduced:
        mask = 0
        for v in e:
            mask |= bit_of[v]
        edge_masks.append(mask)
        for v in e:
            edges_with_v[idx_of[v]].append(mask)
    edge_masks = tuple(edge_masks)
    edges_with_v = tuple(tuple(lst) for lst in edges_with_v)

    start_k = max(k_min, cursor.cardinality) if cursor is not None else k_min
    collected = []
    has_more = False
    need = cut_budget + 1
    for k in range(start_k, k_max + 1):
        after = cursor.last_cut if (cursor is not None and k == cursor.cardinality and cursor.last_cut is not None) else None
        rem = need - len(collected)
        for cut_tuple in _iter_lex_minimal_cuts_of_size(
            reduced, universe, bit_of, edge_masks, edges_with_v, k, after_cut=after, limit=rem
        ):
            collected.append(cut_tuple)
            if len(collected) >= need:
                break
        if len(collected) >= need:
            has_more = True
            break

    page = tuple(collected[:cut_budget])
    is_complete = not has_more
    nxt = None
    if not is_complete and page:
        last = page[-1]
        prev_emitted = cursor.emitted if cursor is not None else 0
        nxt = VetoCutCursor(scope_digest, sig, len(last), last, prev_emitted + len(page))
    return VetoCutReport(
        route_state=route_state,
        route_complete=True,
        has_guaranteed_routes=has_guaranteed_routes,
        has_unresolved_routes=has_unresolved_routes,
        routes=routes,
        cut_status="EXHAUSTIVE_MINIMAL_CUTS" if is_complete else "BOUNDED_CUT_ENUMERATION",
        cut_complete=is_complete,
        cuts=tuple(frozenset(c) for c in page),
        certified_optimum_cut=opt_cut,
        certified_min_cardinality=k_min,
        exact_total_cuts=exact_total,
        lower_bound_total_cuts=exact_total if exact_total is not None else max(lower_bound_total, (nxt.emitted + 1) if nxt else len(page)),
        next_cursor=nxt,
        solver_method=method,
        scope=scope,
    )


def compare_veto_cut_methods(edges, *, cut_budget: int = 2048, scope: tuple = ("benchmark", "v1", 0, "0" * 64)) -> dict:
    """Benchmark Berge-bitmask+MaxSAT vs Z3 incremental MUS/MARCO enumeration on a declared workload."""
    t0 = perf_counter()
    berge_report = solve_veto_cuts(
        edges, scope=scope, cut_budget=cut_budget, method="BERGE_LEXICOGRAPHIC_WITH_Z3_MAXSAT"
    )
    berge_ms = (perf_counter() - t0) * 1000.0

    t1 = perf_counter()
    mus_report = solve_veto_cuts(
        edges, scope=scope, cut_budget=cut_budget, method="Z3_MUS_MARCO_INCREMENTAL"
    )
    mus_ms = (perf_counter() - t1) * 1000.0

    return {
        "berge_maxsat_ms": berge_ms,
        "z3_mus_marco_ms": mus_ms,
        "cut_complete_parity": berge_report.cut_complete == mus_report.cut_complete,
        "certified_min_cardinality_parity": (
            berge_report.certified_min_cardinality == mus_report.certified_min_cardinality
        ),
        "cuts_equal_when_complete": (
            berge_report.cuts == mus_report.cuts
            if (berge_report.cut_complete and mus_report.cut_complete)
            else None
        ),
        "berge_report": berge_report,
        "mus_report": mus_report,
    }


class Field:
    """One supplied site/history edition. No missing activity is inferred.

    Initial stocks, renewals and permission predicates are scenario premises.
    Record unavoidable events via committed. Units are explicitly named per
    resource, bearer and arena by the caller. Outputs mature next period.
    """
    def __init__(self, site, edition, as_of, stocks, activities, *, committed=()):
        activities = tuple(activities)
        committed = tuple(committed)
        body = [stocks, [asdict(a) for a in activities],sorted(committed)]
        self.scope = (site, edition, as_of, sha256(dumps(body,sort_keys=True).encode()).hexdigest())
        if not site or not edition:
            raise ValueError("site and history edition required")
        self.rules = {}
        for a in activities:
            if not a.key or not a.source or not a.parties or a.key in self.rules:
                raise ValueError("unbound or duplicate activity")
            if a.admitted is not None and type(a.admitted) is not bool:
                raise ValueError("admission")
            self.rules[a.key] = replace(a, **{k:MappingProxyType(dict(getattr(a,k)))
                                              for k in ("uses","yields","requires","burdens")})
        if not self.rules:
            raise ValueError("no supplied scope")
        self.rules = MappingProxyType(self.rules)
        self.initial = MappingProxyType(dict(stocks))
        self.prefix = None
        self.obligations = self.committed = frozenset(committed)
        if not self.committed <= self.rules.keys():
            raise ValueError("unbound commitment")
        inputs = [stocks] + [v for a in self.rules.values()
                             for v in (a.uses, a.yields, a.requires, a.burdens)]
        if any(type(x) is not int or x < 0 for m in inputs for x in m.values()):
            raise ValueError("nonnegative integral units required")
        resources = set(chain.from_iterable(m for a in self.rules.values()
                                            for m in (a.uses, a.yields, a.requires)))
        if resources - stocks.keys():
            raise ValueError("unknown initial stock cannot default to zero")
        self.choices = x = {k: z.Bool(f"activity_{i}") for i, k in enumerate(self.rules)}
        self.unknown = set()
        self.solver = z.Solver()
        self.solver.set(timeout=10000)
        add = self.solver.add
        for k, a in self.rules.items():
            if a.admission_known_at > as_of or a.admitted is None:
                self.unknown.add(k)
            elif not a.admitted:
                add(z.Not(x[k]))
            if k in self.committed:
                add(x[k])
            for j in a.excludes:
                add(z.Not(z.And(x[k], x[j])))
        balances = dict(stocks)
        self._updates = []
        dated = {}
        for a in self.rules.values():
            dated.setdefault(a.at, []).append(a)
        for t in sorted(dated):
            now = dated[t]
            for a in now:
                for r, amount in a.requires.items():
                    add(z.Implies(x[a.key], balances[r] >= amount))
            spending, gaining = {}, {}
            for a in now:
                for r, amount in a.uses.items():
                    spending.setdefault(r, []).append((a.key, amount))
                for r, amount in a.yields.items():
                    gaining.setdefault(r, []).append((a.key, amount))
            for r in set(chain.from_iterable([*a.uses, *a.yields] for a in now)):
                spend = sum(z.If(x[k], amount, 0) for k, amount in spending.get(r, ()))
                gain = sum(z.If(x[k], amount, 0) for k, amount in gaining.get(r, ()))
                if not isinstance(spend, int):
                    add(balances[r] >= spend)
                balances[r] = balances[r] - spend + gain
                self._updates.append((t,r,balances[r]))
        if not self._sat():
            raise ValueError("inconsistent supplied history")

    def _sat(self, *assumptions):
        result = self.solver.check(*assumptions)
        if result == z.unknown:
            raise Held(self.solver.reason_unknown())
        return result == z.sat

    def prefixes(self, record, *, admitted, budget):
        """All distinct pasts consistent with a record and the material rules.

        Keep the entire constraint system for cross-cut exclusions, delayed
        yields, old role prerequisites and future obligations. Only project
        the enumeration, never the constraints of the continuation.
        """
        return self._prefixes(record,admitted,budget,None)

    def _signature(self, through, past, retain):
        """Sufficient state for one future feasibility and information inquiry."""
        keep = set(retain)
        spend,threshold = Counter(),Counter()
        for k,a in self.rules.items():
            if a.at>through:
                spend.update(a.uses)
                threshold |= Counter(a.requires)
                keep.update(a.excludes)
            elif any(j not in past for j in a.excludes):
                keep.add(k)
        balances = {r:value for t,r,value in self._updates if t<=through}
        terms = [x for k,x in past.items() if k in keep]
        for r,cap in (spend+threshold).items():
            if r in balances:
                value = balances[r]
                terms.append(z.If(value>=cap,cap,value))
        return terms

    def _prefixes(self, record, admitted, budget, retain, *, first_matching=None):
        if (self.unknown or self.prefix is not None or type(record) is not Record
                or record.scope!=self.scope or type(record.through) is not int
                or not record.source or record not in admitted):
            raise Held("unbound history record or unresolved field")
        if type(budget) is not int or budget<1:
            raise Held("incomplete history expansion")
        past = {k:x for k,x in self.choices.items() if self.rules[k].at<=record.through}
        terms = past.values() if retain is None else self._signature(record.through,past,retain)
        known = dict(record.decisions)
        if (len(known)!=len(record.decisions) or not known.keys()<=past.keys()
                or any(type(v) is not bool for v in known.values())):
            raise Held("duplicate, undated or invalid decision evidence")
        solver = z.Solver()
        solver.set(timeout=10000)
        solver.add(*self.solver.assertions(), *(past[k]==v for k,v in known.items()))
        if first_matching is not None:
            solver.add(z.Or(*(z.And(*(past[k]==v for k,v in decisions))
                              for decisions in first_matching)))
            state = solver.check()
            if state==z.unknown:
                raise Held(solver.reason_unknown())
            if state==z.unsat:
                return ()
            for x in past.values():
                state = solver.check(z.Not(x))
                if state==z.unknown:
                    raise Held(solver.reason_unknown())
                solver.add(x if state==z.unsat else z.Not(x))
        rows = []
        while True:
            result = solver.check()
            if result==z.unsat:
                break
            if result==z.unknown or len(rows)>=budget:
                raise Held("incomplete history expansion")
            model = solver.model()
            row = tuple(z.is_true(model.eval(x,model_completion=True)) for x in past.values())
            rows.append(row)
            solver.add(z.Or(*(x!=model.eval(x,model_completion=True) for x in terms)))
        if not rows:
            raise Held("record incompatible with material history")
        worlds = []
        for row in sorted(rows):
            f = copy(self)
            occurred = frozenset(k for k,v in zip(past,row) if v)
            balance = Counter(self.initial)
            for k in occurred:
                balance.subtract(self.rules[k].uses)
                balance.update(self.rules[k].yields)
            f.prefix = Prefix(record,occurred,tuple(sorted(balance.items())))
            body = [asdict(record),sorted(occurred)]
            f.scope = (*self.scope[:3],sha256(dumps(body,sort_keys=True).encode()).hexdigest())
            f.committed = self.obligations | occurred
            f.solver = z.Solver()
            f.solver.set(timeout=10000)
            f.solver.add(*self.solver.assertions(), *(x==v for x,v in zip(past.values(),row)))
            worlds.append(f)
        return tuple(worlds)

    def _enumerate_routes(self, demand, *, withdrawn=(), forbidden=(), budget=128):
        x = self.choices
        demanded = frozenset(demand)
        withdrawn = frozenset(withdrawn)
        forbidden = frozenset(forbidden)
        if not demanded or budget < 1 or not (forbidden | demanded) <= x.keys():
            raise ValueError("empty or unbound inquiry")
        denied = forbidden | {k for k, a in self.rules.items()
                              if k not in self.committed and withdrawn.intersection(a.veto)}
        if forbidden & self.committed:
            raise ValueError("cannot withdraw committed history")
        self.solver.push()
        out = []
        try:
            self.solver.add(*(x[k] for k in demanded), *(z.Not(x[k]) for k in denied))
            for uncertain in (False, True):
                blocked = set() if uncertain else self.unknown
                while self._sat(*(z.Not(x[k]) for k in blocked)):
                    if len(out) >= budget:
                        return out, False
                    model = self.solver.model()
                    keep = {k for k in x if z.is_true(model.eval(x[k], model_completion=True))}
                    for k in sorted(keep - demanded - self.committed):
                        omit = (x.keys() - keep) | {k}
                        if self._sat(*(z.Not(x[j]) for j in omit)):
                            keep = keep - {k}
                    rules = [self.rules[k] for k in sorted(keep)]
                    burden = Counter()
                    for a in rules:
                        burden.update(a.burdens)
                    veto = frozenset(v for a in rules if a.key not in self.committed for v in a.veto)
                    out.append(Route(frozenset(keep), dict(burden), veto,
                                     frozenset(keep & self.unknown), tuple(a.source for a in rules)))
                    self.solver.add(z.Or(*(z.Not(x[k]) for k in keep)))
        finally:
            self.solver.pop()
        return out, True

    def options(self, demand, *, withdrawn=(), forbidden=(), budget=128, cut_budget=2048):
        """All minimal enabling histories, including alternative providers.
        No later action can pay for earlier access. Prior commitments persist.
        """
        routes, complete = self._enumerate_routes(
            demand, withdrawn=withdrawn, forbidden=forbidden, budget=budget
        )
        return self._result(routes, complete, cut_budget)

    def veto_cuts(
        self,
        demand,
        *,
        withdrawn=(),
        forbidden=(),
        route_budget=128,
        cut_budget=2048,
        cursor: VetoCutCursor | None = None,
        method: str = "BERGE_LEXICOGRAPHIC_WITH_Z3_MAXSAT",
    ) -> VetoCutReport:
        """Expose route completeness independently from cut completeness and uncertainty."""
        routes, complete = self._enumerate_routes(
            demand, withdrawn=withdrawn, forbidden=forbidden, budget=route_budget
        )
        ordered = tuple(sorted(routes, key=lambda r: (bool(r.unresolved),
                                                      tuple(sorted(r.activities)))))
        known = any(not r.unresolved for r in ordered)
        unresolved = any(bool(r.unresolved) for r in ordered)
        state = ("FEASIBLE" if known else "UNSEARCHED" if not complete else
                 "CONTINGENT" if ordered else "BLOCKED_IN_MODEL")
        return solve_veto_cuts(
            [r.vetoes for r in ordered],
            scope=self.scope,
            route_state=state,
            route_complete=complete,
            has_guaranteed_routes=known,
            has_unresolved_routes=unresolved,
            routes=ordered,
            cut_budget=cut_budget,
            cursor=cursor,
            method=method,
        )

    def _result(self, routes, complete, cut_budget):
        known = any(not r.unresolved for r in routes)
        state = ("FEASIBLE" if known else "UNSEARCHED" if not complete else
                 "CONTINGENT" if routes else "BLOCKED_IN_MODEL")
        cuts = minimal_hits([r.vetoes for r in routes], cut_budget) if complete and known else None
        ordered = tuple(sorted(routes, key=lambda r: (bool(r.unresolved),
                                                       tuple(sorted(r.activities)))))
        return Options(state, ordered, complete, cuts, self.scope)

    def capacity(self, demands, *, withdrawn=()):
        """Simultaneous reach of position-specific demands, ignoring prevalence."""
        if not demands or any(not paths or any(not path for path in paths)
                              for paths in demands.values()):
            raise ValueError("nonempty role alternatives required")
        reached = {name:z.Or(*(z.And(*(self.choices[k] for k in path)) for path in paths))
                   for name,paths in demands.items()}
        revoked = {k for k,a in self.rules.items()
                   if k not in self.committed and set(withdrawn).intersection(a.veto)}
        def maximum(blocked):
            restrictions = [z.Not(self.choices[k]) for k in blocked]
            if not self._sat(*restrictions):
                return None
            low,high = 0,len(reached)
            while low<high:
                n = (low+high+1)//2
                if self._sat(*restrictions,z.AtLeast(*reached.values(),n)):
                    low = n
                else:
                    high = n-1
            return low
        conservative = maximum(revoked | self.unknown)
        optimistic = maximum(revoked) if self.unknown else conservative
        return conservative,optimistic

# ===========================================================================
# Order 11 (R22) T56 — Independently Admitted Structural Veto Evaluation
# ===========================================================================
from collections.abc import Sequence as _F56Sequence

_FORBIDDEN_SELF_VETO_TOKENS = ("self", "test only", "unadmitted", "caller authored", "synthetic authority")


def _f56_norm_token(v, label: str) -> str:
    if type(v) is not str or not v.strip() or v != v.strip():
        raise ValueError(f"{label} must be non-empty trimmed str")
    return v


def _f56_is_hex64(v) -> bool:
    return type(v) is str and len(v) == 64 and all(c in "0123456789abcdef" for c in v)


@dataclass(frozen=True)
class AdmittedProposalVetoCheck:
    proposal_id: str
    veto_authority_id: str
    veto_authority_digest: str
    proposal_atoms: tuple[str, ...]
    violated_hyperedges: tuple[tuple[str, ...], ...]
    minimal_veto_cuts: tuple[tuple[str, ...], ...]
    contradicted: bool
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        pid = _f56_norm_token(self.proposal_id, "proposal_id")
        aid = _f56_norm_token(self.veto_authority_id, "veto_authority_id")
        norm_aid = aid.casefold().replace("-", " ").replace("_", " ")
        if any(tok in norm_aid for tok in _FORBIDDEN_SELF_VETO_TOKENS):
            raise ValueError(f"unadmitted or self-issued veto authority forbidden: {aid!r}")
        if not _f56_is_hex64(self.veto_authority_digest):
            raise ValueError("veto_authority_digest must be lowercase hex64")
        if type(self.contradicted) is not bool:
            raise ValueError("contradicted must be strict bool")
        if isinstance(self.proposal_atoms, (str, bytes)) or not isinstance(self.proposal_atoms, _F56Sequence):
            raise ValueError("proposal_atoms must be sequence of tokens")
        if isinstance(self.violated_hyperedges, (str, bytes)) or not isinstance(self.violated_hyperedges, _F56Sequence):
            raise ValueError("violated_hyperedges must be sequence of hyperedges")
        if isinstance(self.minimal_veto_cuts, (str, bytes)) or not isinstance(self.minimal_veto_cuts, _F56Sequence):
            raise ValueError("minimal_veto_cuts must be sequence of cuts")
        atoms = tuple(sorted({_f56_norm_token(a, "proposal_atom") for a in self.proposal_atoms}))
        if len(atoms) != len(self.proposal_atoms) or tuple(self.proposal_atoms) != atoms:
            raise ValueError("proposal_atoms must be canonical sorted unique tuple")
        for seq_lbl, seq_val in (("violated_hyperedges", self.violated_hyperedges), ("minimal_veto_cuts", self.minimal_veto_cuts)):
            for sub in seq_val:
                if isinstance(sub, (str, bytes)) or not isinstance(sub, _F56Sequence):
                    raise ValueError(f"{seq_lbl} elements must be sequences of tokens")
        viol = tuple(tuple(_f56_norm_token(x, "edge_atom") for x in e) for e in self.violated_hyperedges)
        cuts = tuple(tuple(_f56_norm_token(x, "cut_atom") for x in c) for c in self.minimal_veto_cuts)
        if self.contradicted != (len(viol) > 0):
            raise ValueError("contradicted flag disagrees with violated_hyperedges")
        for edge in viol:
            if not edge or not (set(edge) <= set(atoms)):
                raise ValueError("violated_hyperedge is not a subset of proposal_atoms")
        pay = {
            "schema": "MASTRA_FIELD_T56_ADMITTED_PROPOSAL_VETO@1.0.0",
            "proposal_id": pid,
            "veto_authority_id": aid,
            "veto_authority_digest": self.veto_authority_digest,
            "proposal_atoms": list(atoms),
            "violated_hyperedges": [list(e) for e in viol],
            "minimal_veto_cuts": [list(c) for c in cuts],
            "contradicted": self.contradicted,
        }
        ej = dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False)
        eh = sha256(ej.encode("utf-8")).hexdigest()
        if type(self.payload_json) is not str or self.payload_json != ej:
            raise ValueError("AdmittedProposalVetoCheck payload_json mismatch")
        if type(self.content_hash) is not str or self.content_hash != eh:
            raise ValueError("AdmittedProposalVetoCheck content_hash mismatch")


def evaluate_admitted_veto_on_proposal(
    *,
    proposal_id: str,
    proposal_atoms: _F56Sequence[str],
    veto_hyperedges: _F56Sequence[_F56Sequence[str]],
    veto_authority_id: str,
    veto_authority_digest: str,
    is_independently_admitted: bool = True,
    cut_budget: int = 128,
) -> AdmittedProposalVetoCheck:
    """Evaluate an independently admitted structural veto hypergraph against a caller proposal."""
    if type(is_independently_admitted) is not bool:
        raise ValueError("is_independently_admitted must be strict bool")
    if not is_independently_admitted:
        raise ValueError("veto specification must be independently admitted")
    if type(cut_budget) is not int or cut_budget < 1:
        raise ValueError("cut_budget must be strict int >= 1")
    pid = _f56_norm_token(proposal_id, "proposal_id")
    aid = _f56_norm_token(veto_authority_id, "veto_authority_id")
    if not _f56_is_hex64(veto_authority_digest):
        raise ValueError("veto_authority_digest must be lowercase hex64")
    if isinstance(proposal_atoms, (str, bytes)) or not isinstance(proposal_atoms, _F56Sequence):
        raise ValueError("proposal_atoms must be sequence of tokens")
    atoms = tuple(sorted({_f56_norm_token(a, "proposal_atom") for a in proposal_atoms}))
    if not atoms:
        raise ValueError("proposal_atoms must be non-empty")
    if isinstance(veto_hyperedges, (str, bytes)) or not isinstance(veto_hyperedges, _F56Sequence) or not veto_hyperedges:
        raise ValueError("veto_hyperedges must be non-empty sequence of hyperedges")
    cleaned_edges: list[tuple[str, ...]] = []
    for raw_e in veto_hyperedges:
        if isinstance(raw_e, (str, bytes)) or not isinstance(raw_e, _F56Sequence):
            raise ValueError("each veto hyperedge must be a sequence of tokens")
        e_toks = tuple(sorted({_f56_norm_token(x, "hyperedge_atom") for x in raw_e}))
        if not e_toks:
            raise ValueError("empty veto hyperedge forbidden")
        cleaned_edges.append(e_toks)

    cut_rep = solve_veto_cuts(
        cleaned_edges,
        scope=("T56_PROPOSAL_VETO", aid, len(cleaned_edges), veto_authority_digest),
        cut_budget=cut_budget,
    )
    atom_set = set(atoms)
    violated = tuple(sorted({e for e in cleaned_edges if set(e) <= atom_set}))
    minimal_cuts = tuple(tuple(sorted(c)) for c in cut_rep.cuts)
    contradicted = len(violated) > 0
    pay = {
        "schema": "MASTRA_FIELD_T56_ADMITTED_PROPOSAL_VETO@1.0.0",
        "proposal_id": pid,
        "veto_authority_id": aid,
        "veto_authority_digest": veto_authority_digest,
        "proposal_atoms": list(atoms),
        "violated_hyperedges": [list(e) for e in violated],
        "minimal_veto_cuts": [list(c) for c in minimal_cuts],
        "contradicted": contradicted,
    }
    ej = dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False)
    eh = sha256(ej.encode("utf-8")).hexdigest()
    return AdmittedProposalVetoCheck(
        proposal_id=pid,
        veto_authority_id=aid,
        veto_authority_digest=veto_authority_digest,
        proposal_atoms=atoms,
        violated_hyperedges=violated,
        minimal_veto_cuts=minimal_cuts,
        contradicted=contradicted,
        payload_json=ej,
        content_hash=eh,
    )
