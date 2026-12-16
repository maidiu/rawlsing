"""Actual owner discovery and comparison; controlled retained-panel boundary."""
from dataclasses import replace
import pytest
from mastra.families import Held
from C41_PRACTICE_CHANGE import OriginSpec, Identity, Menu, prepare_learned, read_learned
from test_C43_LEARNED_REENTRY import setup


def test_reciprocal_transfer_tests_same_rule_at_both_dates(monkeypatch):
    sources,s,f,p,specs,ad=setup(monkeypatch)
    rows=[]
    for local in specs:
        row=[]
        for i,o in enumerate(sources):
            a=replace(local.analogy,receipt=o.receipt.ref,
                      readings=tuple(o.meanings[k] for k in o.axes))
            spec=replace(local,analogy=a)
            x=OriginSpec(i,spec)
            ad=(*ad,a,spec,x)
            row.append(x)
        rows.append(tuple(row))
    rows=tuple(rows)
    prep,ds=prepare_learned(sources,s,f,p,rows,admitted=ad)
    assert len(ds)==4 and tuple(map(len,prep.candidates))==(2,2)
    assert ds[0].rivals[0].conclusion=='COMPATIBLE'
    assert ds[3].rivals[0].conclusion=='COMPATIBLE'
    identities=tuple(Identity(a.name,b.name,'SAME' if i==j else 'DISTINCT',
                              'independently admitted test identity')
                     for i,a in enumerate(prep.candidates[0])
                     for j,b in enumerate(prep.candidates[1]))
    menu=Menu(p,prep.candidates,identities,'both originating hypotheses tested at both dates')
    admitted=(*ad,prep,menu,*identities,*(c for row in prep.candidates for c in row),
              *(c.model for row in prep.candidates for c in row))
    result,latest=read_learned(sources,s,f,prep,menu,admitted=admitted)
    assert result.disposition=='RULE_CHANGE_REQUIRED_WITHIN_ADMITTED_MENU'
    assert len(result.alternatives)==1
    assert result.alternatives[0].pair==(prep.candidates[0][0].name,prep.candidates[1][1].name)
    assert len(latest)==4
    # Learning and testing an old rule against a new receiving history are
    # different. Both hypotheses are independently admitted at each date.
    with pytest.raises(Held,match='unadmitted or duplicate discovery origin'):
        prepare_learned(sources,s,f,p,rows,admitted=tuple(a for a in ad if a!=rows[1][0]))
    with pytest.raises(Held,match='unadmitted or duplicate discovery origin'):
        prepare_learned(sources,s,f,p,(rows[0]+(rows[0][0],),rows[1]),admitted=ad)
