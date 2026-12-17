"""Native generated cold-retained reciprocal origins; independent modeled successor.
Requires D21's actual cold-source fixture and common C48 native_context.
This is a detached test, not an original historical observation or world grant.
"""
from dataclasses import replace
import pytest
import test_C48_NATIVE_REVISION as fixture
from test_d21_retained_future import cold_source
from rawlsing_next.pre553_empirical_objects import canonical_json
from rawlsing_next.pre553_source_relations import SourceRelationResolver, SourceRelationAuthorizationError, SourceRelationIntegrityError
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
from mastra.families import Held, match
from mastra.field import Field, Activity, Record
from mastra.participation import Participation
from mastra.succession import Succession, identity
from C58_OBSERVED_SUCCESSION import prepare_observed, prepare_historical_revision, read_learned_historical_revision
from test_C57_SUCCESSOR_COURSE import dated


def test_native_retained_origins_observed_successor_feedback(tmp_path,monkeypatch):
    monkeypatch.setattr(fixture,'source',cold_source)
    sources,families,fields,prep,menu,admitted,_,_,_,es,resolvers=fixture.native_context(tmp_path,with_courses=True)
    b=menu.premise.arms[1]; old=fields[1]; f=families[1]
    before=dated(old,b.record)
    successor=Field('C60-site','observed-successor',3,{'successor-hour':99},(
        Activity('new-training',3,('p','firm'),'independently modeled successor practice',uses={'successor-hour':1},veto=('firm',)),))
    record=Record(successor.scope,3,(('new-training',True),),'independent modeled later decision')
    after=dated(successor,record)
    change=Succession(identity(before),identity(after),(('train','new-training'),('care',None)),
                      (('successor-hour','hour'),),(),'explicit modeled institutional succession')
    admitted=(*admitted,before,after,record,change)
    material=prepare_observed(old,b.record,before,after,change,admitted=admitted)
    extra=replace(b.model,scope=material.joined_scope,axes=(('B',f.refs['B'],f.meanings['B']),),
        links=(Participation('new-training','p',match(B=canonical_json('0')),'independent modeled later practice-profile correspondence'),))
    admitted=(*admitted,material,extra)
    q=prepare_historical_revision(old,menu,material,extra,admitted=admitted,
        continuity='explicit test-only fixed modeled profiles through successor cut')
    m=q.menu; admitted=(*admitted,q,m,m.premise,*(a.record for a in m.premise.arms),*(a.model for a in m.premise.arms),
                        *(c for row in m.candidates for c in row),*(c.model for row in m.candidates for c in row))
    result=read_learned_historical_revision(sources,families,fields,prep,q,admitted=admitted)
    assert {a.identity for a in result.before.alternatives}=={'SAME','DISTINCT'}
    assert {a.identity for a in result.after.alternatives}=={'DISTINCT'}
    assert result.after.disposition=='RULE_CHANGE_REQUIRED_WITHIN_ADMITTED_MENU'
    assert dict(material.record.decisions)=={'work':True,'new-training':True}
    assert old.initial=={'hour':1} and b.record.decisions==(('work',True),)
    assert all(s.calls==0 for s in sources) and all(not e['path'].exists() for e in es)
    resolvers[1][0]=SourceRelationResolver(relations=(),authority_registry=AuthorityRegistry(()))
    with pytest.raises((Held,SourceRelationAuthorizationError,SourceRelationIntegrityError)):
        read_learned_historical_revision(sources,families,fields,prep,q,admitted=admitted)
