"""Exact numerical and policy owners with a controlled retained workspace.
Native source acquisition is intentionally a different court.
"""
from dataclasses import dataclass, replace
from types import ModuleType, SimpleNamespace, MappingProxyType
from hashlib import sha1
from pathlib import Path
from typing import Any, Mapping, Sequence
from fractions import Fraction as F
from decimal import Decimal
from enum import Enum
import importlib,json,sys
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C70_CONSTITUTIVE_RECIPIENT import prepare as recipient_prepare
from C78_CONSTITUTIVE_HORIZON import prepare as horizon_prepare,Inquiry,News,Office
from C73_RELATIONAL_POSITIONS import Claim
from C83_RETAINED_CONTINUATION import prepare, read, Intent
from test_C70_CONSTITUTIVE_RECIPIENT import Situated,intent
from test_C78_CONSTITUTIVE_HORIZON import joint
from mastra.field import Record
from mastra.families import Basis,Bound,match,Held


def problem(study,finding,query,receipt,sl,*,withdrawn=()):
    j,ad=joint();i=replace(intent(j,query,receipt,sl,withdrawn),activities=('home-A:care',))
    recipient=recipient_prepare(study,finding,i,admitted=(*ad,i))
    h=horizon_prepare(j,admitted=ad)
    records=tuple(Record(s.scope,4,(),'independent archival cut') for s in h.scenarios)
    offices=tuple(Office(k,'office' if ':filing:' in k else 'worker','independent jurisdiction') for k,_ in h.jurisdiction)
    claim=Claim('care','worker',(('home-A:care',),),'modeled reproduction demand')
    q=Inquiry(h,records,offices,(),(claim,),((),('firm',)),'matched local policy')
    notice=News('legal-news',5,'office',tuple((s.scope,v) for s,v in zip(h.scenarios,('firm','union'))),(),
                'independently warranted timely notice')
    return recipient,q,notice,(*ad,i,recipient,h,*records,*offices,claim,q,notice)


def experiment(finding,p,config,ad,*,targeting=False,disclosure=None):
    from mastra.recipient import Calibration, Proposal
    from mastra.continuation import Arm, Indicator, Experiment
    arms=[]
    for _,scope,_ in p.branches:
        basis=Basis('fixed retained cohort','modeled calendar','common lottery','hypothetical continuation')
        if targeting:
            bound=Bound(basis,'independent half service calibration',match(care=1),F(1,2),F(1,2))
            prop=Proposal(match(A='"1"'),'care',((0,0),(1,1)),'modeled targeting condition')
            props=(prop,)
        else:
            bound=Bound(basis,'independent full service calibration',match(care=1),1,1);props=()
        m=Calibration(finding.receipt.ref,finding.question.meanings,scope,basis,(('care',(0,1)),),(bound,))
        reading=Indicator('care',1,(('home-A:care',),),'material care occurrence correspondence')
        arms.append(Arm(m,(reading,),props))
    signals=() if disclosure is None else (disclosure,)
    e=Experiment(p.horizon_scope,tuple(arms),'fixed measured distribution','common independent ex ante lottery',signals)
    v=Intent(p,e,config,tuple((k,match(care=1)) for k in range(len(arms))),warrant='paired material consequence question')
    return v,(*ad,p,e,*signals,v,*(x for a in arms for x in (a,a.model,a.model.basis,*a.model.bounds,*a.readings,*a.proposals)))


def controlled(monkeypatch):
    import mastra,z3 as z
    from C83_RATIONAL_TEST_BRIDGE import install
    install()
    base=Path(__file__).with_name('_owner')
    pins={'recipient_calibration.py':'0aa643851093f86b9f897cd62c2bf6c2911db984',
          'predict_cells.py':'778932fa99c42160a0e92760a4def060e11cb941',
          'canonical_excerpt.py':'3df4a1cd68a48ce436d271c0e4190cd214497352',
          'refine.py':'9c77d401b7bbcd193720c5d5ce9f52d185d0732d',
          'mastra/continuation.py':'65bab2c53538ad25ec6abdcf114897ea3f4a9277',
          'mastra/plans.py':'9a5bc1e41b7654f363b6e916fcfe6beed468af03'}
    for name,pin in pins.items():
        path=base/name
        if not path.exists():pytest.skip('exact bounded owner source excerpts not materialized')
        raw=path.read_bytes();assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==pin
    def load(name,path,attrs):
        m=ModuleType(name);m.__dict__.update(attrs)
        monkeypatch.setitem(sys.modules,name,m)
        exec((base/path).read_text(),m.__dict__);return m
    class Unused:pass
    canon=load('rawlsing_next.pre553_empirical_objects','canonical_excerpt.py',
        dict(Any=Any,Mapping=Mapping,Sequence=Sequence,MappingProxyType=MappingProxyType,
             Decimal=Decimal,Fraction=F,Enum=Enum,ExactRef=Unused,AuthorityRef=Unused,
             CanonicalSemanticObject=Unused,_FrozenSemanticList=Unused,Pre553IntegrityError=ValueError,json=json))
    class Answer:
        def __init__(self,ref,rows):self.ref=ref;self.rows=rows
        def material(self):return dict(state='OBSERVED_FULL_CASE_SUPPORT',raw_selected_full_case_n=sum(n for _,n in self.rows),
            complete_output_cells=[dict(output_states=list(c),raw_count=n) for c,n in self.rows])
    class Workspace:
        def query_by_refs(self,targets,given):
            assert targets==('A','B') and given=={'G':'0','L':'0'}
            return Answer('slice',[(('0','1'),1),(('1','0'),1)])
    study=SimpleNamespace(calls=0,positions=('G','L'),refs={k:k for k in 'GLAB'},meanings={k:k for k in 'GLAB'},revoked=False)
    finding=SimpleNamespace(question=SimpleNamespace(axes=tuple('GLAB'),meanings=tuple('GLAB')),
        receipt=Answer('receipt',[(('0','0','0','1'),1),(('0','0','1','0'),1)]))
    def resolve(s,f):
        if s.revoked:raise Held('revoked source')
        return SimpleNamespace(joint_workspace=lambda ref:Workspace()),SimpleNamespace(ref='query',target_refs=tuple('GLAB'))
    r=load('mastra.recipient','recipient_calibration.py',dict(dataclass=dataclass,F=F,Held=Held,Situated=Situated,
        _resolve=resolve,exact_ref=lambda x:x,canonical_json=canon.canonical_json))
    exec((base/'refine.py').read_text(),r.__dict__)
    monkeypatch.setattr(mastra,'recipient',r,raising=False)
    pred=load('mastra.predict','predict_cells.py',dict(S04ProjectionAnswer=Answer,canonical_json=canon.canonical_json,Held=Held))
    # Existing monotone-boundary excerpt remains available to other owner consumers.
    exec((base/'mastra/predict.py').read_text(),pred.__dict__)
    monkeypatch.setattr(mastra,'predict',pred,raising=False)
    cont=load('mastra.continuation','mastra/continuation.py',{})
    monkeypatch.setattr(mastra,'continuation',cont,raising=False)
    return study,finding


def test_actual_course_solver_learned_laws_and_independent_notice(monkeypatch):
    s,f=controlled(monkeypatch)
    from mastra.plans import Conflict,Limits
    from mastra.continuation import Disclosure
    recipient,q,n,ad=problem(s,f,'query','receipt','slice')
    p=prepare(s,f,recipient,q,warrant='same retained population',admitted=ad)
    v,full=experiment(f,p,('0','1'),ad)
    x=read(s,f,v,admitted=full)
    assert isinstance(x['answer'],Conflict) and x['answer'].certificate.value<0
    informed=replace(q,notices=(n,));p=prepare(s,f,recipient,informed,warrant=p.warrant,admitted=(*ad,informed))
    v,full=experiment(f,p,('0','1'),(*ad,informed))
    x=read(s,f,v,admitted=full)
    assert isinstance(x['answer'],Limits) and x['answer'].lower==x['answer'].upper==1
    assert x['actor'] is x['selected_law'] is x['observed_joint_with_context'] is None
    # A source profile is not a message until the independently admitted
    # signal reaches the proper decision jurisdiction before the action.
    v,full=experiment(f,p,('1','0'),(*ad,informed),targeting=True)
    assert isinstance(read(s,f,v,admitted=full)['answer'],Conflict)
    d=Disclosure(match(A='"1"'),'worker',6,'independent applicant declaration')
    yes,full=experiment(f,p,('1','0'),(*ad,informed),targeting=True,disclosure=d)
    assert read(s,f,yes,admitted=full)['answer'].lower==1
    no,full=experiment(f,p,('0','1'),(*ad,informed),targeting=True,disclosure=d)
    assert read(s,f,no,admitted=full)['answer'].upper==0
    with pytest.raises(DiscoveryHold):read(s,f,no,admitted=tuple(x for x in full if x!=d))
    with pytest.raises(Held,match='branch budget'):read(s,f,no,admitted=full,branch_budget=3)
    s.revoked=True
    with pytest.raises(Held):read(s,f,no,admitted=full)
