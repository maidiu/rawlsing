"""A115/U01/B155/B162 bridge integration court; NOT_RUN locally."""
import pytest
from dataclasses import replace
from UNIVERSAL_INQUIRY_ENGINE import inquiry_record
from B155_OBSERVATION_SCIENCE import ScienceHold,Lens,Operand,Inquiry
from B167_DISCOVERY_STRUCTURAL_BRIDGE import Discovery,Binding,Selection,prepare,receive
from test_U02_UNIVERSAL_INQUIRY_ENGINE import base_fabric


def test_actual_discovered_missing_target_becomes_unresolved_structural_probe():
    f=base_fabric();ctx=(('period','"1842"'),)
    d=Discovery('district',None,ctx,2,2,128,128,1000,100000)
    record=inquiry_record(f,'district',context={'period':'1842'},max_questions=128)
    question=next(q for q in record.questions if q.subject.key=='D7' and q.predicate=='account:observance' and q.kind=='TEST_LAW')
    law=next(l for l in record.laws if l.id==question.evidence[0])
    value=law.values[0][0]
    expected=(*law.conditions,(law.target,value))
    bindings=[];lenses=[];operands=[]
    rows=tuple(f.query(status='ASSERTED'))
    for i,(predicate,v) in enumerate(expected):
        sample=next((o for o in rows if o.subject==question.subject and o.predicate==predicate),None)
        if sample is None:sample=next(o for o in rows if o.predicate==predicate)
        lens=Lens(sample.source,question.subject,predicate,ctx,None,sample.unit,sample.mode,'qualified generated coordinate')
        operand=Operand('operand '+str(i),'generated observation meaning',(lens,),True,'qualified functional reading')
        binding=Binding(predicate,v,operand.name,'probe '+str(i),'generated proposition','qualified generated binding')
        lenses.append(lens);operands.append(operand);bindings.append(binding)
    q=Inquiry('Structural account of the nominated regularity',tuple(operands),'independently qualified inquiry')
    sel=Selection(law.id,question.id,value,None,ctx,tuple(bindings),'qualified generated structural question')
    ad=(*f.history,*(b.source for b in f.history),*lenses,*operands,*bindings,q,sel)
    proposed=prepare(f,d,record,sel,q,admitted=ad)
    with pytest.raises(ScienceHold):receive(proposed,f,record,admitted=ad)
    ad=(*ad,*proposed.proposed.probes,proposed.proposed)
    result=receive(proposed,f,record,admitted=ad)
    assert dict(result['concepts'])[bindings[-1].probe]=='UNRESOLVED'
    assert all(dict(result['concepts'])[b.probe]=='SUPPORTED_ONLY' for b in bindings[:-1])
    bad=replace(sel,law='foreign')
    with pytest.raises(ScienceHold):prepare(f,d,record,bad,q,admitted=(*ad,bad))
