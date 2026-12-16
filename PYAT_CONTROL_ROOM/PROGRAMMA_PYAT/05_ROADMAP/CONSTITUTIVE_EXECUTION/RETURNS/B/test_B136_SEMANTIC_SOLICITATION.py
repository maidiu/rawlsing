"""Actual retained proper-face solicitation: late proposal, split/resume, acquisition."""
from itertools import product
import json
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from mastra.test_cycle import study
from B125_SEMANTIC_ORIGINATION import originate
from B126_SEMANTIC_CONTINUATION import pursue

def test_late_higher_joint_is_not_lost(tmp_path):
    rows=tuple((x,w,y,w,w^y,w,x,y)
               for x,w,y in product(range(2),repeat=3) for _ in range(2))
    e=acquire(tmp_path,edition_suffix="-B136-late",generated_rows=rows)
    s=study(e);s.learn("XWYZ");s.learn("XWPQ")
    s.acquired.append(issue_followup(e,targets=("Y","P"))[0]);s.learn("YP")
    # Add another proper-face closure: X/Y/P and W/Y/P are both missing.
    nominations=originate(s,budget=0,bridge_budget=0,higher_budget=64,max_joint_order=3)["signals"]
    assert len(nominations)>1
    target=next(v for v in nominations if set(v["scope"])=={"W","Y","P"})
    assert nominations.index(target)>0
    offer=tuple(target["scope"]);presented=[];calls=[]
    def proposer(raw):
        ctx=json.loads(raw);g=ctx["configurations"][0];presented.append(g["id"])
        if g.get("kind")!="UNOBSERVED_HIGHER_ORDER_JOINT" or g["scope"]!=list(offer):
            return json.dumps(dict(rivals=[],reason="No discriminating account here"))
        d={a:sorted(ctx["roles"][a]["states"]) for a in offer}
        def rival(name,parity):
            cells=[[d[a][v] for a,v in zip(offer,values)]
                   for values in product(range(2),repeat=3) if sum(values)%2==parity]
            return dict(name=name,account="Different joint configuration "+name,
                grounds=[g["id"]],unmeasured=["Mechanism not observed"],
                claims=[dict(event=dict(axes=list(offer),cells=cells),
                             given=dict(axes=[],cells=[[]]),lo="1",hi="1",min_n=1)])
        return json.dumps(dict(rivals=[rival("even",0),rival("odd",1)],
                               reason="Test joint alternatives against actual retained counts"))
    def issuer(axes):
        calls.append(axes);assert axes==offer
        return issue_followup(e,targets=axes)[0]
    options=dict(scan_budget=0,bridge_budget=0,higher_budget=64,max_joint_order=3,
                 max_signals=1,authorized_offers=(offer,),timeout_ms=10000)
    first=pursue(s,proposer,rounds=1,**options)
    assert first["history"][-1]["solicitation"]["remaining"]>0
    assert first["history"][-1]["proposal"]["rivals"]==[]
    # Resume explicitly from bank; authorize one actual retained-first acquisition.
    second=pursue(s,proposer,history=first["history"],rounds=8,issuer=issuer,jobs=1,**options)
    records=second["history"]
    keys=[v["key"] for r in records for v in r["solicitation"]["presented"]]
    assert len(keys)==len(set(keys))
    assert all(v["id"] in presented for r in records for v in r["solicitation"]["presented"])
    assert any(r["proposal"]["rivals"] for r in records[1:])
    assert calls==[offer] and s.calls==1 and second["remaining_jobs"]==0
    assert any(r["assessment"]["grade"]=="OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY"
               and r["assessment"]["rival_comparisons"][0]["states"]==[[2,1]] for r in records)
    e["path"].unlink()
