from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C73_RELATIONAL_POSITIONS import fields,read
from C93_SITUATED_OPPORTUNITIES import prepare as opportunities,dependencies as root_dependencies,basis
from C94_SITUATED_REPRODUCTION import prepare as courses,receive as positions,dependencies as course_dependencies
from C95_SITUATED_ACCESS_REVISION import Answer,Batch,prepare,prepared_dependencies,resolve,receive
from C78_CONSTITUTIVE_HORIZON import prepare as horizon_prepare
from test_C94_SITUATED_REPRODUCTION import fixture


def update(root,answers,ad):
    b=Batch(root,tuple(answers),'independently warranted same dated access revision');ad=(*ad,*answers,b)
    p=prepare(b,admitted=ad);ad=(*ad,*prepared_dependencies(p))
    after=opportunities(p.search,admitted=ad);ad=(*ad,*root_dependencies(after))
    r=resolve(p,after,admitted=ad);ad=(*ad,r)
    new=receive(p,after,admitted=ad,warrant='independent revised situated carry')
    return new,(*ad,new)


def test_cumulative_access_receipts_conserve_activity_and_grant_identities():
    s,ad=fixture();root=s.root;old=basis(root);(before,origins),=fields(root,admitted=ad)
    deny=Answer('labor',6,'worker','other',False,'dated labor denial','independent exact access evidence')
    missing=Answer('assist',7,'worker','other',None,'unavailable care receipt','no inference')
    r,ad=update(root,(deny,missing),ad);(mid,h),=fields(r,admitted=ad)
    assert h==origins and set(mid.field.rules)==set(before.field.rules)
    assert r.derivation.prepared.unresolved==(missing,)
    def key(p,t,b):return next(o.key for a,o in p.assignments if a.template==t and dict(a.roles)['worker']==b)
    labor=key(old,'labor','other');care=key(old,'assist','other')
    assert labor in before.field.unknown and labor not in mid.field.unknown and care in mid.field.unknown
    assert mid.field.options((labor,)).state=='BLOCKED_IN_MODEL' and mid.field.options((care,)).state=='CONTINGENT'
    grant=replace(missing,available=True,receipt='independent dated care permission',warrant='exact resolved care access')
    end,ad=update(r,(grant,),ad);(final,h),=fields(end,admitted=ad)
    assert h==origins and set(final.field.rules)==set(before.field.rules) and not final.field.unknown
    assert final.field.options((labor,)).state=='BLOCKED_IN_MODEL' and final.field.options((care,)).state=='FEASIBLE'
    assert horizon_prepare(end,admitted=ad).scenarios[0].origins[-1]==origins
    ss=replace(s,root=end);ad=(*ad,ss);p=courses(ss,admitted=ad);ad=(*ad,*course_dependencies(p))
    i=positions(p,admitted=ad,withdrawals=((),),warrant='revised actual position inquiry');ad=(*ad,i)
    row=read(i,admitted=ad).cases[0].coalitions[0]
    assert row.capacity==(2,2) and row.positions[2].state=='FEASIBLE'
    for x in (deny,grant,root,r):
        with pytest.raises(DiscoveryHold):fields(end,admitted=tuple(v for v in ad if v!=x))


def test_conflicting_known_receipt_and_unbound_answer_hold():
    s,ad=fixture();a=Answer('labor',6,'worker','worker',False,'conflicting exact receipt','contradicts prior admitted access')
    b=Batch(s.root,(a,),'same dated relation');p=prepare(b,admitted=(*ad,a,b))
    assert p.state=='CONTRADICTORY_SITUATED_ACCESS_EVIDENCE' and p.search is None and p.contradictions==(a,)
    with pytest.raises(DiscoveryHold):receive(p,basis(s.root),admitted=(*ad,a,b,p),warrant='invalid')
    bad=replace(a,bearer='unknown');bb=replace(b,answers=(bad,))
    with pytest.raises(DiscoveryHold,match='unbound'):prepare(bb,admitted=(*ad,bad,bb))
