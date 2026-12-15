import pytest
from dataclasses import replace
from mastra.formation import Document, Interpretation, Practice, Register, Ruling, Tally, Docket
from mastra.charters import reconstruct, Held


def estates(totals=None, *, grant=False, budget=8, coin=2, late=False):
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
    tallies = () if totals is None else (record("roll",Tally("hall","seal",2,(x,y),totals),
                                             3 if late else 2),)
    docs,readings = zip(*acts)
    return reconstruct(docs,readings,site="town",edition="term",as_of=2,stocks={"coin":coin},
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


def test_nonlocal_change_without_pairwise_disagreement():
    from mastra.charters import Correspondence,changes
    x,y = ("circle","minutes"),("parish","ticket")
    def record(t,ref):
        d = Document(ref,"town",t.day,str(t))
        return d,Interpretation(ref,d.text,"generated transcript",t)
    def compare(days,extra=None,budget=32,method=changes):
        dockets,tallies,admitted = [],[],[]
        for day in days:
            h = Register("town","term","hall","seal",day,"one recognized item suffices",(),1)
            items = {1:(x,y),2:(x,),3:(y,)}[day]
            case = record(Ruling("hall","seal",day,items,day==1),f"ruling-{day}")
            cases = [case]
            if day==2 and extra is not None:
                cases.append(record(Ruling("hall","seal",day,(y,),extra),"middle"))
            # Dated inventory names both items, leaves all counts open.
            tally = record(Tally("hall","seal",day,(x,y),(0,1,2)),f"list-{day}")
            dockets.append(Docket(h,tuple(cases)))
            tallies.append(tally)
            admitted.extend((h,*cases,tally))
        link = Correspondence(tuple((d.register,(x,y)) for d in dockets),
                              "same two credential functions on the three rolls")
        return method(site="town",edition="term",as_of=3,dockets=dockets,tallies=tallies,
                       admitted=(*admitted,link),correspondence=link,budget=budget)
    for days in ((1,2),(2,3),(1,3)):
        assert compare(days).schedules==(frozenset(),)
    history = compare((1,2,3))
    assert history.conflicts==((0,2),) and history.schedules==(frozenset({0}),frozenset({1}))
    for gaps,rows in zip(history.schedules,history.witnesses):
        assert gaps=={i for i,(a,b) in enumerate(zip(rows,rows[1:])) if a!=b}
    assert compare((1,2,3),True).schedules==(frozenset({1}),)
    assert compare((1,2,3),False).schedules==(frozenset({0}),)
    assert compare((1,2,3),budget=1).schedules is None

    from mastra.charters import localize
    questions = compare((1,2,3),method=localize)
    assert questions.minimal and all(questions.minimal)
    assert len(questions.minimal)==1
    key, = questions.minimal[0]
    answer = questions.filings[key]
    assert (answer.register.day,answer.items)==(2,(y,))
    assert compare((1,2),method=localize).minimal==()
    assert compare((1,2,3),False,method=localize).minimal==(frozenset(),)
    assert compare((1,2,3),budget=6,method=localize).tests<=6
