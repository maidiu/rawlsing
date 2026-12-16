"""Actual-owner generated court, to execute on the pinned MASTRA checkout."""
import pytest
from exposure import Exposure
from history_recipient import read_history


@pytest.mark.parametrize("mode", ["ALIGNED", "OPPOSED"])
def test_history_recipient_actual(tmp_path, mode):
    from B08_ECONOMY_FIXTURE import acquire, issue_followup
    from mastra.test_cycle import study
    from mastra.field import Activity, Field, Record
    from mastra.recipient import Situated, serve
    from mastra.families import Held, match
    from event_batch import Query
    from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority
    from rawlsing_next.pre553_empirical_objects import exact_ref
    e=acquire(tmp_path,mode)
    s=study(e)
    s.learn("XWYZ")
    s.learn("XWPQ")
    trail,_=s.explore(issuer=lambda axes:issue_followup(e,targets=axes)[0],budget=1)
    finding=trail[0][1]
    e["path"].unlink()
    f=Field("district","edition",2,{"token":0},(
        Activity("school",0,("parent",),"generated",yields={"token":1},
                 excludes=("workshop","visit")),
        Activity("workshop",0,("parent",),"generated",yields={"token":1}),
        Activity("renew",1,("office",),"generated",requires={"token":1}),
        Activity("visit",2,("parent","host"),"generated",veto=("host",)),
    ),committed=("renew",))
    r=Record(f.scope,0,(),"generated open history")
    claim=Exposure(f.scope,"instruction","parent",(("school",),("workshop",)),"hypothetical")
    request=Situated("parent",f.scope,exact_ref(finding.receipt.material()["source_query_ref"]),
                     "generated",("0","0"),("visit",))
    _,(offer,)=serve(s,finding,_authority("CEI-A23-GENERATED"),f,(request,))
    sl=exact_ref(offer["empirical_slice"]["projection_ref"])
    qs=(Query(match(Y='"1"'),match(X='"0"',W='"0"')),)
    calls=s.calls
    def read(**kw):
        return read_history(s,finding,f,r,(claim,),request,admitted=(r,claim),
                            slice_ref=sl,event_queries=qs,**kw)
    good=tuple(offer["alternatives"][0]["motif"])
    opposite=(good[0],str(1-int(good[1])))
    initial=read(proposed=good)
    withdrawn=read(proposed=good,withdrawn=("host",))
    empirical=read(proposed=opposite)
    assert len(initial.alternatives)==2
    assert all(a.exposure==("instruction",) for a in initial.alternatives)
    assert len({a.prefix.remaining for a in initial.alternatives})==1
    assert {a.received["material"].state for a in initial.alternatives}=={"FEASIBLE","BLOCKED_IN_MODEL"}
    assert sum(a.received["usable_in_model"] for a in initial.alternatives)==1
    assert initial.empirical==withdrawn.empirical!=empirical.empirical
    assert empirical.empirical[3]=="OBSERVED_ZERO"
    assert all(not a.received["usable_in_model"] for a in withdrawn.alternatives+empirical.alternatives)
    assert initial.events==withdrawn.events==empirical.events and s.calls==calls
    with pytest.raises(Held):
        read(budget=1)
