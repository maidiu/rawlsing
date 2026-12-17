from itertools import product
import pytest
import A20_TEMPORAL_JOINT_COURT as a
from rawlsing_next.pre553_empirical_objects import canonical_json
from mastra.history import Regime, backfill
from mastra.families import Event, Held, Inconsistent, match


def test_same_anchors_different_conversion_and_pre_anchor_history():
    l = a.from_counts("LEFT",{(0,0):2,(0,1):2})
    r = a.from_counts("RIGHT",{(0,0):2,(0,1):2})
    scope,ts = a.scope((0,1),1)
    _,p,reg = a.qualify(l,r,scope,ts)
    compare = lambda: a.compare(l,r,scope,p,reg)
    domain = tuple(canonical_json([[str(j)],[str(i)]]) for j,i in product(range(2),repeat=2))
    times = dict.fromkeys(("prior","left","middle","right"),domain)
    free = frozenset(product(domain,repeat=2))
    same = frozenset(zip(domain,domain))
    rupture = frozenset((s,domain[0]) for s in domain)
    def solve(first,second,last,event,given=match(),fn=compare):
        rules = [Regime(before,after,edge,"external scenario "+str(i))
                 for i,(before,after,edge) in enumerate(zip(times,list(times)[1:],(first,second,last)))]
        return backfill(fn,premise="hypothetical closed configuration paths",times=times,
                        left="left",right="right",regimes=rules,event=event,given=given)["answer"]
    change = Event(("left","right"),free-same)
    q = solve(free,free,free,change)
    assert (q.lower,q.upper)==(0,1)
    assert solve(free,same,same,change).upper==0
    earlier = match(prior=domain[1])
    assert solve(same,same,same,earlier,match(right=domain[1])).lower==1
    assert solve(same,rupture,free,earlier,match(right=domain[1])).lower==0
    assert solve(free,rupture,free,match(middle=domain[1])).upper==0
    with pytest.raises(Inconsistent):
        solve(free,rupture,same,change)
    _,bad,registry = a.qualify(l,r,scope,ts,fail=(a.C.CANDIDATE_MINIMUM_SURFACES[0],))
    with pytest.raises(Held):
        solve(same,same,same,change,fn=lambda:a.compare(l,r,scope,bad,registry))


def renewal(*,inform=1,unequal=False,years=3):
    from mastra.field import Field, Activity
    from mastra.horizon import Horizon, Notice
    from mastra.history import Setting
    l = a.from_counts("LEFT",{(0,0):1,(0,1):7} if unequal else {(0,0):2,(0,1):2})
    r = a.from_counts("RIGHT",{(0,0):7,(0,1):1} if unequal else {(0,0):2,(0,1):2})
    scope,ts = a.scope((0,1),1)
    _,p,reg = a.qualify(l,r,scope,ts)
    compare = lambda: a.compare(l,r,scope,p,reg)
    domain = tuple(canonical_json([[str(j)],[str(i)]]) for j,i in product(range(2),repeat=2))
    times = dict.fromkeys(("left",*(str(n) for n in range(years-2)),"right"),domain)
    free = frozenset(product(domain,repeat=2))
    same = frozenset(zip(domain,domain))
    anchors = ("left","right")
    events = (Event(anchors,same),Event(anchors,free-same))
    # Simulated institutional relation only. Matching endpoints and changed
    # endpoints face different credential renewal requirements by assumption.
    fields = []
    for credential in ("local","transfer"):
        fields.append(Field("district",credential,2,{"fee":1,"local":0,"transfer":0},[
            Activity(k,0,("board",),"registration",uses={"fee":1},yields={k:1})
            for k in ("local","transfer")]+[
            Activity("entry",1,("school",),"recognition",requires={credential:1})]))
    h = Horizon(fields,dict(local="board",transfer="board",entry="school"),
                [Notice(inform,"board","qualification notice",("keep","replace")),
                 Notice(1,"school","arrival check",("keep","replace"))],
                correspondence="counterfactual credential system")
    settings = tuple(Setting(f.scope,e,(("entry",),),"modeled endpoint relation")
                     for f,e in zip(fields,events))
    regimes = tuple(Regime(before,after,free,"open path")
                    for before,after in zip(times,list(times)[1:]))
    return dict(compare=compare,horizon=h,settings=settings,times=times,
                premise="modeled path calibration",left="left",right="right",
                regimes=regimes,lottery_warrant="alternative allocations before path known")


def test_conditional_reach_under_unknown_turnover():
    from fractions import Fraction as F
    from mastra.history import guarantee
    late = renewal(years=24)
    output = guarantee(**late)
    r = output["answer"]
    assert not output["may_be_undefined"] and output["local_cells"]==22*4**3+4**2+4
    assert r.value==F(1,2) and r.adverse==(F(1,2),F(1,2))
    assert r.success_by_setting==(F(1,2),F(1,2))
    assert r.populations==2
    print("robust reach",r.value,"model periods",24,"cells",output["local_cells"],
          "courses",r.columns,"adverse candidates",r.populations)
    assert guarantee(**renewal(inform=0))["answer"].value==1
    with pytest.raises(Held,match="population budget"):
        guarantee(**renewal(),population_budget=1)
    # Endpoint masses now force at least 3/4 to change, even though
    # the point trajectory of any particular applicant remains unknown.
    changed = guarantee(**renewal(unequal=True))["answer"]
    assert changed.value==F(3,4) and changed.success_by_setting==(0,1)
    assert changed.adverse==(F(1,4),F(3,4))
    # Requiring state persistence at every step leaves no turnover
    # branch. Same observed margins, different path premise.
    from dataclasses import replace
    fixed = renewal()
    diagonal = fixed["settings"][0].condition.cells
    fixed["regimes"] = tuple(replace(x,allowed=diagonal,warrant="rigid reproduction")
                             for x in fixed["regimes"])
    kept = guarantee(**fixed)
    assert kept["live"]==(0,) and kept["answer"].value==1
    absent = guarantee(**fixed,given=fixed["settings"][1].condition)
    assert absent["answer"] is None and absent["may_be_undefined"]


def test_partition_and_conditioning_do_not_leak_future():
    from dataclasses import replace
    from mastra.history import guarantee
    args = renewal()
    keep,change = args["settings"]
    for invalid in (keep.condition,match(),Event(("left",),frozenset())):
        with pytest.raises(Held,match="gap or overlap"):
            guarantee(**{**args,"settings":(keep,replace(change,condition=invalid))})
    out = guarantee(**args,given=change.condition)
    assert out["may_be_undefined"] and out["live"]==(0,1)
    assert out["answer"].value==1
    # Even when studying only changers, every strategy must register
    # identically before the notice in both possible contexts.
    for p,(left,right) in out["answer"].lottery:
        assert "transfer" in left and "transfer" in right
