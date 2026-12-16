"""Build multi-event C11 fixture before replay, then exercise real I03/S04."""
from dataclasses import replace
from unittest.mock import patch
import pytest
from rawlsing_next.tests import test_pre553_empirical_query as native
from rawlsing_next.pre553_s04_observed_research import S04KnowledgeError, receive_s04_i03_research
from rawlsing_next.pre553_s04_general_joint_algebra import S04GeneralJointWorkspace,S04Projection
from mastra.predict import forecast, incidence, Held


def pattern(topology,domain,*,absent=False):
    tag = "PATTERN-"+topology
    # Expand the two ordered source acts before the inherited fixture seals
    # the release and builds its replay manifest.
    original = native.C11SourceReleaseCandidate
    def expand(**fields):
        events = []
        for event in fields["respondent_events"]:
            if event.multiplicity_order_rank_fields["kind"]=="SCALAR_SINGULAR":
                events.append(event)
                continue
            for i,v in enumerate((event.raw_response_value,"0")):
                events.append(type(event)(typed_state=event.typed_state,
                    authority_snapshot_refs=event.authority_snapshot_refs,dependency_refs=(),
                    producer_replay_locator_or_reference_root=event.producer_replay_locator_or_reference_root,
                    **{**event.semantic_fields,"raw_response_value":v,
                       "response_event_id_or_deterministic_index":str(i),
                       "multiplicity_order_rank_fields":{"index":i,"kind":topology}}))
        manifest = fields["source_release_manifest"]
        fields["source_release_manifest"]=replace(manifest,declared_record_counts_by_logical_family={
            **manifest.declared_record_counts_by_logical_family,"RespondentEvent":len(events)})
        fields["respondent_events"]=tuple(reversed(events))
        return original(**fields)
    rows = [{"id":"a","responses":{"X":0,"Y":1}},
            {"id":"b","responses":{"X":1} if absent else {"X":1,"Y":0}}]
    with patch.object(native,"C11SourceReleaseCandidate",side_effect=expand):
        source=native._build_source(tag,rows,topology_by_question={"Y":topology})
    auth=native._query_authority(tag)
    pred=native._branch_predicate(source,auth)
    for names in (("Y",),("X","Y")):
        q=native._query(source,auth,pred,names)
        spec=dict(q.target_arity_and_topology)
        parts=list(spec["components"])
        parts[-1]=dict(parts[-1],topology=topology,domain=domain,
                       target_domain_replay_ref=native._ref("TARGET_DOMAIN",tag))
        spec["components"]=parts
        query=type(q)(typed_state=q.typed_state,authority_snapshot_refs=q.authority_snapshot_refs,
                      dependency_refs=q.dependency_refs,producer_replay_locator_or_reference_root=
                      q.producer_replay_locator_or_reference_root,
                      **{**q.semantic_fields,"target_arity_and_topology":spec})
        ex=native._run(source,auth,pred,query)
        with pytest.raises(S04KnowledgeError):
            receive_s04_i03_research(query=query,execution=ex)
        k=receive_s04_i03_research(query=query,execution=ex,whole_patterns=True)
        yield S04GeneralJointWorkspace(knowledge=k,expected_knowledge_ref=k.ref)


@pytest.mark.parametrize("kind,domain",[
    ("UNORDERED_MULTISELECT_SET",[["0","1"],["0"],["1"]]),
    ("MULTISELECT",[["0","1"],["0","0"],["1","1"]]),
    ("ORDERED_SEQUENCE",[["1","0"],["0","0"],["0","1"]]),
    ("RANKED_RESPONSE",[["1","0"],["0","0"],["0","1"]]),
    ("REPEATED_MEASUREMENT",[[{"event_id":str(i),"value":v,
        "multiplicity_order_rank_fields":{"index":i,"kind":"REPEATED_MEASUREMENT"}}
        for i,v in enumerate(seq)] for seq in ["10","00","01"]]),
])
def test_whole_pattern_support(kind,domain):
    unary,joint=pattern(kind,domain)
    m=unary.query(S04Projection((0,),{})).material()
    assert [x["raw_count"] for x in m["complete_output_cells"]]==[1,1,0]
    if "MULTISELECT" in kind:
        receipt,people,mentions=incidence(joint,1,{})
        assert receipt.material()["raw_selected_full_case_n"]==2
        assert people=={'"0"':2,'"1"':1}
        assert mentions['"0"']==(3 if kind=="MULTISELECT" else 2)
    else:
        with pytest.raises(Held):
            incidence(joint,1,{})
    for i,value in enumerate(domain):
        p=joint.query(S04Projection((0,),{1:value})).material()
        assert [x["raw_count"] for x in p["complete_output_cells"]]==[[1,0],[0,1],[0,0]][i]
    assert forecast(joint.query(S04Projection((0,1),{})),1,(0,),budget=1).visited


def test_absence_is_not_empty_selection():
    a,b=pattern("UNORDERED_MULTISELECT_SET",[["0","1"],[]],absent=True)
    for w in a,b:
        assert w.query(S04Projection((0,),{})).material()["state"]=="UPSTREAM_SCIENCE_OR_SOURCE_HELD"
