from fractions import Fraction as F
import pytest
import z3 as z

from mastra.horizon import Horizon, Notice
from mastra.field import Activity as A, Field
from mastra.plans import Courses, Held, Limits, Conflict


def shifts(*,news=False):
    # School and clinic each assign an early or a late slot. Two local
    # calendar changes are initially known only at the respective desks.
    days = ("00","01","10","11")
    offices = ("school","clinic")
    fields = [Field("district",day,3,{"paper":1},[
        A("publish",0,("council",),"circular",{"paper":1},veto=("council",)),
        *(A(k,2,(k,),"late slot allowed") for k in offices)]) for day in days]
    notices = [Notice(1,k,"local calendar",tuple(d[i] for d in days))
               for i,k in enumerate(offices)]
    if news:
        notices.append(Notice(2,"clinic","cross-district calendar",("0","0","1","1"),
                              ("publish",)))
    return Horizon(fields,dict(publish="clerk",school="school",clinic="clinic"),
                   notices,correspondence="same service roles under four calendar interventions")


def fits(h):
    return tuple(z.If((r["school"]!=r["clinic"])==(i==3),1,0)
                 for i,r in enumerate(h.rows))


def test_locally_indistinguishable_margins_and_global_obstruction():
    h = shifts()
    trials = Courses(h)
    good = fits(h)
    # Any three requirements can be met, but the fourth must fail.
    for i in range(4):
        result = trials.envelope([v-1 for j,v in enumerate(good) if i!=j],
                                 (),good[i],z.IntVal(1))
        assert isinstance(result,Limits) and result.lower==result.upper==0
    failure = trials.envelope([v-1 for v in good],(),good[0],z.IntVal(1))
    assert isinstance(failure,Conflict)
    assert failure.certificate.value==F(-1,4)
    assert failure.certificate.scores==tuple((j,F(1,4)) for j in range(4))
    success = Courses(h).envelope((),(),sum(good),z.IntVal(4))
    assert (success.lower,success.upper)==(F(1,4),F(3,4))
    assert sum(p for p,_ in success.attained[1])==1
    other = shifts(news=True)
    assert Courses(other).envelope((),(),sum(fits(other)),z.IntVal(4)).upper==1
    closed = Courses(other,withdrawn=("council",))
    assert closed.envelope((),(),sum(fits(other)),z.IntVal(4)).upper==F(3,4)


def test_conditional_mixture_open_limit_and_cap():
    h = shifts()
    a,b = [z.If(h.rows[0][k],1,0) for k in ("school","clinic")]
    both = z.If(z.And(a==1,b==1),1,0)
    r = Courses(h).envelope((2*a-1,1-2*a),[both],both,a)
    assert (r.lower,r.upper)==(0,1) and r.attained[0] is None and r.attained[1]
    with pytest.raises(Held,match="budget"):
        Courses(h,budget=1).envelope((2*a-1,1-2*a),(),both,a)
