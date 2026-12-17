"""Native I07 receiving court, generated data only.

Uses the actual incumbent I07 registry, relation constructor, resolver and
guard. No new authority type, original data, pooling or respondent linkage.
Run in the existing full owner overlay, not the bounded excerpt replay.
"""
from dataclasses import asdict, replace
from fractions import Fraction as F
import pytest
from mastra.families import Held, match
from mastra.field import Field, Activity
from mastra.participation import Correspondence, Participation, reach
from C35_TARGET_FAMILY import bind_native, capture
from test_C35_TARGET_FAMILY import fixture
from rawlsing_next.pre553_empirical_objects import semantic_hash
from rawlsing_next import pre553_source_relations as i07
from rawlsing_next.tests.test_pre553_source_relations import U1, U2, _positive_bundle, BASE_EFFECTIVE


def setup():
    studies,premise=fixture(F(0))
    refs=(U1,U2)
    for s,ref in zip(premise.sources,refs):
        local=studies[s.name]
        local.basis=replace(local.basis,target=semantic_hash(ref.as_dict()))
    premise=replace(premise,sources=tuple(replace(s,snapshot=capture(studies[s.name]))
                                          for s in premise.sources))
    # The incumbent fixture explicitly certifies disjointness, matching this
    # generated premise. It cannot certify a positive or unknown overlap.
    b=_positive_bundle(scope=asdict(premise),use='HYPOTHETICAL_PARTIAL_COVERAGE_TARGET_LAW',
                       effective=BASE_EFFECTIVE,tag='c40-generated')
    kwargs=dict(admitted=(premise,),resolver=lambda:b['resolver'],source_refs=refs,
                semantic_ref=b['sem'].ref,overlap_ref=b['overlap'].ref,
                composition_ref=b['composition'].ref,effective_scope=BASE_EFFECTIVE,
                composition_operation=b['composition_op'])
    return studies,premise,b,kwargs


def support(family,members):
    f=Field('joint','one',1,{},(Activity('work',1,('p',),'work'),))
    event=match(A=1,B=1,**({'left':1,'right':1} if members else {}))
    model=Correspondence(family.premise.basis,f.scope,
                         tuple((a,family.refs[a],family.meanings[a]) for a in event.axes),
                         (Participation('work','p',event,'hypothetical condition'),),
                         'explicit participation')
    return reach(family,f,model,{'service':(('work',),)},minimum=1).conclusion


def test_c40_actual_i07_guard_and_qualified_target_reach(monkeypatch):
    studies,premise,b,kw=setup()
    calls=[]
    original=i07.guard_estimand_composition
    def traced(**args):
        receipt=original(**args)
        calls.append('native-guard')
        return receipt
    monkeypatch.setattr(i07,'guard_estimand_composition',traced)
    for s in studies.values():
        evidence=s.evidence
        def checked(evidence=evidence):
            assert calls and calls[0]=='native-guard'
            calls.append('source-revalidation')
            return evidence()
        monkeypatch.setattr(s,'evidence',checked)
    family,receipt=bind_native(studies,premise,**kw)
    assert receipt==original(resolver=kw['resolver'](),source_universe_refs=kw['source_refs'],
                             operation_scope=asdict(premise),
                             target_use='HYPOTHETICAL_PARTIAL_COVERAGE_TARGET_LAW',
                             effective_scope=BASE_EFFECTIVE,
                             semantic_equivalence_ref=kw['semantic_ref'],
                             overlap_nonduplication_ref=kw['overlap_ref'],
                             estimand_composition_ref=kw['composition_ref'],
                             composition_authority_operation=kw['composition_operation'])
    before=calls.count('native-guard')
    family.evidence()
    assert calls.count('native-guard')==before+2
    assert support(family,False)=='DEPENDS_ON_COHORT'
    assert support(family,True)=='IMPOSSIBLE'
    studies['L'].positive=F(0)
    with pytest.raises(Held,match='changed source'):
        family.evidence()


def test_c40_wrong_source_scope_or_relation_fails_before_live_source_read(monkeypatch):
    studies,premise,b,kw=setup()
    def forbidden():
        pytest.fail('source evidence accessed without exact relation guard')
    for s in studies.values():
        monkeypatch.setattr(s,'evidence',forbidden)
    with pytest.raises(Held,match='source universe identity mismatch'):
        bind_native(studies,premise,**dict(kw,source_refs=(U2,U1)))
    with pytest.raises(Held,match='unadmitted'):
        bind_native(studies,premise,**dict(kw,admitted=()))
    for change in (dict(composition_ref=b['pool'].ref),dict(semantic_ref=b['overlap'].ref),
                   dict(effective_scope={'release_scope':'wrong-release'})):
        with pytest.raises(i07.SourceRelationError):
            bind_native(studies,premise,**dict(kw,**change))
    altered=replace(premise,warrant='different hypothetical target use')
    with pytest.raises(i07.SourceRelationError):
        bind_native(studies,altered,**dict(kw,admitted=(altered,)))
