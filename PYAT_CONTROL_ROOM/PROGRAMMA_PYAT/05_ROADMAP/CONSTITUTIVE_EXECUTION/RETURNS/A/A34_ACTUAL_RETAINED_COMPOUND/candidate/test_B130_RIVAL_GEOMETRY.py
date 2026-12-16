"""B130 exact empirical-law rival geometry through actual retained Study."""
import pytest
from fractions import Fraction as F
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from mastra.test_cycle import study
from B125_SEMANTIC_ORIGINATION import originate,compile_rivals
from B126_SEMANTIC_CONTINUATION import adjudicate
from B130_RIVAL_GEOMETRY import summarize
from test_B128_SEMANTIC_BRIDGE import hypotheses


def test_geometry_exclusive_overlap_equivalence_support():
    assert summarize([(2,1),(1,2),(1,1)])["relation"]=="EXCLUSIVE_SURVIVAL_ALTERNATIVES"
    assert summarize([(2,1),(1,2),(2,2)])["relation"]=="OVERLAPPING_RIVALS"
    assert summarize([(2,2),(0,1)])["novel_discriminant_needed"]
    assert not summarize([(2,2),(0,1)])["status_equivalent"]
    assert summarize([(2,2),(2,0)])["relation"]=="RIGHT_SURVIVAL_IMPLIES_LEFT"
    assert summarize([(1,0)])["relation"]=="NEITHER_CAN_SURVIVE"


def test_actual_retained_rival_geometry_and_discriminating_observation(tmp_path):
    e=acquire(tmp_path,"OPPOSED",edition_suffix="-B130")
    s=study(e);s.learn("XWYZ");s.learn("XWPQ")
    initial=originate(s,budget=8,bridge_budget=64)
    signal=next(x for x in initial["signals"] if x.get("kind")=="UNOBSERVED_BRIDGE"
                and set(x["scope"])=={"Y","P"})
    states={a:tuple(sorted(s.evidence()[1][a])) for a in ("Y","P")}
    rivals=compile_rivals(hypotheses(signal,states),s.evidence()[1],[signal])["rivals"]
    offer=("Y","P")
    q=adjudicate(s,rivals,authorized_offers=(offer,),timeout_ms=10000)
    p=q["rival_comparisons"][0]
    assert p["relation"]=="EXCLUSIVE_SURVIVAL_ALTERNATIVES"
    assert p["states"]==[[1,1],[1,2],[2,1]]
    assert p["request"]==q["request"]==list(offer)
    assert q["pair_coverage"]=={"visited":1,"remaining":0}
    assert all("denominator" not in c for r in q["rivals"] for c in r["claims"])
    # Distinct grammar, but complement events express the same constraint.
    packet=hypotheses(signal,states)
    claim=packet["rivals"][1]["claims"][0];claim["lo"]=claim["hi"]="0"
    equivalent=compile_rivals(packet,s.evidence()[1],[signal])["rivals"]
    q=adjudicate(s,equivalent,authorized_offers=(),timeout_ms=10000)
    p=q["rival_comparisons"][0]
    assert p["states"]==[[1,1],[2,2]]
    assert p["status_equivalent"] and p["novel_discriminant_needed"]
    assert q["request"] is None
    # Actual retained observation narrows geometry, not a solver witness.
    s.acquired.append(issue_followup(e,targets=offer)[0]);s.learn(offer)
    e["path"].unlink()
    q=adjudicate(s,rivals,authorized_offers=(offer,),timeout_ms=10000)
    p=q["rival_comparisons"][0]
    assert p["states"]==[[1,2]] and p["grade"]=="OBSERVED_STATUS_PAIR_NOT_CAUSAL"
    assert q["observed_n"]==16 and q["request"] is None and s.calls==0
    z=adjudicate(s,rivals,pair_budget=0)
    assert z["rivals"]==q["rivals"] and z["pair_coverage"]=={"visited":0,"remaining":1}
