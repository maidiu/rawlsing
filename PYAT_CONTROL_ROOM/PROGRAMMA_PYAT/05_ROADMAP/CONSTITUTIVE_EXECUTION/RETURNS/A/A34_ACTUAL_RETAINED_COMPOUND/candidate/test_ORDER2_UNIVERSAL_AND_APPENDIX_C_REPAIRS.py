"""Order 2 Verification Court: Appendix C Reproducible Probes & Universal Scientific Architecture Repairs."""
from __future__ import annotations

from itertools import combinations
from math import comb
import random
from types import SimpleNamespace

import pytest

from B125_SEMANTIC_ORIGINATION import originate
from B126_SEMANTIC_CONTINUATION import adjudicate, step
from B131_HIGHER_ORDER_DISCOVERY import plan
from C174_MATERIAL_SITUATED_RECIPIENT import Case, Course, Route
from C189_MATERIAL_CONDITIONED_WORLD_PREVIEW import _signals
from UNIVERSAL_ALIGNMENT import (
    AttributeTranslation,
    ContextTranslation,
    Crosswalk,
    EntityTranslation,
    TemporalTranslation,
    align_fabric,
    align_fabric_qualified,
)
from UNIVERSAL_CONCEPT_FORMATION import induce_concepts, trace_concept
from UNIVERSAL_EVIDENCE_INTERFACE import (
    Bundle,
    CanonicalValue,
    Entity,
    EvidenceFabric,
    Source,
    canonical,
    observe,
)
from UNIVERSAL_STRUCTURAL_EXPLANATION import (
    ActionScenario,
    Equation,
    StructuralAccount,
    StructuralEvidenceBinding,
    begin_aligned_evidence_prediction,
    structural_value,
)


def test_appendix_c_b131_orders_3_to_8_and_cursor_resumption():
    rng = random.Random(161216)
    for n in range(3, 9):
        axes = tuple("ABCDEFGH"[:n])
        dom = {a: (0, 1) for a in axes}
        if n > 5:
            panels = tuple(combinations(axes, n - 1))
            for faces, cap, expected in [
                (panels, 256, "nominated"),
                (panels[:-1], 256, "missing_face"),
                (panels + (axes,), 256, "observed"),
                (panels, 1, "held_face_cap"),
            ]:
                ans, coverage = plan(axes, faces, dom, {}, max_order=n, budget=256, face_cap=cap)
                assert coverage[-1][expected] == 1
                if expected == "nominated":
                    assert len(ans) == 1 and ans[0][0] == axes
        # Cursor conservation across split budget
        sets = [s for j in range(2, n) for s in combinations(axes, j)]
        sample_panels = tuple(rng.sample(sets, min(10, len(sets))))
        full_nom, full_cov = plan(axes, sample_panels, dom, {}, max_order=n, budget=64, face_cap=64)
        part1_nom, part1_cov = plan(axes, sample_panels, dom, {}, max_order=n, budget=5, face_cap=64)
        offsets = {row["order"]: row["offset"] for row in part1_cov}
        part2_nom, part2_cov = plan(axes, sample_panels, dom, offsets, max_order=n, budget=59, face_cap=64)
        assert set(part1_nom + part2_nom) == set(full_nom)
        assert sum(r["attempted"] for r in part1_cov) + sum(r["attempted"] for r in part2_cov) == sum(
            r["attempted"] for r in full_cov
        )


def test_appendix_c_b125_b126_safe_defaults_and_qualified_larger_limits(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire
    from mastra.test_cycle import study

    e = acquire(
        tmp_path,
        edition_suffix="-order2-b125",
    )
    s = study(e)
    s.learn("XWYZ")
    with pytest.raises(ValueError, match="bounded nominal discovery required"):
        originate(s, budget=2, max_targets=4)
    with pytest.raises(ValueError, match="bounded nominal discovery required"):
        originate(s, budget=2, max_context=3)
    out = originate(s, budget=2, max_targets=4, max_context=3, allow_qualified_higher_limits=True)
    assert out["attempted"] == 2
    with pytest.raises(ValueError, match="bounded adjudication required"):
        adjudicate(s, [{"claims": [{"event": {"axes": ["X"], "cells": [[0]]}, "given": {"axes": [], "cells": [[]]}, "lo": "0", "hi": "1", "min_n": 1}]}], max_focus=17)
    rec = step(
        s,
        lambda raw: '{"rivals": [], "reason": "none"}',
        scan_budget=2,
        bridge_budget=0,
        higher_budget=0,
        max_targets=4,
        max_context=3,
        max_focus=18,
        allow_qualified_higher_limits=True,
    )
    assert rec["origin"]["attempted"] == 2


def test_appendix_c_u03_contemporaneous_vs_ever_and_denial_conflict():
    e = Entity("site", "1")
    src = Source("record", "R1", "generated", "v1", "test")

    def mk_fabric(*rows):
        return EvidenceFabric.empty().admit(Bundle("test", src, rows))

    a = observe("use", e, "mill", src, "use1840", at="1840")
    b = observe("role", e, "school", src, "role2024", at="2024")
    f = mk_fabric(a, b)
    lengths = [
        max([len(x.intent) for x in induce_concepts(f, "site", at=t).concepts], default=0)
        for t in (None, "1840", "2024")
    ]
    assert lengths == [1, 1, 1]
    ever_lattice = induce_concepts(f, "site", scope="ever")
    assert max(len(x.intent) for x in ever_lattice.concepts) == 2

    origin = next(c for c in induce_concepts(mk_fabric(a), "site", at="1840").concepts if c.intent)
    neg = observe("use", e, "mill", src, "different", at="1840", status="DENIED")
    traced = trace_concept(origin, mk_fabric(a, neg), "site", at="1840")
    assert traced.status == "CONFLICTED"


def test_appendix_c_u05_unmapped_temporal_and_context_holds_and_u04_bridge():
    e = Entity("site", "1")
    src = Source("record", "R1", "generated", "v1", "test")
    xw = Crosswalk(
        "c",
        (EntityTranslation("site", "1", Entity("node", "X")),),
        (AttributeTranslation("use", "mill", "purpose", "industrial"),),
        (TemporalTranslation("1840", "T0"),),
        (ContextTranslation("season", "dry", "phase", "dry"),),
    )
    outcomes = []
    for t, ctx in [
        ("1840", {"season": "dry"}),
        ("T0", {"phase": "dry"}),
        ("1840", {"phase": "dry"}),
        ("T0", {"season": "dry"}),
    ]:
        f = EvidenceFabric.empty().admit(
            Bundle("test", src, (observe("use", e, "mill", src, f"loc-{t}", at=t, context=ctx),))
        )
        z = align_fabric(f, xw)
        outcomes.append((z.accepted, [h.reasons for h in z.held]))

    assert outcomes[0] == (1, [])
    assert outcomes[1] == (0, [("CONTEXT_UNMAPPED", "TEMPORAL_UNMAPPED")])
    assert outcomes[2] == (0, [("CONTEXT_UNMAPPED",)])
    assert outcomes[3] == (0, [("TEMPORAL_UNMAPPED",)])

    xw_id = Crosswalk(
        "c-id",
        xw.entity_map,
        xw.attribute_map,
        xw.temporal_map,
        xw.context_map,
        identity_temporal=("T0",),
        identity_context_keys=("phase",),
    )
    f2 = EvidenceFabric.empty().admit(
        Bundle("test", src, (observe("use", e, "mill", src, "loc-id", at="T0", context={"phase": "dry"}),))
    )
    assert align_fabric(f2, xw_id).accepted == 1

    # Verify U04 -> U05 align_fabric_qualified bridge
    f_ok = EvidenceFabric.empty().admit(
        Bundle("test", src, (observe("use", e, "mill", src, "loc-ok", at="1840", context={"season": "dry"}),))
    )
    q_res = align_fabric_qualified(f_ok, (xw,))
    assert q_res.accepted == 1 and len(q_res.lineage) == 1
    acc = StructuralAccount(
        "demo",
        (("X", ("industrial", "other")), ("Y", ("yes", "no"))),
        (Equation("Y", ("X",), (((structural_value("industrial"),), structural_value("yes")), ((structural_value("other"),), structural_value("no")))),),
    )
    inv = begin_aligned_evidence_prediction(
        acc,
        f_ok,
        (xw,),
        (StructuralEvidenceBinding("X", Entity("node", "X"), "purpose", "T0", (("phase", canonical("dry")),)),),
        (("obs", {}, ("Y",)),),
        kind="STRUCTURAL",
    )
    assert inv.state == "SEARCH"


def test_appendix_c_c189_material_signal_distinctions_and_typed_json_roundtrip():
    def signal(t, b, stock, contract, cuts):
        r = Route(("labor",), ((b, "time", t),), (), (), (), ())
        co = Course(("labor",), "FEASIBLE", True, (r,), cuts, True)
        case = Case(SimpleNamespace(stock=stock, relations=(contract,)), "KNOWN", (co,), (), (), False, (), (), True)
        return _signals(case, co)

    base = [1, "a", 4, "tenant", None]
    base_sig = signal(*base)
    for j, value in enumerate([6, "b", 0, "owner", ()]):
        xs = base.copy()
        xs[j] = value
        assert signal(*xs) != base_sig, f"variation index {j} ({value!r}) collapsed onto base signal"

    # Typed value roundtrip across 1, "1", True, None, quoted literal, list, and object
    typed_values = [1, "1", True, None, '"1"', [1, "1", True, None], {"a": 1, "b": "1", "c": True, "d": None}]
    encoded = [CanonicalValue(canonical(v)) for v in typed_values]
    assert len({cv.text for cv in encoded}) == len(typed_values)
