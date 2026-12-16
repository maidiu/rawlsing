from dataclasses import replace
from itertools import product
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C73_RELATIONAL_POSITIONS import fields
from C74_INTERPENETRATION import (Component,IdentityMap,JoinIntent,SharedAuthority,
    OriginChoice,JointOrigin,HistoricalCompatibility,compose)
from C78_CONSTITUTIVE_HORIZON import prepare
from test_C87_LINEAGE_RECIPIENT import fixture


def joint():
    t,ad=fixture();components=[];points=[]
    for name in ('A','B'):
        sc=replace(t.constitution.schedule,edition=name)
        c=replace(t.constitution,schedule=sc);local=replace(t,constitution=c)
        m=IdentityMap(name,(('new-hours','common-hours'),),
            (('labor-6','common-work'),('assist-7',name+':care')),
            (('worker','worker'),('company','company'),('child',name+':child'),
             ('collective','collective'),('office','office')),(),
            'independently warranted common physical identities')
        comp=Component(local,m);ad=(*ad,sc,c,local,m,comp);components.append(comp)
        (case,origins),=fields(local,admitted=ad)
        points.append(tuple(OriginChoice(case.field.scope,o.lineage,s) for o in origins for s in o.terminal_states))
    diag=tuple(JointOrigin((a,b)) for a,b in product(*points) if a.lineage==b.lineage)
    relation=HistoricalCompatibility(diag,'complete independently warranted common-lineage joint alternatives')
    q=SharedAuthority('common-work',('A','B'),'both institutions must authorize the single common act')
    j=JoinIntent('joint','lineage-shared',4,tuple(components),None,'explicit joint terminal field',
                 (q,),relation)
    return j,(*ad,q,relation,j),points


def test_joint_lineage_relation_not_marginal_product():
    j,ad,points=joint();out=compose(j,admitted=ad);case,=out.cases
    assert len(case.origins)==2 and all(x.choices[0].lineage==x.choices[1].lineage for x in case.origins)
    assert len(tuple(product(*points)))==4
    assert case.field.rules['common-work'].yields['common-hours']==2
    assert case.field.capacity({'A':(('A:care',),),'B':(('B:care',),)})==(1,1)
    h=prepare(j,admitted=ad);assert h.scenarios[0].origins==case.origins
    missing=replace(j,historical_compatibility=None)
    with pytest.raises(DiscoveryHold,match='explicit joint historical'):compose(missing,admitted=(*ad,missing))
    with pytest.raises(DiscoveryHold):compose(j,admitted=tuple(x for x in ad if x!=j.historical_compatibility))
    assert compose(j,admitted=ad,historical_budget=1).state=='UNSEARCHED'
    invalid=replace(j.historical_compatibility,rows=(JointOrigin((points[1][0],points[0][0])),))
    bad=replace(j,historical_compatibility=invalid)
    with pytest.raises(DiscoveryHold,match='unbound'):compose(bad,admitted=(*ad,invalid,bad))
    impossible=replace(j.historical_compatibility,rows=());none=replace(j,historical_compatibility=impossible)
    assert compose(none,admitted=(*ad,impossible,none)).state=='NO_COMPATIBLE_JOINT_CONSTITUTION'
    wrong=replace(j,compatibility=())
    with pytest.raises(DiscoveryHold,match='physical compatibility differs'):compose(wrong,admitted=(*ad,wrong))
