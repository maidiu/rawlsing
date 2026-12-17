"""Original-shaped generated country carrier -> R5/R13 publication -> operator/Study."""
from dataclasses import replace
from pathlib import Path
import dataclasses
import hashlib
import os

import pytest

from rawlsing_next.pre553_physical_decoder import PHYSICAL_METADATA_CONTRACT
from rawlsing_next.pre553_source_backed_c11_facade import (
    ExactPhysicalCellStream, build_validated_source_backed_c11_release_from_stream,
)
from rawlsing_next.pre553_carrier_execution import RuntimeObjectCatalog
from rawlsing_next.pre553_empirical_objects import semantic_hash, canonical_json, exact_ref
from rawlsing_next.pre553_issued_workload import (
    NativeWorkload, IssuedWorkloadRecord, OriginalWaveIdentity, canonical, operation_jobs,
)
from rawlsing_next.pre553_native_workload_binding import TestOnlyDecisionResolver
from rawlsing_next.pre553_route_b_production import I03ExecutionRequest
from rawlsing_next.pre553_country_numeric_carrier import build_country, prepare_country_release
from rawlsing_next.tests.test_pre553_source_backed_c11_facade import _fixture
from rawlsing_next.tests.test_pre553_empirical_query import (
    _ref, _query_authority, _branch_predicate, _query, _predicate, _response_leaf,
)
from rawlsing_next.tests.test_pre553_discovery_exact import (
    _atom, _d_auth, _discovery_authority, _grammar, _qt, _rule,
)
from PYAT_COUNTRY_ISSUED_PACKET import PACKET_SCHEMA, load_packet
from PYAT_R13_COUNTRY_ADAPTER import held_preparation_identity, investigate_prepared
from PYAT_PRODUCTION_OPERATOR import (
    OriginalProductRetentionSpec, RetainedProductRef,
    retain_original_empirical_product, reopen_retained_empirical_product,
    EstateOpenSpec, open_qualified_estate, recruit_scientific_machinery,
    ScientificRecruitmentSpec,
)
from NATIVE_RETAINED_MASTRA_ADAPTER import QualifiedAxis
from mastra.inquiry import Reading
from rawlsing_next.pre553_saved_durable_delivery import (
    SavedDeliveryError, read_country_s04_selected, read_country_s04_questions_selected,
    SelectedCountryQuestionSource,
)


def original_fixture(tmp_path):
    fx = _fixture("country-operator")
    inc = replace(fx["incidence"], file_metadata={
        "contract_schema": PHYSICAL_METADATA_CONTRACT,
        "raw_layout_declarations": {}, "normalized_geometry": {},
        "display_metadata": {}, "decoder_identity": {"fixture": "country-operator"},
    })
    chosen = (1, 3)
    original = fx["projection"]
    respondents = tuple(original.respondents[i - 1] for i in chosen)
    refs = {x.ref.object_id for x in respondents}
    projection = replace(
        original, respondents=respondents,
        row_bindings=tuple(x for x in original.row_bindings if x.row_ordinal in chosen),
        routing=tuple(x for x in original.routing
                      if x.scoped_respondent_ref["object_id"] in refs),
    )
    cells = tuple(c for c in inc.iter_cells() if c.row_ordinal in chosen)
    build_validated_source_backed_c11_release_from_stream(
        ExactPhysicalCellStream(inc.source_sha256, len(chosen), lambda: iter(cells)), projection
    )
    qa = _query_authority("country-operator")
    da = _d_auth("country-operator-discovery")
    base = _branch_predicate(fx, qa, members=respondents, tag="country-operator-all")
    atom = _predicate(fx, qa, _response_leaf(fx, qa, "X", "1"), tag="country-operator-x")
    query = _query(fx, qa, base, ("X", "Y"), tag="country-operator-joint")
    unary = _query(fx, qa, base, ("Y",), tag="country-operator-y")
    grammar = _grammar(
        operation="I03-OP-country-operator-discovery",
        atoms=[_atom("ALL", base, "BRANCH"), _atom("X1", atom, "RESPONSE")],
        templates=[_qt("Y", unary)],
        rules=[_rule("pair", "PAIR_RESPONSE_COTRAVEL", "SINGLE_ATOM",
                     atom_ids=("X1",), baseline_atom_id="ALL", query_template_id="Y",
                     validation={"kind": "DISTRIBUTION_DIFFERS_FROM_BASELINE"})],
    )
    discovery = _discovery_authority(fx, grammar, da)
    cat = RuntimeObjectCatalog((*fx["authorities"], qa, da), (base, atom), (query, unary), (discovery,))
    requests = tuple(I03ExecutionRequest(q.ref, base.ref) for q in (query, unary))
    ds = (discovery.ref,)
    jobs = operation_jobs(requests, ds)
    root = semantic_hash({"fixture": "country-operator"})
    frontier = semantic_hash({"jobs": jobs, "root": root})
    decision = _ref("TEST_ONLY_DECISION", "country-operator")
    host, purpose = "test-country", "TEST_ONLY_COUNTRY_OPERATOR"
    descriptor = dict(
        source_edition=inc.source_sha256, native_item_ids=["X", "Y"],
        release_tag=projection.instrument_release_id, routing_and_risk={"fixture": True},
        carrier={"kind": "COUNTRY_NUMERIC"}, country_and_population={"fixture": "A"},
        weight_design_estimand={"measure": "RAW"}, missing_and_occurrence_policy={"fixture": True},
        target_conditioner_roles={"joint": ["X", "Y"]},
    )
    workload = NativeWorkload(
        decision_ref=decision, source_factory_ref=_ref("TEST_ONLY_FACTORY", "country-operator"),
        descriptor=canonical(descriptor), projection=projection, catalog=cat,
        requests=requests, discoveries=ds, original_u_root=root,
        expected_frontier_root=frontier,
    )
    record = IssuedWorkloadRecord(
        decision_ref=decision,
        source_permission_ref=_ref("TEST_ONLY_SOURCE_PERMISSION", "country"),
        scientific_permission_refs=(_ref("TEST_ONLY_SCIENCE_PERMISSION", "country"),),
        host=host, purpose=purpose, source_sha256=inc.source_sha256,
        envelope_sha256=semantic_hash(workload.envelope()),
        original_u_root=root, expected_frontier_root=frontier, expected_jobs=jobs,
        currentness="CURRENT_GRANTED", scope="TEST_ONLY_SOURCEFREE",
        native_universe_refs=(fx["universe"].ref,),
    )
    resolver = TestOnlyDecisionResolver(record)
    path = tmp_path / "country.sqlite"
    products = tmp_path / "products"
    products.mkdir()
    receipt = build_country(inc, country_variable="G", country_value="A",
                            output=path, require_current=lambda: None)
    prepared = tmp_path / "prepared.gz"
    identity, pin = prepare_country_release(
        path, receipt, projection,
        require_source_current=lambda: True,
        require_preparation_current=lambda: True,
        preparation_path=prepared,
    )
    pin_sha = hashlib.sha256(canonical(dataclasses.asdict(pin))).hexdigest()
    old = {
        "phase": "I02_PREPARE_EXECUTED__NO_INVESTIGATION", "investigation_executed": False,
        "country": 1, "physical_sha256": receipt.sha256, "physical_bytes": receipt.bytes,
        "preparation_sha256": pin.artifact_sha256, "preparation_bytes": pin.artifact_bytes,
        "pin_sha256": pin_sha, "release_identity": identity.as_dict(),
    }
    assert held_preparation_identity(old, pin, country=1, receipt=receipt, pin_sha=pin_sha) == identity
    wave = OriginalWaveIdentity("SRC04", "GENERATED-FIXTURE-NOT-ORIGINAL", "fixture", "1")

    def write_private(name, value):
        target = tmp_path / name
        data = canonical(value)
        target.write_bytes(data)
        os.chmod(target, 0o600)
        return target, hashlib.sha256(data).hexdigest()

    loaded = []
    for j, (reqs, disc) in enumerate(((requests[:1], ()), (requests[1:], ds))):
        w = replace(workload, decision_ref=_ref("TEST_ONLY_DECISION", "r4-fixture-" + str(j)),
                    requests=reqs, discoveries=disc, original_wave_identity=wave)
        rec = replace(
            record, decision_ref=w.decision_ref, scope="ORIGINAL_SOURCE_GRANTED",
            original_wave_identity=wave, expected_jobs=operation_jobs(reqs, disc),
            envelope_sha256=semantic_hash(w.envelope()),
        )
        env = w.envelope()
        env.pop("projection")
        packet = {
            "schema": PACKET_SCHEMA, "physical_sha256": receipt.sha256,
            "country_key": receipt.country_key,
            "projection_identity": projection.cache_identity,
            "release_identity": identity.as_dict(),
            "decision_ref": w.decision_ref.as_dict(), "envelope": env,
        }
        pp, ps = write_private("packet" + str(j) + ".json", packet)
        dp, ds_sha = write_private("decision" + str(j) + ".json", rec)
        loaded.append(load_packet(
            pp, ps, dp, ds_sha, projection=projection, physical_receipt=receipt,
            release_identity=identity, host=host, purpose=purpose,
        ))
    return dict(
        fx=fx, path=path, products=products, receipt=receipt, prepared=prepared,
        pin=pin, identity=identity, wave=wave, loaded=tuple(loaded), host=host,
        purpose=purpose, query=query, unary=unary, discovery=discovery,
    )


def test_original_execution_publication_reopen_and_study(tmp_path):
    fx = original_fixture(tmp_path)
    got = []
    investigate_prepared(
        fx["path"], fx["receipt"], fx["prepared"], fx["pin"], fx["identity"],
        fx["loaded"], host=fx["host"], purpose=fx["purpose"],
        source_current=lambda: True, retention_current=lambda: True,
        on_result=lambda executed, seconds: got.append(executed),
    )
    assert len(got) == 2
    state = {"retain": True, "serve": True}
    recipe = {"tranche_sha256": "a" * 64, "recipe_id": "fixture-0", "recipe_sha256": "b" * 64}

    def result_use(binding, action):
        if not state["retain"]:
            return False
        if action == "LOCAL_RESULT_SERVE" and not state["serve"]:
            return False
        return (binding["result_store_root"] == str(fx["products"].resolve())
                and action in ("LOCAL_RESULT_RETAIN", "LOCAL_RESULT_SERVE"))

    pubs = []
    for index, (executed, (workload, resolver, wave)) in enumerate(zip(got, fx["loaded"])):
        rb = {**recipe, "recipe_id": "fixture-" + str(index)}
        spec = OriginalProductRetentionSpec(
            executed=executed, workload=workload, resolver=resolver,
            host=fx["host"], purpose=fx["purpose"], country_receipt=fx["receipt"],
            root_dir=fx["products"], recipe_binding=rb,
            original_delivery_current=result_use,
        )
        ref = retain_original_empirical_product(spec)
        assert type(ref) is RetainedProductRef
        assert ref.root_identity
        pubs.append(ref)
    assert pubs[0].root_identity != pubs[1].root_identity
    workload, resolver, wave = fx["loaded"][0]
    reopened = reopen_retained_empirical_product(
        pubs[0], workload=workload, resolver=resolver, host=fx["host"],
        purpose=fx["purpose"], country_receipt=fx["receipt"],
        original_delivery_current=result_use,
    )
    assert reopened.complete and reopened._record.scope == "ORIGINAL_SOURCE_GRANTED"
    assert reopened._country_scope.action == "LOCAL_RESULT_SERVE"
    state["serve"] = False
    with pytest.raises(SavedDeliveryError):
        reopen_retained_empirical_product(
            pubs[0], workload=workload, resolver=resolver, host=fx["host"],
            purpose=fx["purpose"], country_receipt=fx["receipt"],
            original_delivery_current=result_use,
        )
    state["serve"] = True
    selected = read_country_s04_selected(
        pubs[0].closure_path, expected_root=pubs[0].root_identity,
        expected_release_ref=pubs[0].release_ref, country_receipt=fx["receipt"],
        workload=workload, resolver=resolver, host=fx["host"], purpose=fx["purpose"],
        requests=((workload.requests[0].query_ref, None),),
        original_delivery_current=result_use, recipe_binding=pubs[0].recipe_binding,
    )
    assert len(selected.reads) == 1
    assert selected.root_identity == pubs[0].root_identity
    source = SelectedCountryQuestionSource(
        pubs[0].closure_path, pubs[0].root_identity, pubs[0].release_ref,
        fx["receipt"], workload, resolver, fx["host"], fx["purpose"],
        original_delivery_current=result_use,
        recipe_binding=pubs[0].recipe_binding,
    )
    queried = read_country_s04_questions_selected(
        source, basis_query_ref=fx["query"].ref,
        requests=[(tuple(exact_ref(x) for x in fx["query"].target_refs), {})],
    )
    assert queried.results and queried.results[0]["route"] == "EXACT_RETAINED_PROJECTION"
    # Qualified Study adapter over the original-scope retained product.
    targets = tuple(exact_ref(x) for x in fx["query"].target_refs)
    quals = tuple(
        QualifiedAxis(
            name, ref,
            Reading("qualified " + name, (name,), "edition-1",
                    frozenset([canonical_json("1")]), "fixture contrast",
                    frozenset([canonical_json("0")])),
            "source-qualification:" + name, "explicit generated semantic qualification",
        )
        for name, ref in zip(("X", "Y"), targets)
    )
    recruited = recruit_scientific_machinery(ScientificRecruitmentSpec(
        reopened, fx["query"].ref, quals, positions=("X",),
    ))
    assert recruited.source_scope == "ORIGINAL_SOURCE_GRANTED"
    assert recruited.result_use_action == "LOCAL_RESULT_SERVE"
    study = recruited.study
    study.learn(("X", "Y"))
    basis, domains, constraints = study.evidence()
    assert basis is not None and constraints
    assert recruited.audit_record()["limits"]
    # A recorded aggregate ref is not a retained native basis.
    with pytest.raises(Exception):
        recruit_scientific_machinery(ScientificRecruitmentSpec(
            reopened, exact_ref(workload.decision_ref), quals, positions=("X",),
        ))
