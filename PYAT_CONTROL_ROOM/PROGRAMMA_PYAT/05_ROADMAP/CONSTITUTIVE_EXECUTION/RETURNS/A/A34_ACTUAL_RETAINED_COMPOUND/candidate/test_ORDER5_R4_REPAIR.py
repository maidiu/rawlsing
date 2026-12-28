"""R4 author checks. The frozen reviewer suites are exercised separately."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from dataclasses import replace
import json
from threading import Barrier

import pytest
import test_REVIEWER_B_C3_ROUND2B_ORDER5 as b
from rawlsing_next.pre553_empirical_objects import semantic_hash

n, w, h, r, world = b.n, b.w, b.h, b.r, b.world
check = b.check


def save(t, store, d, offer=None, label="v1", refs=(r.WORLD, r.RELEASE)):
    return store.persist_evaluation(
        version_label=label, bundle=d, wire_store=t.store, g0b_registry=t.g,
        recipient_id=r.USER, data_refs_to_recheck=refs, public_offer=offer,
    )


@pytest.mark.parametrize("change", ["population", "cut"])
def test_divergent_offer_rejected_before_publication(world, change):
    _, _, d = b.case(world)
    store = n.VersionedPYATDecisionStore(world.tmp.joinpath("decisions"))
    original = r.public(world)
    off = deepcopy(original)
    if change == "population":
        off["scope"]["population_ref"] = h("different-population")
    else:
        off["cut"]["known_at"] += 1
    w.validate_offer(off, store=world.store)
    with pytest.raises(r.HELD, match="OFFER_REQUEST_SCOPE_OR_CUT_MISMATCH"):
        save(world, store, d, off)
    check(not any(any(p.iterdir()) for p in (store.cas_dir, store.decisions_dir, store.issuances_dir)),
          "mismatch wrote a record or reserved a version")
    env = save(world, store, d, original)
    check(store.read_decision(d.decision_ref)["envelope"] == env, "matching scope failed")
    check(save(world, store, d, original) == env, "identical publication must be idempotent")
    scope = w.compute_record_ref("Scope", original["scope"])
    inv = store.invalidate_dependency_and_descendants(scope)
    check(env["offer_ref"] in inv["transitive_invalidated_refs"], "missing Offer scope edge")
    with pytest.raises(r.HELD):
        store.read_decision(d.decision_ref)


@pytest.mark.parametrize("field", ["counts", "joint", "native_id", "foreign", "extra_event", "marginal"])
def test_rehashed_f6_cannot_override_source_constraints(world, field):
    source = r.generated_composition()
    comp = source["composition"]
    left = comp["left_source"]
    if field == "counts":
        left["event_raw_n"] = left["eligible_raw_n"] + 1
    elif field == "joint":
        comp["identification_bounds"]["covered_stratum_A_AND_B"] = {
            k: {"numerator": 1, "denominator": 1} for k in ("lower", "upper")
        }
    elif field == "native_id":
        third = dict(left, source_id="aux")
        left["source_id"] = comp["right_source"]["source_id"]
        comp["sources"] = [third]
    elif field == "marginal":
        left["raw_marginal"] = {"numerator": 1, "denominator": 2}
    else:
        extra = dict(left, source_id="aux")
        if field == "foreign":
            extra["territory_iso3"] = "LBN"
        else:
            extra["event_raw_n"] = -1
        comp["source_contributions"] = [extra]
    comp["composition_hash"] = semantic_hash({k: v for k, v in comp.items() if k != "composition_hash"})
    with pytest.raises(r.HELD) as exc:
        r.serve(world, f6_bundle=source)
    check("HASH_OR_SCHEMA" not in str(exc.value), "checksum alone caught the drift")


def test_valid_supplementary_contributor_revokes_cached_parent(world):
    source = r.generated_composition()
    comp = source["composition"]
    comp["source_contributions"] = [r.generated_composition("third", 5)["composition"]["left_source"]]
    comp["composition_hash"] = semantic_hash({k: v for k, v in comp.items() if k != "composition_hash"})
    a, e = r.serve(world, f6_bundle=source), r.empirical(world)
    check(r.join(world, a, e).selected_option_id == r.CREDIT, "valid contributor lost")
    world.svc.withdraw_source("third")
    with pytest.raises(r.HELD):
        r.join(world, a, e)


def test_reconciled_record_must_be_issued_in_serving_context(world):
    a = r.serve(world)
    other_store = w.TypedWireStore()
    e = r.empirical(world, wire_store=other_store)
    check(world.store.put("N10E", e.n10e_record) == e.n10e_ref, "record body changed")
    with pytest.raises(r.HELD, match="NOT_ISSUED"):
        r.join(world, a, e)
    issued = r.empirical(world)
    check(e.n10e_ref == issued.n10e_ref, "issuance changed record identity")
    check(r.join(world, a, issued).selected_option_id == r.CREDIT, "valid issuer blocked")


@pytest.mark.parametrize("what", ["alias", "both_copies", "missing_receipt", "wrong_request"])
def test_immutable_issuance(world, what):
    _, _, d = b.case(world)
    store = n.VersionedPYATDecisionStore(world.tmp.joinpath("decisions"))
    if what == "wrong_request":
        changed = replace(d, request_record=dict(d.request_record, subject_ref=h("other")))
        with pytest.raises(r.INVALID, match="REQUEST_PARENT_DRIFT"):
            save(world, store, changed)
        check(not any(store.decisions_dir.iterdir()), "conflicting request published")
        return
    env = save(world, store, d, r.public(world))
    if what == "alias":
        with pytest.raises(r.INVALID, match="REBIND"):
            save(world, store, d, label="v2")
        check(env == store.read_decision(d.decision_ref)["envelope"], "alias rewrote original")
        return
    if what == "both_copies":
        raw = w.canonical_wire_bytes(dict(env, offer_ref=None))
        for p in store.decisions_dir.glob("*.json"):
            p.write_bytes(raw)
    else:
        store.issuances_dir.joinpath(d.decision_ref + ".json").unlink()
    with pytest.raises(b.BLOCK):
        store.read_decision(d.decision_ref, prefer_warm_cache=False)


def test_concurrent_writers_preserve_every_invalidation(world):
    d, st = r.persist(world)
    peers = [n.VersionedPYATDecisionStore(st.store_dir) for _ in range(5)]
    targets = [d.request_record["query_ref"]] + [h("other" + str(i)) for i in range(4)]
    barrier = Barrier(len(peers))
    def invalidate(i):
        barrier.wait(timeout=20)
        peers[i].invalidate_dependency_and_descendants(targets[i])
    with ThreadPoolExecutor(len(peers)) as pool:
        list(pool.map(invalidate, range(len(peers))))
    invalid = set(json.loads(st.store_dir.joinpath("invalidated_refs.json").read_bytes()))
    check(set(targets + [d.decision_ref]) <= invalid, "lost invalidation")
    with pytest.raises(r.HELD):
        st.read_decision(d.decision_ref)


@pytest.mark.parametrize("action", ["revoke_leaf", "remove_body", "corrupt_body"])
def test_public_provenance_remains_resolvable(world, action):
    _, _, d = b.case(world)
    st = n.VersionedPYATDecisionStore(world.tmp.joinpath("decisions"))
    off = deepcopy(r.public(world))
    leaf = world.store.put("Scope", dict(off["scope"], population_ref=h("leaf")))
    middle = world.store.put("Scope", dict(off["scope"], population_ref=leaf))
    off["evidence"][0]["source_ref"] = middle
    env = save(world, st, d, off)
    check(st.read_decision(d.decision_ref)["envelope"] == env, "positive replay")
    path = st.cas_dir.joinpath("Scope__" + leaf + ".json")
    if action == "revoke_leaf":
        result = st.invalidate_dependency_and_descendants(leaf)
        check(env["offer_ref"] in result["transitive_invalidated_refs"], "leaf did not reach Offer")
    elif action == "remove_body":
        path.unlink()
    else:
        path.write_bytes(w.canonical_wire_bytes(off["scope"]))
    for warm in (True, False):
        with pytest.raises(b.BLOCK):
            st.read_decision(d.decision_ref, prefer_warm_cache=warm)


@pytest.mark.parametrize("change", ["population", "replay_ref"])
def test_evidence_inside_matched_offer_cannot_change_population(world, change):
    args = r.boundary(world)
    ev = args["offer"]["evidence"][0]
    if change == "population":
        ev["scope"] = dict(ev["scope"], population_ref=h("different"))
    else:
        ev["replay_scope_ref"] = h("unrelated-scope")
    check(args["offer"]["scope"] == args["request"]["scope"], "outer scopes must agree")
    result = w.evaluate_seam_boundary_request(operation="READ", **args)
    check(result["disposition"] == "DENIED" and result["effect_count"] == 0, "evidence mismatch served")
    _, _, d = b.case(world)
    st = n.VersionedPYATDecisionStore(world.tmp.joinpath("decisions"))
    with pytest.raises(r.HELD, match="OFFER_REQUEST_SCOPE_OR_CUT_MISMATCH"):
        save(world, st, d, args["offer"])


def test_stale_authority_cannot_restore_revoked_read(world):
    d, st = r.persist(world)
    stale = st.load_g0b_registry()
    world.g.revoke_data_ref(r.RELEASE)
    st.save_g0b_registry(world.g)
    with pytest.raises(r.DENIED):
        st.save_g0b_registry(stale)
    for warm in (True, False):
        with pytest.raises(r.DENIED):
            st.read_decision(d.decision_ref, g0b_registry=stale, prefer_warm_cache=warm)
