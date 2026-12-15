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
