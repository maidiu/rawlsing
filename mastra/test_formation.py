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
            row[2:6] = [str(int(v)) for v in (y,z,p,j==0)]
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


from mastra.formation import Practice, Recognition, Document, Interpretation, constitute, reopen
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
    assert before.formation.open_slots == (("circle","room"),)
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
    assert examine(archive()).revisions[-1]==after.revisions[-1]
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
            demand="teach",issuer=issue,jobs=1)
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
    found = run((d,r))
    assert found.before.revisions[-1].tests[0].conclusion=="CONTRADICTED"
    assert found.after.revisions[-1].tests[0].conclusion=="NOT_CONTRADICTED"
    assert calls==[tuple("XWYPZ")]
