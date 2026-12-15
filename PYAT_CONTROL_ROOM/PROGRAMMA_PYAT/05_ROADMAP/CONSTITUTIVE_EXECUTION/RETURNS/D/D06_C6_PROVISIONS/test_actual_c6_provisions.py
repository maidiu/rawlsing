"""Pinned MASTRA generated-only C6 integration court; D05 patch required."""
from dataclasses import replace
import pytest
from mastra.c6_provisions import provisions

@pytest.mark.parametrize("mode", ["ALIGNED","OPPOSED"])
def test_actual_plural_provision(tmp_path,mode):
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from mastra.test_cycle import study
    from mastra.test_field import town
    from mastra.recipient import Situated,serve
    from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority
    from rawlsing_next.pre553_empirical_objects import exact_ref,canonical_json
    from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,ENTRY_NADIA,HELD_WORLD_STATE
    e=acquire(tmp_path,mode);s=study(e)
    s.learn("XWYZ");s.learn("XWPQ")
    trail,_=s.explore(issuer=lambda axes:issue_followup(e,targets=axes)[0],budget=1)
    finding=trail[0][1]
    e["path"].unlink()
    opened=town(clinic=False);closed=town(clinic=False,renewal=False)
    req=Situated("parent",opened.scope,exact_ref(finding.receipt.material()["source_query_ref"]),
                 "generated",("0","0"),("shift","return"))
    _,(offer,)=serve(s,finding,_authority("CEI-D06-GENERATED"),opened,(req,))
    sl=exact_ref(offer["empirical_slice"]["projection_ref"])
    cases=((opened,req),(closed,replace(req,history_scope=closed.scope)))
    calls=s.calls
    before=provisions(s,finding,cases,slice_ref=sl,entrance=ENTRY_PARENT,slot="test",seed=0)
    raw=finding.receipt.material()["complete_output_cells"]
    expected={canonical_json(c["output_states"]) for c in raw if c["output_states"][:2]==["0","0"] and c["raw_count"]>=2}
    assert len(expected)==2
    for item in before:
        assert {canonical_json([x["candidate_state"] for x in p.material()["hypothetical_joint_configuration"]]) for p,_ in item.entrances}==expected
        assert all(w.step["state"]==HELD_WORLD_STATE and not w.step["cells"] for _,w in item.entrances)
    assert before[0].material.state=="FEASIBLE" and before[1].material.state=="BLOCKED_IN_MODEL"
    assert tuple(p.ref for p,_ in before[0].entrances)==tuple(p.ref for p,_ in before[1].entrances)
    nadia=provisions(s,finding,cases,slice_ref=sl,entrance=ENTRY_NADIA,slot="test",seed=0)
    assert all(p.material()["entrance"]==ENTRY_NADIA for a in nadia for p,_ in a.entrances)
    withheld=provisions(s,finding,cases,slice_ref=sl,entrance=ENTRY_PARENT,slot="test",seed=0,min_disclosure_cell_n=3)
    assert all(x.withheld and not x.entrances for x in withheld)
    assert s.calls==calls
