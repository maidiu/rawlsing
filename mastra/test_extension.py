from dataclasses import replace
from fractions import Fraction as F
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority
from rawlsing_next.pre553_empirical_objects import exact_ref
from mastra.test_cycle import study
from mastra.test_field import town
from mastra.families import Basis, Bound, Inconsistent, Held, match
from mastra.recipient import Calibration, Situated, Proposal, extend, serve


def test_cannot_spend_one_external_margin_twice(tmp_path):
    e = acquire(tmp_path)
    s = study(e)
    s.learn("XWYZ")
    s.learn("XWPQ")
    f = s.investigate(s.propose()[0],issuer=lambda q:issue_followup(e,targets=q)[0])
    e["path"].unlink()
    field = town()
    ref = exact_ref(f.receipt.material()["source_query_ref"])
    req = Situated("worker",field.scope,ref,"generated",("0","0"),("shift",))
    _,(o,) = serve(s,f,_authority("EXTENSION"),field,[req])
    basis = Basis("modeled district","generated date","calibrated mass","generated alignment")
    # Each measured tip has mass 1/8. The independent model premise also
    # puts 1/8 in the covered class. Both tips cannot take all of it.
    covered = match(cover="yes")
    model = Calibration(f.receipt.ref,f.question.meanings,field.scope,basis,
                        (("cover",("yes","no")),),
                        (Bound(basis,"independent hypothetical margin",covered,F(1,8),F(1,8)),))
    def offer(index,**kw):
        args = dict(configuration=tuple(o["alternatives"][index]["motif"]),
                    slice_ref=exact_ref(o["empirical_slice"]["projection_ref"]),
                    model=model,event=covered)
        return extend(s,f,field,req,**{**args,**kw})
    a,b = offer(0),offer(1)
    assert a["given"]!=b["given"]
    for r in (a,b):
        assert (r["envelope"].lower,r["envelope"].upper)==(0,1)
    def grant(r):
        return Proposal(r["given"],"cover",(("yes",1),("no",0)),"modeled allocation")
    first = grant(a)
    narrowed = offer(1,proposals=(first,))
    assert narrowed["envelope"].upper==0
    def equivalent(offer):
        empirical = dict(offer["empirical"])
        material = empirical.pop("material")
        # The order of alternative strategies is not a ranking.
        return empirical,replace(material,routes=tuple(sorted(
            material.routes,key=lambda route:sorted(route.activities))))
    assert equivalent(narrowed)==equivalent(b)
    assert narrowed["observed_joint_with_context"] is narrowed["selected_law"] is None
    with pytest.raises(Inconsistent):
        offer(1,proposals=(first,grant(b)))
    with pytest.raises(Inconsistent):
        offer(1,proposals=(first,),context=(("cover","yes"),))
    with pytest.raises(Held):
        offer(0,context=(("Y",'"1"'),))
    with pytest.raises(Held):
        offer(0,model=replace(model,history_scope=town(clinic=False).scope))
    with pytest.raises(Held):
        offer(0,configuration=("0","1"))
