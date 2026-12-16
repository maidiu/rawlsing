"""Controlled owner-read seam with the exact proposed Study method fragment.
Actual product execution belongs to the integrated incumbent owner tests.
"""
from dataclasses import dataclass, replace
from fractions import Fraction as F
from pathlib import Path
from types import ModuleType
import sys
import pytest
from B85_RETAINED_CONTEXT_TRANSFER import Correspondence, Request
from test_B99_FROZEN_QUANTITATIVE_BANDS import setup, AX, GRID
from test_B94_RETAINED_REFINEMENT_CYCLE import fixture, AX as RAX, DOM


@pytest.fixture
def seam(monkeypatch):
    class Held(Exception): pass
    @dataclass(frozen=True)
    class Ref: content_hash: str
    class Study:
        def __init__(self, name, rows):
            self.basis_ref=name; self.read=((Ref(name),name),tuple(rows)); self.reads=0
            self.calls=0
        def _scientific_panel(self, panel):
            self.reads+=1; return self.read
    fragment=Path(__file__).with_name('B124_STUDY_ENTRYPOINTS.txt').read_text()
    namespace={}; exec('class Entrypoints:\n'+fragment,namespace)
    for name,method in vars(namespace['Entrypoints']).items():
        if not name.startswith('_'): setattr(Study,name,method)
    for name,vals in (('mastra.inquiry',{'Study':Study}),('mastra.families',{'Held':Held})):
        m=ModuleType(name);m.__dict__.update(vals);monkeypatch.setitem(sys.modules,name,m)
    return Study,Held


def req(s,t,axes,domains):
    return Request(t,axes,Correspondence(s.read[0],t.read[0],tuple((k,k,tuple((v,v) for v in domains[k])) for k in domains),'controlled'))


def test_calibration_to_hybrid_to_withheld_and_replay(seam):
    Study,Held=seam;g,a,b=setup();d=dict(g.domains);d['K']=(0,1)
    s,t,v,w=(Study(n,r) for n,r in zip(('c0','c1','v0','v1'),(a,b,a,b)))
    ca=req(s,t,AX,d);va=req(v,w,AX,dict(g.domains))
    def calibrate(**opts):return s.receive_quantitative_calibration(AX,s.read[0],ca,v,AX,v.read[0],va,g,'K',(0,1),GRID,**opts)
    result=calibrate();assert result['status']=='VERIFIED';f=result['receipt'].cycle.frozen
    assert calibrate(receipt=result['receipt'])['validation']==result['validation']
    hybrid=v.receive_retained_hybrid(AX,v.read[0],va,f); assert hybrid['status']=='VERIFIED'
    assert v.receive_retained_hybrid(AX,v.read[0],va,f,receipt=hybrid['receipt'])['labels']==hybrid['labels']
    r=v.retrospective_quantitative_inquiry(AX,v.read[0],va,f,withholding=((),()),field_costs={k:F(1) for k in 'CXY'},sizes=(1,),max_order=1,depth=1)
    assert r['status']=='SETTLED' and r['truth']==r['state']['labels']==hybrid['labels'] and r['state']['spent_cost']==0
    assert all(x.calls==0 for x in (s,t,v,w))
    with pytest.raises(TypeError):v.receive_retained_hybrid(AX,v.read[0],va,f,left_n=1)
    with pytest.raises(Held):v.receive_retained_hybrid(AX,(),va,f)
    row,n=w.read[1][0];w.read=(w.read[0],((row,n+1),*w.read[1][1:]))
    with pytest.raises(Held):v.receive_retained_hybrid(AX,v.read[0],va,f,receipt=hybrid['receipt'])


def test_six_frame_refinement_through_same_reader(seam):
    Study,Held=seam;data=fixture(True);ss=[Study(f.name,f.rows) for f in data];s=ss[0]
    requests=tuple(req(s,t,RAX,{k:DOM[k] for k in ('C','D','N','E','K','X','Y')}) for t in ss[1:])
    result=s.receive_refinement_cycle(RAX,s.read[0],tuple(f.name for f in data),requests,('C','D','N'),('E',),'K','X','Y',DOM,(1,),(1,),training_options={'max_order':2,'scope_budget':6},revision_options={'max_order':1,'scope_budget':1})
    assert result['status']=='ASSESSED' and result['owner_pins']==tuple(t.read[0] for t in ss)
    assert all(t.calls==0 and t.reads==2 for t in ss)
    labels={r.name:s for r,s,_,_ in result['validation']['classification']}
    assert labels['refinement0:local']=='IMPOSSIBLE' and labels['refinement0:reversed']=='NECESSARY'
