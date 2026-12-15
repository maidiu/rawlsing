"""Learned reciprocal origins plus independently observed material succession."""
from dataclasses import replace
import pytest
from mastra.families import Held, match
from mastra.field import Field, Activity, Record
from mastra.participation import PracticeAnalogy, Participation
from mastra.succession import Succession, identity
from C41_PRACTICE_CHANGE import DiscoverySpec, OriginSpec, Identity, Menu, prepare_learned
from C58_OBSERVED_SUCCESSION import prepare_observed, prepare_historical_revision, read_learned_historical_revision
from test_C43_LEARNED_REENTRY import Origin
from test_C49_COURSE_CONTINUATION import case
from test_C57_SUCCESSOR_COURSE import dated


def test_learned_origin_retention_through_observed_succession(monkeypatch):
    import mastra.predict as predict
    monkeypatch.setattr(predict,'cells',lambda receipt: receipt.rows,raising=False)
    s,f,authored,ad,_=case(); p=authored.premise
    sources=(Origin('source-zero',0),Origin('source-one',1)); specs=[]
    for study,field in zip(s,f):
        row=[]
        for i,o in enumerate(sources):
            a=PracticeAnalogy(o.axes,o.receipt.ref,tuple(o.meanings[k] for k in o.axes),
                'report',(('r','R',study.refs['R'],study.meanings['R']),),
                study.basis,field.scope,(('work','p'),),'explicit hypothetical transfer')
            spec=DiscoverySpec(a,2); x=OriginSpec(i,spec); row.append(x);ad=(*ad,a,spec,x)
        specs.append(tuple(row))
    prep,_=prepare_learned(sources,s,f,p,tuple(specs),admitted=ad)
    ids=tuple(Identity(a.name,b.name,'SAME' if i==j else 'DISTINCT','explicit independent identity')
              for i,a in enumerate(prep.candidates[0]) for j,b in enumerate(prep.candidates[1]))
    m=Menu(p,prep.candidates,ids,'reciprocal learned rivals')
    ad=(*ad,prep,m,*ids,*(c for row in prep.candidates for c in row),*(c.model for row in prep.candidates for c in row))
    before=dated(f[1],p.arms[1].record)
    g=Field('site','learned-successor',2,{},(Activity('later-training',2,('p',),'independent later training'),))
    rec=Record(g.scope,2,(('later-training',True),),'independent modeled later register')
    after=dated(g,rec);change=Succession(identity(before),identity(after),
        (('train','later-training'),('care',None)),(),(),'explicit modeled institutional succession')
    ad=(*ad,before,after,rec,change)
    material=prepare_observed(f[1],p.arms[1].record,before,after,change,admitted=ad)
    extra=replace(p.arms[1].model,scope=material.joined_scope,axes=(('R',s[1].refs['R'],s[1].meanings['R']),),
                  links=(Participation('later-training','p',match(R=1),'independent modeled later profile'),))
    ad=(*ad,material,extra)
    q=prepare_historical_revision(f[1],m,material,extra,admitted=ad,continuity='explicit modeled fixed bearer profiles')
    nm=q.menu;ad=(*ad,q,nm,nm.premise,*(a.record for a in nm.premise.arms),*(a.model for a in nm.premise.arms),
                 *(c for row in nm.candidates for c in row),*(c.model for row in nm.candidates for c in row))
    r=read_learned_historical_revision(sources,s,f,prep,q,admitted=ad)
    assert len(r.after.alternatives)<len(r.before.alternatives)
    assert all(x.pair[1]==prep.candidates[1][1].name for x in r.after.alternatives)
    assert all(o.reads>=4 for o in sources)
    sources[1].meanings['report']=replace(sources[1].meanings['report'],edition='changed')
    with pytest.raises(Held,match='changed source practice interpretation'):
        read_learned_historical_revision(sources,s,f,prep,q,admitted=ad)
