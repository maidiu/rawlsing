"""Actual Field/shared-reader on retained boundary; generated native C6 separate."""
from dataclasses import replace
from fractions import Fraction
from types import SimpleNamespace, ModuleType
from pathlib import Path
import sys
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C70_CONSTITUTIVE_RECIPIENT import prepare, read
from test_C70_CONSTITUTIVE_RECIPIENT import Situated,intent
from test_C78_CONSTITUTIVE_HORIZON import joint


def test_historical_join_retained_boundary(tmp_path,monkeypatch):
    pytest.importorskip('z3'); pytest.importorskip('mastra.field')
    import mastra
    from mastra.families import Held
    # Exact incumbent shared-reader source, no replacement Field. The
    # source resolution and one empirical refine are controlled fixtures.
    import importlib.util
    paths=(Path(__file__).with_name('refine_many.py'),Path(__file__).parent/'_owner'/'refine_many.py')
    path=next((x for x in paths if x.exists()),None)
    if path is None:
        spec=importlib.util.find_spec('refine_many')
        if spec is None or spec.origin is None:
            pytest.skip('incumbent shared reader source unavailable')
        path=Path(spec.origin)
    calls=[]
    study=SimpleNamespace(calls=0,positions=('G','L'),refs={k:k for k in 'GLAB'},meanings={k:k for k in 'GLAB'},revoked=False)
    finding=SimpleNamespace(question=SimpleNamespace(axes=tuple('GLAB')),receipt=SimpleNamespace(ref='receipt'))
    r=ModuleType('mastra.recipient');r.Situated=Situated;r.Held=Held
    def resolve(s,f):
        if s.revoked: raise Held('revoked')
        return None,SimpleNamespace(ref='query')
    def refine(s,f,field,req,**kw):
        calls.append(req)
        o=field.options(req.activities,withdrawn=kw['withdrawn'])
        return dict(request=req,source='answer',base=kw['slice_ref'],prefix=kw['prefix'],selection=None,route_probability=None,
            empirical_state='CONDITIONAL_SOURCE_SUPPORT',source_full_case_law=((('1','1'),Fraction(1)),),
            material=o,usable_in_model=o.state=='FEASIBLE')
    r._resolve=resolve;r.refine=refine
    exec(path.read_text(),r.__dict__)
    monkeypatch.setitem(sys.modules,'mastra.recipient',r);monkeypatch.setattr(mastra,'recipient',r,raising=False)
    j,ad=joint();i=replace(intent(j,'query','receipt','slice'),activities=('home-A:care',))
    p=prepare(study,finding,i,admitted=(*ad,i));full=[*ad,i,p]
    out=read(study,finding,p,admitted=full)
    assert len(out.cases)==2 and len(calls)==1 and study.calls==0
    assert len({x.law for x in out.cases})==1
    assert tuple(x.origins for x in out.cases)==p.origins
    assert all(len(x.origins)==2 and not x.recipes and not x.rules for x in out.cases)
    assert {x.material.state for x in out.cases}=={'FEASIBLE','BLOCKED_IN_MODEL'}
    assert out.selected is out.route_probability is out.actor_state_transition is None
    with pytest.raises(DiscoveryHold):prepare(study,finding,i,admitted=(*ad,i),budget=1)
    t=j.components[0].terminal; ti=replace(i,constitution=t,activities=('care-7',))
    tp=prepare(study,finding,ti,admitted=(*ad,ti));tr=read(study,finding,tp,admitted=(*ad,ti,tp))
    assert len(tr.cases)==4 and all(len(x.origins)==1 and x.recipes and x.rules for x in tr.cases)
    old=r.refine_many; revoked=j.components[0].terminal.formation.intent.epochs[0].ledgers[0]
    def revoke(*args,**kw):
        answer=old(*args,**kw);full.remove(revoked);return answer
    monkeypatch.setattr(r,'refine_many',revoke)
    with pytest.raises(DiscoveryHold,match='admission changed'):read(study,finding,p,admitted=full)
