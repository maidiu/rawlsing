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


    from dataclasses import replace
    from mastra.field import Record
    from mastra.horizon import DatedInquiry
    club = dues_hall(26)
    public = Record(club.scope,1,(),"ledger missing")
    private = Record(club.scope,1,(("0",True),),"stub")
    news = Notice(2,"union","posted receipt",("paid",),("0",))
    inquiry = DatedInquiry((club,),tuple(dict.fromkeys(club.rules,"union").items()),
                           (news,),"one club",(public,),budget=3)
    evidence = dict(admitted=(public,private),given=(private,))
    ref = inquiry.reference(**evidence)
    assert ref.prefix.occurred=={"0"}
    role = Situated("class",ref.scope,exact_ref(f.receipt.material()["source_query_ref"]),
                    "club crosswalk",("0","0"),("rent",))
    def present(q,**kw):
        return circulation(s,f,ref,[role],projected=q,**evidence,**kw)
    seen = present(inquiry)
    blind = present(replace(inquiry,notices=()))
    denied = present(inquiry,withdrawn=("owner",))
    assert seen["observation"]==blind["observation"]==a["observation"]
    supported = []
    for k,row in seen["motifs"].items():
        assert row["positions"]==a["motifs"][k]["positions"]
        if row["modeled_roles"]:
            supported.append(row["prospects"])
            assert len(row["prospects"].witnesses)==3
            assert row["capacity"]==(1,1) and row["security"].guaranteed_same==1
            assert blind["motifs"][k]["security"].guaranteed_same==0
            assert denied["motifs"][k]["capacity"]==(0,0)
            assert denied["motifs"][k]["security"].guaranteed_same==0
        else:
            assert row["capacity"] is None and "prospects" not in row
    assert len(supported)>1 and all(p is supported[0] for p in supported)
    with pytest.raises(Held,match="reference"):
        circulation(s,f,club,[role],projected=inquiry,**evidence)
    with pytest.raises(Held,match="incomplete history"):
        present(replace(inquiry,budget=2))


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


def dues_hall(n,edition="winter"):
    # Independent old contributions leave an uncertain balance. Any one
    # can cover the hall, but only the first carries a public receipt.
    rules = [A(str(i),1,("member",),"dues",yields={"coin":1}) for i in range(n)]
    rules.append(A("rent",2,("union",),"lease",uses={"coin":1},veto=("owner",)))
    return Field("hall",edition,2,{"coin":0},rules)


def test_projected_past_and_future_security():
    from mastra.field import Record

    role = {"class":[("rent",)]}
    receipt = Notice(2,"union","one posted receipt",("paid",),("0",))
    def compare(n,news,condition,demands=role):
        f = dues_hall(n)
        blank = Record(f.scope,1,(),"ledger missing")
        private = Record(f.scope,1,(("0",True),),"retained stub")
        given = (private,) if condition else ()
        args = dict(fields=[f],offices=dict.fromkeys(f.rules,"union"),notices=news,
                    records=[blank],admitted=(blank,private),correspondence="one club")
        reduced = Horizon.prospects(**args,demands=demands,given=given,budget=4)
        def result(s):
            return (s.guaranteed_count,s.guaranteed_same,s.cuts,set(s.retrospective),
                    {p.controllers for p in s.strategies})
        if n==4:
            full = Horizon.resume(**args,budget=16)
            assert len(full.fields)==16
            assert result(full.assess(demands,given=given,admitted=(private,)))==result(reduced.security)
        else:
            with pytest.raises(Held,match="incomplete history"):
                Horizon.resume(**args,budget=4)
        return reduced

    assert len(compare(4,(),False).witnesses)==2
    assert len(compare(4,(),False,{"member":[("0","rent")]}).witnesses)==3
    assert len(compare(4,(receipt,),False).witnesses)==3
    for n in (4,26):
        blind = compare(n,(),True)
        assert len(blind.witnesses)==3 and blind.security.guaranteed_same==0
        seen = compare(n,(receipt,),True)
        assert len(seen.witnesses)==3 and seen.security.guaranteed_same==1
        assert seen.security.cuts==({"owner"},)
        assert len(seen.security.cases)==1 and seen.origins==(0,0,0)
        assert "0" in seen.witnesses[seen.security.cases[0]].occurred
        (decision,), = seen.instructions
        assert decision.key=="rent" and decision.office=="union" and decision.at==2
        assert decision.decide({0:"paid"}) and not decision.decide({0:None})
        with pytest.raises(Held,match="unreachable"):
            decision.decide({0:"private stub"})
        with pytest.raises(Held,match="incomplete"):
            decision.decide({})


def test_projection_preserves_spending_before_thresholds_and_cross_cut_conflicts():
    from mastra.field import Record
    rules = [A(str(i),1,("member",),"dues",yields={"coin":1}) for i in range(3)]
    rules.extend([A("bar",1,("owner",),"decree",excludes=("sit",)),
                  A("pay",2,("union",),"lease",uses={"coin":1}),
                  A("sit",3,("reader",),"bond",requires={"coin":1})])
    f = Field("club","term",3,{"coin":0},rules)
    r = Record(f.scope,1,(),"missing papers")
    args = dict(fields=[f],offices=dict.fromkeys(f.rules,"club"),notices=(),
                records=[r],admitted=[r],correspondence="same library")
    role = {"reader":[("pay","sit")]}
    full = Horizon.resume(**args).assess(role)
    reduced = Horizon.prospects(**args,demands=role,budget=6)
    assert len(full.retrospective)==16 and sum(full.retrospective)==4
    assert len(reduced.witnesses)==6 and sum(reduced.security.retrospective)==1
    assert full.guaranteed_count==reduced.security.guaranteed_count==0
    with pytest.raises(Held,match="incomplete history"):
        Horizon.prospects(**args,demands=role,budget=5)


def test_local_program_replays_endogenous_news():
    from dataclasses import replace
    from mastra.field import Record
    from mastra.horizon import _certify
    # Printing is a future choice here, so the second office's transcript
    # must be replayed from the first office's actual instruction.
    original = district()
    scopes,offices,news,match = original.scope
    records = tuple(Record(s,-1,(),"before printing") for s in scopes)
    result = Horizon.prospects(original.fields,dict(offices),news,TARGET,correspondence=match,
                               records=records,admitted=records)
    program, = result.instructions
    rules = {r.key:r for r in program}
    assert rules["print"].office=="editor" and rules["print"].decide({})
    for side in ("east","west"):
        assert rules[side].decide({0:side})
        assert not rules[side].decide({0:"west" if side=="east" else "east"})
    strategy, = result.security.strategies
    leaked = tuple(replace(r,channels=(0,)) if r.key=="print" else r for r in program)
    with pytest.raises(Held,match="unmatched local"):
        _certify(original.fields,records,news,result.security,strategy,leaked)
    broken = tuple(replace(r,table=(((),False),)) if r.key=="print" else r for r in program)
    with pytest.raises(Held,match="local implementation fails"):
        _certify(original.fields,records,news,result.security,strategy,broken)


def test_reference_matches_full_order_across_archival_alternatives():
    from dataclasses import replace
    from mastra.field import Record
    from mastra.horizon import DatedInquiry
    f,g = dues_hall(3),dues_hall(3,"spring")
    fields = (f,g)
    offices = dict.fromkeys(f.rules,"union")
    records = tuple(Record(w.scope,1,(),"ledger") for w in fields)
    first,second = (Record(w.scope,1,(("0",True),),"stub") for w in fields)
    other = replace(second,decisions=(("2",True),))
    admitted = (*records,first,second,other)
    q = DatedInquiry(fields,tuple(offices.items()),(),"same hall",records)
    h = Horizon.resume(fields,offices,(),correspondence=q.correspondence,
                       records=records,admitted=admitted)
    for given in ((),(second,),(second,other),(other,first)):
        i = h.cases(iter(given),admitted=admitted)[0]
        assert q.reference(given=given,admitted=admitted).scope==h.fields[i].scope
    with pytest.raises(Held,match="unbound archival"):
        q.reference(given=(second,),admitted=records)
    with pytest.raises(Held,match="duplicate office"):
        replace(q,offices=(*q.offices,("rent","owner")))


def test_local_functions_match_all_feasible_transcripts():
    from itertools import product
    import z3 as z
    fields = [Field("market",str(i),3,{},[
        A("send",1,("office",),"dispatch"),
        A("take",2,("school",),"decision",admitted=i!=2),
        A("late",3,("school",),"second decision")]) for i in range(3)]
    news = (Notice(1,"office","instructions",("a","a","b")),
            Notice(2,"school","slip",("yes","no","yes"),("send",)),
            Notice(3,"school","correction",("x","x","y")))
    h = Horizon(fields,{"send":"office","take":"school","late":"school"},news,
                correspondence="matched deadlines")
    # Independent truth table. The office can vary dispatch by instruction.
    # The school sees the absence of a slip but never the instructions.
    expected = set()
    for values in product((False,True),repeat=9):
        send,take,late = values[::3],values[1::3],values[2::3]
        if send[0]!=send[1] or take[2]:
            continue
        slip = [news[1].contents[i] if s else None for i,s in enumerate(send)]
        if any(slip[i]==slip[j] and (take[i]!=take[j] or
               (news[2].contents[i]==news[2].contents[j] and late[i]!=late[j]))
               for i in range(3) for j in range(i)):
            continue
        expected.add(values)
    variables = [row[k] for row in h.rows for k in ("send","take","late")]
    actual = set()
    while h._sat():
        model = h.solver.model()
        values = tuple(z.is_true(model.eval(x,model_completion=True)) for x in variables)
        actual.add(values)
        h.solver.add(z.Or(*(x!=v for x,v in zip(variables,values))))
    assert actual==expected and actual


def test_matched_roster_scaling():
    from time import perf_counter
    for n in (16,64):
        fields = [Field("site",str(i),3,{},[
            A("post",0,("clerk",),"dispatch",veto=("clerk",)),
            A("east",1,("board",),"roster",admitted=i%2==0),
            A("west",1,("board",),"roster",admitted=i%2==1),
            A("teach",2,("teacher",),"class")]) for i in range(n)]
        news = [Notice(1,"desk","duty",tuple(str(i%2) for i in range(n)),("post",)),
                Notice(2,"desk","later",tuple(str(i) for i in range(n)))]
        start = perf_counter()
        h = Horizon(fields,dict.fromkeys(fields[0].rules,"desk"),news,
                    correspondence="generated matched roster")
        elapsed = perf_counter()-start
        result = h.assess({"teacher":[("east","teach"),("west","teach")]})
        size = len(h.solver.assertions())
        print("matched roster",n,size,elapsed,perf_counter()-start)
        assert result.guaranteed_same==1 and result.cuts==({"clerk"},)
        assert size<=5*n
