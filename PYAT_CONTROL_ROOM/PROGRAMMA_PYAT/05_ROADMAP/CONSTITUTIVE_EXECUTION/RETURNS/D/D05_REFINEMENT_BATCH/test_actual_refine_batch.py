"""Execute with MASTRA check.py on pinned generated-only checkout.
Load original refine from exact D05 bank, using incumbent globals.
"""
from pathlib import Path
from dataclasses import replace
from time import perf_counter
import pytest

@pytest.mark.parametrize("mode", ["ALIGNED","OPPOSED"])
def test_actual_many_matches_preimage(tmp_path, monkeypatch, mode):
    from B08_ECONOMY_FIXTURE import acquire, issue_followup
    from mastra.test_cycle import study
    from mastra.field import Activity, Field, Record
    from mastra import recipient as r
    from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority
    from rawlsing_next.pre553_empirical_objects import exact_ref
    e=acquire(tmp_path,mode); s=study(e)
    s.learn("XWYZ"); s.learn("XWPQ")
    trail,_=s.explore(issuer=lambda axes:issue_followup(e,targets=axes)[0],budget=1)
    finding=trail[0][1]
    e["path"].unlink()
    f=Field("district","edition",2,{"token":0},(
        Activity("school",0,("parent",),"generated",yields={"token":1},excludes=("workshop","visit")),
        Activity("workshop",0,("parent",),"generated",yields={"token":1}),
        Activity("renew",1,("office",),"generated",requires={"token":1}),
        Activity("visit",2,("parent","host"),"generated",veto=("host",)),
    ),committed=("renew",))
    rec=Record(f.scope,0,(),"generated open history")
    req=r.Situated("parent",f.scope,exact_ref(finding.receipt.material()["source_query_ref"]),
                   "generated",("0","0"),("visit",))
    _,(offer,)=r.serve(s,finding,_authority("CEI-D05-GENERATED"),f,(req,))
    sl=exact_ref(offer["empirical_slice"]["projection_ref"])
    worlds=f.prefixes(rec,admitted=(rec,),budget=8)
    cases=tuple((w,replace(req,history_scope=w.scope)) for w in worlds)
    assert len(cases)==2
    good=tuple(offer["alternatives"][0]["motif"])
    opposite=(good[0],str(1-int(good[1])))
    ns=dict(vars(r))
    exec(compile(Path(__file__).with_name("refine_preimage.py").read_text(),"refine_preimage.py","exec"),ns)
    old=ns["refine"]; calls=s.calls
    resolve=r._resolve; count=[]
    def counted(*args):
        count.append(1); return resolve(*args)
    # Both exact old and new paths use counted actual source resolution.
    monkeypatch.setattr(r,"_resolve",counted); ns["_resolve"]=counted
    for proposal,withdrawn in ((good,()),(good,("host",)),(opposite,())):
        count.clear(); t=perf_counter()
        expected=tuple(old(s,finding,w,x,slice_ref=sl,proposed=proposal,withdrawn=withdrawn) for w,x in cases)
        old_s=perf_counter()-t
        assert len(count)==4
        count.clear(); t=perf_counter()
        new=r.refine_many(s,finding,cases,slice_ref=sl,proposed=proposal,withdrawn=withdrawn)
        new_s=perf_counter()-t
        assert len(count)==2 and new==expected and s.calls==calls
        print("actual cold/repeated history refinement",mode,proposal,withdrawn,old_s,new_s)
    assert {x["material"].state for x in r.refine_many(s,finding,cases,slice_ref=sl,proposed=good)}=={"FEASIBLE","BLOCKED_IN_MODEL"}
