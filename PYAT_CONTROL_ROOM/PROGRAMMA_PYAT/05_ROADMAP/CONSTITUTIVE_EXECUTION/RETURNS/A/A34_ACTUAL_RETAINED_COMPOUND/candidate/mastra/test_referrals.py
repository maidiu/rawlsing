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


def successor_cases(s):
    from mastra.referrals import HistoricalAccount
    from mastra.test_succession import stage,joint
    old = stage(Field("market","before",2,{"ticket":0},[
        Activity("early",0,("board",),"unmarked entrance",yields={"ticket":1}),
        Activity("patron",2,("patron",),"sponsorship",yields={"ticket":1}),
        Activity("hire",3,("firm",),"hire",uses={"ticket":1})]),0,"firm")

    def case(union=False,direct=False,missed=True):
        rules = [Activity("sponsor",2,("patron",),"renewal",yields={"pass":1}),
                 Activity("appoint",3,("firm",),"terms",uses={"pass":1})]
        if union:
            rules.append(Activity("delegate",2,("union",),"agreement",yields={"pass":1}))
        if direct:
            rules.append(Activity("exam",2,("agency",),"new exam",yields={"pass":1}))
        later = stage(Field("market","after",3,{"pass":0},rules),1,"board")
        before = replace(old,records=(replace(old.records[0],decisions=(("early",False),)),)) if missed else old
        rev = joint(before,later,(("patron","sponsor" if not direct else None),
                                 ("hire","appoint")),(("pass","ticket"),))
        history = HistoricalAccount(rev)
        def report(k):
            return Report(k,s.refs[k],s.meanings[k],"applicant","reformed round",
                          "generated successor reporting rule")
        markers = (("sponsor",report("P")),)
        if union:
            markers += (("delegate",report("Q")),)
        return history,Account("successor",history.scope,s.basis_ref,("appoint",),report("Y"),
                               markers,F(0),"all compatible successor appointments")
    return case(),case(union=True),case(direct=True),case(missed=False)


@pytest.mark.parametrize("shift",[False,True])
def test_hiring_after_succession(tmp_path,monkeypatch,shift):
    from mastra.inquiry import Study
    e,s = reports(tmp_path,monkeypatch,shift)
    _,template = account(s)
    cases = successor_cases(s)
    with pytest.raises(Held,match="unbound account"):
        confront(s,[(cases[0][0],template)],offers=())
    log = []
    def issue(q):
        log.append(q)
        return issue_followup(e,targets=q)[0]
    trail = confront(s,cases,offers=("YPQ","YP","YQ"),issuer=issue,jobs=2)
    a,b,c,d = trail[0].tests
    assert a.clauses==({"P"},) and b.clauses==({"P","Q"},)
    assert c.conclusion==d.conclusion=="NO_NECESSARY_REPORT"
    assert log==[tuple("YP")]+([tuple("YPQ")] if shift else [])
    assert s.calls==len(log)
    a,b,c,d = trail[-1].tests
    assert a.conclusion==b.conclusion==("CONTRADICTED" if shift else "NOT_CONTRADICTED")
    assert a.observation[1]==(6,int(shift),int(shift))
    assert (b.observation[1]==(6,1,1)) if shift else (b.observation is None)
    e["path"].unlink()
    cold = Study(s.cold,s.basis_ref,s.refs,s.meanings,s.positions)
    cold.acquired.extend(s.acquired)
    for axes in s.panels:
        cold.learn(axes)
    replay, = confront(cold,cases,offers=())
    assert replay.grounds==trail[-1].grounds and cold.calls==0
    assert [(t.clauses,t.observation,t.conclusion) for t in replay.tests]==[
        (t.clauses,t.observation,t.conclusion) for t in trail[-1].tests]
    limited, = confront(cold,cases[1:2],offers=(),route_budget=1)
    assert limited.tests[0].conclusion=="UNSEARCHED_ROUTES"
    cold.meanings["Q"] = replace(cold.meanings["Q"],edition="new population")
    with pytest.raises(Held,match="interpretation"):
        confront(cold,cases[1:2],offers=())


def test_successor_reports_across_archival_cases():
    from mastra.field import Record
    from mastra.referrals import HistoricalAccount
    from mastra.test_succession import stage,joint
    old = Field("ward","old",1,{"pass":0},[
        Activity("early",0,("board",),"old gate",yields={"pass":1})])
    start = stage(old,0,"office")
    miss = replace(start.records[0],decisions=(("early",False),))
    start = replace(start,fields=(old,old),records=(miss,start.records[0]))
    later = Field("ward","new",2,{"pass":0},[
        Activity("test",1,("union",),"qualification",yields={"pass":1}),
        Activity("hire",2,("firm",),"entry",uses={"pass":1})])
    end = stage(later,1,"office")
    failed = replace(end.records[0],decisions=(("test",False),))
    end = replace(end,fields=(later,later),records=(end.records[0],failed))
    def check(given):
        return HistoricalAccount(joint(start,end,(),(("pass","pass"),),given=given))
    all_rows = check(())
    both = all_rows.options(("hire",),budget=2)
    assert both.origins==(0,1) and both.exhaustive
    assert {r.activities for r in both.routes}=={frozenset(("early","hire")),frozenset(("test","hire"))}
    assert not all_rows.options(("hire",),budget=1).exhaustive
    early = Record(old.scope,0,(("early",True),),"private file")
    specific = check((early,))
    assert specific.scope!=all_rows.scope
    one = specific.options(("hire",),budget=1)
    assert one.origins==(1,) and one.exhaustive and one.routes[0].activities=={"early","hire"}
    with pytest.raises(ValueError,match="positive route"):
        specific.options(("hire",),budget=0)


def test_successor_local_cover(tmp_path,monkeypatch):
    from mastra.referrals import Search
    from mastra.inquiry import Study
    e,s = reports(tmp_path,monkeypatch,True)
    search = Search(tuple("XWYZ"),s.positions,tuple(s.meanings[k] for k in s.positions),
                    "generated quarter limit separately at each position")
    cases = [(f,replace(a,tolerance=F(1,4),search=search)) for f,a in successor_cases(s)]
    log = []
    def issue(q):
        log.append(q)
        return issue_followup(e,targets=q)[0]
    menu = ("YP","YPQ","XWYP","XWYPQ")
    cheap, = confront(s,cases,offers=menu)
    assert cheap.request==tuple("YP")
    start,final = confront(s,cases,offers=menu,issuer=issue,jobs=1,cover=True)
    assert log==[tuple("XWYPQ")] and start.request==log[0] and s.calls==1
    assert not final.request
    for root in final.tests[:2]:
        assert root.observation[1]==(6,1,1) and root.conclusion=="NOT_CONTRADICTED"
        assert root.atlas.complete and len(root.branches)==8
        local, = [b for b in root.branches if b.conclusion=="CONTRADICTED"]
        assert local.account.position==(("X",'"1"'),("W",'"1"'))
        assert local.observation[1]==(3,1,1)
        assert all(b.conclusion=="NOT_CONTRADICTED" for b in root.branches
                   if len(b.account.position)==1)
    assert all(t.conclusion=="NO_NECESSARY_REPORT" and not t.branches for t in final.tests[2:])
    e["path"].unlink()
    cold = Study(s.cold,s.basis_ref,s.refs,s.meanings,s.positions)
    cold.acquired.extend(s.acquired)
    for panel in ("XWYZ","XWPQ"):
        cold.learn(panel)
    planned,replayed = confront(cold,cases,offers=menu,cover=True)
    assert planned.request==log[0] and cold.calls==0 and not replayed.request
    assert replayed.grounds==final.grounds
    assert [[b.observation for b in t.branches] for t in replayed.tests]==[
        [b.observation for b in t.branches] for t in final.tests]


@pytest.mark.parametrize("shift",[False,True])
def test_successor_measurement_economy(tmp_path,monkeypatch,shift):
    from mastra.inquiry import Study
    from mastra.predict import cells
    from mastra.referrals import Search
    e,s = reports(tmp_path,monkeypatch,shift)
    search = Search(tuple("XWYZ"),s.positions,tuple(s.meanings[k] for k in s.positions),
                    "quarter limit at each position")
    cases = [(f,replace(a,tolerance=F(1,4),search=search)) for f,a in successor_cases(s)]
    menu = ("YP","YPQ","XWYP","XWYPQ")

    def fresh():
        t = Study(s.cold,s.basis_ref,s.refs,s.meanings,s.positions)
        for panel in s.panels:
            t.learn(panel)
        return t

    def run(name,cover):
        t = fresh()
        output = tmp_path/name
        output.mkdir()
        jobs = []
        def issue(q):
            product,_,elapsed = issue_followup(dict(e,products=output),targets=q)
            jobs.append((q,elapsed))
            return product
        trail = confront(t,cases,offers=menu,issuer=issue,jobs=4,cover=cover)
        assert t.calls==len(jobs) and not trail[-1].request
        sizes = [(''.join(q),len(cells(t.panels[q].receipt))) for q,_ in jobs]
        print("shift",shift,name,sizes,"publisher seconds",sum(dt for _,dt in jobs))
        assert trail[0].grounds==tuple(p.receipt.ref for p in s.panels.values())
        return t,trail[-1],sizes

    adaptive,a,small = run("individual",False)
    _,b,wide = run("shared",True)
    def answers(r):
        return [(t.account.position,t.conclusion,t.clauses) for root in r.tests
                for t in (root,*root.branches)]
    assert answers(a)==answers(b)
    assert wide==[("XWYPQ",32)] and small[0]==("YP",4)
    assert small==[("YP",4)]+([("XWYP",16)] if shift else [])
    assert a.spent==sum(n for _,n in small) and b.spent==32
    assert all(t.conclusion!="UNRESOLVED" for t in a.tests)
    # With a single 16-cell job available the planner can choose a partial
    # cover. Check the actual result, not just the initial bound.
    bounded = fresh()
    destination = tmp_path/"bounded"
    destination.mkdir()
    def acquire(q):
        return issue_followup(dict(e,products=destination),targets=q)[0]
    plan = confront(bounded,cases,offers=menu,issuer=acquire,jobs=1,cover=True,fresh_cells=16)
    assert plan[0].request==tuple("XWYP") and (tuple("XWYPQ"),32) in plan[0].deferred
    assert bounded.calls==1 and plan[-1].spent==16
    assert answers(plan[-1])==answers(a)
    # A retained smaller answer should take precedence over fresh issuance.
    t = fresh()
    t.acquired.append(adaptive.acquired[0])
    e["path"].unlink()
    reused = confront(t,cases,offers=menu,cover=True,fresh_cells=0)
    assert reused[0].request==tuple("YP") and t.calls==0
    assert reused[-1].spent==0 and not reused[-1].request
    assert bool(reused[-1].deferred)==shift
    assert any(b.conclusion=="UNRESOLVED" for r in reused[-1].tests for b in r.branches)==shift
    if not shift:
        assert answers(reused[-1])==answers(a)
    else:
        missing = confront(t,cases,offers=("YP",),cover=True)[-1]
        assert any(t.conclusion=="NO_SUFFICIENT_OFFER" for t in missing.tests[1].branches)


def test_rejected_joint_spends_budget_and_preserves_fallback(tmp_path,monkeypatch):
    e,s = reports(tmp_path,monkeypatch,True)
    accounts = successor_cases(s)[:2]
    log = []
    def issue(q):
        log.append(q)
        return issue_followup(e,targets=q,risk="S" if len(q)==3 else "R")[0]
    rounds = confront(s,accounts,offers=("YP","YPQ"),cover=True,jobs=2,
                      fresh_cells=12,issuer=issue)
    assert log==[tuple("YPQ"),tuple("YP")]
    assert [r.spent for r in rounds]==[0,8,12]
    assert rounds[1].held[0][0]==tuple("YPQ")
    assert len(s.acquired)==1 and s.calls==2
    assert [t.conclusion for t in rounds[-1].tests]==["CONTRADICTED","NO_SUFFICIENT_OFFER"]
    assert tuple("YPQ") not in s.panels
    with pytest.raises(ValueError,match="cell budget"):
        confront(s,accounts,offers=("YPQ",),fresh_cells=-1)


def test_budgeted_joint_portfolio():
    from itertools import combinations
    from mastra.referrals import _portfolio
    pending = tuple(map(tuple,"ABCDEF"))
    menu = tuple(map(tuple,("ABCD","ABE","CDF","A","B","C","D","E","F")))
    cost = lambda q:(2**len(q),len(q))
    # Greedy ABCD wins four immediately but cannot cover both E and F
    # in the remaining job. Two three-axis queries cover all six.
    assert _portfolio(pending,menu,cost,2,24)==menu[1:3]
    for jobs,budget in ((1,16),(2,10),(2,15),(2,None),(3,10),(2,1)):
        def score(plan):
            axes = set().union(*plan)
            return sum(axes.issuperset(p) for p in pending),-len(plan),-sum(cost(q)[0] for q in plan)
        oracle = max(score(plan) for j in range(jobs+1) for plan in combinations(menu,j)
                     if budget is None or -score(plan)[2]<=budget)
        assert score(_portfolio(pending,menu,cost,jobs,budget))==oracle


def test_joint_margin(tmp_path,monkeypatch):
    import B08_ECONOMY_FIXTURE as fixture
    from types import SimpleNamespace
    from mastra.test_cycle import study
    from time import perf_counter
    pd = fixture.pd
    def frame(rows,columns):
        for i,row in enumerate(rows):
            j = i%4
            row[2:6] = [str(int(v)) for v in (j<2,False,j==0,j==1)]
        return pd.DataFrame(rows,columns=columns)
    with monkeypatch.context() as m:
        make = fixture._fixture
        m.setattr(fixture,"_fixture",lambda tag:make(tag+"-exclusive"))
        m.setattr(fixture,"pd",SimpleNamespace(DataFrame=frame))
        e = fixture.acquire(tmp_path)
    s = study(e)
    s.learn("XWYZ")
    s.learn("XWPQ")
    for k,name in zip("YPQ",("hired","patron referral","union referral")):
        s.meanings[k] = replace(s.meanings[k],meaning=name,edition="exclusive")
    f,a = account(s,union=True)
    calls = []
    def issue(q):
        start = perf_counter()
        product = issue_followup(e,targets=q)[0]
        calls.append((q,perf_counter()-start))
        return product
    def run(jobs,cells):
        return confront(s,[(f,a)],offers=("YP","YQ"),jobs=jobs,issuer=issue,
                        fresh_cells=cells,package_budget=16)
    old, = confront(s,[(f,a)],offers=("YP","YQ"),cover=True)
    assert old.tests[0].conclusion=="NO_SUFFICIENT_OFFER"
    assert run(1,8)[0].request is None and run(2,7)[0].request is None and not calls
    start = perf_counter()
    first,second,last = run(2,8)
    print("joint margins",calls,"wall",perf_counter()-start,"proof cells",first.tests[0].proof.cells)
    assert first.plan==(tuple("YP"),tuple("YQ"))
    assert second.plan==(tuple("YQ"),)
    assert last.spent==8 and last.tests[0].conclusion=="NOT_CONTRADICTED"
    assert last.tests[0].observation is None
    assert len(calls)==2
    comparison = study(e)
    comparison.meanings.update(s.meanings)
    comparison.learn("XWYZ")
    comparison.learn("XWPQ")
    start = perf_counter()
    joint,observed = confront(comparison,[(f,a)],offers=("YP","YQ","YPQ"),
                              issuer=issue,jobs=2,fresh_cells=8,package_budget=16)
    print("single joint",calls[-1],"wall",perf_counter()-start)
    assert joint.plan==(tuple("YPQ"),)
    assert observed.spent==8 and observed.tests[0].observation[1]==(8,0,0)
    assert observed.tests[0].conclusion==last.tests[0].conclusion
    e["path"].unlink()
    replay, = run(0,0)
    assert replay.spent==0 and replay.tests[0].conclusion=="NOT_CONTRADICTED"


def test_joint_margin_retained_actual_answer(tmp_path,monkeypatch):
    e,s = reports(tmp_path,monkeypatch,False)
    a = account(s,union=True)
    before, = confront(s,[a],offers=("YP",),package_budget=16)
    assert before.tests[0].conclusion=="NO_SUFFICIENT_OFFER"
    s.acquired.append(issue_followup(e,targets=tuple("YP"))[0])
    e["path"].unlink()
    pending,after = confront(s,[a],offers=("YP",),package_budget=16,fresh_cells=0)
    assert pending.request==tuple("YP")
    assert after.tests[0].conclusion=="NOT_CONTRADICTED"
    assert after.spent==0 and after.tests[0].observation is None


@pytest.mark.parametrize("district",range(4))
def test_adaptive_screen(tmp_path,monkeypatch,district):
    import B08_ECONOMY_FIXTURE as fixture
    from types import SimpleNamespace
    from mastra.test_cycle import study
    from time import perf_counter
    pd = fixture.pd
    def frame(rows,columns):
        for i,row in enumerate(rows):
            region,j = divmod(i,4)
            row[2:5] = [str(int(region==k and j==0)) for k in range(3)]
            row[5] = "0"
            row[6] = str(int(region==district and j==0))
        return pd.DataFrame(rows,columns=columns)
    with monkeypatch.context() as m:
        make = fixture._fixture
        m.setattr(fixture,"_fixture",lambda tag:make(tag+"-screen-"+str(district)))
        m.setattr(fixture,"pd",SimpleNamespace(DataFrame=frame))
        e = fixture.acquire(tmp_path)
    s = study(e)
    s.learn("XWYZ")
    s.learn("XWPQ")
    s.acquired.append(issue_followup(e,targets=("A","Q"))[0])
    s.learn("AQ")
    def report(k):
        return Report(k,s.refs[k],s.meanings[k],"applicant","one term","generated channel")
    for k,label in zip("AYZP",("hired","guild","school","patron")):
        s.meanings[k]=replace(s.meanings[k],meaning=label,edition="pilot")
    f = Field("town","period",1,{"seal":0},[
        *(Activity(k,0,("applicant",k),"generated offer",yields={"seal":1}) for k in "YZP"),
        Activity("hire",1,("applicant","hall"),"generated charter",uses={"seal":1})])
    a = Account("access",f.scope,s.basis_ref,("hire",),report("A"),
                tuple((k,report(k)) for k in "YZP"),F(0),"generated")
    log = []
    def issue(q):
        log.append(q)
        return issue_followup(e,targets=q)[0]
    args = dict(offers=("AY","AZ","AP","AXWQ"),issuer=issue,jobs=2,
                fresh_cells=20,package_budget=32)
    fixed, = confront(s,[(f,a)],**args)
    assert fixed.request is None and not log
    start = perf_counter()
    path = confront(s,[(f,a)],adaptive=True,**args)
    print("pilot",district,log,perf_counter()-start,flush=True)
    assert log==[tuple("AXWQ")]+([("A","YZP"[district])] if district<3 else [])
    assert path[-1].spent==(20 if district<3 else 16)
    assert path[-1].tests[0].conclusion==("NOT_CONTRADICTED" if district<3 else "CONTRADICTED")
    assert all(p.obstruction for p in path[0].pilots[:-1])
    assert not path[0].pilots[-1].obstruction


def test_funding_news_changes_practical_security_without_rewriting_evidence(tmp_path,monkeypatch):
    from mastra.succession import (identity,Succession,FundingAlternatives,
                                  PayerNotice,common_funding,revise)
    from mastra.referrals import HistoricalAccount
    from mastra.test_succession import stage,assess
    e,s = reports(tmp_path,monkeypatch,True)
    _,template = account(s)
    before = stage(Field("market","first",1,{"rent":1,"dues":1},[
        Activity("paid",1,("worker",),"lease",uses={"rent":1})]),1,"worker",
        facts=(("paid",True),))
    after = stage(Field("market","second",2,{"left":0,"right":0,"ticket":0},[
        Activity("patron",3,("patron",),"sponsorship",uses={"left":1},yields={"ticket":1}),
        Activity("union",3,("union",),"agreement",uses={"right":1},yields={"ticket":1}),
        Activity("hire",4,("firm",),"terms",uses={"ticket":1})]),2,"desk")
    terms = tuple(Succession(identity(before),identity(after),(),
                             (("left",l),("right",r),("ticket",None)),(),
                             "generated terms "+l) for l,r in (("dues","rent"),("rent","dues")))
    evidence = (*before.records,*after.records,*terms)
    def rival(messages):
        arrangement = FundingAlternatives(terms,messages,"same hiring desk")
        return common_funding(before,after,arrangement,admitted=(*evidence,arrangement))
    private = rival(())
    posted = rival((PayerNotice("left","desk",3,"certified payer bulletin"),))
    roles = {"worker":[("hire",)]}
    assert assess(private,roles).security.guaranteed_same==0
    assert assess(posted,roles).security.guaranteed_same==1

    def claim(revision):
        h = HistoricalAccount(revision)
        return h,replace(template,scope=h.scope,warrant="same report implications under both contracts")
    single = claim(revise(before,after,terms[0],admitted=evidence))
    hidden,public = claim(private),claim(posted)
    with pytest.raises(Held,match="unbound account"):
        confront(s,[(public[0],hidden[1])],offers=())
    initial,final = confront(s,[single,hidden],offers=("YP","YPQ"),cover=True,
                             jobs=1,fresh_cells=8,issuer=lambda q:issue_followup(e,targets=q)[0])
    assert initial.request==tuple("YPQ") and final.spent==8 and s.calls==1
    one,both = final.tests
    assert one.clauses==({"P"},) and both.clauses==({"P","Q"},)
    assert both.access.origins==(0,1) and both.observation[1]==(6,1,1)
    e["path"].unlink()
    replay, = confront(s,[public],offers=(),fresh_cells=0)
    again, = replay.tests
    assert again.clauses==both.clauses and again.observation==both.observation
    assert again.conclusion==both.conclusion=="CONTRADICTED"
    assert again.account.scope!=both.account.scope and replay.spent==0 and s.calls==1
