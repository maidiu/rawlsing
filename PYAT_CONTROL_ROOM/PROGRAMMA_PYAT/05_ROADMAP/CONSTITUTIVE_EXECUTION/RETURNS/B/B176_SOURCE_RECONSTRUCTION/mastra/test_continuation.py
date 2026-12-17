from dataclasses import replace
from fractions import Fraction as F
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority
from rawlsing_next.pre553_empirical_objects import exact_ref
from mastra.test_cycle import study
from mastra.test_plans import shifts
from mastra.families import Basis, Bound, Event, Held, match
from mastra.recipient import Calibration, Situated, Proposal, extend, serve
from mastra.continuation import Arm, Fact, Indicator, Disclosure, Experiment, continuation
from mastra.plans import Conflict, Limits

SAME = Event(("education","health"),frozenset([(0,0),(1,1)]))
DIFFERENT = Event(SAME.axes,frozenset([(0,1),(1,0)]))
HALF = F(1,2)


@pytest.fixture
def received(tmp_path):
    e = acquire(tmp_path,"OPPOSED")
    s = study(e)
    s.learn("XWYZ")
    s.learn("XWPQ")
    f = s.investigate(s.propose()[0],issuer=lambda q:issue_followup(e,targets=q)[0])
    assert f.rate==0
    e["path"].unlink()
    baseline = shifts().fields[0]
    ref = exact_ref(f.receipt.material()["source_query_ref"])
    req = Situated("applicant",baseline.scope,ref,"modeled desk use",("0","0"),("school",))
    _,(o,) = serve(s,f,_authority("MATCHED"),baseline,[req])
    tips = [tuple(a["motif"]) for a in o["alternatives"]]
    assert set(tips)=={("0","1"),("1","0")}
    return s,f,req,exact_ref(o["empirical_slice"]["projection_ref"])


def assignment(f,h,*,require=4):
    arms = []
    for i,field in enumerate(h.fields):
        b = Basis("fixed district","modeled calendar","calibrated mass","same applicant roles")
        bs = [Bound(b,"half late",match(**{a:1}),HALF,HALF) for a in SAME.axes]
        if i<require:
            bs.append(Bound(b,"timing requirement",DIFFERENT if i==3 else SAME,1,1))
        m = Calibration(f.receipt.ref,f.question.meanings,field.scope,b,
                        tuple((a,(0,1)) for a in SAME.axes),tuple(bs))
        arms.append(Arm(m,(Indicator("education",1,(("school",),),"school register"),
                           Indicator("health",1,(("clinic",),),"clinic register"))))
    return Experiment(h.scope,tuple(arms),"fixed measured composition across calendars",
                      "common lottery for paired services independent of applicants and calendar")


def ask(received,h,exp,*,query=((3,DIFFERENT),),tip=("0","1"),**kwargs):
    s,f,req,sl = received
    return continuation(s,f,req,h,exp,slice_ref=sl,configuration=tip,query=query,**kwargs)


def test_no_shared_implementation_despite_all_separate_passes(received):
    s,f,req,sl = received
    h = shifts()
    exp = assignment(f,h)
    for i,(field,arm) in enumerate(zip(h.fields,exp.arms)):
        o = extend(s,f,field,replace(req,history_scope=field.scope),slice_ref=sl,
                   configuration=("0","1"),model=arm.model,event=DIFFERENT if i==3 else SAME)
        assert o["envelope"].lower==1
    failure = ask(received,h,exp)
    r = failure["answer"]
    assert isinstance(r,Conflict) and r.certificate.value==F(-1,4)
    assert {failure["restrictions"][i][0] for i,q in r.certificate.scores}==set(range(4))
    assert {failure["restrictions"][i][1].source for i,q in r.certificate.scores}=={"timing requirement"}
    forced = ask(received,h,assignment(f,h,require=3))
    assert forced["answer"].upper==0
    informed = shifts(news=True)
    other = assignment(f,informed)
    ok = ask(received,informed,other)
    assert ok["answer"].lower==1 and ok["empirical"]["source"]==failure["empirical"]["source"]
    assert ok["actor"] is ok["observed_joint_with_context"] is ok["selected_law"] is None
    publishing = (s,f,replace(req,activities=("publish",)),sl)
    closed = ask(publishing,informed,other,withdrawn=("council",))
    assert isinstance(closed["answer"],Conflict)
    assert closed["empirical"]["material"].state=="BLOCKED_IN_MODEL"
    print("schedule",[(x["columns"],x["oracle_checks"]) for x in (failure,forced,ok)])
    with pytest.raises(Held):
        ask(received,informed,exp)
    with pytest.raises(Held):
        ask(received,h,exp,tip=("0","0"))
    with pytest.raises(Held):
        ask(received,h,replace(exp,independent_lottery=""))


def test_knowledge_of_response_requires_an_independent_channel(received):
    s,f,req,sl = received
    h = shifts()
    exp = assignment(f,h,require=0)
    reported = match(Y='"1"')
    first = exp.arms[0]
    prop = Proposal(reported,"education",((0,0),(1,1)),"hypothetical targeting")
    exp = replace(exp,arms=(replace(first,proposals=(prop,)),*exp.arms[1:]))
    query = ((0,match(education=1)),)
    def with_message(office,at):
        notice = Disclosure(reported,office,at,"fictional application declaration",("publish",))
        return replace(exp,disclosures=(notice,))
    for e in (exp,with_message("clinic",2),with_message("school",3)):
        assert isinstance(ask(received,h,e,query=query)["answer"],Conflict)
    public = with_message("school",2)
    yes = ask(received,h,public,query=query,tip=("1","0"))
    no = ask(received,h,public,query=query)
    assert yes["answer"].lower==1 and no["answer"].upper==0
    assert len(yes["row_order"])==8
    assert len(yes["empirical"]["source_full_case_law"])==2
    assert isinstance(ask(received,h,public,query=query,withdrawn=("council",))["answer"],Conflict)
    with pytest.raises(Held,match="branch budget"):
        ask(received,h,public,branch_budget=7)


def test_world_fact_can_vary_without_becoming_public_knowledge(received):
    _,f,_,_ = received
    h = shifts()
    exp = assignment(f,h,require=0)
    def attach(i,arm):
        m = arm.model
        domain = ("office_open",(0,1))
        b = Bound(m.basis,"imposed alternating hours",match(office_open=1),i%2,i%2)
        return replace(arm,model=replace(m,domains=(*m.domains,domain),bounds=(*m.bounds,b)),
                       readings=(*arm.readings,Fact("office_open",i%2,"independent roster")))
    exp = replace(exp,arms=tuple(attach(i,arm) for i,arm in enumerate(exp.arms)))
    out = ask(received,h,exp,query=((0,match(office_open=0)),(1,match(office_open=1))))
    assert isinstance(out["answer"],Limits) and out["answer"].lower==1
    # School sees the same local calendar in 00 and 01. A new roster fact
    # can vary. The school cannot condition its slot on that hidden change.
    same = ask(received,h,exp,query=((1,match(education=1)),),given=((0,match(education=0)),))
    assert same["answer"].upper==0
    impossible = ask(received,h,exp,given=((0,match(office_open=1)),))
    assert impossible["answer"].reason=="NO_SIMULTANEOUS_SUPPORT"
