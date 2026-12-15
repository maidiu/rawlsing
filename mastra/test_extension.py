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


def test_partial_coverage_from_separate_instruments(tmp_path,monkeypatch):
    from mastra.recipient import Transport
    from mastra.predict import cells
    from mastra.test_rivals import generated
    for name in ("home","other","third"):
        (tmp_path/name).mkdir()
    e = acquire(tmp_path/"home")
    s = study(e)
    s.learn("XWYZ")
    s.learn("XWPQ")
    f = s.investigate(s.propose()[0],issuer=lambda q:issue_followup(e,targets=q)[0])
    field = town()
    req = Situated("worker",field.scope,exact_ref(f.receipt.material()["source_query_ref"]),
                   "generated",("0","0"),("shift",))
    _,(o,) = serve(s,f,_authority("TRANSPORT"),field,[req])
    basis = Basis("modeled district","generated date","calibrated mass","generated alignment")
    covered = match(cover="yes")
    model = Calibration(f.receipt.ref,f.question.meanings,field.scope,basis,
                        (("cover",("yes","no")),),())
    e2 = acquire(tmp_path/"other","OPPOSED")
    other = study(e2)
    other.learn("XWYZ")
    other.learn("XWPQ")
    other.investigate(other.propose()[0],issuer=lambda q:issue_followup(e2,targets=q)[0])
    e3,third = generated(tmp_path/"third",monkeypatch,False)
    for data in (e,e2,e3):
        data["path"].unlink()

    def rule(source,axes,where,choose):
        axes = tuple(axes)
        panel = source.panels[axes]
        mapping = tuple((c,frozenset([(choose(c),)])) for c,n in cells(panel.receipt) if n)
        coverage = Bound(basis,"generated half-frame",where,F(1,2),F(1,2))
        return Transport(axes,panel.receipt.ref,tuple(source.meanings[a] for a in axes),
                         coverage,("cover",),mapping,F(0),"fictional reporting relation")
    x = rule(other,"XWYP",match(X='"0"'),lambda c:"yes" if c[2]!=c[3] else "no")
    w = rule(third,"XWYZ",match(W='"0"'),lambda c:"yes" if c[-1]=='"1"' else "no")
    def ask(*sources):
        return extend(s,f,field,req,slice_ref=exact_ref(o["empirical_slice"]["projection_ref"]),
                      configuration=tuple(o["alternatives"][0]["motif"]),
                      model=model,event=covered,transports=sources)["envelope"]
    assert ask((other,x)).lower==1
    assert ask((third,w)).upper==0
    # One of eight equal response configurations permits either reading.
    # On a half-frame it carries 1/16 of the whole. At a 1/8 tip it can
    # displace at most half the mass, or none of it.
    first = x.compatible[0][0]
    ambiguous = ((first,frozenset([("yes",),("no",)])),*x.compatible[1:])
    partial = ask((other,replace(x,compatible=ambiguous)))
    assert (partial.lower,partial.upper)==(F(1,2),1)
    with pytest.raises(Inconsistent):
        ask((other,x),(third,w))
    # The overlap has mass 1/4. Each instrument may miss 1/8 of the
    # whole. Both allocations at this particular tip remain feasible.
    loose = replace(x,discrepancy=F(1,4))
    rival = replace(w,discrepancy=F(1,4))
    r = ask((other,loose),(third,rival))
    assert (r.lower,r.upper)==(0,1)
    with pytest.raises(Inconsistent):
        ask((other,loose),(third,replace(w,discrepancy=F(1,5))))
    with pytest.raises(Held,match="unclassified"):
        ask((other,replace(x,compatible=x.compatible[:-1])))
    other.meanings["P"] = replace(other.meanings["P"],edition="changed")
    with pytest.raises(Held,match="source instrument"):
        ask((other,x))
