from dataclasses import replace

import pytest

from mastra.field import Activity as A, Field, Record
from mastra.horizon import DatedInquiry, Notice, Held
from mastra.succession import Succession, Transfer, identity, revise


def stage(f,cut,office,news=(),facts=(),budget=8):
    record = Record(f.scope,cut,facts,"generated ledger "+f.scope[1])
    return DatedInquiry((f,),tuple((k,office) for k in f.rules if k not in f.obligations),
                        news,"generated coverage", (record,),budget)


def joint(a,b,acts,accounts,transfers=(),given=()):
    change = Succession(identity(a),identity(b),acts,accounts,transfers,"generated reform")
    return revise(a,b,change,admitted=(*a.records,*b.records,change,*given),given=given)


def assess(result,role,withdrawn=()):
    return result.inquiry.prospects(role,given=result.given,admitted=result.admitted,
                                    withdrawn=withdrawn)


def test_hall_succession():
    receipt = Notice(1,"union","posted receipt",("paid",),("0",))
    # Move the contributions to tick 0 so the receipt is observable at 1.
    club = Field("hall","winter",2,{"coin":0},[
        A(str(i),0,("member",),"dues",yields={"coin":1}) for i in range(26)]+[
        A("rent",3,("union",),"lease",uses={"coin":1},veto=("owner",))])
    old = stage(club,1,"union",(receipt,),budget=3)
    stub = Record(club.scope,1,(("0",True),),"private receipt")
    move = Transfer(0,"committee",2,"signed file transfer")
    def successor(office="committee"):
        # Template stock cannot pay for a successor activity.
        return stage(Field("hall","spring",3,{"fund":900},[
            A("lease",3,("club",),"new charter",uses={"fund":1},veto=("board",))]),
            2,office,budget=3)
    new = successor()
    role = {"class":[("lease",)]}
    def run(b=new,transfers=(move,),acts=(("rent","lease"),)):
        return joint(old,b,acts,(("fund","coin"),),transfers,(stub,))
    shifted = run()
    result = assess(shifted,role)
    assert result.security.guaranteed_same==1 and result.security.cuts==({"board"},)
    assert len(result.witnesses)==3 and len(result.security.cases)==1
    assert set(dict(w.remaining)["coin"] for w in result.witnesses)<={*range(27)}
    assert assess(shifted,role,("owner",)).security.guaranteed_same==1
    assert assess(shifted,role,("board",)).security.guaranteed_same==0
    (rule,), = result.instructions
    assert rule.office=="committee" and rule.decide({0:"paid"}) and not rule.decide({0:None})
    for rev in (run(transfers=()),run(successor("union"),()),run(transfers=(replace(move,at=4),))):
        blind = assess(rev,role).security
        assert blind.guaranteed_same==0 and set(blind.retrospective)=={1}
    with pytest.raises(Held,match="ambiguous"):
        run(acts=())
    with pytest.raises(Held,match="transfer"):
        run(transfers=(replace(move,audience="other"),))
    with pytest.raises(Held,match="fresh"):
        joint(old,new,(("rent",None),),(("fund",None),))
    with pytest.raises(Held,match="unwarranted"):
        revise(old,new,replace(shifted.warrant,source="rumour"),
               admitted=(*old.records,*new.records,shifted.warrant))
    with pytest.raises(Held,match="unwarranted"):
        revise(old,successor("union"),shifted.warrant,
               admitted=(*old.records,*new.records,shifted.warrant))


def test_obligations_and_conflicts():
    a = stage(Field("ward","v1",1,{"cash":2},[
        A("spent",1,("hall",),"book",uses={"cash":1}),
        A("due",4,("hall",),"invoice",uses={"cash":1}),
        A("pass",4,("hall",),"bylaw",excludes=("spent",))],committed=("due",)),
        1,"desk",facts=(("spent",True),))
    def later(due=1,committed=("pay",)):
        return stage(Field("ward","v2",2,{"fund":5},[
            A("pay",4,("club",),"invoice",uses={"fund":due}),
            A("issue",4,("club",),"bylaw"),
            A("extra",4,("club",),"new offer",uses={"fund":1})],committed=committed),2,"club")
    def build(b,continuation):
        return joint(a,b,(("due","pay"),("pass",continuation)),(("fund","cash"),))
    same = build(later(),"issue")
    replacement = build(later(),None)
    # A renaming retains the disqualification. A separately warranted new
    # entitlement after abolition can admit the very same person.
    role = {"reader":[("issue",)]}
    assert assess(same,role).security.guaranteed_same==0
    assert assess(replacement,role).security.guaranteed_same==1
    assert assess(replacement,{"extra":[("extra",)]}).security.guaranteed_same==0
    for b in (later(2),later(committed=())):
        with pytest.raises(Held,match="obligation"):
            build(b,"issue")


def test_reform_cannot_select_the_past():
    old = stage(Field("port","a",1,{"coin":0},[
        A("collect",1,("council",),"dues",yields={"coin":1}),
        A("levy",3,("council",),"tax",uses={"coin":1})]),1,"council")
    new = stage(Field("port","b",2,{"coin":1},[
        A("mandatory",3,("board",),"tax",uses={"coin":1})],committed=("mandatory",)),2,"board")
    with pytest.raises(Held,match="lost compatible past"):
        joint(old,new,(("levy","mandatory"),),(("coin","coin"),))
    # An obligation had required earlier collection. A new donor would
    # allow an impossible earlier omission to pass as history.
    a = stage(Field("port","a",1,{"coin":0},[
        A("collect",1,("council",),"dues",yields={"coin":1}),
        A("levy",4,("council",),"tax",uses={"coin":1})],committed=("levy",)),1,"council")
    b = stage(Field("port","b",2,{"coin":0},[
        A("donate",3,("patron",),"subsidy",yields={"coin":1}),
        A("mandatory",4,("board",),"tax",uses={"coin":1})],committed=("mandatory",)),2,"board")
    inherited = joint(a,b,(("levy","mandatory"),),(("coin","coin"),))
    assert inherited.excluded==((),)
    assert inherited.inquiry.fields[0].options(("donate",),forbidden=("collect",)).state=="BLOCKED_IN_MODEL"
    secured = assess(inherited,{"dues":[("collect","mandatory")]})
    assert secured.security.guaranteed_same==1 and secured.witnesses[0].occurred=={"collect"}
    # Another successor inherits the restriction, not a particular donor policy.
    c = stage(Field("port","c",3,{"coin":0},[
        A("gift",3,("charity",),"gift",yields={"coin":1}),
        A("remit",4,("board",),"tax",uses={"coin":1})],committed=("remit",)),3,"board")
    third = joint(inherited.inquiry,c,(("mandatory","remit"),("donate","gift")),(("coin","coin"),))
    later = assess(third,{"dues":[("collect","remit")]})
    assert later.security.guaranteed_same==1
    assert {w.prefix.occurred for w in third.inquiry.fields[0].prefixes(
        third.inquiry.records[0],admitted=third.admitted,budget=2)}=={frozenset(["collect"]),frozenset(["collect","gift"])}


def test_intervening_records_and_shared_templates():
    old = Field("ward","term",1,{"cash":1},[
        A("spend",1,("hall",),"account",uses={"cash":1})])
    new = Field("ward","council",2,{"coin":1},[
        A("file",2,("hall",),"application",uses={"coin":1}),
        A("teach",3,("hall",),"lesson",uses={"coin":1})])
    def two(f,t,records):
        return DatedInquiry((f,f),tuple((k,"desk") for k in f.rules),(),"same site",
                            tuple(Record(f.scope,t,r,"accounts") for r in records))
    a = two(old,1,[(("spend",True),),(("spend",False),)])
    b = two(new,2,[(),()])
    accounts = (("coin","cash"),)
    rev = joint(a,b,(),accounts)
    x,y = rev.inquiry.fields
    assert x.scope!=y.scope
    assert x.capacity({"reader":[("teach",)]})==(0,0)
    assert y.capacity({"reader":[("teach",)]})==(1,1)
    with pytest.raises(Held,match="intervening record"):
        joint(a,two(new,2,[(("file",True),),()]),(),accounts)
    later = joint(a,two(new,2,[(),(("file",True),)]),(),accounts)
    assert set(assess(later,{"reader":[("teach",)]}).security.retrospective)=={0}


def test_filing_contents_determine_minimal_support():
    from mastra.succession import FiledDecision,restorations
    a = stage(Field("post","1",1,{},[A("open",1,("desk",),"log")]),1,"desk")
    b = stage(Field("post","2",2,{"pass":0},[
        A("file",2,("desk",),"file",yields={"pass":1}),
        A("duplicate",2,("desk",),"copy"),
        A("use",3,("board",),"entry",uses={"pass":1})]),2,"board")
    def packet(*decisions):
        return (replace(b.records[0],decisions=decisions,source="register"),)
    yes,no = ("file",True),("file",False)
    full = packet(yes,("duplicate",False))
    filings = (full,packet(no),packet(yes))
    def link(records):
        return Succession(identity(a),identity(replace(b,records=records)),(),
                          (("pass",None),),(),"recorded change")
    base = link(b.records)
    admitted = (*a.records,*b.records,base,*(r[0] for r in filings),*map(link,filings))
    result = restorations(a,b,base,{"user":[("use",)]},payers=(),filings=filings,admitted=admitted)
    assert len(result.sufficient)==2 and len(result.insufficient)==2 and not result.held
    winner, = result.minimal
    assert winner.premises=={FiledDecision(0,"file",True)}
    assert winner.records==packet(yes)
    # The larger packet cannot authorize its own unoffered subset.
    alone = restorations(a,b,base,{"user":[("use",)]},payers=(),filings=(full,),admitted=admitted)
    assert alone.minimal[0].records==full and len(alone.minimal[0].premises)==2


def test_sparse_independent_treasuries():
    from mastra.succession import Sponsorship,restorations
    # Every office needs its own single coin. Only two full agreements
    # are documented, at opposite ends of the candidate order.
    n = 26
    names = tuple(f"office-{i}" for i in range(n))
    old = stage(Field("school","old",1,
        {**dict.fromkeys(names,0),**{"fund-"+k:1 for k in names}},
        [A("opened",1,("hall",),"register")]),1,"hall")
    new = stage(Field("school","new",2,dict.fromkeys(names,1),[
        A("teach",3,("board",),"school agreement",uses=dict.fromkeys(names,1))]),2,"board")
    def license(prefix):
        return Succession(identity(old),identity(new),(),tuple((k,prefix+k) for k in names),
                          (),"generated treasury agreement")
    base,full = license(""),license("fund-")
    alternatives = tuple(Sponsorship(k,"fund-"+k) for k in names)
    args = dict(payers=alternatives,filings=(),admitted=(*old.records,*new.records,base,full))
    roles = {"teacher":[("teach",)]}
    found = restorations(old,new,base,roles,budget=2,**args)
    assert found.unwarranted==2**n-2 and not found.untested and not found.held
    assert len(found.insufficient)==1 and not found.insufficient[0].premises
    win, = found.minimal
    assert win.premises==set(alternatives) and win.warrant==full
    partial = restorations(old,new,base,roles,budget=1,**args)
    assert partial.untested==1 and partial.minimal is None
