"""B127 positive scientific owner controls; generated physical input only.

Uses incumbent B08 I03/S04 and the actual B124 Study methods, not a substitute
Study, a fabricated panel or direct invocation of pure numerical kernels.
Requires the optional generated_rows fixture patch.
"""
from dataclasses import replace
from fractions import Fraction as F
import pytest
from B08_ECONOMY_FIXTURE import acquire, issue_followup
from mastra.test_cycle import study
from mastra.families import Held
from B85_RETAINED_CONTEXT_TRANSFER import Correspondence, Request, align
from B86_FROZEN_CONTEXT_LAWS import FrozenLaw, LocalClaim
from B89_REFINEMENT_RIVALS import compile
from B78_COMPOSITION_TRANSFER import Interval
from B99_FROZEN_QUANTITATIVE_BANDS import Band
from test_B94_RETAINED_REFINEMENT_CYCLE import fixture
from test_B99_FROZEN_QUANTITATIVE_BANDS import setup, GRID

PHYSICAL=tuple("XWYZPQAB")
# Distinct source roles mapped onto B08 native question identifiers.
REFINEMENT=dict(zip("CDENKXY",("X","W","Z","Q","A","Y","P")))
CALIBRATION=dict(zip("CKXY",("X","W","Y","P")))


def owner(path, name, rows, axes, mapping):
    path.mkdir()
    assert set(mapping)==set(axes)
    physical=[]
    for r,n in rows:
        by={mapping[a]:v for a,v in zip(axes,r)}
        physical.extend([tuple(by.get(a,0) for a in PHYSICAL)]*n)
    e=acquire(path,edition_suffix="-B127-"+name,generated_rows=tuple(physical))
    s=study(e)
    roles=tuple(mapping[a] for a in axes)
    product,_,_=issue_followup(e,targets=roles)
    s.acquired.append(product)
    p=s.learn(roles)
    e["path"].unlink()
    read=s._scientific_panel(p.axes)
    assert sum(n for _,n in read[1])==sum(n for _,n in rows)
    return s,p,read


def domains(owner,roles):
    _,p,read=owner
    return {a:tuple(sorted({row[p.axes.index(a)] for row,_ in read[1]}))
            for a in roles}


def request(left,right,roles,d):
    s,p,read=left;t,q,v=right
    x=Correspondence(read[0],v[0],
        tuple((a,a,tuple((z,z) for z in d[a])) for a in roles),
        "generated physical control correspondence, not empirical equivalence")
    return Request(t,q.axes,x)


def test_forced_positive_retained_refinement_and_adverse_validation(tmp_path):
    from test_B87_CONTEXT_REFINEMENT import AX
    # Positive training and revision, adverse validation. Pure kernel oracle
    # is test_B94's adverse fixture; the reader here receives physical rows.
    data=fixture(True)
    ss=[owner(tmp_path/f"r{i}",f"r{i}",f.rows,AX,REFINEMENT)
        for i,f in enumerate(data)]
    features=tuple(REFINEMENT[a] for a in "CDN")
    extras=(REFINEMENT["E"],)
    block,exposure,outcome=(REFINEMENT[a] for a in "KXY")
    roles=features+extras+(block,exposure,outcome)
    d=domains(ss[0],roles)
    s,p,read=ss[0]
    q=s.receive_refinement_cycle(p.axes,read[0],
        tuple(f.name for f in data),tuple(request(ss[0],v,roles,d) for v in ss[1:]),
        features,extras,block,exposure,outcome,d,(d[exposure][1],),(d[outcome][1],),
        training_options={"max_order":2,"scope_budget":6},
        revision_options={"max_order":1,"scope_budget":1})
    assert q["status"]=="ASSESSED"
    assert q["training"]["law"].context==features[:2]
    assert q["revision"]["proposals"][0].scope==features[:2]+extras
    labels={r.name:v for r,v,_,_ in q["validation"]["classification"]}
    assert labels["parent:local"]=="NECESSARY"
    assert labels["refinement0:local"]=="IMPOSSIBLE"
    assert labels["refinement0:reversed"]=="NECESSARY"
    assert q["observed_complete_case_n"]==tuple(f.observed_n for f in data)
    assert all(s.calls==0 for s,_,_ in ss)


def test_forced_verified_calibration_and_nonempty_retrospective(tmp_path):
    from test_B99_FROZEN_QUANTITATIVE_BANDS import AX
    _,a,b=setup()
    ss=[owner(tmp_path/f"c{i}",f"c{i}",rows,AX,CALIBRATION)
        for i,rows in enumerate((a,b,a,b))]
    ctx,block,exposure,outcome=(CALIBRATION[a] for a in "CKXY")
    roles=(ctx,exposure,outcome)
    # One target state is genuinely absent in the left source frame.
    # Obtain the declared binary test domain from the union of qualified
    # observed states in both retained products, not a made-up denominator.
    d={r:tuple(sorted(set(domains(ss[0],(r,))[r]) |
                           set(domains(ss[1],(r,))[r]))) for r in roles+(block,)}
    assert all(len(d[r])==2 for r in roles+(block,))
    g=compile(FrozenLaw(("model0","model1"),"generated test premise",(ctx,),
        exposure,outcome,tuple((r,d[r]) for r in roles),
        (d[exposure][1],),(d[outcome][1],),
        tuple(LocalClaim((v,),"ZERO",Interval(F(),F()),()) for v in d[ctx]),
        F(),()),())["grammar"]
    def pair(i,rs):
        s,p,read=ss[i]
        return s,p.axes,read[0],request(ss[i],ss[i+1],rs,d)
    cal=pair(0,roles+(block,));val=pair(2,roles)
    s=cal[0]
    def run(receipt=None):
        return s.receive_quantitative_calibration(cal[1],cal[2],cal[3],*val,
            g,block,d[block],GRID,receipt=receipt)
    q=run()
    assert q["status"]=="VERIFIED" and q["observed_n"]==(32,)*4
    assert len(q["receipt"].cycle.frozen.bands)==3
    assert all(v=="NECESSARY" for k,v in q["validation"] if k.endswith(":inside"))
    assert run(q["receipt"])["validation"]==q["validation"]
    c=q["receipt"]; frozen=c.cycle.frozen
    with pytest.raises(Held):
        run(replace(c,cycle=replace(c.cycle,frozen=replace(frozen,bands=frozen.bands[:-1]))))
    # True nominal row (C=0, X=0, Y=0), two withheld outcome observations.
    # This is simulated withholding of known physical counts, not missingness.
    t,p,read=ss[3]
    row=(d[ctx][0],d[exposure][0],d[outcome][0])
    x=val[3].correspondence
    counts,n=align(read[1],p.axes,roles,dict(g.domains),x)
    assert dict(counts)[row]>=2
    left,lp,lpin,req=val
    r=left.retrospective_quantitative_inquiry(lp,lpin,req,frozen,
        withholding=((),((row,(outcome,),2),)),
        field_costs={a:F(1) for a in roles},sizes=(1,),max_order=1,depth=2)
    assert r["status"]=="SETTLED" and r["history"]
    assert 0<r["state"]["spent_cost"]<=2
    assert r["truth"]==r["state"]["labels"]
    assert tuple(sum(n for _,n in frame) for frame in r["masked"])==(32,32)
    assert all(s.calls==0 for s,_,_ in ss)
