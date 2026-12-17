from dataclasses import replace
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import Entity,Source,Bundle,EvidenceFabric,observe,canonical
from B155_OBSERVATION_SCIENCE import Lens,Operand,Inquiry,ScienceHold,assess,read,compile_packet


def fixture():
    a=Source('charter','1','register://test','pin1','custodian');b=Source('oral','2','oral://test','pin2','custodian');c=Source('ledger','3','ledger://test','pin3','custodian')
    office=Entity('institution','guild');site=Entity('site','mill');ctx=(('season','"winter"'),)
    lenses=(Lens(a,office,'authority',ctx,'1842','','RULED','charter meaning'),Lens(b,office,'authority',ctx,'1842','','REPORTED','qualified testimony about charter'),Lens(c,site,'stock',ctx,'1842','sacks','MEASURED','qualified stock'))
    control=Operand('control','Accounts of who is authorized',lenses[:2],True,'explicit aligned authority claims, not actual exercise')
    stock=Operand('stock','Recorded material balance',lenses[2:],True,'exact ledger quantity')
    q=Inquiry('Do records support authority with stock?',(control,stock),'bounded question')
    def bundle(s,rows):return Bundle('generated',s,tuple(rows))
    rows=(bundle(a,(observe('authority',office,'guild',a,'p1',context=dict(season='winter'),at='1842',mode='RULED'),)),bundle(b,(observe('authority',office,'council',b,'p2',context=dict(season='winter'),at='1842',mode='REPORTED'),)),bundle(c,(observe('stock',site,4,c,'p3',context=dict(season='winter'),at='1842',unit='sacks',mode='MEASURED'),)))
    f=EvidenceFabric.empty()
    for r in rows:f=f.admit(r)
    ad=(a,b,c,*lenses,control,stock,q,*rows)
    p=dict(reason='Authority and reproduction may diverge',concepts=[dict(name='capacity',meaning='Claimed authorization and recorded balance',expr=['and',['eq','control','guild'],['eq','stock',4]])],rivals=[dict(name='capacity',account='Both reported/recorded conditions',claims=[['concept','capacity']]),dict(name='lack',account='Contrary condition',claims=[['not',['concept','capacity']]])])
    return q,f,ad,p,rows


def test_actual_heterogeneous_fabric_conflict_not_explosion():
    q,f,ad,p,_=fixture();r=assess(q,f,p,admitted=ad)
    assert r['rivals']==(('capacity','CONFLICTED',('CONFLICTED',)),('lack','CONFLICTED',('CONFLICTED',)))
    atom=next(x for x in r['atoms'] if x[0]=='control');assert len(atom[3])==len(atom[4])==1
    assert next(x for x in r['atoms'] if x[0]=='stock')[2]=='SUPPORTED_ONLY'
    assert r['snapshot']==f.snapshot_digest


def test_revocation_missingness_and_different_mode_never_negative():
    q,f,ad,p,rows=fixture();f=f.revoke(rows[1].id).revoke(rows[2].id)
    r=assess(q,f,p,admitted=ad)
    assert r['rivals'][0][1]=='UNRESOLVED'
    assert next(x for x in r['atoms'] if x[0]=='stock')[2]=='UNRESOLVED'
    l=q.operands[1].lenses[0];s=l.source
    new=Bundle('new',s,(observe(l.predicate,l.subject,4,s,'other',at=l.at,context={'season':'winter'},unit=l.unit,mode='REPORTED'),))
    assert assess(q,f.admit(new),p,admitted=(*ad,new))['rivals'][0][1]=='UNRESOLVED'


def test_explicit_denial_vs_nonfunctional_alternative():
    q,f,ad,p,rows=fixture();x=replace(q.operands[0],functional=False);q=replace(q,operands=(x,q.operands[1]));ad=(*ad,x,q)
    assert assess(q,f,p,admitted=ad)['rivals'][0][1]=='SUPPORTED_ONLY'
    l=x.lenses[1];b=Bundle('denial',l.source,(observe(l.predicate,l.subject,'guild',l.source,'p4',at=l.at,context={'season':'winter'},mode=l.mode,status='DENIED'),))
    assert assess(q,f.admit(b),p,admitted=(*ad,b))['rivals'][0][1]=='CONFLICTED'


def test_unadmitted_source_bundle_lens_and_mutable_index_refused():
    q,f,ad,p,rows=fixture()
    for x in (q,q.operands[0],q.operands[0].lenses[0],rows[0],rows[0].source):
        with pytest.raises(ScienceHold):assess(q,f,p,admitted=tuple(z for z in ad if z!=x))
    f._by_id[rows[0].id]=rows[1]
    with pytest.raises(ScienceHold):read(q,f,admitted=ad)


def test_exact_context_and_time_no_implicit_pooling():
    q,f,ad,p,rows=fixture();l=q.operands[1].lenses[0];s=l.source
    b=Bundle('other',s,(observe(l.predicate,l.subject,9,s,'p4',at='1843',context={'season':'winter'},unit=l.unit,mode=l.mode),observe(l.predicate,l.subject,9,s,'p5',at=l.at,context={'season':'winter','extra':True},unit=l.unit,mode=l.mode)))
    r=assess(q,f.admit(b),p,admitted=(*ad,b));assert next(x for x in r['atoms'] if x[0]=='stock')[2]=='SUPPORTED_ONLY'


def test_concept_cycle_invented_operand_and_authority_refused():
    q,f,ad,p,_=fixture()
    for expr in (['concept','capacity'],['eq','made-up',True],['execute','arbitrary']):
        p['concepts'][0]['expr']=expr
        with pytest.raises(ScienceHold):assess(q,f,p,admitted=ad)
    with pytest.raises(ScienceHold):read(q,f,admitted=ad,row_cap=1)


def test_missing_status_never_asserts_null_and_canonical_type_distinction():
    q,f,ad,p,rows=fixture();l=q.operands[1].lenses[0];s=l.source
    b=Bundle('missing',s,(observe(l.predicate,l.subject,None,s,'p9',at=l.at,context={'season':'winter'},unit=l.unit,mode=l.mode,status='MISSING'),))
    p['concepts'][0]['expr']=['eq','stock',None]
    r=assess(q,f.revoke(rows[2].id).admit(b),p,admitted=(*ad,b));assert r['rivals'][0][1]=='UNRESOLVED'
    p['concepts'][0]['expr']=['eq','stock',True]
    assert assess(q,f,p,admitted=ad)['rivals'][0][1]=='COUNTERSUPPORTED_ONLY'
