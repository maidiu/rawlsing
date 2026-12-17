"""B131 actual retained proper faces -> higher-order semantic science."""
from itertools import product
import json
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from mastra.test_cycle import study
from B125_SEMANTIC_ORIGINATION import originate
from B126_SEMANTIC_CONTINUATION import adjudicate
from B131_HIGHER_ORDER_DISCOVERY import plan


def test_actual_retained_parity_faces_autonomous_discovery(tmp_path):
    # Actual generated physical input. All XY, XP, YP faces are uniform.
    # Opposite parity laws have identical proper faces, no original data.
    rows=tuple((x,w,y,w,x^y,w,x,y)
               for x,w,y in product(range(2),repeat=3) for _ in range(2))
    e=acquire(tmp_path,edition_suffix="-B131-parity",generated_rows=rows)
    s=study(e);s.learn("XWYZ");s.learn("XWPQ")
    s.acquired.append(issue_followup(e,targets=("Y","P"))[0]);s.learn("YP")
    offer=("X","Y","P")
    result=originate(s,budget=0,bridge_budget=0,higher_budget=64,max_joint_order=3)
    signal=next(v for v in result["signals"] if set(v["scope"])==set(offer))
    assert signal["kind"]=="UNOBSERVED_HIGHER_ORDER_JOINT"
    assert len(signal["observed_faces"])==3
    assert all(sorted(n for _,n in v["cells"])==[4]*4 for v in signal["observed_faces"])
    assert all("joint_counts" not in v for v in result["signals"])
    prompts=[]
    def proposer(raw):
        ctx=json.loads(raw);prompts.append(ctx)
        if len(prompts)>1:
            return json.dumps(dict(rivals=[],reason="Reassess frozen rival accounts"))
        g=next(v for v in ctx["configurations"] if set(v["scope"])==set(offer))
        d={a:sorted(ctx["roles"][a]["states"]) for a in offer}
        def rival(name,parity):
            cells=[[d[a][v] for a,v in zip(offer,values)]
                   for values in product(range(2),repeat=3) if sum(values)%2==parity]
            return dict(name=name,account="Alternative joint configuration "+name,
                grounds=[g["id"]],unmeasured=["mechanism unobserved"],
                claims=[dict(event=dict(axes=list(offer),cells=cells),
                             given=dict(axes=[],cells=[[]]),lo="1",hi="1",min_n=1)])
        return json.dumps(dict(rivals=[rival("even",0),rival("odd",1)],
                               reason="All proper faces fail to distinguish the rivals"))
    calls=[]
    def issuer(axes):
        calls.append(axes);assert axes==offer
        return issue_followup(e,targets=axes)[0]
    q=s.pursue_semantic_science(proposer,rounds=2,scan_budget=0,bridge_budget=0,
        higher_budget=64,max_joint_order=3,max_signals=32,
        authorized_offers=(offer,),issuer=issuer,jobs=1,timeout_ms=10000)
    a,b=q["history"]
    assert a["assessment"]["grade"]=="COMPATIBLE_FINITE_LAW_NOT_OBSERVATION"
    assert a["assessment"]["rival_comparisons"][0]["relation"]=="EXCLUSIVE_SURVIVAL_ALTERNATIVES"
    assert a["assessment"]["request"]==list(offer)
    assert calls==[offer] and s.calls==1
    assert b["assessment"]["grade"]=="OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY"
    assert b["assessment"]["rival_comparisons"][0]["states"]==[[2,1]]
    assert b["assessment"]["observed_n"]==16
    assert all(set(v["scope"])!=set(offer) for v in b["origin"]["signals"])
    e["path"].unlink()
    assert s._scientific_panel(offer)[1]
