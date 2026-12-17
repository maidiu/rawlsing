from dataclasses import replace, dataclass
from fractions import Fraction
from types import SimpleNamespace, ModuleType
from pathlib import Path
import sys
import pytest
from C67_MATERIAL_DISCOVERY import discover, Opportunity, Schedule, DiscoveryHold
from C69_CONTROL_CONSTITUTION import discover_gate, GateBinding, Constitution
from C70_CONSTITUTIVE_RECIPIENT import RecipientIntent, prepare, read, C6Intent
from test_C67_MATERIAL_DISCOVERY import setup
from test_C69_CONTROL_CONSTITUTION import gate


def constitution():
    p,row,ad=setup()
    solo=replace(row,key='solo',occurrences=(('care',1),),after_debit=2,closing=2)
    m=discover(p,(row,solo),admitted=(*ad,solo))
    a=Opportunity('work-6','work',6,('worker','firm'),(),'independent modeled work')
    b=Opportunity('care-7','care',7,('worker','child'),(),'independent modeled care')
    s=Schedule(p,'future',(('care-hours',0),),(a,b),'shared reproduction account')
    g,ds,ga=gate(); d=discover_gate(g,ds,admitted=ga)
    bind=GateBinding(d,a.key,5,'office','admitted application of gate')
    c=Constitution(m,s,(bind,),'independently admitted product hypothesis')
    return c,(*ad,solo,m,a,b,s,*ga,d,bind,c)


def intent(c,query,receipt,slice_ref,withdrawn=('firm',)):
    return RecipientIntent(c,'worker',query,receipt,('0','0'),('care-7',),
                           'explicit modeled recipient correspondence',slice_ref,(),withdrawn,
                           'independent modeled constitution-to-demand warrant')


@dataclass(frozen=True)
class Situated:
    role: str
    history_scope: tuple
    source_query: object
    crosswalk: str
    position: tuple
    activities: tuple


def test_owner_batch_with_controlled_retained_boundary(tmp_path,monkeypatch):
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
    c,ad=constitution(); i=intent(c,'query','receipt','slice')
    p=prepare(study,finding,i,admitted=(*ad,i))
    full=[*ad,i,p]; out=read(study,finding,p,admitted=full)
    assert len(out.cases)==4 and len(calls)==1 and study.calls==0
    assert len({x.law for x in out.cases})==1
    assert {x.material.state for x in out.cases}=={'FEASIBLE','BLOCKED_IN_MODEL'}
    assert out.selected is out.route_probability is out.actor_state_transition is None
    with pytest.raises(DiscoveryHold):read(study,finding,p,admitted=full[:-1])
    old=r.refine_many
    def revoke(*args,**kw):
        answer=old(*args,**kw);full.remove(c.gates[0].discovery.decisions[0]);return answer
    monkeypatch.setattr(r,'refine_many',revoke)
    with pytest.raises(DiscoveryHold,match='admission changed'):read(study,finding,p,admitted=full)
    full.append(c.gates[0].discovery.decisions[0]);monkeypatch.setattr(r,'refine_many',old)
    study.meanings['A']='changed'
    with pytest.raises(DiscoveryHold,match='changed prepared'):read(study,finding,p,admitted=full)
