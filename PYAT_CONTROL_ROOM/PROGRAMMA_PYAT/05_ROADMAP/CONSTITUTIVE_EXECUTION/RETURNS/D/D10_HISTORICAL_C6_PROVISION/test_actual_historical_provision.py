"""Actual generated MASTRA history/C6 join; authored, not locally executed."""
from dataclasses import replace
import pytest
from exposure import Exposure
from history_recipient import read_historical_provisions

@pytest.mark.parametrize("mode",["ALIGNED","OPPOSED"])
def test_actual_history_c6(tmp_path,monkeypatch,mode):
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from mastra.test_cycle import study
    from mastra.field import Activity,Field,Record
    from mastra import recipient as r
    from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority
    from rawlsing_next.pre553_empirical_objects import exact_ref
    from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT
    e=acquire(tmp_path,mode);s=study(e)
    s.learn("XWYZ");s.learn("XWPQ")
    trail,_=s.explore(issuer=lambda axes:issue_followup(e,targets=axes)[0],budget=1)
    finding=trail[0][1];e["path"].unlink()
    f=Field("district","edition",2,{"token":0},(
        Activity("school",0,("parent",),"generated",yields={"token":1},excludes=("workshop","visit")),
        Activity("workshop",0,("parent",),"generated",yields={"token":1}),
        Activity("renew",1,("office",),"generated",requires={"token":1}),
        Activity("visit",2,("parent","host"),"generated",veto=("host",)),
    ),committed=("renew",))
    record=Record(f.scope,0,(),"generated open history")
    claim=Exposure(f.scope,"instruction","parent",(("school",),("workshop",)),"hypothetical")
    request=r.Situated("parent",f.scope,exact_ref(finding.receipt.material()["source_query_ref"]),"generated",("0","0"),("visit",))
    _,(offer,)=r.serve(s,finding,_authority("CEI-D10-GENERATED"),f,(request,))
    sl=exact_ref(offer["empirical_slice"]["projection_ref"])
    evidence=s.evidence;refine=r.refine_many;reads=[];refinements=[]
    def counted_evidence():reads.append(1);return evidence()
    def counted_refine(*a,**kw):refinements.append(1);return refine(*a,**kw)
    monkeypatch.setattr(s,"evidence",counted_evidence);monkeypatch.setattr(r,"refine_many",counted_refine)
    out=read_historical_provisions(s,finding,f,record,(claim,),request,admitted=(record,claim),
        slice_ref=sl,entrance=ENTRY_PARENT,slot="test",seed=0)
    assert len(reads)==2 and len(refinements)==1 and len(out.alternatives)==2
    assert {a.provision.material.state for a in out.alternatives}=={"FEASIBLE","BLOCKED_IN_MODEL"}
    assert all(a.exposure==("instruction",) and a.provision.entrances for a in out.alternatives)
    assert not hasattr(out,"empirical") and not hasattr(out,"events")
    assert all(not hasattr(a,"received") and not hasattr(a.provision,"source_full_case_law") for a in out.alternatives)
    assert all(p.material()["world_or_actor_issuer"] is None for a in out.alternatives for p,w in a.provision.entrances)
