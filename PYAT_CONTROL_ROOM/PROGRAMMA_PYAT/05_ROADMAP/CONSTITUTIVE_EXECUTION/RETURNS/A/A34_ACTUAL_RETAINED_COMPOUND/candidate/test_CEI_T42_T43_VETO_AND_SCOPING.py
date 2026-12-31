"""CEI T42 (Veto-Cut Contract) and T43 (Crosswalk & Trajectory Scoping) Court.

Verifies:
- T42: Independent route_complete vs cut_complete & uncertainty exposure;
  certified Z3 MaxSAT optimum cut; Berge-bitmask vs Z3 MUS/MARCO parity against
  an exhaustive brute-force hitting-set oracle; 11 disjoint pairs = 2,048 cuts
  and 12 disjoint pairs = 4,096 cuts in <5 ms median / <15 ms p99; 30 disjoint
  pairs = 2^30 exact count acknowledgment + deterministic VetoCutCursor
  pagination in <5 ms median / <15 ms p99; distinct terminal states for
  exhaustion, unresolved contingent edges, no solutions (proven empty cut), and
  immune protected routes.
- T43: Crosswalk valid_times, valid_window, and required_regime applicability
  holds in align_fabric, align_fabric_qualified, and translate_concept (with
  unchanged digests when omitted); pooled date-range (POOLED_INTERVAL) vs true
  point observation (POINT) separation and point-velocity refusal in
  UNIVERSAL_TRAJECTORY_STRUCTURE; denial propagation in UNIVERSAL_EVIDENCE_INTERFACE
  / UNIVERSAL_ALIGNMENT; bounded higher-order face nomination in
  B131_HIGHER_ORDER_DISCOVERY; zero forbidden domain vocabulary.
"""
from __future__ import annotations

import importlib.util
from itertools import combinations
from pathlib import Path
import statistics
from time import perf_counter

import pytest

import B131_HIGHER_ORDER_DISCOVERY as b131
from UNIVERSAL_ALIGNMENT import (
    AttributeTranslation,
    ContextTranslation,
    Crosswalk,
    EntityTranslation,
    TemporalTranslation,
    align_fabric,
    align_fabric_qualified,
    translate_concept,
)
from UNIVERSAL_CONCEPT_FORMATION import induce_concepts
from UNIVERSAL_EVIDENCE_INTERFACE import (
    Bundle,
    Entity,
    EvidenceFabric,
    Source,
    canonical,
    observe,
)
from UNIVERSAL_STRUCTURAL_EXPLANATION import Equation, StructuralAccount
from UNIVERSAL_TRAJECTORY_STRUCTURE import (
    TemporalGrain,
    abduce_trajectory,
    derive_point_velocity,
    trajectory_intervention_bounds,
)
from mastra.field import (
    Activity,
    Field,
    VetoCutCursor,
    compare_veto_cut_methods,
    solve_veto_cuts,
)


def _bruteforce_minimal_hitting_sets(edges: list[set[str]]) -> tuple[frozenset[str], ...]:
    """Independent exhaustive power-set oracle for tiny hypergraphs."""
    if not edges:
        return (frozenset(),)
    if any(len(e) == 0 for e in edges):
        return ()
    universe = sorted({v for e in edges for v in e})
    minimal: list[frozenset[str]] = []
    for r in range(len(universe) + 1):
        for comb in combinations(universe, r):
            cand = frozenset(comb)
            if all(bool(cand & e) for e in edges):
                if not any(prev <= cand for prev in minimal):
                    minimal.append(cand)
    minimal.sort(key=lambda c: (len(c), sorted(c)))
    return tuple(minimal)


def _disjoint_pair_field(num_pairs: int) -> Field:
    """Build a Field where `goal` requires `num_pairs` independent stages, each supplied by 2 vetoable providers."""
    stocks: dict[str, int] = {}
    rules: list[Activity] = []
    req_tokens: dict[str, int] = {}
    for i in range(num_pairs):
        s_tok = f"cap_{i}"
        out_tok = f"stage_{i}"
        stocks[s_tok] = 1
        stocks[out_tok] = 0
        req_tokens[out_tok] = 1
        rules.append(
            Activity(
                f"prov_{i}_a",
                0,
                (f"ctrl_{i:02d}_a", "actor"),
                "charter",
                uses={s_tok: 1},
                yields={out_tok: 1},
                veto=(f"ctrl_{i:02d}_a",),
            )
        )
        rules.append(
            Activity(
                f"prov_{i}_b",
                0,
                (f"ctrl_{i:02d}_b", "actor"),
                "charter",
                uses={s_tok: 1},
                yields={out_tok: 1},
                veto=(f"ctrl_{i:02d}_b",),
            )
        )
    rules.append(
        Activity(
            "goal",
            1,
            ("actor", "arena"),
            "charter",
            uses=req_tokens,
        )
    )
    return Field("bench-site", f"pairs-{num_pairs}", 2, stocks, rules)


def test_t42_exhaustive_tiny_oracle_and_maxsat_vs_mus_comparison():
    workloads = [
        [{"a", "b"}, {"b", "c"}, {"c", "d"}],
        [{"v1", "v2"}, {"v2", "v3", "v4"}, {"v1", "v4"}, {"v3", "v5"}],
        [{"p1", "p2"}, {"p3", "p4"}, {"p1", "p3", "p5"}],
        [{"solo"}],
    ]
    for edges in workloads:
        expected = _bruteforce_minimal_hitting_sets(edges)
        cmp_res = compare_veto_cut_methods(edges, cut_budget=256)
        assert cmp_res["cut_complete_parity"] is True
        assert cmp_res["certified_min_cardinality_parity"] is True
        assert cmp_res["cuts_equal_when_complete"] is True

        berge = cmp_res["berge_report"]
        mus = cmp_res["mus_report"]
        assert berge.cut_status == "EXHAUSTIVE_MINIMAL_CUTS"
        assert berge.cut_complete is True
        assert berge.cuts == expected
        assert mus.cuts == expected
        assert berge.certified_min_cardinality == len(expected[0])
        assert berge.certified_optimum_cut in expected
        assert len(berge.certified_optimum_cut) == len(expected[0])


def test_t42_11_and_12_disjoint_pairs_exact_counts_and_latency_budget():
    edges_11 = [{f"c{i:02d}_0", f"c{i:02d}_1"} for i in range(11)]
    edges_12 = [{f"c{i:02d}_0", f"c{i:02d}_1"} for i in range(12)]

    rep11 = solve_veto_cuts(edges_11, scope=("s", "e11", 1, "a" * 64), cut_budget=2048)
    assert rep11.cut_complete is True
    assert rep11.cut_status == "EXHAUSTIVE_MINIMAL_CUTS"
    assert len(rep11.cuts) == 2048
    assert rep11.exact_total_cuts == 2048
    assert rep11.certified_min_cardinality == 11
    assert rep11.next_cursor is None

    rep12 = solve_veto_cuts(edges_12, scope=("s", "e12", 1, "b" * 64), cut_budget=4096)
    assert rep12.cut_complete is True
    assert rep12.cut_status == "EXHAUSTIVE_MINIMAL_CUTS"
    assert len(rep12.cuts) == 4096
    assert rep12.exact_total_cuts == 4096
    assert rep12.certified_min_cardinality == 12
    assert rep12.next_cursor is None

    # Verify agreed bounded contract latency: median < 5 ms and p99 < 15 ms across 101 trials
    import gc
    gc.collect()
    gc_was = gc.isenabled()
    gc.disable()
    try:
        samples_ms = []
        for _ in range(101):
            t0 = perf_counter()
            r = solve_veto_cuts(edges_12, scope=("s", "e12", 1, "b" * 64), cut_budget=4096)
            elapsed_ms = (perf_counter() - t0) * 1000.0
            assert len(r.cuts) == 4096
            samples_ms.append(elapsed_ms)
    finally:
        if gc_was:
            gc.enable()
    ordered_ms = sorted(samples_ms)
    median_ms = statistics.median(ordered_ms)
    p99_ms = ordered_ms[min(len(ordered_ms) - 1, int(0.99 * len(ordered_ms)))]
    assert median_ms < 5.0, f"median {median_ms:.3f} ms exceeded 5 ms"
    assert p99_ms < 15.0, f"p99 {p99_ms:.3f} ms exceeded 15 ms"


def test_t42_30_pairs_2_pow_30_acknowledgment_cursor_continuation_and_terminal_states():
    edges_30 = [{f"p{i:02d}_0", f"p{i:02d}_1"} for i in range(30)]
    scope_30 = ("s", "e30", 1, "c" * 64)

    # Bounded contract timing on 30 pairs (2^30 = 1,073,741,824 total cuts)
    timings = []
    first_page = None
    for _ in range(25):
        t0 = perf_counter()
        first_page = solve_veto_cuts(edges_30, scope=scope_30, cut_budget=32)
        timings.append((perf_counter() - t0) * 1000.0)
    timings.sort()
    assert statistics.median(timings) < 5.0
    assert timings[min(len(timings) - 1, int(0.99 * len(timings)))] < 15.0

    assert first_page is not None
    assert first_page.route_complete is True
    assert first_page.cut_complete is False
    assert first_page.cut_status == "BOUNDED_CUT_ENUMERATION"
    assert first_page.exact_total_cuts == 2 ** 30
    assert first_page.lower_bound_total_cuts == 2 ** 30
    assert first_page.certified_min_cardinality == 30
    assert len(first_page.cuts) == 32
    assert first_page.next_cursor is not None

    # Round-trip cursor serialization and resume next 32 cuts without overlap or gap
    restored_cursor = VetoCutCursor.from_dict(first_page.next_cursor.as_dict())
    second_page = solve_veto_cuts(edges_30, scope=scope_30, cut_budget=32, cursor=restored_cursor)
    assert len(second_page.cuts) == 32
    assert set(first_page.cuts).isdisjoint(set(second_page.cuts))
    combined_64 = first_page.cuts + second_page.cuts
    single_64 = solve_veto_cuts(edges_30, scope=scope_30, cut_budget=64).cuts
    assert combined_64 == single_64

    # Wrong cursor scope must fail closed
    with pytest.raises(ValueError, match="cursor scope"):
        solve_veto_cuts(edges_30, scope=("other", "e30", 1, "d" * 64), cut_budget=16, cursor=restored_cursor)

    # Distinct terminal states on an actual Field instance:
    # 1. Incomplete route search vs cut search
    f3 = _disjoint_pair_field(3)  # 2^3 = 8 routes
    inc_routes = f3.veto_cuts(["goal"], route_budget=3, cut_budget=64)
    assert inc_routes.route_complete is False
    assert inc_routes.cut_complete is False
    assert inc_routes.cut_status == "HELD_INCOMPLETE_ROUTE_SEARCH"
    assert inc_routes.cuts is None

    # Route complete (8 routes), cut budget bounded (cut_budget=1 on single cut -> exhaustive; let's test multi-cut Field)
    # In f3, each route uses 3 providers (1 from each pair), so there are 8 routes and 2^3? Wait:
    # Cutting ALL 8 routes requires hitting at least one pair completely ({ctrl_i_a, ctrl_i_b}), so 3 minimal cuts of size 2!
    exh_f3 = f3.veto_cuts(["goal"], route_budget=16, cut_budget=2)
    assert exh_f3.route_complete is True
    assert exh_f3.cut_complete is False
    assert exh_f3.cut_status == "BOUNDED_CUT_ENUMERATION"
    assert len(exh_f3.cuts) == 2
    resumed_f3 = f3.veto_cuts(["goal"], route_budget=16, cut_budget=2, cursor=exh_f3.next_cursor)
    assert resumed_f3.cut_complete is True
    assert resumed_f3.cut_status == "EXHAUSTIVE_MINIMAL_CUTS"
    assert len(resumed_f3.cuts) == 1
    assert len(set(exh_f3.cuts) | set(resumed_f3.cuts)) == 3

    # 2. Immune protected route (legally protected activity with empty veto=())
    f_immune = Field(
        "ward",
        "ed-immune",
        1,
        {"s": 1},
        [Activity("protected_act", 0, ("public", "actor"), "statute", uses={"s": 1}, veto=())],
    )
    rep_immune = f_immune.veto_cuts(["protected_act"])
    assert rep_immune.route_complete is True
    assert rep_immune.cut_complete is True
    assert rep_immune.cut_status == "IMMUNE_PROTECTED_ROUTE_NO_CUT"
    assert rep_immune.cuts == ()
    assert rep_immune.certified_optimum_cut is None

    # 3. No solutions / already blocked in model -> proven empty cut (frozenset())
    f_blocked = Field(
        "ward",
        "ed-blocked",
        1,
        {"s": 1},
        [
            Activity("open_act", 0, ("public", "actor"), "statute", uses={"s": 1}),
            Activity("closed_act", 0, ("firm", "actor"), "roster", uses={"s": 1}, admitted=False),
        ],
    )
    rep_blocked = f_blocked.veto_cuts(["closed_act"])
    assert rep_blocked.route_state == "BLOCKED_IN_MODEL"
    assert rep_blocked.route_complete is True
    assert rep_blocked.cut_complete is True
    assert rep_blocked.cut_status == "PROVEN_EMPTY_CUT_NO_FEASIBLE_ROUTES"
    assert rep_blocked.cuts == (frozenset(),)
    assert rep_blocked.certified_optimum_cut == frozenset()
    assert rep_blocked.certified_min_cardinality == 0

    # 4. Unresolved contingent edges only -> held
    f_contingent = Field(
        "ward",
        "ed-contingent",
        1,
        {"s": 1},
        [Activity("maybe_act", 0, ("firm", "actor"), "roster", uses={"s": 1}, admitted=None, veto=("firm",))],
    )
    rep_cont = f_contingent.veto_cuts(["maybe_act"])
    assert rep_cont.route_state == "CONTINGENT"
    assert rep_cont.route_complete is True
    assert rep_cont.has_guaranteed_routes is False
    assert rep_cont.has_unresolved_routes is True
    assert rep_cont.cut_complete is False
    assert rep_cont.cut_status == "HELD_UNRESOLVED_CONTINGENT_EDGES"
    assert rep_cont.cuts is None


def test_t43_crosswalk_valid_time_regime_applicability_and_denial_propagation():
    src = Source("ledger-alpha", "v1", "mem://alpha", "sha256:alpha", "steward")
    e_s1 = Entity("unit", "U1")
    e_t1 = Entity("node", "N1")

    base_cw = Crosswalk(
        "legacy-digest-check",
        entity_map=(EntityTranslation("unit", "U1", e_t1),),
        attribute_map=(AttributeTranslation("tier", "1", "band", "high"),),
        temporal_map=(
            TemporalTranslation("1995", "1995", "EXACT"),
            TemporalTranslation("2005", "2005", "EXACT"),
        ),
        identity_context_keys=("regime",),
    )
    # Scoped crosswalks for pre-2000 regime_A vs post-2000 regime_B
    cw_pre = Crosswalk(
        "scoped-pre-2000",
        entity_map=(EntityTranslation("unit", "U1", e_t1),),
        attribute_map=(AttributeTranslation("tier", "1", "band", "high"),),
        temporal_map=(
            TemporalTranslation("1995", "1995", "EXACT"),
            TemporalTranslation("2005", "2005", "EXACT"),
        ),
        identity_context_keys=("regime",),
        valid_window=("1990", "1999"),
        required_regime=(("regime", "pre_reform"),),
    )
    cw_post = Crosswalk(
        "scoped-post-2000",
        entity_map=(EntityTranslation("unit", "U1", e_t1),),
        attribute_map=(AttributeTranslation("tier", "1", "band", "moderate"),),
        temporal_map=(
            TemporalTranslation("1995", "1995", "EXACT"),
            TemporalTranslation("2005", "2005", "EXACT"),
        ),
        identity_context_keys=("regime",),
        valid_window=("2000", "2010"),
        required_regime=(("regime", "post_reform"),),
    )
    assert base_cw.id != cw_pre.id and cw_pre.id != cw_post.id

    obs_valid_pre = observe("tier", e_s1, "1", src, "loc-1", context={"regime": "pre_reform"}, at="1995")
    obs_wrong_time = observe("tier", e_s1, "1", src, "loc-2", context={"regime": "pre_reform"}, at="2005")
    obs_wrong_regime = observe("tier", e_s1, "1", src, "loc-3", context={"regime": "foreign_regime"}, at="1995")
    obs_valid_post = observe("tier", e_s1, "1", src, "loc-4", context={"regime": "post_reform"}, at="2005")

    fab = EvidenceFabric.empty().admit(
        Bundle("raw-items", src, (obs_valid_pre, obs_wrong_time, obs_wrong_regime, obs_valid_post))
    )

    single = align_fabric(fab, cw_pre)
    assert single.accepted == 1
    held_by_loc = {h.observation.locator: h.reasons for h in single.held}
    assert "CROSSWALK_OUTSIDE_VALID_TIME" in held_by_loc["loc-2"]
    assert "CROSSWALK_OUTSIDE_REGIME_SCOPE" in held_by_loc["loc-3"]
    assert "CROSSWALK_OUTSIDE_VALID_TIME" in held_by_loc["loc-4"]
    assert "CROSSWALK_OUTSIDE_REGIME_SCOPE" in held_by_loc["loc-4"]

    # Qualified multi-route alignment disambiguates pre vs post cleanly and holds out-of-scope records
    qual = align_fabric_qualified(fab, (cw_pre, cw_post))
    assert qual.accepted == 2
    assert len(qual.held) == 2
    aligned_1995 = qual.fabric.query(subject=e_t1, at="1995")
    aligned_2005 = qual.fabric.query(subject=e_t1, at="2005")
    assert [o.value() for o in aligned_1995] == ["high"]
    assert [o.value() for o in aligned_2005] == ["moderate"]

    # Concept transport across validity / regime boundary + denial propagation
    f_pre_only = EvidenceFabric.empty().admit(Bundle("b-pre", src, (obs_valid_pre,)))
    origin_concept = induce_concepts(
        f_pre_only, "unit", at="1995", context={"regime": "pre_reform"}
    ).concepts[0]
    tr_ok = translate_concept(
        origin_concept, cw_pre, single.fabric, "node",
        at="1995", context={"regime": "pre_reform"},
    )
    assert tr_ok.status == "TRANSPORTED"

    tr_bad_time = translate_concept(
        origin_concept, cw_pre, single.fabric, "node",
        at="2005", context={"regime": "pre_reform"},
    )
    assert tr_bad_time.status == "HELD_OUTSIDE_VALID_TIME" and tr_bad_time.target is None

    tr_bad_reg = translate_concept(
        origin_concept, cw_pre, single.fabric, "node",
        at="1995", context={"regime": "post_reform"},
    )
    assert tr_bad_reg.status == "HELD_OUTSIDE_REGIME_SCOPE" and tr_bad_reg.target is None

    # Denial propagation into target evidence must block transport as CONFLICTED
    denied_obs = observe(
        "band", e_t1, "high", src, "loc-deny",
        context={"regime": "pre_reform"}, at="1995", status="DENIED",
    )
    conflicted_target = single.fabric.admit(Bundle("b-deny", src, (denied_obs,)))
    tr_conflicted = translate_concept(
        origin_concept, cw_pre, conflicted_target, "node",
        at="1995", context={"regime": "pre_reform"},
    )
    assert tr_conflicted.status == "CONFLICTED" and tr_conflicted.target is None


def test_t43_pooled_interval_vs_point_trajectory_and_b131_bounded_faces():
    acc = StructuralAccount(
        "grain-account",
        (("driver", ("lo", "hi")), ("shock", ("off", "on")), ("state", ("calm", "strained"))),
        (
            Equation(
                "state",
                ("driver", "shock"),
                (
                    (("lo", "off"), "calm"),
                    (("lo", "on"), "strained"),
                    (("hi", "off"), "strained"),
                    (("hi", "on"), "strained"),
                ),
            ),
        ),
        "structural account for grain tests",
    )
    pooled_t0 = TemporalGrain("window_1995_1998", kind="POOLED_INTERVAL", start="1995", end="1998")
    point_t1 = TemporalGrain("point_2000", kind="POINT", start="2000", end="2000")
    point_t0 = TemporalGrain("point_1996", kind="POINT", start="1996", end="1996")

    obs_pooled = {"window_1995_1998": {"state": "strained"}, "point_2000": {"state": "calm"}}
    # Pooled multi-year window is preserved when allow_pooled_intervals=True
    preserved = abduce_trajectory(
        acc,
        obs_pooled,
        ("window_1995_1998", "point_2000"),
        persistent=("driver",),
        time_grains=(pooled_t0, point_t1),
        allow_pooled_intervals=True,
    )
    assert preserved.status == "COMPATIBLE_TRAJECTORIES" and len(preserved.paths) == 1

    # Disallowing pooled intervals on point-only trajectory holds cleanly
    held_traj = abduce_trajectory(
        acc,
        obs_pooled,
        ("window_1995_1998", "point_2000"),
        persistent=("driver",),
        time_grains=(pooled_t0, point_t1),
        allow_pooled_intervals=False,
    )
    assert held_traj.status == "HELD_POOLED_INTERVAL_DISALLOWED_FOR_POINT_TRAJECTORY"
    assert held_traj.paths == ()

    # Point velocity across a pooled interval is refused (no inferred point velocity from pooled years!)
    vel_pooled = derive_point_velocity(
        acc,
        obs_pooled,
        ("window_1995_1998", "point_2000"),
        "state",
        time_grains=(pooled_t0, point_t1),
        persistent=("driver",),
    )
    assert vel_pooled.status == "HELD_POOLED_INTERVAL_NO_POINT_VELOCITY"
    assert vel_pooled.transitions == ()

    # True point-to-point observation derives exact point transitions
    obs_points = {"point_1996": {"state": "strained"}, "point_2000": {"state": "calm"}}
    vel_point = derive_point_velocity(
        acc,
        obs_points,
        ("point_1996", "point_2000"),
        "state",
        time_grains=(point_t0, point_t1),
        persistent=("driver",),
    )
    assert vel_point.status == "EXACT_POINT_TRANSITIONS"
    assert vel_point.compatible_paths == 1
    assert dict(vel_point.transitions) == {(canonical("strained"), canonical("calm")): 1}

    # B131 bounded higher-order discovery: budget exhaustion & face_cap never fabricate unobserved faces
    axes = ("A", "B", "C", "D")
    panels = (("A", "B"), ("B", "C"), ("A", "C"), ("A", "D"))  # (A,B,C) has all 3 proper 2-faces; others lack faces
    domains = {"A": (0, 1), "B": (0, 1), "C": (0, 1), "D": (0, 1, 2, 3, 4)}
    nom_b1, cov_b1 = b131.plan(axes, panels, domains, {}, budget=1, max_order=3, face_cap=8)
    assert len(nom_b1) == 1 and nom_b1[0][0] == ("A", "B", "C")
    assert cov_b1[0]["remaining"] == 3  # remaining combinations explicitly tracked as unsearched

    nom_rest, cov_rest = b131.plan(
        axes, panels, domains, {3: cov_b1[0]["offset"]}, budget=10, max_order=3, face_cap=8
    )
    assert nom_rest == ()  # missing proper 2-faces (B,D) and (C,D) are never fabricated!
    assert cov_rest[0]["missing_face"] == 3 and cov_rest[0]["remaining"] == 0

    # Domain-free vocabulary lock on UNIVERSAL_ALIGNMENT and UNIVERSAL_TRAJECTORY_STRUCTURE
    forbidden = (
        "survey", "respondent", "questionnaire", "barometer", "world values",
        "arab", "i03", "s04", "country", "wave",
    )
    for mod_name in ("UNIVERSAL_ALIGNMENT", "UNIVERSAL_TRAJECTORY_STRUCTURE"):
        src_text = Path(importlib.util.find_spec(mod_name).origin).read_text().lower()
        for tok in forbidden:
            assert tok not in src_text, f"{mod_name} leaked forbidden token {tok!r}"
