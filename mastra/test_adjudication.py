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


def issue(e,q,cell):
    tag = "generated-local-"+semantic_hash([q.ref,cell])
    d = i05._d_auth(tag)
    pred = e["predicate"]
    grammar = i05._grammar(operation="I03-OP-"+tag,atoms=[i05._atom("ALL",pred,"BRANCH")],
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
