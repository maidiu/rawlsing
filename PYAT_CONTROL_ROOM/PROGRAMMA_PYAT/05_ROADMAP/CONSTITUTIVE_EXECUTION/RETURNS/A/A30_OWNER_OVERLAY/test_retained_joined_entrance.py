"""Generated-only full owner route: actual retained Study -> joined Field -> plural C6."""
import pytest
from test_joined_entrance import inputs, status
from joined_entrance import prepare,read
from mastra.families import match
from mastra.participation import Correspondence,Participation

@pytest.mark.parametrize("mode",["ALIGNED","OPPOSED"])
def test_retained_joined_entrance(tmp_path, mode):
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from mastra.test_cycle import study
    from mastra import recipient
    from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority
    from rawlsing_next.pre553_empirical_objects import exact_ref,canonical_json
    from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,ENTRY_NADIA,HELD_WORLD_STATE
    e=acquire(tmp_path,mode)
    s=study(e);s.learn("XWYZ");s.learn("XWPQ")
    trail,_=s.explore(issuer=lambda axes:issue_followup(e,targets=axes)[0],budget=1)
    finding=trail[0][1]
    assert finding.rate==(1 if mode=="ALIGNED" else 0)
    e["path"].unlink()
    calls=s.calls
    # Only the authored synthetic material operands are borrowed from A29.
    # Its controlled Study and controlled recipient fixture are NOT used.
    _,fields,premise,histories,old_models,admitted=inputs()
    basis,_,_=s.evidence()
    def model(f,act,role,axis):
        return Correspondence(basis,f.scope,((axis,s.refs[axis],s.meanings[axis]),),
            (Participation(act,role,match(**{axis:canonical_json("1")}),"fixture conditional"),),
            "generated role correspondence")
    models=(model(fields[0],"visit","p","Y"),model(fields[1],"appointment","person","P"))
    joined=prepare(s,fields,premise,histories,models,
                  admitted=tuple(x for x in admitted if x not in old_models)+models)
    h=joined.history
    assert h.field is joined.joined.revision.joined.field
    approved=(h.record,*h.exposures,joined.correspondence)
    ref=exact_ref(finding.receipt.material()["source_query_ref"])
    req=recipient.Situated("p",h.field.scope,ref,"generated position correspondence",("0","0"),("visit",))
    _,(offer,)=recipient.serve(s,finding,_authority("CEI-A31-GENERATED"),h.field,(req,))
    sl=exact_ref(offer["empirical_slice"]["projection_ref"])
    for entrance in (ENTRY_PARENT,ENTRY_NADIA):
        kw=dict(admitted=approved,slice_ref=sl,entrance=entrance,slot="test",seed=0)
        result=read(s,finding,joined,req,**kw)
        closed=read(s,finding,joined,req,withdrawn=("manager",),**kw)
        want="ALL_COHORTS" if mode=="ALIGNED" else "IMPOSSIBLE"
        assert status(result)=={("school",):("BLOCKED_IN_MODEL","IMPOSSIBLE"),
                                ("workshop",):("FEASIBLE",want)}
        assert all(v==("BLOCKED_IN_MODEL","IMPOSSIBLE") for v in status(closed).values())
        def packet_refs(r):
            return {a.scope:tuple(p.ref for p,_ in a.provision.entrances) for a in r.entrance.alternatives}
        assert packet_refs(result)==packet_refs(closed)
        assert not hasattr(result.entrance,"research")
        for a in result.entrance.alternatives:
            assert a.provision.entrances and a.exposure==("0:instruction","1:instruction")
            for packet,world in a.provision.entrances:
                mat=packet.material()
                cells=[c["candidate_state"] for c in mat["hypothetical_joint_configuration"]]
                assert (cells[2]==cells[3])==(mode=="ALIGNED")
                assert mat["actor_state_transition"] is None and mat["world_or_actor_issuer"] is None
                assert world.step["state"]==HELD_WORLD_STATE and not world.step["cells"]
    assert s.calls==calls==1
