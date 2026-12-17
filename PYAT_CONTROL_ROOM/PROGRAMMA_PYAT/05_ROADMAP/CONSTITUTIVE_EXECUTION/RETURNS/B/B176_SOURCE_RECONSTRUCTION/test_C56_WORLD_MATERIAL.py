"""Controlled selected-catalog boundary; actual Field and comparative compiler.
Native M1–M5 world producer and actual retained C6 are exercised separately.
"""
from copy import deepcopy
from dataclasses import dataclass, replace
from datetime import date
from hashlib import sha256
import json
import sys
from types import ModuleType
import pytest
from mastra.field import Field
from mastra.families import Held, match
from C41_PRACTICE_CHANGE import (CourseContextScope, CourseContextInput,
    project_courses, read_modeled_course_context)
from C56_WORLD_MATERIAL import (WorldRule, WorldMaterialSpec, WorldMaterialInput,
    prepare_world_material, verify_context_world)
from test_C53_CHOICE_COVERAGE import complementary
from test_C42_RIVAL_CHANGE import candidate, menu


def world_case():
    s,f,m,_,courses,choice=complementary()
    a,b=m.premise.arms
    g=Field(f[1].scope[0],f[1].scope[1]+':tokens',2,{'hour':1,'tokens':5},
        tuple(replace(act,**{k:dict(getattr(act,k)) for k in ('uses','yields','requires','burdens')})
              for act in f[1].rules.values()))
    b=replace(b,record=replace(b.record,scope=g.scope),model=replace(b.model,scope=g.scope))
    p=replace(m.premise,arms=(a,b)); f=(f[0],g)
    m,ad=menu(p,((candidate(a,'x',match(R=0)),),(candidate(b,'x',match(R=0)),)),m.identities)
    cs=tuple(replace(c,premise=p,model=replace(c.model,scope=g.scope)) for c in courses)
    c=replace(choice,premise=p,courses=tuple((k,member) for (k,_),member in zip(choice.courses,cs)))
    return s,f,m,(*ad,c,*cs,*(member.model for member in cs)),c


def bound_case(s,f,m,ad,choice,catalog,snapshot):
    spec=WorldMaterialSpec(f[1].scope,1,2,snapshot.snapshot_hash,catalog.catalog_hash,
        snapshot.material['valid_at'],snapshot.material['published_asof'],
        (WorldRule('train','training_access','ALLOW_TRUE',None,'independent modeled eligibility counterpart'),
         WorldRule('train','training_fee','ADD_TOKENS','tokens','independent modeled fee counterpart',
                   'exact token denomination of this hypothetical stock')),
        'explicit modeled tick 2 on selected date, not observed chronology','test-only modeled future premise')
    p=prepare_world_material(f[1],m.premise.arms[1].record,spec,catalog,snapshot,admitted=(*ad,spec))
    mat=WorldMaterialInput(p,snapshot)
    members=tuple((k,replace(c,material=mat)) for k,c in choice.courses)
    new=replace(choice,courses=members)
    admitted=(*ad,spec,p,p.overlay,mat,new,*(c for _,c in members))
    scope=CourseContextScope('modeled material inquiry',m,(('local menu',new),))
    return new,mat,admitted,CourseContextInput(scope,s,f,(*admitted,scope))


@pytest.fixture
def controlled(monkeypatch):
    # Only this test boundary is controlled: exact source read shape and
    # permission frontier. No native selected-world producer claim.
    def semantic_hash(x):
        return sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    units={'training_access':'modeled policy eligibility boolean','training_fee':'modeled resource tokens'}
    @dataclass(frozen=True)
    class Snapshot:
        material:dict
        snapshot_hash:str
        def verify(self): assert semantic_hash(self.material)==self.snapshot_hash
    class Catalog:
        def __init__(self): self.catalog_hash='controlled:catalog';self.revocations=[];self.revoked=set()
        def verify(self): pass
        def select(self,allowed,fee,date):
            values={'training_access':allowed,'training_fee':fee}; fields={}
            for k,v in values.items():
                payload={'key':k,'unit':units[k],'epistemic_class':'MODELED_NOT_OBSERVED',
                         'value':v,'effective_from':'2026-01-01','effective_to':'2028-01-01','publication':'2026-03-01'}
                fields[k]={'state':'SUPPORTED_TEST_ONLY','unit':units[k],'value':v,'payload':payload,
                           'requested_permission':'CONTEXT','payload_hash':semantic_hash(payload),
                           **{r:{'content_hash':semantic_hash([k,v,r])} for r in ('field_ref','resolution_ref','validation_ref','currentness_ref')}}
            m={'catalog_hash':self.catalog_hash,'purpose':'TEST_ONLY_CONTEXT','operative_N9':False,
               'operative_CURRENT':False,'valid_at':date,'published_asof':date,'fields':fields}
            return Snapshot(m,semantic_hash(m))
        def read(self,snapshot,key):
            return {'state':'REVOKED'} if key in self.revoked else deepcopy(snapshot.material['fields'][key])
        def revoke(self,k): self.revoked.add(k);self.revocations.append(k)
    root=ModuleType('rawlsing_next');root.__path__=[]
    sub=ModuleType('rawlsing_next.sourcefree_world');sub.__path__=[]
    w=ModuleType('rawlsing_next.sourcefree_world.world')
    w.SelectedWorldCatalog=Catalog;w.SelectedSnapshot=Snapshot;w.UNITS=units;w.iso=date.fromisoformat
    e=ModuleType('rawlsing_next.pre553_empirical_objects');e.semantic_hash=semantic_hash
    for mod in (root,sub,w,e): monkeypatch.setitem(sys.modules,mod.__name__,mod)
    return Catalog()


def test_selected_world_material_gate_and_charge_change_only_future(controlled):
    s,f,m,ad,c=world_case()
    early=controlled.select(True,2,'2026-09-01')
    later=controlled.select(False,2,'2027-09-01')
    expensive=controlled.select(True,6,'2027-10-01')
    results=[]
    for snap in (early,later,expensive):
        q,mat,admitted,ctx=bound_case(s,f,m,ad,c,controlled,snap)
        r=project_courses(s,f,m,(q,),admitted=admitted)
        view=read_modeled_course_context(ctx)
        results.append((r,view,mat))
        assert r.historical.menu==m and r.historical.answers==()
        assert view['courses'][0]['material_basis']['snapshot_hash']==snap.snapshot_hash
        assert view['crosswalk'] is None and view['route_probability'] is None
        assert not view['operative_N9'] and not view['operative_N10W']
        verify_context_world(ctx,controlled,snap)
    assert [r.courses[0].research.coverage.signatures[0].state for r,_,_ in results]==[
        'EVERY_PAST_SUPPORTS_CONTINUATION','SOME_PASTS_SUPPORT_CONTINUATION','SOME_PASTS_SUPPORT_CONTINUATION']
    assert f[1].initial['tokens']==5 and 'tokens' not in f[1].rules['train'].uses
    assert results[0][2].prepared.overlay.changes[0].extra_uses==(('tokens',2),)
    assert results[1][2].prepared.overlay.changes[0].permits is False


def test_derived_overlay_cannot_bypass_live_permission_or_wrong_context(controlled):
    s,f,m,ad,c=world_case(); snap=controlled.select(True,2,'2026-09-01')
    q,mat,admitted,ctx=bound_case(s,f,m,ad,c,controlled,snap)
    bare=replace(q.courses[0][1],material=mat.prepared.overlay)
    with pytest.raises(Held,match='unadmitted prospective material'):
        project_courses(s,f,m,(bare,),admitted=(*admitted,bare))
    different=controlled.select(False,2,'2027-09-01')
    with pytest.raises(Held,match='contextual snapshot differ'):
        verify_context_world(ctx,controlled,different)
    wrong=replace(mat,snapshot=different)
    member=replace(q.courses[0][1],material=wrong)
    with pytest.raises(Held,match='unmatched selected world'):
        project_courses(s,f,m,(member,),admitted=(*admitted,member))
    with pytest.raises(Held,match='independent prepared world material'):
        project_courses(s,f,m,(q,),admitted=tuple(x for x in admitted if x!=mat.prepared))
    controlled.revoke('training_fee')
    with pytest.raises(Held,match='selected world material unavailable: training_fee'):
        read_modeled_course_context(ctx)


def test_revocation_during_course_read_holds_entire_batch(controlled,monkeypatch):
    import C41_PRACTICE_CHANGE as kernel
    s,f,m,ad,c=world_case(); snap=controlled.select(True,2,'2026-09-01')
    q,mat,admitted,ctx=bound_case(s,f,m,ad,c,controlled,snap)
    original=kernel._compare
    def change(*args,**kw):
        result=original(*args,**kw)
        if kw['course'] is not None: controlled.revoke('training_fee')
        return result
    monkeypatch.setattr(kernel,'_compare',change)
    with pytest.raises(Held,match='world material permission frontier changed'):
        read_modeled_course_context(ctx)
