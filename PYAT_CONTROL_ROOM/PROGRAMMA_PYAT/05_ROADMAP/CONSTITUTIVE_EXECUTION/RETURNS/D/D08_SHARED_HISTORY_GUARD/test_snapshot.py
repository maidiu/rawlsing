"""Exact local event engine/history source with controlled owner boundaries."""
from dataclasses import dataclass
from fractions import Fraction as F
from types import ModuleType,SimpleNamespace as N
import importlib.util,sys,pytest
from test_covered_family import batch,Study,match,Held


def study():
    return Study({('ab',('a','b')):{('0','0'):2,('1','1'):2}},4)


def test_standalone_guard_and_frozen_domain(batch):
    s=study();q=batch.Query(match(a='1'),match(b='1'))
    before=batch._freeze_evidence(s.evidence());s.domains['a']=('0','1','2')
    assert dict(before[1])['a']==('0','1')
    assert batch._answer_frozen(before,(q,))[0].observation==('ab',2,2)
    assert batch.answer_many(s,())[0:]==() and s.reads==1
    assert batch.answer_many(s,(q,))[0].result.lower==F(1) and s.reads==3


@pytest.fixture
def history(batch,monkeypatch):
    ex=ModuleType('exposure');ex.validate_exposures=lambda *args:None;ex.exposure_signature=lambda *args:('exposure',)
    rec=ModuleType('mastra.recipient')
    @dataclass(frozen=True)
    class Situated:
        role:str;history_scope:tuple;source_query:str;crosswalk:str;position:tuple;activities:tuple
    rec.Situated=Situated
    def refine(s,f,w,r,**kw):
        return dict(source='source',base=kw['slice_ref'],prefix=kw['prefix'],empirical_state='OBSERVED',source_full_case_law=((('1',),F(1)),),request=r,
                    material=N(scope=w.scope,state=w.state),selection=None,route_probability=None)
    rec.refine=refine;rec.refine_many=lambda s,f,cases,**kw:tuple(refine(s,f,w,r,**kw) for w,r in cases)
    for name,mod in [('exposure',ex),('mastra.recipient',rec),('event_batch',batch)]:monkeypatch.setitem(sys.modules,name,mod)
    spec=importlib.util.spec_from_file_location('history_recipient',__file__.replace('test_snapshot.py','history_recipient.py'));mod=importlib.util.module_from_spec(spec);monkeypatch.setitem(sys.modules,spec.name,mod);spec.loader.exec_module(mod)
    s=study();s.calls=0;record='record';root=('site','date','role','root');worlds=tuple(N(scope=(*root[:3],key),prefix=N(record=record,occurred=('a',)),state=state) for key,state in [('h1','FEASIBLE'),('h2','BLOCKED')]);field=N(scope=root,rules={'act':1},prefixes=lambda *args,**kw:worlds)
    req=Situated('role',root,'q','crosswalk',('a',),('act',));q=batch.Query(match(a='1'),match(b='1'))
    def read(**kw):return mod.read_history(s,'finding',field,record,(),req,admitted=(),slice_ref='slice',event_queries=(q,),batch=True,**kw)
    return s,field,worlds,read


def test_whole_history_two_reads(history):
    s,field,worlds,read=history;out=read();assert s.reads==2
    assert out.events[0].observation==('ab',2,2)
    assert tuple(x.received['material'].state for x in out.alternatives)==('FEASIBLE','BLOCKED')
    assert len(out.alternatives)==2 and out.authority=='HYPOTHETICAL_CONDITIONAL_SUPPORT_ONLY'


def test_whole_history_reject_changed_evidence(history):
    s,field,worlds,read=history
    def changed(*args,**kw):s.domains['b']=('0','1','2');return worlds
    field.prefixes=changed
    with pytest.raises(Held,match='retained evidence changed'):read()
    assert s.reads==2
