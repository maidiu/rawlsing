from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C69_CONTROL_CONSTITUTION import Filing,FilingMenu,compose
from test_C70_CONSTITUTIVE_RECIPIENT import constitution


def stable(extra=False):
    c,ad=constitution();b,=c.gates
    a=Filing('firm',('firm',),'independently available channel')
    z=Filing('union',('union',),'independently available channel')
    fs=(a,z)+( (Filing('joint',('firm','union'),'independently available joint channel'),) if extra else ())
    menu=FilingMenu(b,fs,'complete available grant opportunities')
    c=replace(c,filings=(menu,));return c,(*ad,*fs,menu,c)


def test_same_filing_universe_and_no_invented_channel():
    c,ad=stable();q=compose(c,admitted=ad)
    assert len(q.cases)==4 and len({tuple(x.field.rules) for x in q.cases})==1
    assert len({tuple(x.field.initial) for x in q.cases})==1
    assert len({x.field.scope for x in q.cases})==4
    for case in q.cases:
        f=case.field;rule=case.rules[0][1]
        granted={k.rsplit(':',1)[1] for k,a in f.rules.items() if ':filing:' in k and a.admitted}
        assert granted=={v for v in ('firm','union') if rule.permits((v,))}
        assert f.options(('care-7',)).state==('FEASIBLE' if granted else 'BLOCKED_IN_MODEL')
        assert f.rules['work-6'].yields['care-hours']==2
    assert all(':filing:joint' not in k for k in q.cases[0].field.rules)
    x,ad2=stable(True);rows=compose(x,admitted=ad2).cases
    assert all(a.field.options(('care-7',)).state=='FEASIBLE' for a in rows)
    alt=next(a.field for a in rows if a.rules[0][1].coalitions==( ('firm',),('union',) ))
    assert alt.options(('care-7',),withdrawn=('firm',)).state=='FEASIBLE'
    assert alt.options(('care-7',),withdrawn=('firm','union')).state=='BLOCKED_IN_MODEL'
    m,=c.filings;a=m.filings[0];bad=replace(a,coalition=('outsider',));n=replace(m,filings=(bad,*m.filings[1:]));v=replace(c,filings=(n,))
    with pytest.raises(DiscoveryHold):compose(v,admitted=(*ad,bad,n,v))
    with pytest.raises(DiscoveryHold):compose(c,admitted=tuple(v for v in ad if v!=a))
