from dataclasses import replace
from fractions import Fraction as F
import pytest
from B08_ECONOMY_FIXTURE import issue_followup
from mastra.test_rivals import generated
from mastra.field import Activity,Field
from mastra.referrals import Account,Report,confront,Held


def reports(tmp_path,monkeypatch,shift):
    e,s = generated(tmp_path,monkeypatch,shift)
    for k,name in zip("YPQA",("hired","patron referral","union referral","agency referral")):
        s.meanings[k] = replace(s.meanings[k],meaning=name,edition="referral-1")
    return e,s


def account(s,*,union=False,as_of=3,direct=False):
    f = Field("market","hiring test",as_of,{"credential":0},[
        Activity("patron",0,("sponsor","worker"),"recommendation",yields={"credential":1}),
        Activity("union",0,("union","worker"),"agreement",yields={"credential":1},
                 admitted=union,admission_known_at=2),
        Activity("exam",0,("board","worker"),"exam rule",yields={"credential":1},
                 admitted=direct),
        Activity("hire",1,("firm","worker"),"terms",uses={"credential":1})])
    def r(k):
        return Report(k,s.refs[k],s.meanings[k],"applicant","same hiring round",
                      "generated one-sided reporting implication")
    return f,Account("hiring routes",f.scope,s.basis_ref,("hire",),r("Y"),
                     (("patron",r("P")),("union",r("Q"))),F(0),"generated correspondence")


@pytest.mark.parametrize("shift",[False,True])
def test_discover_route_disjunction_and_revisit(tmp_path,monkeypatch,shift):
    e,s = reports(tmp_path,monkeypatch,shift)
    strict = account(s)
    alternative = account(s,union=True)
    log=[]
    def issue(q):
        log.append(q)
        return issue_followup(e,targets=q)[0]
    trail = confront(s,[strict,alternative],offers=("YPQ","YP","YQ"),issuer=issue,jobs=2)
    a,b = trail[0].tests
    assert a.clauses==({"P"},) and b.clauses==({"P","Q"},)
    assert a.proof.selected==tuple("YP") and b.proof.selected==tuple("YPQ")
    assert trail[0].request==tuple("YP")
    a,b = trail[-1].tests
    assert a.observation[1]==(6,int(shift),int(shift))
    if shift:
        assert log==[tuple("YP"),tuple("YPQ")]
        assert b.observation[1]==(6,1,1)
        assert b.observation[2]==((('"1"','"0"','"0"'),1),)
        assert a.conclusion==b.conclusion=="CONTRADICTED"
    else:
        assert log==[tuple("YP")] and b.observation is None
        assert a.conclusion==b.conclusion=="NOT_CONTRADICTED"
    assert not trail[-1].request
    e["path"].unlink()
    final, = confront(s,[strict,alternative],offers=())
    assert [t.conclusion for t in final.tests]==[a.conclusion,b.conclusion]
    print("exchange",shift,log,a.conclusion,b.conclusion)


def test_no_implicit_reporting_or_route_authority(tmp_path,monkeypatch):
    e,s = reports(tmp_path,monkeypatch,True)
    strict = account(s)
    extra = account(s,union=True)
    uncertain = account(s,union=True,as_of=1)
    open_exam = account(s,direct=True)
    trial = confront(s,[strict,extra,uncertain,open_exam],offers=("YP",),
                     issuer=lambda q:issue_followup(e,targets=q)[0],jobs=1)
    a,b,c,d = trial[-1].tests
    assert a.conclusion=="CONTRADICTED"
    assert b.conclusion==c.conclusion=="NO_SUFFICIENT_OFFER"
    assert c.known_clauses==({"P"},) and c.clauses==({"P","Q"},)
    assert d.conclusion=="NO_NECESSARY_REPORT"
    assert s.calls==1
    f,r = extra
    partial, = confront(s,[extra],offers=("YPQ",),route_budget=1)
    assert partial.tests[0].conclusion=="UNSEARCHED_ROUTES"
    with pytest.raises(Held,match="unbound account"):
        confront(s,[(strict[0],r)],offers=())
    s.meanings["Q"] = replace(s.meanings["Q"],edition="changed subject")
    with pytest.raises(Held,match="interpretation"):
        confront(s,[extra],offers=())


def test_unavailable_and_wrong_risk_are_not_denials(tmp_path,monkeypatch):
    e,s = reports(tmp_path,monkeypatch,False)
    f,r = account(s)
    marker = r.markers[0][1]
    def substitute(k,target,reading):
        return f,replace(r,markers=(("patron",replace(marker,axis=k,target=target,reading=reading)),))
    missing = substitute("not asked",None,None)
    routed = substitute("A",s.refs["A"],s.meanings["A"])
    t, = confront(s,[missing,routed],offers=("YA","YP"))
    assert t.tests[0].unavailable==(("not asked","ABSENT_ITEM"),)
    assert t.tests[1].unavailable[0][0]=="A"
    assert all(x.conclusion=="MISSING_REPORT" for x in t.tests) and not t.request
    before,after = confront(s,[(f,r)],offers=("YP",),
                           issuer=lambda q:issue_followup(e,targets=q,risk="S")[0],jobs=1)
    assert before.request==tuple("YP") and after.held and not after.request
    assert after.tests[0].conclusion=="NO_SUFFICIENT_OFFER"
    assert not s.acquired and len(s.panels)==2


def test_union_route_can_save_one_position_without_a_new_survey(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire
    from mastra.test_cycle import study
    e = acquire(tmp_path,"OPPOSED")
    s = study(e)
    for k,name in zip("YPQ",("hired","patron referral","union referral")):
        s.meanings[k] = replace(s.meanings[k],meaning=name,edition="referral-2",contrast="")
    s.learn("XWYZ")
    s.learn("XWPQ")
    def local(union,at,x="0",tolerance=F()):
        f,r = account(s,union=union,as_of=at)
        return f,replace(r,position=(("X",'"'+x+'"'),("W",'"0"')),tolerance=tolerance)
    # A pooled patron-only claim is decidable by YP. A generic answer
    # to YP cannot decide the local claim, but complete opposition can.
    cases = [account(s),local(True,1),local(True,3),local(False,3),local(True,3,x="1")]
    before,after = confront(s,cases,offers=("YP","XWYPQ"),jobs=1,
                            issuer=lambda q:issue_followup(e,targets=q)[0])
    assert before.request==tuple("YP")
    assert before.tests[1].proof.selected==tuple("XWYPQ")
    assert [t.conclusion for t in after.tests[1:]]==[
        "REPORT_OR_ACCESS_UNRESOLVED","NOT_CONTRADICTED","CONTRADICTED","CONTRADICTED"]
    assert s.calls==1 and not after.request
    # In XW=00, the authorization of the union route is decisive. In
    # XW=10, two reports can be denied together and opening it is insufficient.
    e["path"].unlink()
    replay, = confront(s,cases,offers=())
    assert replay.grounds==after.grounds and not replay.request


def test_unnamed_local_failure_under_pooled_tolerance(tmp_path,monkeypatch):
    from mastra.referrals import Search
    e,s = reports(tmp_path,monkeypatch,True)
    f,r = account(s)
    search = Search(tuple("XWYZ"),s.positions,tuple(s.meanings[k] for k in s.positions),
                    "generated limit applies separately to each position")
    a = replace(r,tolerance=F(1,4),search=search)
    trail = confront(s,[(f,a)],offers=("YP","XWYP"),jobs=2,
                     issuer=lambda q:issue_followup(e,targets=q)[0])
    assert [row.request for row in trail]==[tuple("YP"),tuple("XWYP"),None]
    pooled = trail[1].tests[0]
    assert pooled.conclusion=="NOT_CONTRADICTED"
    assert any(b.conclusion=="UNRESOLVED" for b in pooled.branches)
    root = trail[-1].tests[0]
    assert root.atlas.complete and len(root.branches)==8
    assert root.observation[1]==(6,1,1)
    local, = [b for b in root.branches if b.conclusion=="CONTRADICTED"]
    assert local.account.position==(("X",'"1"'),("W",'"1"'))
    assert local.observation[1]==(3,1,1)
    # Both single-axis branches pass at the tolerance boundary.
    assert all(b.conclusion=="NOT_CONTRADICTED" for b in root.branches
               if len(b.account.position)==1)
    limited = replace(a,search=replace(search,budget=2))
    out, = confront(s,[(f,limited)],offers=())
    assert not out.tests[0].atlas.complete and len(out.tests[0].branches)==1
    s.meanings["W"] = replace(s.meanings["W"],edition="revised")
    with pytest.raises(Held,match="conditional reporting scope"):
        confront(s,[(f,a)],offers=())
