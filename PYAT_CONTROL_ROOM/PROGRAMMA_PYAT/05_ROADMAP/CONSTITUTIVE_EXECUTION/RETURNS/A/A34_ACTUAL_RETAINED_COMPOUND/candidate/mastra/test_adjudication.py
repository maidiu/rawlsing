"""Generated-only exact I05 issuance, using the B08 country carrier."""
from dataclasses import replace
from fractions import Fraction as F
import pytest
import B08_ECONOMY_FIXTURE as b
from rawlsing_next.tests import test_pre553_discovery_exact as i05
from rawlsing_next.tests.test_pre553_learned_empirical_adjudication import _binding,_m1_authority,_registry
from rawlsing_next.tests.test_pre553_learned_world_composition import _contract
from rawlsing_next.pre553_empirical_objects import semantic_hash
from mastra.test_referrals import reports,account
from mastra.referrals import Search,confront


def issue(e,q,cell,kind="BRANCH"):
    tag = "generated-local-"+semantic_hash([q.ref,cell])
    d = i05._d_auth(tag)
    pred = e["predicate"]
    grammar = i05._grammar(operation="I03-OP-"+tag,atoms=[i05._atom("ALL",pred,kind)],
        templates=[i05._qt("joint",q)],rules=[i05._rule("cell",
            "BOUNDED_K_WAY_RESPONSE_CONFIGURATION","BASE_QUERY",baseline_atom_id="ALL",
            query_template_id="joint",target_cells=(cell,),
            validation={"kind":"TARGET_CELL_SUPPORTED"})],j=len(cell))
    disc = i05._discovery_authority(e["src"],grammar,d,tag=tag)
    w,old = e["workload"],e["record"]
    cat = b.RuntimeObjectCatalog((*w.catalog.authorities,d),(pred,),(q,),(disc,))
    jobs = b.operation_jobs((),(disc.ref,))
    root = semantic_hash({"fixture":tag})
    frontier = semantic_hash({"jobs":jobs,"root":root})
    decision = b._ref("TEST_ONLY_DECISION",tag)
    work = replace(w,decision_ref=decision,catalog=cat,requests=(),discoveries=(disc.ref,),
                   original_u_root=root,expected_frontier_root=frontier)
    rec = replace(old,decision_ref=decision,source_permission_ref=b._ref("TEST_ONLY_SOURCE_PERMISSION",tag),
        scientific_permission_refs=(b._ref("TEST_ONLY_SCIENCE_PERMISSION",tag),),
        envelope_sha256=semantic_hash(work.envelope()),original_u_root=root,
        expected_frontier_root=frontier,expected_jobs=jobs)
    resolver = b.Resolver(rec)
    pub = b.execute_publish_country(work,resolver,host=rec.host,purpose=rec.purpose,
        country_path=e["path"],country_receipt=e["receipt"],root_dir=e["products"])
    assert pub.complete
    cold = b.open_country_product(pub.receipt.root_path,expected_root=pub.receipt.root_identity,
        expected_release_ref=pub.release_identity.release_ref,country_receipt=e["receipt"],
        workload=work,resolver=resolver,host=rec.host,purpose=rec.purpose)
    receipt, = cold._closure.discovery_results[0].receipts
    return cold,receipt


def test_actual(tmp_path,monkeypatch):
    e,s = reports(tmp_path,monkeypatch,True)
    f,a = account(s)
    search = Search(tuple("XWYZ"),s.positions,tuple(s.meanings[k] for k in s.positions),
                    "generated conditional tolerance")
    a = replace(a,tolerance=F(1,4),search=search)
    fresh,q,_ = b.issue_followup(e,targets=tuple("XWYP"))
    s.acquired.append(fresh)
    s.learn("XWYP")
    step, = confront(s,[(f,a)],offers=())
    local, = [t for t in step.tests[0].branches if t.conclusion=="CONTRADICTED"]
    from mastra.adjudication import exception_cell
    from mastra.families import Held
    template,cell = exception_cell(s,local)
    assert template.ref==q.ref and cell==tuple("1110")
    with pytest.raises(Held):
        exception_cell(s,replace(local,observation=(local.observation[0],(4,1,1),local.observation[2])))
    cold,r = issue(e,template,cell)
    k,role = cold.read_i05_role(r.ref,"BASE")
    assert r.typed_state=="DISCOVERED_RESULT_SUPPORTED"
    assert local.observation[1]==(3,1,1)
    assert k.material()["raw_fully_resolved_joint_n"]==16
    from mastra.adjudication import nominate,FAMILY,RULE,ALGORITHM
    original = fresh.read_s04(q.ref).first_consumer.knowledge
    e["path"].unlink()
    auth = _m1_authority("generated-prefix")
    with pytest.raises(Held,match="retest differs"):
        nominate(s.cold.read_s04(s.basis_ref).first_consumer.knowledge,cold,r.ref,
                 cell=cell,prefix_length=3,limit=F(1,4))
    decisions = []
    for threshold in (F(1,4),F(1,3)):
        test = nominate(original,cold,r.ref,cell=cell,prefix_length=len(cell)-1,limit=threshold)
        binding = replace(_binding(auth,claim_family=FAMILY,claim_rule=RULE),
                          validator_algorithm_identity_if_required=ALGORITHM,
                          validator_parameters_ref=test.ref)
        contract = _contract(route="M01_M1_M2_B5",binding=binding,tag="prefix")
        bundle,d = cold.adjudicate_m1(contract=contract,family_rule_binding=binding,
                    selected_discovery_receipt_refs=(r.ref,),requested_scope=test.material(),
                    validator_registry=_registry(binding,test.validate),
                    additional_authority_snapshots=(auth,))
        print("threshold",threshold,d.adjudication_outcome,d.reason_code)
        decisions.append(d)
    assert [d.adjudication_outcome for d in decisions]==["RULE_SATISFIED","RULE_NOT_SATISFIED"]
    assert decisions[0].ref!=decisions[1].ref

    from rawlsing_next.tests.test_pre553_learned_world_composition import _compose_disposition
    for d in decisions:
        result,_,_ = _compose_disposition(d,contract=replace(contract,route="M1_M2_B5",
                    m1_family_rule_binding_ref=d.family_rule_binding_ref))
        assert result.receipt.terminal_state==d.adjudication_outcome
        assert not any(result.receipt.side_effects.values())


def test_historical_prefix(tmp_path,monkeypatch):
    """Preserve a positive conditional exception without any current selection."""
    from rawlsing_next.tests.test_pre553_empirical_query import _predicate,_response_leaf
    from rawlsing_next.tests import c1_at08_at13_fixture as fx
    from rawlsing_next.pre553_analytical_composition import compose_positioned_subject_possibility
    from rawlsing_next.pre553_durable_learned_lifecycle import LearnedConsumerDeterminants
    from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
    from rawlsing_next.pre553_empirical_objects import ExactRef,exact_ref
    from rawlsing_next.pre553_learned_product_lifecycle import LearnedProductLifecycleExecutor
    from rawlsing_next.pre553_learned_product_release import M2Repository
    from mastra.adjudication import nominate,FAMILY,RULE,ALGORITHM
    e,s = reports(tmp_path,monkeypatch,True)
    tag = "generated-archival-exception"
    # The generated frame has all 16 records in the original branch.
    # Bind X explicitly in the producer predicate, keeping W,Y,P joint.
    leaf = _response_leaf(e["src"],e["qa"],"X","1")
    pred = _predicate(e["src"],e["qa"],leaf,tag=tag)
    conditioned = dict(e,tag=tag,predicate=pred)
    fresh,q,_ = b.issue_followup(conditioned,targets=tuple("WYP"))
    cell = tuple("110")
    cold,r = issue(conditioned,q,cell,"RESPONSE")
    e["path"].unlink()
    original = fresh.read_s04(q.ref).first_consumer.knowledge
    test = nominate(original,cold,r.ref,cell=cell,prefix_length=2,limit=F(1,4))
    closure = cold._closure
    discovery = closure.discovery_by_receipt(r.ref)
    release = closure.release_identities[0].release_ref
    universe, = map(exact_ref,q.empirical_universe_refs)
    x = e["refs"]["X"]
    pairing = fx.make_pairing_authority(tag)
    binding = fx.make_conditioner_binding(binding_id="X",
        subject_fact_ref=ExactRef(**fx.subject_fact_ref(e["src"],"X","1")),
        empirical_coordinate_ref=x,comparability_authority_ref=pairing,
        source_universe_ref=universe,release_ref=release)
    consumer = fx.make_multi_conditioner_consumer_query(query_id=tag,
        subject_ref=ExactRef("TEST_ONLY_SUBJECT","urn:test:"+tag,semantic_hash({"tag":tag})),
        target_ref=e["refs"]["W"],source_universe_ref=universe,release_ref=release,
        bindings=[binding],projection_kind="TEST_ONLY_SAVED_LEARNED")
    # I05 materializes a new query identity from the I03 template.
    from rawlsing_next.pre553_analytical_composition import _validate_discovery_consumption
    from rawlsing_next.pre553_discovery_exact import _cell_counts
    from rawlsing_next.pre553_empirical_objects import canonical_json
    fact,pred,q = _validate_discovery_consumption(discovery_result=discovery,
                                      consumer_query=consumer,receipt_ref=r.ref)
    counts,n = _cell_counts(fact)
    assert n==8 and counts[canonical_json(cell)]==1
    assert sum(counts[canonical_json(("1","1",v))] for v in "01")==3
    witness = fx.build_witness_for_binding(witness_object_id="urn:test:"+tag+":witness",
        consumer_query=consumer,producer_query=q,producer_predicate=pred,
        bindings=[binding],coordinate_value_pairs=[(x,"1")],pairing_authority=pairing,
        source_universe_ref=universe,release_ref=release)
    model = fx.make_model_rule(universe,tag)
    composition = compose_positioned_subject_possibility(repository=None,
        empirical_query=q,predicate=pred,release_refs=(release,),consumer_query=consumer,
        authority_registry=AuthorityRegistry(closure.object_graph.authority_snapshots),
        model_rule=model,condition_binding_witness=witness,discovery_result=discovery,
        discovery_receipt_ref=r.ref)
    result = composition.consumer_result_or_null
    assert result.result_state=="EXACT_SUPPORTED"
    auth = _m1_authority(tag)
    rule = replace(_binding(auth,claim_family=FAMILY,claim_rule=RULE),
                   validator_algorithm_identity_if_required=ALGORITHM,
                   validator_parameters_ref=test.ref)
    ingress = _contract(route="M01_M1_M2_B5",binding=rule,tag=tag)
    product = _contract(route="M1_M2_B5",binding=rule,tag=tag,actions=("REGISTER","PUBLISH"))
    determinants = LearnedConsumerDeterminants(s2f_root_identity=closure.root_identity,
        discovery_receipt_ref=r.ref,producer_query_ref=q.ref,producer_predicate_ref=pred.ref,
        release_ref=release,consumer_query=consumer,model_rule=model,condition_binding_witness=witness,
        expected_composition_identity=composition.composed_result_identity_hash,
        expected_consumer_result_hash=result.result_hash,purpose_ref=product.consumer_product_purpose_ref)
    archive,replay = cold.publish_learned(ingress_contract=ingress,product_contract=product,
        family_rule_binding=rule,requested_scope=test.material(),validator_registry=_registry(rule,test.validate),
        determinants=determinants,additional_authority_snapshots=(auth,),m2_repository=M2Repository(),
        lifecycle_executor=LearnedProductLifecycleExecutor(),root_dir=tmp_path/"archive",
        require_current_selection=False)
    assert archive.selection_receipt_ref is None
    expected = dict(expected_root=archive.root_identity,expected_purpose_ref=determinants.purpose_ref)
    assert cold.read_learned(archive.artifact_path,**expected).state=="REFUSED"
    history = cold.read_learned(archive.artifact_path,require_current_selection=False,**expected)
    assert history.consumer_result_hash==replay.consumer_result_hash==result.result_hash
