"""Full independent U01 structural transport court; NOT_RUN locally."""
from dataclasses import asdict
import json
from UNIVERSAL_EVIDENCE_INTERFACE import Entity,Source,Bundle,EvidenceFabric,observe,canonical,digest
from B155_OBSERVATION_SCIENCE import Lens,Operand,Inquiry
from B162_STRUCTURAL_ABDUCTION import Probe,StructuralInquiry
from B179_COMMON_STRUCTURAL_BRIDGE import Binding,Scope,assess
from B184_STRUCTURAL_TRANSPORT import Transfer,propose,compare,verify
from test_B184_STRUCTURAL_TRANSPORT import maps
from test_B162_STRUCTURAL_ABDUCTION import setup


def test_actual_transported_mechanism_new_evidence_not_old_evidence_pool():
    q,f,ad,_,rows=setup()
    def model(name,table):
        return dict(name=name,account='generated rival',
            variables=[dict(name='authority',meaning='hypothetical authority',domain=['guild','other']),
                       dict(name='stock',meaning='hypothetical stock',domain=[4,5])],
            equations=[dict(target='stock',parents=['authority'],table=table)])
    p=dict(reason='Opposed stock accounts',rivals=[model('dependent',[[['guild'],4],[['other'],5]]),model('opposed',[[['guild'],5],[['other'],4]])])
    bs=tuple(Binding(n,k,v,(canonical(x),),'qualified generated mapping') for n in ('dependent','opposed') for k,v,x in (
                 ('authority condition','authority','guild'),('stock condition','stock',4)))
    s=Scope(digest(p),digest(asdict(q)),bs,'independently qualified mapping');ad=(*ad,*bs,s)
    a=assess(q,f,p,s,admitted=ad)
    src=Source('new archive','1','archive://new','pin','generated custodian');entity=Entity('collectivity','cooperative')
    ls=(Lens(src,entity,'management',(),'1950','','DOCUMENTED','qualified new archive'),Lens(src,entity,'balance',(),'1950','','DOCUMENTED','qualified new balance'))
    os=tuple(Operand(l.predicate,'receiving proposition',(l,),True,'qualified reading') for l in ls)
    rq=Inquiry('Does the new account support the translated mechanism?',os,'independent target inquiry')
    probes=(Probe('new authority condition','receiving authority',canonical(['eq','management','cooperative']),'qualified target probe'),
            Probe('new stock condition','receiving balance',canonical(['eq','balance','adequate']),'qualified target probe'))
    t=StructuralInquiry(rq,probes,'new structural inquiry')
    bundle=Bundle('target archive',src,tuple(observe(l.predicate,entity,v,src,l.predicate,at=l.at,mode=l.mode) for l,v in zip(ls,('cooperative','adequate'))))
    g=EvidenceFabric.empty().admit(bundle)
    vs,ps,extra=maps(p,s,{canonical('guild'):'cooperative',canonical('other'):'council','4':'adequate','5':'scarce'})
    new,expected=propose(a,vs,ps,admitted=extra)
    nb=tuple(Binding(n,k,v,vals,'independently qualified receiving binding') for n,k,v,vals in expected)
    ns=Scope(digest(new),digest(asdict(t)),nb,'target scope');tr=Transfer(a.identity,ns,vs,ps,'qualified mechanism correspondence')
    ga=(src,*ls,*os,rq,*probes,t,bundle,*extra,*nb,ns,tr)
    c=compare(a,f,t,g,tr,source_admitted=ad,admitted=ga)
    assert [json.loads(x)['compatible'] for x in a.candidates]==[1,1]
    assert [json.loads(x)['compatible'] for x in c.target.candidates]==[1,0]
    assert c.target.snapshot==g.snapshot_digest and f.snapshot_digest!=g.snapshot_digest
    assert verify(c,a,f,g,source_admitted=ad,admitted=ga)==c
