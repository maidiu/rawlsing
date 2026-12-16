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
from C86_LINEAGE_DISCOVERY import receive
from C73_RELATIONAL_POSITIONS import LineageTerminalIntent, fields
from C78_CONSTITUTIVE_HORIZON import prepare as horizon_prepare
from C67_MATERIAL_DISCOVERY import Opportunity, Schedule
from C69_CONTROL_CONSTITUTION import GateBinding, Constitution
from test_C86_LINEAGE_DISCOVERY import inputs, admitted_family


def test_lineage_family_retained_boundary(tmp_path,monkeypatch):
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
    t,ad=fixture();i=replace(intent(t,'query','receipt','slice',withdrawn=()),activities=('assist-7',))
    p=prepare(study,finding,i,admitted=(*ad,i));full=[*ad,i,p]
    out=read(study,finding,p,admitted=full)
    assert len(out.cases)==len(calls)==1 and study.calls==0
    origins=out.cases[0].origins[0][1]
    assert len(origins)==2 and len({o.lineage for o in origins})==2
    assert origins[0].terminal_states==origins[1].terminal_states
    assert out.cases[0].material.state=='FEASIBLE'
    assert out.selected is out.route_probability is out.actor_state_transition is None
    old=r.refine_many;revoked=t.family.prepared.search.adjacent[0].menus[0]
    def revoke(*args,**kw):
        answer=old(*args,**kw);full.remove(revoked);return answer
    monkeypatch.setattr(r,'refine_many',revoke)
    with pytest.raises(DiscoveryHold,match='admission changed'):read(study,finding,p,admitted=full)


def fixture(changes=1):
    s,ad=inputs(changes);p,ad=admitted_family(s,ad);f=receive(p,admitted=ad)
    h=next(h for h in f.formations if h.state=='COMPATIBLE_BOUNDED_FORMATIONS')
    m,gs=h.discoveries[-1];a=m.premise
    work=Opportunity('labor-6','labor',6,('worker','company'),(),'independent modeled production')
    care=Opportunity('assist-7','assist',7,('worker','child'),(),'independent modeled reproduction')
    sc=Schedule(a,'prospective',(('new-hours',0),),(work,care),'independent terminal stocks')
    g=GateBinding(gs[0],work.key,5,'office','independent terminal authorization')
    c=Constitution(m,sc,(g,),'common prospective hypothesis')
    t=LineageTerminalIntent(f,c,'explicit prospective carry across lineages')
    return t,(*ad,f,*f.formations,m,*gs,work,care,sc,g,c,t)


def test_lineage_family_terminal_coverage_and_horizon():
    t,ad=fixture();(c,h),=fields(t,admitted=ad)
    assert len(h)==2 and h[0].lineage!=h[1].lineage
    assert c.field.options(('assist-7',),withdrawn=('company',)).state=='BLOCKED_IN_MODEL'
    hp=horizon_prepare(t,admitted=ad)
    assert len(hp.scenarios)==1 and hp.scenarios[0].origins[-1]==h
    t1,ad1=fixture(0);(_,h1),=fields(t1,admitted=ad1)
    assert len(h1)==1
    with pytest.raises(DiscoveryHold):fields(t,admitted=tuple(x for x in ad if x!=t.family.formations[0]))
    with pytest.raises(DiscoveryHold):fields(t,admitted=ad,lineage_limits={'family_budget':1})
