from dataclasses import replace
from fractions import Fraction as F
from types import SimpleNamespace

import pytest
import B08_ECONOMY_FIXTURE as fixture
from mastra.test_cycle import study
from mastra.formation import discover_breaks, Held


def town(path, monkeypatch, other=True, breach=True):
    # Y and Z jointly change in one position. Swapping two P values
    # preserves *both* initially acquired panels, including P,Q together.
    pd = fixture.pd
    def frame(rows,columns):
        for i,row in enumerate(rows):
            j = i%4
            focal = row[:2]==["1","1"]
            y = j<2
            z = y and not (breach and focal and j==1)
            p = j==(1 if other else 3)
            if other in ("crowded","tie"):
                swap = ["0","0"] if other=="crowded" else ["1","1"]
                p = j!=(0 if row[:2]==swap else 3)
            row[2:6] = [str(int(v)) for v in (y,z,p,j==(2 if other in ("crowded","tie") else 0))]
        return pd.DataFrame(rows,columns=columns)
    with monkeypatch.context() as m:
        m.setattr(fixture,"pd",SimpleNamespace(DataFrame=frame))
        original = fixture._fixture
        m.setattr(fixture,"_fixture",lambda tag:original(f"{tag}-town-{other}-{breach}"))
        e = fixture.acquire(path)
    s = study(e)
    for k,name in zip("XWYZPQ",("shift work","outlying district","gave instruction",
                             "attended official course","attended circle","library card")):
        s.meanings[k] = replace(s.meanings[k],meaning=name,edition="term-1",contrast="")
    s.learn("XWYZ")
    s.learn("XWPQ")
    return e,s


def test_discover(tmp_path,monkeypatch):
    e,s = town(tmp_path,monkeypatch)
    r = discover_breaks(s,"XWYZ",tolerance=F(1,4))
    b, = r.breaks
    assert (b.outcome,b.markers)==("Y",("Z",))
    assert b.root.exception_rate==F(1,8) and b.root.reverse==1
    assert b.local.exception_rate==F(1,2)
    assert [p.exception_rate for p in b.parents]==[F(1,4)]*2
    assert r.atlas.complete and r.considered==2 and r.unvisited==0
    limited = discover_breaks(s,"XWYZ",tolerance=F(1,4),budget=1,extent_budget=3)
    assert not limited.breaks and limited.unvisited==1 and not limited.atlas.complete
    assert not discover_breaks(s,"XWYZ",tolerance=F(1,2)).breaks


from mastra.formation import Condition, Practice, Recognition, Document, Interpretation, constitute, reopen
from mastra.referrals import Report


def records():
    # Separate notices. No route or set of report alternatives supplied.
    return [
        ("Hall",1,"The hall admits district readers to instruct on day 5 with a seal.",
         Practice("teach",5,"reader","hall","lesson",("seal",))),
        ("College",1,"College course on day 3 issues a diploma at the dean's discretion.",
         Practice("course",3,"reader","college","diploma",veto=("dean",))),
        ("Charter",1,"Hall recognizes college diplomas as seals through day 6.",
         Recognition("hall","seal","college","diploma",1,7)),
        ("Charter",1,"Hall recognizes circle minutes as seals through day 6.",
         Recognition("hall","seal","circle","minutes",1,7)),
        ("Club",1,"On day 3 the circle issues minutes to readers with text and a room.",
         Practice("circle",3,"reader","circle","minutes",("text","room"),veto=("circle",))),
        ("Club",1,"Circle accepts a college copy as text.",
         Recognition("circle","text","college","copy",1,4)),
        ("College",1,"Copies distributed to readers on day 1.",
         Practice("copy",1,"reader","college","copy")),
        ("Club",1,"Circle accepts a library lease for a room.",
         Recognition("circle","room","library","lease",1,4)),
        ("Library",4,"On day 2 readers could rent for a coin subject to librarian assent.",
         Practice("rent",2,"reader","library","lease",spend=(("coin",1),),veto=("librarian",))),
    ]


def materials(entries=None,unknown=False):
    docs,readings,accepted = [],[],[]
    for i,(source,day,text,term) in enumerate(records() if entries is None else entries):
        d = Document(f"{source}-{i}","town",day,text)
        r = Interpretation(d.ref,text,"generated reading",term)
        docs.append(d)
        readings.append(r)
        if not unknown or i!=3:
            accepted.append((d,r))
    return docs,readings,accepted


def archive(*,cut=5,coin=1,unknown=False,entries=None,committed=()):
    docs,readings,accepted = materials(entries,unknown)
    return constitute(docs,readings,site="town",edition="test",as_of=cut,
                      stocks={"coin":coin},demand="teach",admitted=accepted,committed=committed)


def correspondence(s):
    return {k:Report(a,s.refs[a],s.meanings[a],"reader","term-1","generated implication")
            for k,a in zip(("teach","course","circle"),"YZP")}


@pytest.mark.parametrize("other",[True,False])
def test_institution_rewrites_question(tmp_path,monkeypatch,other):
    e,s = town(tmp_path,monkeypatch,other)
    r = discover_breaks(s,"XWYZ",tolerance=F(1,4))
    b, = r.breaks
    calls = []
    def issue(q):
        calls.append(q)
        return fixture.issue_followup(e,targets=q)[0]
    def examine(f):
        return reopen(s,r,b,f,correspondence(s),correspondence="generated term",
                      issuer=issue,jobs=1)
    before = examine(archive(cut=3))
    assert before.formation.open_slots == (("circle",Condition("reader","circle","room")),)
    assert not before.revisions
    assert not before.alternatives and not calls
    assert not examine(archive(coin=0)).alternatives
    after = examine(archive())
    assert len(after.alternatives)==1
    assert calls==[tuple("XWYPZ")]
    assert after.revisions[0].tests[0].clauses==({"Z","P"},)
    final = after.revisions[-1].tests[0]
    assert final.conclusion==("NOT_CONTRADICTED" if other else "CONTRADICTED")
    assert final.observation[1]==(2,int(not other),int(not other))
    e["path"].unlink()
    from mastra.formation import reanalyse
    axes,pooled,local = reanalyse(s,after)
    assert pooled.unfinished is local.unfinished is None
    if other:
        assert {frozenset(axes[i] for i in indices) for indices,c in pooled.sufficient}=={frozenset("ZP")}
        assert local.sufficient==pooled.sufficient
    else:
        assert not pooled.sufficient and not local.sufficient
        assert local.insufficient==((local.predictors,1),) and local.new_counts==1
    assert not sum(x.new_counts for x in reanalyse(s,after,budget=0)[1:])
    from mastra.formation import distinguish
    from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority
    result,counts = distinguish(s,after,_authority("MASTRA-TEST-ONLY"))
    development = result["records"][0]["development"]
    assert development["disposition"]==("RETAIN" if other else "NEGATE")
    assert development["reason"]==("With success 1/1, without 0/2" if other
                                    else "With success 0/1, without 1/2")
    assert not result["semantic_truth_effect"] and not result["actor_v3_effect"]
    replay = examine(archive()).revisions[-1]
    assert replay==after.revisions[-1]
    assert replay.spent==0 and after.revisions[-1].spent==32
    assert len(calls)==1
    uncertain = examine(archive(unknown=True)).revisions[-1].tests[0]
    assert uncertain.conclusion==("REPORT_OR_ACCESS_UNRESOLVED" if other else "CONTRADICTED")
    s.meanings["Z"]=replace(s.meanings["Z"],edition="new wording")
    with pytest.raises(Held,match="meaning"):
        examine(archive())


def test_peer_precedent_is_only_a_question(tmp_path,monkeypatch):
    from mastra.formation import investigate
    e,s = town(tmp_path,monkeypatch)
    discovery = discover_breaks(s,"XWYZ",tolerance=F(1,4))
    b, = discovery.breaks
    entries = records()+[
        ("Workshop",2,"Workshop accepts college diplomas.",
         Recognition("workshop","seal","college","diploma",2,6)),
        ("Workshop",2,"Workshop accepts circle minutes.",
         Recognition("workshop","seal","circle","minutes",2,6))]
    docs,rs,accepted = materials(entries)
    d,r = docs.pop(3),rs.pop(3)
    asked,calls = [],[]
    def issue(q):
        calls.append(q)
        return fixture.issue_followup(e,targets=q)[0]
    def run(answer, decisions=accepted, sources=rs):
        def consult(q):
            asked.append(q)
            return answer
        return investigate(s,discovery,b,documents=docs,readings=sources,
            admitted=decisions,site="town",edition="test",as_of=5,stocks={"coin":1},
            links=correspondence(s),correspondence="generated term",consult=consult,
            issuer=issue,jobs=1)
    assert not run((d,r),sources=rs[:-1]).questions and not asked
    missing = run(None)
    q, = missing.questions
    assert (q.office,q.slot,q.issuer,q.standing)==("hall","seal","circle","minutes")
    assert len(q.grounds[0])==6 and missing.before is missing.after
    with pytest.raises(Held,match="documentary question"):
        run((replace(d,published=6),r))
    pending = run((d,r),decisions=set(accepted)-{(d,r)})
    assert not pending.returns[0][-1] and pending.after.alternatives[0].unresolved
    assert not calls
    from mastra.formation import Docket, Register, Ruling, infer_recognition
    h = Register("town","test","hall","seal",5,"same hearing, complete independent files",())
    x,y = ("circle","minutes"),("parish","ticket")
    def case(ref,bundle,ok):
        text = f"{bundle} were the entire presentation. Seal {'granted' if ok else 'denied'}."
        doc = Document(ref,"town",5,text)
        return doc,Interpretation(ref,text,"register reading",Ruling("hall","seal",5,bundle,ok))
    yes,no = case("A",(x,y),True),case("B",(y,),False)
    cases = (yes,no)
    decisions = set(accepted)-{(d,r)} | set(cases) | {h}
    ambiguous = run(Docket(h,cases),decisions)
    inference, = ambiguous.deductions
    assert inference.conclusion=="OPEN" and inference.counterpolicy==((x,y),)
    assert not ambiguous.returns and not calls
    denied = case("C",(x,),False)
    assert infer_recognition(q,Docket(h,(*cases,denied)),decisions|{denied}).conclusion=="DENIED"
    single = replace(h,max_size=1,warrant="seal granted on any one recognized item")
    with pytest.raises(Held,match="regime"):
        infer_recognition(q,Docket(single,cases),decisions)
    decisions.add(single)
    contradiction = infer_recognition(q,Docket(single,(*cases,denied)),decisions|{denied})
    assert contradiction.conclusion=="INCONSISTENT" and contradiction.derived is None
    found = run(Docket(single,cases),decisions)
    assert found.deductions[0].conclusion=="ENTAILED"
    assert found.returns[0][2].term==replace(r.term,start=5,end=6)
    assert found.before.revisions[-1].tests[0].conclusion=="CONTRADICTED"
    assert found.after.revisions[-1].tests[0].conclusion=="NOT_CONTRADICTED"
    assert calls==[tuple("XWYPZ")]


def hearing(*,past=True,independent=True,coin=1,work="hear both parties"):
    # A registrar teaches a procedure, but can refuse to renew the venue.
    # Only the cooperative needs the earlier facilitator and an actual room.
    entries = [
        ("Hall",0,"Day 1 seminar for the facilitator on "+work,
         Practice("seminar",1,"facilitator","hall","attendance",veto=("registrar",),work=work)),
        ("Hall",0,"Day 3 the hall may sponsor the reader at registrar discretion.",
         Practice("official",3,"reader","hall","sponsorship",veto=("registrar",))),
        ("Union",1,"Day 3 sponsorship requires a prepared facilitator and union premises.",
         Practice("mutual",3,"reader","union","sponsorship",veto=("members",),conditions=(
             Condition("facilitator","union","procedure"),Condition("union","union","venue")))),
        ("Union",1,"Only the hall seminar on hearing both parties qualifies.",
         Recognition("union","procedure","hall","attendance",1,5,work="hear both parties")),
        ("Union",1,"A lease from the commons suffices.",
         Recognition("union","venue","commons","lease",1,5)),
        ("Commons",1,"Day 2 lease for a coin "+("by right" if independent else "by registrar assent"),
         Practice("lease",2,"union","commons","lease",spend=(("coin",1),),
                  veto=() if independent else ("registrar",))),
        ("Board",1,"Day 4 a sponsored reader may challenge the registrar.",
         Practice("appeal",4,"reader","board","public hearing",("sponsor",))),
        ("Board",1,"Hall sponsorship accepted.",Recognition("board","sponsor","hall","sponsorship",1,5)),
        ("Board",1,"Union sponsorship accepted.",Recognition("board","sponsor","union","sponsorship",1,5))]
    docs,rs,accepted = materials(entries)
    return constitute(docs,rs,admitted=accepted,site="town",edition="term",as_of=1,
                      stocks={"coin":coin},demand="appeal",committed=("seminar",) if past else ())


def test_past_instruction_can_move_authority_at_the_recipient(tmp_path):
    from mastra.recipient import serve, Situated, refine
    from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority
    from rawlsing_next.pre553_empirical_objects import exact_ref
    def cuts(f):
        return f.field.options(("appeal",)).cuts
    live = hearing()
    assert cuts(live)==(frozenset(("registrar","members")),)
    for other in (hearing(past=False),hearing(independent=False),hearing(coin=0)):
        assert cuts(other)==(frozenset(("registrar",)),)
    wrong = hearing(work="follow the chair")
    assert wrong.open_slots==(("mutual",Condition("facilitator","union","procedure")),)
    e = fixture.acquire(tmp_path,"ALIGNED")
    s = study(e)
    s.learn("XWYZ")
    s.learn("XWPQ")
    trail,_ = s.explore(issuer=lambda axes:fixture.issue_followup(e,targets=axes)[0],budget=1)
    finding = trail[0][1]
    ref = exact_ref(finding.receipt.material()["source_query_ref"])
    req = Situated("reader",live.field.scope,ref,"generated district",("0","0"),("appeal",))
    _,(entry,) = serve(s,finding,_authority("MASTRA-TEST-ONLY"),live.field,[req])
    sl = exact_ref(entry["empirical_slice"]["projection_ref"])
    def reach(f):
        return refine(s,finding,f.field,replace(req,history_scope=f.field.scope),
                      slice_ref=sl,withdrawn=("registrar",))
    secure,dependent = reach(live),reach(hearing(independent=False))
    assert secure["source_full_case_law"]==dependent["source_full_case_law"]
    assert secure["usable_in_model"] and not dependent["usable_in_model"]
    assert secure["selection"] is None and secure["route_probability"] is None
    route, = secure["material"].routes
    steps = live.trace(route)
    assert [t.name for t in steps if isinstance(t,Practice)]==["seminar","lease","mutual","appeal"]
    assert steps[0].work=="hear both parties"


def test_joint_documentary_abduction(tmp_path,monkeypatch):
    from mastra.formation import investigate
    e,s = town(tmp_path,monkeypatch)
    discovery = discover_breaks(s,"XWYZ",tolerance=F(1,4))
    b, = discovery.breaks
    entries = records()+[
        ("Workshop",2,"Workshop admits college diplomas as seals.",
         Recognition("workshop","seal","college","diploma",2,6)),
        ("Workshop",2,"Workshop admits circle minutes as seals.",
         Recognition("workshop","seal","circle","minutes",2,6)),
        ("Club",1,"Circle accepts a commons key for choir practice.",
         Recognition("circle","room","commons","key",1,5,work="choir")),
        ("Guild",1,"Guild accepts library leases as rooms.",
         Recognition("guild","room","library","lease",1,5)),
        ("Guild",1,"Guild accepts a donated key for a room.",
         Recognition("guild","room","commons","key",1,5)),
        ("Commons",1,"Readers receive free keys on day 2.",
         Practice("gift",2,"reader","commons","key")),
        ("Club",2,"Circle admits a commons key for a room.",
         Recognition("circle","room","commons","key",2,4))]
    docs,rs,accepted = materials(entries)
    room = docs.pop(),rs.pop()
    seal = docs.pop(3),rs.pop(3)
    calls = []
    def issue(q):
        calls.append(q)
        return fixture.issue_followup(e,targets=q)[0]
    def examine(coin,answers):
        return investigate(s,discovery,b,documents=docs,readings=rs,admitted=accepted,
            site="town",edition="test",as_of=5,stocks={"coin":coin},links=correspondence(s),
            correspondence="generated term",consult=lambda q:answers.get(q.slot),issuer=issue,jobs=1)
    paid = examine(1,{})
    assert [q.slot for q in paid.questions]==["seal"]
    proposal, = paid.explanations
    assert (proposal.conflict.lower,proposal.conflict.upper)==(0,F(1,2))
    assert not proposal.robust and len(proposal.conflict.witnesses)==2
    missing = examine(0,{})
    explanation, = missing.explanations
    assert {q.slot for q in explanation.required}=={"seal","room"}
    path, = explanation.paths
    assert {a.name for a in path if isinstance(a,Practice)}=={"gift","copy","circle","teach"}
    assert missing.before is missing.after
    partial = examine(0,{"seal":seal})
    assert not partial.after.alternatives and not calls
    full = examine(0,{"room":room,"seal":seal})
    assert full.after.revisions[-1].tests[0].conclusion=="NOT_CONTRADICTED"
    assert calls==[tuple("XWYPZ")]
    # Reopen after the hall charter is known. The paid route exists but
    # requires a library report denied by the uncovered instructor.
    (tmp_path/"reentry").mkdir()
    e,s = town(tmp_path/"reentry",monkeypatch,"crowded")
    discovery = discover_breaks(s,"XWYZ",tolerance=F(1,4))
    b, = discovery.breaks
    revised = correspondence(s)
    revised["rent"] = replace(revised["circle"],axis="Q",target=s.refs["Q"],reading=s.meanings["Q"])
    def retry(returned):
        return investigate(s,discovery,b,documents=docs+[seal[0]],readings=rs+[seal[1]],
            admitted=accepted,site="town",edition="test",as_of=5,stocks={"coin":1},
            links=revised,correspondence="generated library condition",consult=lambda q:returned,
            issuer=issue,jobs=1,fresh_cells=64)
    trial = retry(room)
    assert calls==[tuple("XWYPZ"),tuple("XWYPQZ")]
    assert trial.before.revisions[-1].spent==64 and trial.after.revisions[-1].spent==0
    e["path"].unlink()
    assert trial.before.alternatives
    assert trial.before.revisions[-1].tests[0].conclusion=="CONTRADICTED"
    assert [q.slot for q in trial.questions]==["room"]
    assert trial.explanations[0].residual==0
    assert trial.explanations[0].robust and trial.explanations[0].conflict.upper==0
    assert trial.after.revisions[-1].tests[0].conclusion=="NOT_CONTRADICTED"
    with pytest.raises(Held,match="documentary question"):
        retry((room[0],replace(room[1],term=replace(room[1].term,work="other procedure"))))


@pytest.mark.parametrize("other",[True,False,"crowded","tie"])
def test_discovered_measurement(tmp_path,monkeypatch,other):
    from time import perf_counter
    from mastra.formation import investigate
    e,s = town(tmp_path,monkeypatch,other)
    discovery = discover_breaks(s,"XWYZ",tolerance=F(1,4))
    b, = discovery.breaks
    entries = records()+[
        ("Workshop",2,"Workshop accepts college diplomas.",
         Recognition("workshop","seal","college","diploma",2,6)),
        ("Workshop",2,"Workshop accepts circle minutes.",
         Recognition("workshop","seal","circle","minutes",2,6))]
    if other in ("crowded","tie"):
        source,day,excerpt,rule = entries[3]
        entries[3] = (source,day,excerpt+" Registrar may withhold assent.",
                      replace(rule,veto=("registrar",)))
    docs,rs,accepted = materials(entries)
    seal = docs.pop(3),rs.pop(3)
    calls = []
    def issue(q):
        calls.append(q)
        return fixture.issue_followup(e,targets=q)[0]
    def consult(q):
        assert (q.office,q.issuer)==("hall","circle")
        return seal
    start = perf_counter()
    result = investigate(s,discovery,b,documents=docs,readings=rs,admitted=accepted,
        site="town",edition="test",as_of=5,stocks={"coin":1},links=correspondence(s),
        correspondence="generated term",consult=consult,issuer=issue,jobs=1,
        package_budget=128,fresh_cells=8)
    first,last = result.after.revisions
    print("derived measurement",calls,"seconds",perf_counter()-start,first.tests[0].proof.packages)
    assert calls==[tuple("YPZ")] and last.spent==8
    assert last.tests[0].observation is None
    assert last.tests[0].conclusion==("NOT_CONTRADICTED" if other else "CONTRADICTED")
    from mastra.formation import contrast,reanalyse,losses
    with pytest.raises(Held,match="measured joint"):
        reanalyse(s,result.after)
    reverse = contrast(s,result.after)
    assert reverse.denominators==(1,2)
    print("reverse",reverse.numerators,reverse.greater,reverse.proofs[0].packages)
    if other in ("crowded","tie"):
        from mastra.rivals import _receive
        assert reverse.greater is None and reverse.numerators==(1,None)
        pooled,*parents = losses(s,result.after)
        assert pooled.broader==() and pooled.denominators==(1,8)
        assert pooled.lost is None and len(parents)==2
        assert reverse.proofs[0].rejected
        choice = min(reverse.proofs[0].packages,key=lambda qs:(len(qs),sum(map(len,qs)),qs))
        assert choice==(tuple("XWPZ"),)
        assert _receive(s,choice[0],issue)==(True,1)
        final = contrast(s,result.after)
        assert final.greater is (other=="crowded")
        contrasts = losses(s,result.after)
        assert all(x.lost is (other=="tie") for x in contrasts)
        assert final.numerators==(1,1 if other=="crowded" else 2)
        assert len(calls)==2 and tuple("XWYPZ") not in s.panels
        from mastra.field import Record
        from mastra.formation import passage
        f = result.after.formation.field
        roll = Record(f.scope,6,(("circle",True),("course",False)),"independent term roll")
        def follow(record):
            return passage(s,result.after,record,admitted={record})
        if other=="tie":
            with pytest.raises(Held,match="historical comparison"):
                follow(replace(roll,decisions=(("circle",True),)))
            from mastra.formation import filings
            def ask(r,available=None):
                return filings(s,result.after,r,admitted={r},available=available)
            gap = replace(roll,decisions=(("circle",True),))
            assert ask(gap).packages==(frozenset({"course"}),)
            silent = ask(gap,["rent","copy"])
            assert not silent.packages and silent.differences[0][0]==frozenset()
            assert ask(roll).packages==(frozenset(),)
            # Once validation time has passed, attendance alone no longer
            # settles the remaining opportunity. Which office act matters?
            late = ask(replace(roll,through=9,source="roll and later inventory"))
            package, = late.packages
            key, = package
            assert dict(late.menu)[key][0]=="circle"
            assert {v[0] for _,v in late.cases}=={"FEASIBLE","BLOCKED_IN_MODEL"}
            from mastra.horizon import Notice
            from mastra.formation import circulation
            public = replace(roll,decisions=(),source="public cut")
            offices = {k:("hall" if k=="teach" else "registrar") for k in f.rules}
            minutes = Notice(9,"registrar","minutes delivered",("file",),("circle",))
            delayed = replace(minutes,at=10)
            seal_notice = Notice(10,"hall","validated seal",("file",),(key,))
            direct = Notice(10,"hall","minutes delivered",("file",),("circle",))
            news = (minutes,delayed,seal_notice,direct)
            step,good,bad,todo = circulation(s,result.after,roll,common=public,
                admitted={roll,public},offices=offices,correspondence="generated desks",
                channels=news,admitted_channels=news)
            assert todo is None
            assert {qs for qs,_ in good}=={(minutes,seal_notice),(minutes,direct)}
            assert all(result.security.guaranteed_same==0 and
                       set(result.security.retrospective)=={1} for _,result in bad)
            assert all(result.instructions for _,result in good)
            # One body can control both institutional and information
            # channels. The librarian has no residual veto over past rent.
            from mastra.formation import Dispatch,Condition,documented_circulation
            def circular(audience,when,veto,validation=None,work="",date=1):
                text = f"Send {work} minutes to {audience} at {when} via {veto} on {validation}."
                doc = Document(text,"town",date,text)
                term = Dispatch("test","circle","minutes","reader",audience,1,10,when,
                                veto,validation,work)
                return doc,Interpretation(text,text,"term circular",term)
            papers = [circular("registrar",9,("clerk",)),circular("registrar",10,()),
                      circular("hall",10,("porter","registrar"),Condition("reader","hall","seal")),
                      circular("hall",10,("messenger",)),circular("hall",10,(),work="choir"),
                      circular("hall",10,("later",),date=6),circular("hall",10,("unconfirmed",))]
            def documented(evidence):
                return documented_circulation(s,result.after,roll,common=public,
                    admitted={roll,public,*evidence},offices=offices,
                    correspondence="generated desks",readings=papers)
            archive,(_,supports,failures,unfinished) = documented(papers[:-1])
            assert archive.withheld==tuple(papers[-2:]) and archive.unmatched==(papers[4],)
            control = {n:v for n,v,*_ in archive.channels}
            assert [n.via for n in control]==[("circle",),("circle",),(key,),("circle",)]
            assert unfinished is None
            assert {frozenset(names) for names,_ in supports}=={
                frozenset(("registrar","clerk",last)) for last in ("porter","messenger")}
            assert {p.security.withdrawn for _,p in failures}=={
                frozenset(["registrar"]),frozenset(["clerk"]),frozenset(["porter","messenger"])}
            restricted,(_,supports,failures,unfinished) = documented(papers[1:-1])
            assert papers[0] in restricted.withheld
            assert not supports and unfinished is None
            (_,failure), = failures
            assert not failure.security.withdrawn and not failure.security.guaranteed_same
            assert set(failure.security.retrospective)=={1}
            from mastra.formation import missing_news
            def seek(evidence):
                packages,_ = missing_news(s,result.after,roll,common=public,
                    admitted={roll,public,*evidence},offices=offices,
                    correspondence="generated desks",readings=papers)
                return {frozenset((q.event,q.audience,q.by) for q in qs) for qs in packages}
            early = ("circle","registrar",9)
            assert seek([])=={frozenset((early,(event,"hall",10))) for event in ("circle",key)}
            assert seek(papers[1:-1])=={frozenset([early])}
            assert seek(papers[:-1])=={frozenset()}
            from mastra.formation import seek_circulars
            def find(evidence,respond,lookups=3):
                return seek_circulars(s,result.after,roll,common=public,
                    admitted={roll,public,*evidence},offices=offices,readings=(),
                    correspondence="generated desks",consult=respond,lookups=lookups)
            with pytest.raises(Held,match="delivery question"):
                find(papers[:4],lambda q:papers[1],1)
            def answer(q):
                if q.audience=="registrar":
                    return papers[0]
                return papers[3] if q.event=="circle" else None
            acquired = find(papers[:4],answer)
            assert acquired.returns[0][0].by==9 and acquired.remaining==((),)
            assert acquired.readings==(papers[0],papers[3])
            assert [len(qs) for qs,_ in acquired.rounds]==[2,2,1]
            def challenge(who):
                def consult(q):
                    assert q.independent_of=={who}
                    return papers[2] if q.event==key else papers[3]
                return seek_circulars(s,result.after,roll,common=public,withdrawn=(who,),
                    admitted={roll,public,*papers[:4]},offices=offices,readings=acquired.readings,
                    correspondence="generated desks",consult=consult,lookups=2)
            bypass = challenge("messenger")
            assert bypass.remaining==((),) and bypass.readings[-1]==papers[2]
            assert {q.event for qs in bypass.rounds[0][0] for q in qs}=={"circle",key}
            fixed = challenge("registrar")
            assert not fixed.remaining and not fixed.returns
            from mastra.formation import challenge_powers
            def recover(q):
                if q.event==key and "porter" not in q.independent_of:
                    return papers[2]
                return None
            changed = challenge_powers(s,result.after,roll,common=public,
                admitted={roll,public,*papers[:4]},offices=offices,readings=acquired.readings,
                correspondence="generated desks",consult=recover,lookups=8)
            assert len(changed.rounds)==2 and not changed.untested
            def blockers(stage):
                return {p.security.withdrawn for _,p in stage[1][2]}
            old,new = map(blockers,changed.rounds)
            assert old-new=={frozenset(["messenger"])}
            assert new-old=={frozenset(["messenger","porter"])}
            assert {cut for cut,_ in changed.inquiries}==old|new
            incomplete = find(papers[1:4],answer)
            assert incomplete.returns[0][2]=="WITHHELD"
            assert incomplete.readings==(papers[3],)
            assert [q.audience for qs in incomplete.remaining for q in qs]==["registrar"]
            public_gap = replace(public,decisions=(("course",False),))
            split,yes,no,unfinished = circulation(s,result.after,gap,common=public_gap,
                admitted={gap,public_gap},offices=offices,correspondence="generated desks",
                channels=(minutes,seal_notice),admitted_channels=news)
            assert unfinished is None and len(yes)==1 and len(no)==2
            assert all(p.record==public_gap for p,_ in split.continuations)
            denial = replace(public,decisions=(("circle",False),))
            with pytest.raises(Held,match="no compatible archival case"):
                passage(s,result.after,gap,common=denial,admitted={gap,denial})
            assert step.practice=="circle"
            assert set(step.earlier.cuts)=={frozenset([v]) for v in ("librarian","circle","registrar")}
            for prefix,access in step.continuations:
                assert "rent" in prefix.occurred
                assert access.cuts==(frozenset({"registrar"}),)
        else:
            with pytest.raises(Held,match="no established contrast loss"):
                follow(roll)
    else:
        assert reverse.greater is other
        assert reverse.numerators==((1,0) if other else (0,1))


def test_delivery_succession():
    from mastra.formation import Dispatch,dated_distribution
    from mastra.field import Record
    from mastra.succession import Succession,Transfer,identity,revise

    # One independently located term. Its validation desk is replaced
    # between the issue of minutes and the decision on their standing.
    def edition(name,cut,desk,arrival,validation):
        docs,rs,accepted = materials(records()+[
            ("Courier",4,"A certified package can be sent on day 4 for one coin.",
             Practice("certify",4,"reader","courier","package",spend=(("coin",1),)))])
        form = constitute(docs,rs,site="town",edition=name,as_of=5,
                          stocks={"coin":1,"guild":1},demand="teach",admitted=accepted,include=("certify",))
        f = form.field
        offices = {k:("hall" if k=="teach" else desk) for k in f.rules}
        audience = "hall" if validation else desk
        text = f"{name} sends {'validation' if validation else 'minutes'} to {audience} at {arrival}"
        d = Document(name,"town",5,text)
        rule = Dispatch(name,"circle","minutes","reader",audience,1,10,arrival,(),
                        Condition("reader","hall","seal") if validation else None)
        pair = d,Interpretation(name,text,"generated circular",rule)
        public = Record(f.scope,cut,(),"public register "+name)
        archive,q = dated_distribution(form,public,offices=offices,correspondence=name,
            readings=(pair,),admitted=(pair,public))
        assert len(archive.channels)==1
        return q

    old = edition("first",7,"registrar",7,False)
    new = edition("second",8,"board",10,True)
    f = old.fields[0]
    private = Record(f.scope,7,(("circle",True),("course",False)),"private roll")
    future = {k for k,a in f.rules.items() if a.at>7}
    accounts = {r for k in future for m in (f.rules[k].requires,f.rules[k].uses,
                                           f.rules[k].yields) for r in m}
    def assess(before,transfers,discover=False,*,payer="coin",filed=False):
        target = replace(new,records=(replace(new.records[0],decisions=(("certify",True),),
                                              source="courier file"),)) if filed else new
        change = Succession(identity(before),identity(target),tuple((k,k) for k in sorted(future)),
            tuple((k,payer if k=="coin" else k) for k in sorted(accounts)),transfers,"generated continued accounts")
        if discover:
            from mastra.succession import handovers
            return handovers(before,target,change,{"teacher":(("teach",),)},given=(private,),
                admitted=(*before.records,*target.records,private,change))[0]
        revision = revise(before,target,change,given=(private,),
            admitted=(*before.records,*target.records,private,change))
        return revision.inquiry.prospects({"teacher":(("teach",),)},given=revision.given,
            admitted=revision.admitted,withdrawn=()).security
    transfer = Transfer(0,"board",9,"handover register")
    absent = assess(old,())
    assert set(absent.retrospective)=={1} and absent.guaranteed_same==0
    assert assess(old,(transfer,)).guaranteed_same==1
    assert assess(old,(replace(transfer,at=10),)).guaranteed_same==0
    with pytest.raises(Held,match="undelivered"):
        assess(edition("first",7,"registrar",8,False),(transfer,))

    ((question,),) = assess(old,(),True)
    assert (question.channel,question.audience,question.by)==(0,"board",9)
    assert assess(old,(transfer,),True)==((),)
    assert assess(edition("first",7,"registrar",8,False),(),True)==()

    # The return names exactly the requested file and deadline, but
    # requires a new dispatch after rent has exhausted the reader's coin.
    conditional = replace(transfer,via=("certify",),source="certified handover only")
    assert assess(old,(conditional,)).guaranteed_same==0
    ((again,),) = assess(old,(conditional,),True)
    assert again==question
    assert assess(old,(conditional,transfer),True)==((),)

    # The guild has its own inherited account. Means alone cannot
    # establish that the courier actually sent the package by the cut.
    assert assess(old,(conditional,),payer="guild").guaranteed_same==0
    assert assess(old,(conditional,),payer="guild",filed=True).guaranteed_same==1
    with pytest.raises(Held,match="compatible archival case|incompatible"):
        assess(old,(conditional,),filed=True)

    from mastra.succession import restorations,Sponsorship,FiledDecision
    payment = Sponsorship("coin","guild")
    filing = (replace(new.records[0],decisions=(("certify",True),),source="courier file"),)
    def license(payer,records):
        return Succession(identity(old),identity(replace(new,records=records)),
                          tuple((k,k) for k in sorted(future)),
                          tuple((k,payer if k=="coin" else k) for k in sorted(accounts)),
                          (conditional,),"generated treasury and filing correspondence")
    base = license("coin",new.records)
    authority = (*old.records,*new.records,private,*filing,base,
                 license("coin",filing),license("guild",new.records))
    def search(*extra,budget=4):
        return restorations(old,new,base,{"teacher":(("teach",),)},payers=(payment,),
                            filings=(filing,),admitted=(*authority,*extra),given=(private,),
                            budget=budget)
    answer = search(license("guild",filing))
    winner, = answer.minimal
    fact = FiledDecision(0,"certify",True)
    assert winner.records==filing
    assert winner.premises=={payment,fact} and winner.prospects.security.guaranteed_same==1
    assert {r.premises for r in answer.insufficient}=={frozenset(),frozenset({payment})}
    rejected, = answer.held
    assert rejected.premises=={fact} and rejected.prospects is None
    assert "compatible archival case" in rejected.held or "incompatible" in rejected.held
    absent = search()
    assert not absent.sufficient and len(absent.held)==2
    assert absent.held[-1].warrant is None and "missing exact" in absent.held[-1].held
    short = search(license("guild",filing),budget=1)
    assert short.untested==3 and short.minimal is None
