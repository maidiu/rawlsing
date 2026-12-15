import pytest
from mastra.field import Activity as A, Field
from mastra.horizon import Horizon, Notice, Held


def district(*, reserve=False, audience="household", deadline=1, news=True, same=False):
    fields = []
    for office in ("east","west"):
        rules = [
            A("print",0,("press","union"),"bulletin agreement",
              uses={"paper":1},veto=("publisher",)),
            A("reserve",1,("mutual","family"),"mutual rolls",{"token":1},{"care":1},
              admitted=reserve,veto=("mutual",)),
            *(A(k,1,(k,"family"),"rotating roster "+k,{"token":1},{"care":1},
                admitted=k==office,admission_known_at=1) for k in ("east","west")),
            A("work",2,("firm","family"),"shift",{"care":1},{"pay":1}),
            A("forum",3,("club","family"),"dues",{"pay":1}),
        ]
        fields.append(Field("ward",office,3,dict(token=1,paper=1,care=0,pay=0),rules))
    offices = {k:"household" for k in fields[0].rules}
    offices["print"]="editor"
    bulletin = Notice(deadline,audience,"roster publication",
                      ("open","open") if same else ("east","west"),("print",))
    return Horizon(fields,offices,[bulletin] if news else [],
                   correspondence="same dated arrangements, different duty office")


TARGET = {"worker":[("work","forum")]}


def test_realizable_guarantee_depends_on_timing_content_and_audience():
    for h in (district(news=False),district(audience="editor"),district(deadline=2),
              district(same=True)):
        r = h.assess(TARGET)
        assert r.retrospective==(1,1)
        assert r.guaranteed_count==r.guaranteed_same==0
        assert not r.strategies and r.cuts is None
    h = district()
    r = h.assess(TARGET)
    assert r.guaranteed_same==r.guaranteed_count==1
    assert r.cuts==({"publisher"},)
    policy, = r.strategies
    for acts,name in zip(policy.branches,("east","west")):
        assert {k for k,src in acts}=={"print",name,"work","forum"}
    assert h.assess(TARGET,withdrawn=("publisher",)).guaranteed_same==0
    with pytest.raises(Held,match="delivery too late"):
        district(deadline=0)


def test_mutual_provision_changes_power_of_publisher():
    h = district(reserve=True)
    r = h.assess(TARGET)
    assert r.cuts==({"publisher","mutual"},)
    assert {s.controllers for s in r.strategies}=={frozenset([v]) for v in ("publisher","mutual")}
    assert h.assess(TARGET,withdrawn=("publisher",)).cuts==({"mutual"},)
    assert h.assess(TARGET,withdrawn=("publisher","mutual")).guaranteed_count==0
    part = h.assess(TARGET,budget=1)
    assert not part.exhaustive and part.cuts is None


def test_guaranteed_count_can_mask_entirely_different_beneficiaries():
    fields = [Field("site",k,1,{},[A(a,1,(a,),"roster",admitted=a==k) for a in "ab"])
              for k in "ab"]
    h = Horizon(fields,dict.fromkeys("ab","clerk"),[Notice(1,"clerk","list",("a","b"))],
                correspondence="same service positions")
    r = h.assess({a:[(a,)] for a in "ab"})
    assert r.retrospective==(1,1) and r.guaranteed_count==1 and r.guaranteed_same==0


def test_repertoire_circulation_under_unequal_news(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from mastra.test_cycle import study
    from mastra.recipient import Situated,circulation
    from rawlsing_next.pre553_empirical_objects import exact_ref
    e = acquire(tmp_path)
    s = study(e)
    s.learn("XWYZ")
    s.learn("XWPQ")
    f = s.investigate(s.propose()[0],issuer=lambda q:issue_followup(e,targets=q)[0])
    e["path"].unlink()
    def offer(h):
        ref = exact_ref(f.receipt.material()["source_query_ref"])
        x = Situated("worker",h.fields[0].scope,ref,"generated work correspondence",
                     ("0","0"),("work","forum"))
        return circulation(s,f,h.fields[0],[x],horizon=h)
    a,b = offer(district()),offer(district(deadline=2))
    assert a["observation"]==b["observation"] and a["history"]==b["history"]
    for key,row in a["motifs"].items():
        other = b["motifs"][key]
        assert row["positions"]==other["positions"]
        if row["total"]:
            assert row["capacity"]==other["capacity"]==(1,1)
            assert row["security"].cuts==({"publisher"},)
            assert other["security"].guaranteed_count==0
        else:
            assert "security" not in row


def test_resume_from_publication():
    from dataclasses import replace
    from mastra.field import Record
    original = district()
    scopes,offices,news,match = original.scope
    def records(printed):
        return tuple(Record(s,0,(("print",printed),),"generated press log") for s in scopes)
    def resume(rows,notices=news,**kw):
        return Horizon.resume(original.fields,dict(offices),notices,correspondence=match,
                              records=rows,admitted=kw.pop("admitted",rows),**kw)

    late = resume(tuple(replace(r,through=1) for r in records(True)))
    assert late.assess(TARGET).retrospective==(0,1,0,1)
    assert late.assess(TARGET).guaranteed_same==0
    published = resume(records(True))
    assert original.assess(TARGET,withdrawn=("publisher",)).guaranteed_same==0
    secured = published.assess(TARGET,withdrawn=("publisher",))
    assert secured.guaranteed_same==1 and secured.cuts==()
    assert all("print" in dict(b) for b in secured.strategies[0].branches)
    assert all(dict(f.prefix.remaining)["paper"]==0 for f in published.fields)
    assert published.fields[0].options(("work",),withdrawn=("publisher",)).cuts==()
    silent = resume(records(False))
    assert silent.assess(TARGET).retrospective==(1,1)
    assert silent.assess(TARGET).guaranteed_same==0
    assert silent.fields[0].options(("print",)).state=="BLOCKED_IN_MODEL"
    assert resume(records(True),()).assess(TARGET).guaranteed_same==0
    assert resume(records(True),[replace(news[0],audience="editor")]).assess(TARGET).guaranteed_same==0
    with pytest.raises(Held,match="unbound"):
        resume(records(False),admitted=records(True))
    with pytest.raises(Held,match="unbound"):
        resume(records(True)[::-1])
    a,b = records(True)
    with pytest.raises(Held,match="decision evidence"):
        resume((replace(a,decisions=(("forum",True),)),b))
    with pytest.raises(Held,match="decision evidence"):
        resume((replace(a,decisions=a.decisions*2),b))
    with pytest.raises(Held,match="unmatched"):
        resume((replace(a,through=1),b))


def test_partial_past_is_uncertainty_not_a_choice():
    from mastra.field import Record
    # The two uses deplete the same stock. A future obligation forces exactly
    # one. They exclude different successors even with identical balances.
    rules = [
        A("left",1,("bureau",),"log",uses={"coin":1},yields={"token":1},
          veto=("old",),excludes=("west",)),
        A("right",1,("bureau",),"log",uses={"coin":1},yields={"token":1},
          veto=("old",),excludes=("east",)),
        A("due",2,("court",),"liability",uses={"token":1}),
        A("east",2,("school",),"class",veto=("first",)),
        A("west",2,("school",),"class",veto=("second",)),
        A("buy",2,("school",),"market",uses={"coin":1})]
    f = Field("ward","term",4,{"coin":1,"token":0},rules,committed=("due",))
    offices = {k:("bureau" if a.at==1 else "school") for k,a in f.rules.items() if k!="due"}
    role = {"reader":[("east",),("west",),("buy",)]}
    receipt = Notice(2,"school","dated receipt",("filed",),("left",))
    def run(decisions=(),news=(),budget=2):
        r = Record(f.scope,1,decisions,"incomplete ledger")
        return Horizon.resume((f,),offices,news,correspondence="same school",
                              records=(r,),admitted=(r,),budget=budget)
    assert Horizon([f],offices,(),correspondence="same school").assess(role).guaranteed_same==1
    h = run()
    assert {a.prefix.occurred for a in h.fields}=={frozenset(["left"]),frozenset(["right"])}
    assert all(dict(a.prefix.remaining)=={"coin":0,"token":1} for a in h.fields)
    assert all(a.capacity({"buyer":[("buy",)]})==(0,0) for a in h.fields)
    assert h.assess(role).retrospective==(1,1) and h.assess(role).guaranteed_same==0
    left = Record(f.scope,1,(("left",True),),"private register")
    with pytest.raises(Held,match="unbound archival"):
        h.assess(role,given=(left,))
    assert h.assess(role,given=(left,),admitted=(left,)).guaranteed_same==0
    with pytest.raises(Held,match="no compatible"):
        run((("left",False),)).assess(role,given=(left,),admitted=(left,))
    future = Record(f.scope,1,(("east",True),),"private register")
    with pytest.raises(Held,match="invalid archival"):
        h.assess(role,given=(future,),admitted=(future,))
    public = run(news=(receipt,)).assess(role,withdrawn=("old",))
    assert public.guaranteed_same==1 and set(public.cuts)=={frozenset(["first"]),frozenset(["second"])}
    assert run((("left",False),)).assess(role).cuts==({"second"},)
    with pytest.raises(Held,match="incompatible"):
        run((("left",False),("right",False)))
    with pytest.raises(Held,match="incomplete"):
        run(budget=1)
