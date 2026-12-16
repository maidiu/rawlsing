import pytest
from dataclasses import replace
from mastra.formation import Document, Interpretation, Practice, Register, Ruling, Tally, Docket
from mastra.charters import reconstruct, Held


def estates(totals=None, *, grant=False, budget=8, coin=2, late=False, method=reconstruct, extra=0):
    x,y = ("circle","minutes"),("parish","ticket")
    def record(ref,t,day=2):
        d = Document(ref,"town",day,str(t))
        return d,Interpretation(ref,d.text,"generated case reading",t)
    acts = [record("clerk-"+str(i),a,1) for i,a in enumerate((
        Practice("copy",1,"Ann",*x,spend=(("coin",1),),veto=("secretary",)),
        Practice("stamp",1,"Bo",*y,spend=(("coin",1),),veto=("warden",)),
        Practice("appeal",2,"Ann","hall","hearing",("seal",)),
        Practice("petition",2,"Bo","hall","hearing",("seal",))))]
    h = Register("town","term","hall","seal",2,"all filings complete, one credential suffices",(),1)
    # A grant on a bundle leaves open which credential worked.
    cases = (record("ruling",Ruling("hall","seal",2,(x,y),True)),) if grant else ()
    tallies = () if totals is None else (record("roll",Tally("hall","seal",2,(x,y)+tuple(("other",str(i)) for i in range(extra)),totals),
                                             3 if late else 2),)
    docs,readings = zip(*acts)
    return method(docs,readings,site="town",edition="term",as_of=2,stocks={"coin":coin},
        demands=("appeal","petition"),admitted=(*acts,h,*cases,*tallies),
        dockets=(Docket(h,cases),),tallies=tallies,budget=budget)


BOTH = {"Ann":[("appeal",)],"Bo":[("petition",)]}
EITHER = {"petitioners":[("appeal",),("petition",)]}


def test_joint_rulings():
    exclusive,together = estates((1,)),estates((0,2))
    assert set(exclusive.rows)=={(True,False),(False,True)}
    assert set(together.rows)=={(False,False),(True,True)}
    assert all(set(column)=={False,True} for e in (exclusive,together) for column in zip(*e.rows))
    def capacities(e):
        return sorted(w.field.capacity(BOTH)[0] for w in e.worlds)
    assert capacities(exclusive)==[1,1]
    assert capacities(together)==[0,2]
    assert capacities(estates(grant=True))==[1,1,2]
    assert capacities(estates((0,2),grant=True))==[2]
    assert capacities(estates((0,2),grant=True,coin=1))==[1]
    with pytest.raises(Held,match="inconsistent"):
        estates((0,),grant=True)
    with pytest.raises(Held,match="incomplete"):
        estates(grant=True,budget=2)
    with pytest.raises(Held,match="tally"):
        estates((1,),late=True)


def test_records_and_practical_news_are_different():
    from mastra.charters import diagnose,provision,Disclosure
    # With no count restriction the archive permits all four assignments.
    free = estates((0,1,2))
    joint = diagnose(free,BOTH,width=2)
    assert joint.outcomes==(0,1,1,2)
    assert joint.minimal==(frozenset((0,1)),)
    one = diagnose(free,EITHER,width=2)
    assert set(one.minimal)=={frozenset((2,)),frozenset((0,1))}
    # A single grant on the bundle decides reach of at least one claimant.
    assert one.filings[2].answers(free)==(False,True,True,True)
    assert diagnose(estates((1,)),EITHER).minimal==(frozenset(),)
    def ask(e,at,budget=8):
        fs = diagnose(e,EITHER).filings
        return provision(e,EITHER,offices=dict.fromkeys(e.worlds[0].field.rules,"union"),
            correspondence="the same joint union desk and claimants",budget=budget,
            disclosures=tuple(Disclosure(q,at,"union","certified decisions") for q in fs))
    # Knowledge that one path exists does not tell the desk which to fund.
    early = ask(estates((1,),coin=1),2)
    assert {keys for keys,s in early.sufficient}=={(0,),(1,)}
    (empty,blind), = early.insufficient
    assert empty==() and blind.retrospective==(1,1) and blind.guaranteed_same==0
    for keys,secure in early.sufficient:
        assert secure.guaranteed_same==1
        assert set(secure.cuts)=={frozenset(("secretary",)),frozenset(("warden",))}
    late = ask(estates((1,),coin=1),3)
    assert late.sufficient==() and late.insufficient[0][0]==(0,1)
    # With money to prepare both filings, learning at validation still suffices.
    assert len(ask(estates((1,),coin=2),3).sufficient)==2
    assert ask(estates((1,)),2,budget=1).unfinished is not None


def tribunal(days):
    from mastra.charters import Correspondence
    x,y = ("circle","minutes"),("parish","ticket")
    def record(t,ref):
        d = Document(ref,"town",t.day,str(t))
        return d,Interpretation(ref,d.text,"generated transcript",t)
    dockets,tallies,admitted = [],[],[]
    for day in days:
        h = Register("town","term","hall","seal",day,"one recognized item suffices",(),1)
        items = {1:(x,y),2:(x,),3:(y,)}[day]
        case = record(Ruling("hall","seal",day,items,day==1),f"ruling-{day}")
        cases = [case]
        # Dated inventory names both items, leaves all counts open.
        tally = record(Tally("hall","seal",day,(x,y),(0,1,2)),f"list-{day}")
        dockets.append(Docket(h,tuple(cases)))
        tallies.append(tally)
        admitted.extend((h,*cases,tally))
    link = Correspondence(tuple((d.register,(x,y)) for d in dockets),
                          "same two credential functions on the three rolls")
    return dict(site="town",edition="term",as_of=3,dockets=dockets,tallies=tallies,
                admitted=(*admitted,link),correspondence=link)


def test_nonlocal_change_without_pairwise_disagreement():
    from mastra.charters import changes
    y = ("parish","ticket")
    def compare(days,budget=32,method=changes):
        return method(**tribunal(days),budget=budget)
    for days in ((1,2),(2,3),(1,3)):
        assert compare(days).schedules==(frozenset(),)
    history = compare((1,2,3))
    assert history.conflicts==((0,2),) and history.schedules==(frozenset({0}),frozenset({1}))
    for gaps,rows in zip(history.schedules,history.witnesses):
        assert gaps=={i for i,(a,b) in enumerate(zip(rows,rows[1:])) if a!=b}
    assert compare((1,2,3),budget=1).schedules is None

    from mastra.charters import localize
    questions = compare((1,2,3),method=localize)
    assert questions.minimal and all(questions.minimal)
    assert len(questions.minimal)==1
    key, = questions.minimal[0]
    answer = questions.filings[key]
    assert (answer.register.day,answer.items)==(2,(y,))
    assert compare((1,2),method=localize).minimal==()
    assert compare((1,2,3),budget=6,method=localize).tests<=6


def test_a_past_recognition_can_outlive_its_repeal(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from mastra.test_cycle import study
    from mastra.charters import localize,changes,diagnose,receive,shared_filings,Horizon
    from mastra.formation import Condition,Recognition
    from mastra.recipient import Situated,circulation
    from rawlsing_next.pre553_empirical_objects import exact_ref
    data = tribunal((1,2,3))
    # A later district can use a procedure taught earlier. The old ticket
    # is no longer valid for entry by day 3, regardless of day 2.
    acts = (
        Practice("obtain",1,"carer","parish","ticket"),
        Practice("seminar",2,"carer","hall","completed",("seal",),work="public accounting"),
        Practice("teach",4,"reader","union","course",
                 conditions=(Condition("carer","union","tutor"),),work="public accounting"),
        Recognition("union","tutor","hall","completed",3,5,work="public accounting"))
    docs = [Document("school-"+str(i),"town",1,str(t)) for i,t in enumerate(acts)]
    readings = [Interpretation(d.ref,d.text,"generated syllabus",t) for d,t in zip(docs,acts)]
    data["admitted"] += tuple(zip(docs,readings))
    def histories(info):
        return reconstruct(docs,readings,demands=("teach",),stocks={},
                           **{k:v for k,v in info.items() if k!="correspondence"})
    earlier = localize(**data)
    initial = histories(data)
    later = diagnose(initial,{"reader":[("teach",)]})
    assert set(later.outcomes)=={0,1}
    (question,), = shared_filings(earlier,later)
    from mastra.charters import symbolic
    compact = symbolic(docs,readings,demands=("teach",),stocks={},roles={"reader":[("teach",)]},
                       **{k:v for k,v in data.items() if k!="correspondence"})
    assert shared_filings(earlier,compact)==((question,),)
    assert question.register.day==2 and question.items==(("parish","ticket"),)
    e = acquire(tmp_path)
    s = study(e)
    s.learn("XWYZ")
    s.learn("XWPQ")
    finding = s.investigate(s.propose()[0],issuer=lambda q:issue_followup(e,targets=q)[0])
    e["path"].unlink()
    query = exact_ref(finding.receipt.material()["source_query_ref"])
    def continued(fields, role, correspondence):
        from mastra.field import Record
        from mastra.horizon import Notice
        # Administrative evidence common to all branches. Attendance is
        # missing. The school gets no access to the historian's later roll.
        offices = {k:("school" if a.at>4 else "hall") for k,a in fields[0].rules.items()}
        records = tuple(Record(f.scope,4,(("obtain",True),),"ticket counter") for f in fields)
        def hearing(at,attended):
            notices = () if at is None else (
                Notice(at,"school","completion slip",("completed",)*len(fields),("seminar",)),)
            h = Horizon.resume(fields,offices,notices,correspondence=correspondence,
                               records=records,admitted=records)
            given = tuple(Record(f.scope,4,(("seminar",attended),),"attendance roll")
                          for f in fields)
            i = h.cases(given,admitted=given)[0]
            ref = h.fields[i]
            from mastra.horizon import DatedInquiry
            inquiry = DatedInquiry(fields,tuple(offices.items()),notices,correspondence,records)
            mapped = [replace(role,history_scope=ref.scope)]
            exact = circulation(s,finding,ref,mapped,horizon=h,given=given,admitted=given)
            reduced = circulation(s,finding,ref,mapped,projected=inquiry,given=given,
                                  admitted=(*records,*given))
            assert exact["history"]==reduced["history"]
            for key,row in exact["motifs"].items():
                other = reduced["motifs"][key]
                assert {k:v for k,v in row.items() if k!="security"}=={
                    k:v for k,v in other.items() if k not in ("security","prospects")}
                if "security" in row:
                    def result(sec):
                        return sec.guaranteed_same,sec.guaranteed_count,sec.cuts,set(sec.retrospective)
                    assert result(row["security"])==result(other["prospects"].security)
                else:
                    assert "security" not in other and "prospects" not in other
            return exact

        return tuple(hearing(*case) for case in ((None,True),(7,True),(8,True),(7,False)))

    def new_board(worlds,role,base):
        from mastra.field import Record
        from mastra.formation import constitute
        from mastra.horizon import DatedInquiry, Notice
        from mastra.succession import identity, Succession, Transfer, revise, standing_account

        def syllabus(work):
            # The successor catalogues the old award under another name.
            # Its catalogue alone cannot establish that it was obtained.
            terms = (Practice("entry",2,"carer","hall","completed",work=work),
                     Practice("class",4,"reader","library","meeting",
                              conditions=(Condition("carer","library","guide"),),work=work),
                     Recognition("library","guide","hall","completed",3,5,work=work))
            texts = [Document("library-"+str(i),"town",3,str(t)) for i,t in enumerate(terms)]
            uses = [Interpretation(d.ref,d.text,"new syllabus",t) for d,t in zip(texts,terms)]
            return constitute(texts,uses,site="town",edition="library",as_of=3,stocks={},
                              demand="class",admitted=tuple(zip(texts,uses)))

        first = worlds[0]
        library = syllabus("public accounting")
        with pytest.raises(Held,match="different historical award"):
            standing_account(first,syllabus("bookbinding"),5,"seminar","entry")
        token = standing_account(first,library,5,"seminar","entry")
        original = tuple(w.field for w in worlds)
        roll = Notice(5,"school","old slip",("attended",)*len(worlds),("seminar",))
        prior = tuple(Record(f.scope,5,(("obtain",True),),"ticket register") for f in original)
        before = DatedInquiry(original,tuple(dict.fromkeys(first.field.rules,"school").items()),
                              (roll,),"old charter",prior)
        later = (library.field,)*len(original)
        recent = tuple(Record(f.scope,6,(),"board appointed") for f in later)
        after = DatedInquiry(later,tuple(dict.fromkeys(library.field.rules,"library").items()),
                             (),"new charter",recent)
        old_edge, = (k for k,a in first.field.rules.items() if a.at==7)
        new_edge, = (k for k,a in library.field.rules.items() if a.at==7)
        assert old_edge!=new_edge
        fresh = tuple((r,None) for k in ("class",new_edge) for r in library.field.rules[k].yields)
        for linked,heard,attended in ((True,True,True),(True,False,True),
                                      (False,True,True),(True,True,False)):
            evidence = tuple(Record(f.scope,5,(("seminar",attended),),"attendance book")
                             for f in original)
            acts = ((old_edge,None),("teach",None))
            transfer = (Transfer(0,"library",6,"forwarded completion slip"),) if heard else ()
            accounts = (*fresh,token if linked else (token[0],None))
            change = Succession(identity(before),identity(after),acts,accounts,transfer,
                                "generated school reform")
            result = revise(before,after,change,admitted=(*prior,*recent,*evidence,change),
                            given=evidence)
            q = result.inquiry
            scope = dict(given=result.given,admitted=result.admitted)
            ref = q.reference(**scope)
            assert "entry" not in ref.rules and "teach" not in ref.rules
            assert ("seminar" in ref.prefix.occurred)==attended
            channel = replace(role,history_scope=ref.scope,activities=("class",),
                              crosswalk="library reader")
            view = circulation(s,finding,ref,[channel],projected=q,**scope)
            assert view["observation"]==base["observation"]
            for key,row in view["motifs"].items():
                assert row["positions"]==base["motifs"][key]["positions"]
                if row["modeled_roles"]:
                    assert row["capacity"]==(int(linked and attended),)*2
                    assert row["security"].guaranteed_same==int(linked and heard and attended)

    def offer(granted):
        text = "Parish ticket alone "+("accepted" if granted else "refused")+" for a hall seal on day 2."
        doc = Document("file-2","town",3,text)
        reading = Interpretation(doc.ref,text,"generated filing",Ruling("hall","seal",2,
                                                                      question.items,granted))
        with pytest.raises(Held,match="evidence"):
            receive(data["dockets"],question,(doc,reading),admitted=data["admitted"],as_of=3)
        admitted = (*data["admitted"],(doc,reading))
        dockets = receive(data["dockets"],question,(doc,reading),admitted=admitted,as_of=3)
        revised = dict(data,dockets=dockets,admitted=admitted)
        expected = 1 if granted else 0
        assert changes(**revised).schedules==(frozenset({expected}),)
        assert localize(**revised).minimal==(frozenset(),)
        family = histories(revised)
        assert len(family.worlds)>1
        with pytest.raises(Held,match="basis"):
            shared_filings(earlier,diagnose(family,{"reader":[("teach",)]}))
        fields = tuple(w.field for w in family.worlds)
        h = Horizon(fields,dict.fromkeys(fields[0].rules,"school"),(),
                    correspondence="common historical syllabus and board")
        role = Situated("reader",fields[0].scope,query,"generated neighborhood",("0","0"),("teach",))
        base = circulation(s,finding,fields[0],[role],horizon=h)
        if granted:
            new_board(family.worlds,role,base)
        return base,continued(fields,role,h.scope[3]) if granted else ()
    (yes,after),(no,_) = offer(True),offer(False)
    assert yes["observation"]==no["observation"]
    reached = 0
    for key,row in yes["motifs"].items():
        other = no["motifs"][key]
        assert row["positions"]==other["positions"]
        if "security" in row:
            reached += 1
            assert row["security"].guaranteed_same==1
            assert other["security"].guaranteed_same==0
            for view,possible,secure in zip(after,(1,1,1,0),(0,1,0,0),strict=True):
                assert view["observation"]==yes["observation"]
                later = view["motifs"][key]
                assert later["positions"]==row["positions"]
                assert later["capacity"]==(possible,possible)
                security = later["security"]
                assert set(security.retrospective)=={possible}
                assert security.guaranteed_same==secure
                assert len(security.cases)<len(security.scope[0])
                if secure:
                    policy, = security.strategies
                    assert len(policy.branches)==len(security.scope[0])
                    for i,branch in enumerate(policy.branches):
                        assert ("teach" in dict(branch))==(i in security.cases)
    assert reached


def test_symbolic_capacity():
    from functools import partial
    from mastra.charters import symbolic,diagnose
    for opts in (dict(totals=(1,)),dict(totals=(0,2)),dict(grant=True),
                 dict(grant=True,coin=1),dict(totals=(0,2),grant=True)):
        family = estates(**opts)
        for roles in (BOTH,EITHER):
            for lost in ((),("warden",),("warden","secretary")):
                oracle = diagnose(family,roles,withdrawn=lost,width=2)
                proof = estates(**opts,method=partial(symbolic,roles=roles,withdrawn=lost,width=2))
                assert proof.laws==family.laws and proof.filings==oracle.filings
                assert tuple(map(proof.capacity,family.rows))==oracle.outcomes
                assert proof.minimal==oracle.minimal
                for _,(a,b) in proof.failures:
                    assert proof.capacity(a)!=proof.capacity(b)
    # All 2^26 policies are allowed but only the first two items affect reach.
    wide = dict(totals=tuple(range(27)),extra=24,budget=64)
    with pytest.raises(Held,match="incomplete charter"):
        estates(**wide)
    proof = estates(**wide,method=partial(symbolic,roles=BOTH))
    assert tuple(map(len,proof.thresholds))==(2,1)
    assert proof.minimal==(frozenset((0,1)),)


def test_projected_policies_preserve_information():
    from functools import partial
    from mastra.charters import Filing,Disclosure,provision,diagnose
    args = dict(totals=(1,),extra=2,grant=True,coin=1)
    full = estates(**args)
    h = full.dockets[0].register
    # Irrelevant credential rulings vary even for equal action supports.
    args["totals"] = (1,2,3,4)
    full = estates(**args,budget=16)
    file = Filing(h,(("other","0"),("other","1")))
    def reduced(questions,limit=6):
        return estates(**args,budget=limit,method=partial(reconstruct,project_for=questions))
    with pytest.raises(Held,match="incomplete"):
        reduced((file,),5)
    small = reduced((file,))
    assert len(full.rows)==12 and len(small.rows)==6 and len(reduced(()).rows)==3
    def signatures(f):
        return {(row[:2],v) for row,v in zip(f.rows,file.answers(f))}
    assert signatures(full)==signatures(small)
    with pytest.raises(Held,match="projection"):
        diagnose(small,EITHER)
    def compare(f,notice=file):
        result = provision(f,EITHER,offices=dict.fromkeys(f.worlds[0].field.rules,"desk"),
            correspondence="common desk",disclosures=(Disclosure(notice,2,"desk","register"),))
        return [(keys,s.guaranteed_same,s.guaranteed_count,s.cuts)
                for keys,s in result.sufficient+result.insufficient]
    assert compare(full)==compare(small)
    wide = estates(tuple(range(27)),extra=24,budget=4,method=partial(reconstruct,project_for=()))
    assert len(wide.rows)==4

    useful = Filing(h,(("circle","minutes"),))
    compressed = reduced((useful,),3)
    positive = compare(compressed,useful)
    assert positive==compare(full,useful)
    assert {keys:same for keys,same,count,cuts in positive}=={():0,(0,):1}
    with pytest.raises(Held,match="projection"):
        compare(compressed,file)


def test_warranted_disclosure_search():
    from functools import partial
    from mastra.charters import Disclosure, provision, search_disclosures, symbolic

    args = dict(totals=(1,), coin=1)
    full = estates(**args)
    proof = estates(**args, method=partial(symbolic, roles=EITHER))
    assert proof.minimal == (frozenset(),)
    early = Disclosure(proof.filings[0], 2, "desk", "certified register")
    late = replace(early, at=3)
    options = dict(offices=dict.fromkeys(full.worlds[0].field.rules, "desk"),
                   correspondence="one continuing desk")

    def search(channels, warrants, case=args, **extra):
        method = partial(search_disclosures, roles=EITHER, channels=channels,
                         admitted_channels=warrants, **options, **extra)
        return estates(**case, method=method)

    def outcomes(p):
        return {keys: (s.guaranteed_same, s.guaranteed_count, s.cuts)
                for keys, s in p.sufficient + p.insufficient}

    for lost in ((), ("warden",)):
        found = search((late, early), (early, late), withdrawn=lost)
        oracle = provision(full, EITHER, disclosures=(late, early), withdrawn=lost, **options)
        assert outcomes(found.result) == outcomes(oracle)
        assert found.filings == proof.filings and found.excluded == proof.filings[1:]
        assert found.family.projected == (early.question,)
    assert outcomes(search((), ()).result)[()][0] == 0
    assert search((late, early), (late, early), search_budget=1).result.unfinished is not None
    for changed in (late, replace(early, audience="other"), replace(early, via=("copy",)),
                    replace(early, source="rumour"), replace(early, question=proof.filings[1])):
        with pytest.raises(Held, match="unwarranted"):
            search((changed,), (early,))

    # At least one filing succeeds, even with 24 unrelated laws free.
    wide = dict(totals=tuple(range(1, 27)), grant=True, coin=1, extra=24, budget=32)
    with pytest.raises(Held, match="decision jurisdiction"):
        search((late, early), (late, early), wide)
    # Transmission keys include the register evidence. Bind the desk anew.
    wide_proof = estates(**wide, method=partial(symbolic, roles=EITHER))
    options["offices"] = dict.fromkeys(wide_proof.formation.field.rules, "desk")
    answer = search((late, early), (late, early), wide)
    assert answer.filings == wide_proof.filings
    assert len(answer.family.rows) == 3 and len(answer.excluded) == 25
    assert {keys: v[0] for keys, v in outcomes(answer.result).items()} == {(0,): 0, (1,): 1}


def test_shared_answers_for_guarantees_only():
    from functools import partial
    from mastra.charters import Disclosure, search_disclosures, symbolic

    def compare(extra, totals, budget, exact=False):
        case = dict(totals=totals, grant=True, coin=1, extra=extra, budget=budget)
        proof = estates(**case, method=partial(symbolic, roles=EITHER))
        channels = tuple(Disclosure(q,2,"desk","roll") for q in proof.filings)
        if extra==1:
            channels = (*channels[:-1],replace(channels[-1],at=3,via=("copy",)))
        search = partial(search_disclosures, roles=EITHER, channels=channels,
                         admitted_channels=channels, correspondence="one continuing desk",
                         offices=dict.fromkeys(proof.formation.field.rules,"desk"))
        def run(factor):
            return estates(**case,method=partial(search,factor=factor))
        def boundary(result):
            assert result.unfinished is None
            return tuple({keys:(s.guaranteed_count,s.guaranteed_same,s.cuts)
                          for keys,s in side} for side in (result.sufficient,result.insufficient))
        reduced = run(True)
        if exact:
            assert boundary(reduced.result)==boundary(run(False).result)
        else:
            with pytest.raises(Held,match="incomplete charter"):
                run(False)
        return reduced

    small = compare(1,(1,2,3),8,True)
    assert small.result.insufficient[0][1].scope[2][0].via==("copy",)
    assert len(small.common)==1 and len(small.family.rows)==3
    with pytest.raises(Held,match="projection"):
        small.common[0][0].answers(small.family)
    # Exactly two grants ties the third credential to the first two.
    tied = compare(1,(2,),8,True)
    assert not tied.common and tied.family.projected==tied.filings
    wide = compare(24,tuple(range(1,27)),32)
    assert len(wide.common)==24 and len(wide.family.rows)==3 and not wide.excluded
    assert wide.result.unfinished is None
    assert {keys for keys,s in wide.result.sufficient}=={(0,),(1,)}
    assert [keys for keys,s in wide.result.insufficient]==[tuple(range(2,26))]
