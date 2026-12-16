"""Actual generated retained-origin scientific revision by independent successor record."""
from dataclasses import replace
from time import perf_counter
import pytest
import test_C48_NATIVE_REVISION as fixture
from test_d21_retained_future import cold_source
from mastra.families import Held,match
from mastra.field import Field,Activity,Record
from mastra.horizon import DatedInquiry
from mastra.succession import Succession,identity
from mastra.participation import Participation
from C58_OBSERVED_SUCCESSION import prepare_observed,prepare_historical_revision,read_learned_historical_revision
from rawlsing_next.pre553_empirical_objects import canonical_json
from rawlsing_next.pre553_source_relations import SourceRelationResolver,SourceRelationAuthorizationError,SourceRelationIntegrityError
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry


def dated(field,record):
    return DatedInquiry((field,),tuple((k,'office:'+k) for k in field.rules if k not in field.obligations),(),'independent modeled institutional edition',(record,))


def test_cold_retained_learned_successor_feedback(tmp_path,monkeypatch):
    t=perf_counter();monkeypatch.setattr(fixture,'source',cold_source)
    sources,families,fields,prep,menu,admitted,probe,positive,negative,es,resolvers=fixture.native_context(tmp_path,with_courses=True)
    old=fields[1];b=menu.premise.arms[1];before=dated(old,b.record)
    successor=Field('C48-site','successor-observed',3,{'new-hour':99},(Activity('new-train',3,('p','firm'),'independent successor training',uses={'new-hour':1}),))
    record=Record(successor.scope,3,(('new-train',True),),'independent generated successor training register')
    after=dated(successor,record)
    change=Succession(identity(before),identity(after),(('train','new-train'),('care',None)),(('new-hour','hour'),),(),'admitted retirement and unit-preserving account continuity')
    ad=(*admitted,before,after,record,change)
    material=prepare_observed(old,b.record,before,after,change,admitted=ad)
    f=families[1];code=canonical_json('0')
    extra=replace(b.model,scope=material.joined_scope,axes=(('B',f.refs['B'],f.meanings['B']),),links=(Participation('new-train','p',match(B=code),'separate independently modeled successor profile classification'),))
    ad=(*ad,material,extra)
    p=prepare_historical_revision(old,menu,material,extra,admitted=ad,continuity='explicit fixed hypothetical profile and calibration across the modeled succession')
    new=p.menu;ad=(*ad,p,new,new.premise,*(a.model for a in new.premise.arms),*(a.record for a in new.premise.arms),*(c for row in new.candidates for c in row),*(c.model for row in new.candidates for c in row))
    result=read_learned_historical_revision(sources,families,fields,prep,p,admitted=ad)
    assert {x.identity for x in result.before.alternatives}=={'SAME','DISTINCT'}
    assert {x.identity for x in result.after.alternatives}=={'DISTINCT'}
    assert result.after.disposition=='RULE_CHANGE_REQUIRED_WITHIN_ADMITTED_MENU'
    assert {k[1] for k in result.eliminated}=={'SAME'} and {k[1] for k in result.retained}=={'DISTINCT'}
    assert b.record.decisions==(('work',True),) and dict(p.material.record.decisions)=={'work':True,'new-train':True}
    for x in result.after.alternatives:
        assert x.comparison.arms[1][1].occurred=={'work','new-train'}
    assert old.initial=={'hour':1} and successor.initial=={'new-hour':99}
    with pytest.raises(Held,match='independent historical revision admission'):
        read_learned_historical_revision(sources,families,fields,prep,p,admitted=tuple(x for x in ad if x!=p))
    resolvers[1][0]=SourceRelationResolver(relations=(),authority_registry=AuthorityRegistry(()))
    with pytest.raises((Held,SourceRelationAuthorizationError,SourceRelationIntegrityError)):
        read_learned_historical_revision(sources,families,fields,prep,p,admitted=ad)
    assert all(s.calls==0 for s in sources) and all(not e['path'].exists() for e in es)
    print('D22 observed successor feedback',result.before.disposition,'->',result.after.disposition,'retained',len(result.retained),'eliminated',len(result.eliminated),'seconds',round(perf_counter()-t,3),flush=True)
