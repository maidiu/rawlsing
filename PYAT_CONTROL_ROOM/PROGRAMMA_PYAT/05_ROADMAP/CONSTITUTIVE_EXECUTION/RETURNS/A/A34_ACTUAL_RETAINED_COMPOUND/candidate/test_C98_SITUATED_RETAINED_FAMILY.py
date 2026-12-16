from dataclasses import replace
from fractions import Fraction
from types import SimpleNamespace,ModuleType
from pathlib import Path
import sys
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C94_SITUATED_REPRODUCTION import prepare as courses,dependencies as course_dependencies
from C98_SITUATED_RETAINED_FAMILY import Search,prepare,dependencies,bind,read,bound_dependencies
from test_C70_CONSTITUTIVE_RECIPIENT import Situated
from test_C94_SITUATED_REPRODUCTION import fixture as course_fixture


def inputs(query='query',receipt='receipt',sl='slice'):
    s,ad=course_fixture(True);p=courses(s,admitted=ad);ad=(*ad,*course_dependencies(p))
    q=Search(p,'elder-care',query,receipt,('0','0'),'independently warranted retained claimant/course crosswalk',sl,(),((),('company',)),'bounded complete retained course family')
    return q,(*ad,q)


def controlled(monkeypatch):
    import mastra
    from mastra.families import Held
    import importlib.util
    path=Path(__file__).parent/'_owner'/'refine_many.py'
    if not path.exists():path=Path(__file__).with_name('refine_many.py')
    if not path.exists():
        spec=importlib.util.find_spec('refine_many')
        if spec is None or spec.origin is None:
            pytest.skip('incumbent shared reader source unavailable')
        path=Path(spec.origin)
    calls=[];study=SimpleNamespace(calls=0,positions=('G','L'),refs={k:k for k in 'GLAB'},meanings={k:k for k in 'GLAB'},revoked=False)
    finding=SimpleNamespace(question=SimpleNamespace(axes=tuple('GLAB')),receipt=SimpleNamespace(ref='receipt'))
    r=ModuleType('mastra.recipient');r.Situated=Situated;r.Held=Held
    def resolve(s,f):
        if s.revoked:raise Held('revoked')
        return None,SimpleNamespace(ref='query')
    def refine(s,f,field,req,**kw):
        calls.append(req);o=field.options(req.activities,withdrawn=kw['withdrawn'])
        return dict(request=req,source='answer',base=kw['slice_ref'],prefix=kw['prefix'],selection=None,route_probability=None,
            empirical_state='CONDITIONAL_SOURCE_SUPPORT',source_full_case_law=((('1','1'),Fraction(1)),),
            material=o,usable_in_model=o.state=='FEASIBLE')
    r._resolve=resolve;r.refine=refine;exec(path.read_text(),r.__dict__)
    monkeypatch.setitem(sys.modules,'mastra.recipient',r);monkeypatch.setattr(mastra,'recipient',r,raising=False)
    return study,finding,r,calls


def test_complete_generated_course_family_retains_one_source_and_every_material_alternative(monkeypatch):
    s,f,r,calls=controlled(monkeypatch);q,ad=inputs();p=prepare(q,admitted=ad)
    assert len(p.intents)==4 and p.state=='COMPLETE_BOUNDED_RETAINED_COURSES'
    ad=(*ad,*dependencies(p));b=bind(s,f,p,admitted=ad);full=[*ad,*bound_dependencies(b)]
    out=read(s,f,b,admitted=full)
    assert len(out.results)==len(calls)==4 and s.calls==0
    assert tuple((path,w) for path,w,_ in out.results)==tuple((i.activities,i.withdrawn) for i in p.intents)
    assert len({c.law for _,_,x in out.results for c in x.cases})==1
    assert all(c.material.state==('BLOCKED_IN_MODEL' if w else 'FEASIBLE') for _,w,x in out.results for c in x.cases)
    assert len({c.origins for _,_,x in out.results for c in x.cases})==1
    assert out.selection is out.route_probability is out.actor_state_transition is None
    with pytest.raises(DiscoveryHold):read(s,f,b,admitted=tuple(x for x in full if x!=p.intents[0]))
    orig=r.refine_many;revoked=q.courses.search.needs[2]
    def revoke(*a,**kw):
        value=orig(*a,**kw)
        if revoked in full:full.remove(revoked)
        return value
    monkeypatch.setattr(r,'refine_many',revoke)
    with pytest.raises(DiscoveryHold):read(s,f,b,admitted=full)


def test_missing_course_or_budget_not_fabricated_as_retained_source(monkeypatch):
    s,f,r,calls=controlled(monkeypatch);q,ad=inputs();missing=replace(q,claim='unserved-care');ad=(*ad,missing)
    p=prepare(missing,admitted=ad);ad=(*ad,*dependencies(p));b=bind(s,f,p,admitted=ad);ad=(*ad,*bound_dependencies(b))
    out=read(s,f,b,admitted=ad)
    assert out.state=='ABSENT_BOUNDED_COURSE' and not out.results and not calls
    held=prepare(q,admitted=ad,request_budget=1);assert held.state=='UNSEARCHED' and not held.intents
    with pytest.raises(DiscoveryHold):bind(s,f,held,admitted=(*ad,held))


def test_incomplete_entrance_family_cannot_issue(monkeypatch):
    from C98_SITUATED_RETAINED_FAMILY import Entrance,entrances
    s,f,r,calls=controlled(monkeypatch);q,ad=inputs();p=prepare(q,admitted=ad)
    ad=(*ad,*dependencies(p));b=bind(s,f,p,admitted=ad);e=Entrance('parent','situated-family',0)
    ad=(*ad,*bound_dependencies(b),e);specs=entrances(b,e,admitted=ad)
    assert len(specs)==4
    with pytest.raises(DiscoveryHold):read(s,f,b,admitted=(*ad,*specs),entrance=e,c6=specs[:-1])
    with pytest.raises(DiscoveryHold):read(s,f,b,admitted=(*ad,*specs[:-1]),entrance=e,c6=specs)
    assert not calls
