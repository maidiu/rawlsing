from dataclasses import replace
from itertools import product

import pytest
from B08_ECONOMY_FIXTURE import issue_followup
from mastra.families import Held,match,Event
from mastra.field import Field,Activity as A
from mastra.participation import Correspondence,Participation,investigate,reach
from mastra.test_rivals import generated


def correspondence(s,f,links):
    names = sorted({a for x in links for a in x.profile.axes})
    return Correspondence(s.evidence()[0],f.scope,tuple((a,s.refs[a],s.meanings[a]) for a in names),
                          tuple(links),"synthetic cohort reproduces generated frame counts")


def care(s,seats):
    acts,links,roles = [],[],{}
    for i in range(6):
        person,child = f"worker{i}",f"child{i}"
        release,group = f"leave{i}",f"meet{i}"
        acts.extend([A(release,1,(person,"firm"),"shift exchange",uses={"cover":1},
                       yields={release:1},veto=("firm",)),
                     A(group,2,(person,child),"neighborhood meeting",uses={release:1})])
        links.extend([Participation(release,person,match(P='"1"'),"model reported unpaid carers"),
                      Participation(group,person,match(Y='"1"'),"model leave supporters")])
        roles[child] = [(group,)]
    f = Field("district",str(seats),2,{"cover":seats,**{f"leave{i}":0 for i in range(6)}},acts)
    return f,correspondence(s,f,links),roles


@pytest.mark.parametrize("shift",[False,True])
def test_shared_care_profiles_direct_measurement(tmp_path,monkeypatch,shift):
    e,s = generated(tmp_path,monkeypatch,shift)
    f,m,roles = care(s,6)
    assert f.capacity(roles)==(6,6)
    offers = ("Y","P","XW","YP","XWYP")
    def issue(q):
        assert q==tuple("YP")
        return issue_followup(e,targets=q)[0]
    before,after = investigate(s,f,m,roles,minimum=6,offers=offers,issuer=issue,jobs=1)
    assert before.conclusion=="DEPENDS_ON_COHORT"
    assert set(before.packages)=={(tuple("YP"),),(tuple("XWYP"),)}
    assert before.possible[0]['"1"','"1"']==6
    assert before.excluded.get(('"1"','"1"'),0)<6
    assert after.conclusion==("IMPOSSIBLE" if shift else "ALL_COHORTS")
    print("care",shift,before.cells,before.schedules,after.conclusion)
    e["path"].unlink()
    fewer,mm,rr = care(s,5)
    assert reach(s,fewer,mm,rr,minimum=6).conclusion=="IMPOSSIBLE"
    possible = reach(s,fewer,mm,rr,minimum=5)
    assert possible.conclusion=="ALL_COHORTS" and len(possible.possible[2])==5
    assert reach(s,f,m,roles,minimum=1,withdrawn=("firm",)).conclusion=="IMPOSSIBLE"
    assert s.calls==1
    s.meanings["Y"] = replace(s.meanings["Y"],edition="new")
    with pytest.raises(Held,match="interpretation"):
        reach(s,f,m,roles,minimum=1)


def test_against_all_small_cohorts_and_assignments():
    from fractions import Fraction
    from itertools import permutations
    from mastra.inquiry import Reading,Study
    from mastra.families import Basis,Bound

    basis = Basis("model","one shift","count","generated",("four",4))
    class Four(Study):
        def evidence(self):
            half = Fraction(1,2)
            return basis,dict.fromkeys("AB",(0,1)),tuple(
                Bound(basis,k,match(**{k:1}),half,half) for k in "AB")
    s = Four(None,None,{k:k for k in "AB"},
             {k:Reading(k,(k,),"1",frozenset(),"",frozenset()) for k in "AB"},())
    # With balanced margins, the number of 11 rows is 0, 1 or 2.
    cohorts = [tuple([(0,0),(1,1)]*i+[(0,1),(1,0)]*(2-i)) for i in range(3)]
    profiles = tuple(product((0,1),repeat=2))
    f = Field("hall","shift",1,{"room":2},[
        A(k,1,(k,),"timetable",uses={"room":1}) for k in "xyz"])
    roles = {"first":[("x",),("y",)],"second":[("z",)]}
    same,different = {profiles[0],profiles[3]},{profiles[1],profiles[2]}
    for x,y,t in product((same,different,{profiles[0]}),repeat=3):
        links = tuple(Participation(k,k,Event(("A","B"),frozenset(p)),"model")
                      for k,p in zip("xyz",(x,y,t)))
        model = correspondence(s,f,links)
        result = reach(s,f,model,roles,minimum=2,offers=("A","B","AB"))
        def feasible(rows):
            return any(a in x|y and b in t for a,b in permutations(rows,2))
        expected = list(map(feasible,cohorts))
        assert result.conclusion==("ALL_COHORTS" if all(expected) else
                                   "DEPENDS_ON_COHORT" if any(expected) else "IMPOSSIBLE")
        if result.possible:
            counts,acts,assigned = result.possible
            assert len(assigned)==2 and set(acts)==assigned.keys()
            assert all(list(assigned.values()).count(c)<=counts.get(c,0) for c in profiles)
        if result.excluded:
            assert not feasible([c for c,n in result.excluded.items() for _ in range(n)])
            assert result.packages==((("A","B"),),)
    # No single fixed activity works in every cohort, yet one of them always can.
    links = tuple(Participation(k,k,Event(("A","B"),frozenset(p)),"model")
                  for k,p in zip("xy",(same,different)))
    model = correspondence(s,f,links)
    args = (s,f,model,{"first":roles["first"]})
    result = reach(*args,minimum=1)
    assert result.conclusion=="ALL_COHORTS" and result.schedules>=2
    with pytest.raises(Held,match="incomplete schedule"):
        reach(*args,minimum=1,budget=1)


def test_recipient_shared_prefix(tmp_path):
    from fractions import Fraction
    from B08_ECONOMY_FIXTURE import acquire
    from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority
    from rawlsing_next.pre553_empirical_objects import exact_ref,canonical_json
    from mastra.test_cycle import study
    from mastra.recipient import Situated,serve,household

    e = acquire(tmp_path)
    s = study(e)
    s.learn("XWYZ")
    s.learn("XWPQ")
    finding = s.investigate(s.propose()[0],issuer=lambda q:issue_followup(e,targets=q)[0])
    e["path"].unlink()
    family = ("parent","partner","neighbor")
    f = Field("district","generation",2,{"hour":1,"access":0},[
        A("shift",1,("parent","firm"),"work",uses={"hour":1},yields={"access":1}),
        A("visit",2,(*family,"child"),"shared visit",uses={"access":1},veto=("host",))])
    links = tuple(Participation(k,r,match(X='"0"',W='"0"'),"generated position")
                  for k in f.rules for r in family if r in f.rules[k].parties)
    model = correspondence(s,f,links)
    ref = exact_ref(finding.receipt.material()["source_query_ref"])
    reqs = tuple(Situated(r,f.scope,ref,"generated",("0","0"),
                 tuple(k for k,v in f.rules.items() if r in v.parties)) for r in family)
    _,offers = serve(s,finding,_authority("SHARED-TEST"),f,reqs)
    people = tuple((r,exact_ref(o["empirical_slice"]["projection_ref"]))
                   for r,o in zip(reqs,offers))
    def read(prefix=(),**kw):
        return household(s,finding,f,model,schedule=("shift","visit"),residents=people,
                         premise="generated uniform allocation",prefix=prefix,**kw)
    a,b = (tuple(o["motif"]) for o in offers[0]["alternatives"])
    def key(motif):
        return tuple(map(canonical_json,("0","0",*motif)))
    with pytest.raises(Held,match="unbound cohort profile"):
        bad = replace(model,links=(replace(links[0],profile=match(X='"other"',W='"0"')),*links[1:]))
        household(s,finding,f,bad,schedule=("shift","visit"),residents=people,premise="generated")
    base = read()
    assert base["assignments"]==24 and base["transitions"]==3
    assert base["conditional_profiles"]["parent"][key(a)]==Fraction(1,2)
    first = read((("parent",a[:1]),))
    assert first["conditional_profiles"]["partner"][key(a)]==Fraction(1,3)
    assert first["conditional_profiles"]["partner"][key(b)]==Fraction(2,3)
    two = (("parent",a),("partner",a))
    assert read(two)["conditional_profiles"]["neighbor"]=={key(b):1}
    impossible = read((*two,("neighbor",a)))
    assert not impossible["usable"] and impossible["assignments"]==0
    assert all(v["empirical_state"]=="CONDITIONAL_SOURCE_SUPPORT"
               for v in impossible["residents"].values())
    blocked = read(withdrawn=("host",))
    assert not blocked["usable"] and not blocked["conditional_profiles"]
    assert blocked["assignments"]==24 and s.calls==1
    with pytest.raises(Held,match="incomplete cohort allocation"):
        read(budget=1)


def test_compressed_injections():
    from fractions import Fraction
    from itertools import permutations
    from math import perm
    from mastra.recipient import _allocations
    population = "aabbccd"
    counts = {c:population.count(c) for c in population}
    eligible = dict(parent="abc",neighbor="ab",friend="cd",carer="abcd")
    valid = [p for p in permutations(population,4)
             if all(c in eligible[r] for r,c in zip(eligible,p))]
    n,laws,_ = _allocations(counts,eligible,1000)
    assert n==len(valid)
    for i,r in enumerate(eligible):
        assert laws[r]=={c:Fraction(sum(p[i]==c for p in valid),n) for c in eligible[r]}
    n,laws,work = _allocations({"a":500000,"b":500000},dict.fromkeys(range(64),"ab"),64)
    assert n==perm(1000000,64) and work==64
    assert all(v=={"a":Fraction(1,2),"b":Fraction(1,2)} for v in laws.values())


def test_dated_practice_refutes_joint_requirement(tmp_path,monkeypatch):
    from mastra.field import Record
    from mastra.participation import challenge_links
    e,s = generated(tmp_path,monkeypatch,True)
    f,m,roles = care(s,6)
    record = Record(f.scope,2,tuple((k,True) for k in f.rules if k.startswith("meet")),
                    "generated attendance record")
    def challenge(item,**kw):
        return challenge_links(s,f,m,item,admitted=(item,),**kw)
    # One completion fits before measuring the joint. This is no confirmation.
    early = challenge(record)
    assert early.conflicts==() and early.revisions[0][0]==()
    investigation = investigate(s,f,m,roles,minimum=6,offers=("YP",),
        issuer=lambda axes:issue_followup(e,targets=axes)[0],jobs=1)
    assert investigation[-1].conclusion=="IMPOSSIBLE"
    e["path"].unlink()
    result = challenge(record)
    assert result.conflicts==(result.assumptions,) and len(result.assumptions)==2
    assert {drop for drop,_ in result.revisions}=={(a,) for a in result.assumptions}
    assert early.discriminants()==((),)
    assert set(result.discriminants())=={(a,) for a in result.assumptions}
    assert result.discriminants(available=())==()
    assert result.discriminants(available=result.assumptions[:1])==(result.assumptions[:1],)
    for drop,(counts,acts,people) in result.revisions:
        for g in result.assumptions:
            _,event = g
            idx = tuple(k for k,_,_ in m.axes).index(event.axes[0])
            assert any((c[idx],) not in event.cells for c in people.values())==(g in drop)
        assert len(people)==6 and len(acts)==12
        assert counts['"1"','"1"']==5
    # Omission of the sixth attendance permits an explanation without it.
    assert not challenge(replace(record,decisions=record.decisions[:-1])).conflicts
    with pytest.raises(Held,match="independent material"):
        challenge(replace(record,decisions=record.decisions+(("leave0",False),)))
    with pytest.raises(Held,match="incomplete link"):
        challenge(record,budget=1)
    with pytest.raises(Held,match="unbound practice"):
        challenge_links(s,f,m,record,admitted=())
    assert s.calls==1


def test_unanticipated_joint_control(tmp_path,monkeypatch):
    from mastra.participation import discover_obstructions
    e,s = generated(tmp_path,monkeypatch,False)
    # Only one of four cases in the position denies unpaid care.
    position = match(X='"1"',W='"1"',P='"0"')
    def district(stock):
        f = Field("district",str(stock),2,{"places":stock},[
            A("relief",1,("council",),"replacement",yields={"places":1},veto=("council",)),
            A("staff",1,("teacher",),"school",yields={"places":1}),
            A("assist",1,("visitor",),"clinic",yields={"places":1}),
            A("teach",2,("school",),"lesson",uses={"places":1}),
            A("visit",2,("clinic",),"visit",uses={"places":1})])
        links = tuple(Participation(k,r,position,"local volunteers")
                      for k,r in (("staff","teacher"),("assist","visitor")))
        return f,correspondence(s,f,links)
    args = dict(activities=("teach","visit"))
    f,m = district(0)
    result = discover_obstructions(s,f,m,**args)
    obstruction, = result.minimal
    assert obstruction.activities==("teach","visit")
    assert obstruction.withdrawals==("council",) and len(obstruction.profiles)==1
    assert len(obstruction.alternatives)==4
    assert "relief" in obstruction.alternatives[2][1]
    assert "relief" not in obstruction.alternatives[3][1]
    assert not discover_obstructions(s,*district(1),**args).minimal
    with pytest.raises(Held,match="incomplete obstruction"):
        discover_obstructions(s,f,m,budget=1,**args)
    assert s.calls==0


def test_learn_and_break_practice_analogies(tmp_path,monkeypatch):
    from types import SimpleNamespace
    import B08_ECONOMY_FIXTURE as fixture
    from mastra.test_cycle import study
    from mastra.field import Record
    from mastra.participation import PracticeAnalogy,discover_profiles
    pd = fixture.pd
    original = fixture._fixture
    def district(name):
        def frame(rows,columns):
            for i,row in enumerate(rows):
                pair = ("00","11","01" if name!="unseen" else "10")[min(i%4,2)]
                y = int(pair=="01")
                x = y if name=="origin" else int(i<2)
                row[:4] = [str(x),pair[0],str(y),pair[1]]
                if name=="hidden":
                    row[3] = row[4] = str(i%2)
            return pd.DataFrame(rows,columns=columns)
        path = tmp_path/name
        path.mkdir()
        with monkeypatch.context() as m:
            m.setattr(fixture,"pd",SimpleNamespace(DataFrame=frame))
            m.setattr(fixture,"_fixture",lambda tag:original(tag+name))
            e = fixture.acquire(path)
        s = study(e)
        for k,term in zip("XWYZ",("long residence","shift work","reported tutoring","club")):
            s.meanings[k] = replace(s.meanings[k],meaning=term)
        if name=="hidden":
            s.meanings["Z"] = replace(s.meanings["Z"],meaning="shift work")
            s.meanings["P"] = replace(s.meanings["P"],meaning="club")
            s.learn("XZ")
            s.learn("XP")
            return s,e
        s.learn("XWYZ" if name=="origin" else "XWZ")
        e["path"].unlink()
        return s

    origin = district("origin")
    axes = tuple("XWYZ")
    f = Field("school","term",2,{},[A(str(i),2,(str(i),"school"),"lesson") for i in range(4)])
    record = Record(f.scope,2,tuple((k,True) for k in f.rules),"generated attendance")
    for name in ("receiving","unseen"):
        s = district(name)
        a = PracticeAnalogy(axes,origin.panels[axes].receipt.ref,
            tuple(origin.meanings[k] for k in axes),"Y",
            tuple((k,k,s.refs[k],s.meanings[k]) for k in "XWZ"),
            s.evidence()[0],f.scope,tuple((k,k) for k in f.rules),"generated comparable teaching")
        def run(**kw):
            return discover_profiles(origin,s,f,a,record,admitted=(record,),min_excluded=8,**kw)
        result = run()
        rules = {r.predictors:r for r in result.rivals}
        assert set(rules)=={("X",),("W","Z")}
        assert all(r.counts==(8,0,8) for r in rules.values())
        assert rules["X",].conclusion=="CONTRADICTED"
        joint = rules["W","Z"]
        assert joint.unseen.cells=={('"1"','"0"')}
        assert joint.conclusion==("REQUIRES_UNSEEN_PROFILE" if name=="unseen" else "COMPATIBLE")
        assert not origin.calls and not s.calls
        with pytest.raises(Held,match="incomplete practice"):
            run(budget=1)
        s.meanings["W"] = replace(s.meanings["W"],edition="changed")
        with pytest.raises(Held,match="unbound practice analogy"):
            run()

    from mastra.participation import investigate_transfer
    s,e = district("hidden")
    alignment = tuple((k,d,s.refs[d],s.meanings[d]) for k,d in zip("XWZ","XZP"))
    analogy = replace(a,alignment=alignment,basis=s.evidence()[0])
    args = dict(admitted=(record,),min_excluded=8,offers=("XZ","XP","ZP","XZP"))
    before,after = investigate_transfer(origin,s,f,analogy,record,**args,jobs=1,
        issuer=lambda q:fixture.issue_followup(e,targets=q)[0])
    assert before.request==("Z","P") and after.request is None
    j = next(i for i,r in enumerate(before.discovery.rivals) if r.predictors==("W","Z"))
    assert all(t.conclusion=="DEPENDS_ON_COHORT" for t in before.tests[j])
    assert all(t.conclusion=="IMPOSSIBLE" for t in after.tests[j])
    assert all(r.conclusion=="CONTRADICTED" for r in after.discovery.rivals)
    assert s.calls==1
