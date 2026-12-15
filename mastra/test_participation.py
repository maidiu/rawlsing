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
