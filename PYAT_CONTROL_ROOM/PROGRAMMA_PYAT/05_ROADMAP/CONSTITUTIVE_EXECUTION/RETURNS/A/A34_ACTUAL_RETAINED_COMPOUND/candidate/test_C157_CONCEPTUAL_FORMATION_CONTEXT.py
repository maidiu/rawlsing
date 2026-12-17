"""Use actual B125/B144 compiler and B55 fracture on controlled local carriers."""
from copy import deepcopy
from itertools import product
from types import SimpleNamespace as N
import pytest
from B125_SEMANTIC_ORIGINATION import compile_rivals,digest
from B147_FROZEN_CONCEPTS import active_packet
from C157_CONCEPTUAL_FORMATION_CONTEXT import recompile,conceptual_context,GRADE
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from mastra.families import Held

DOMAINS={k:('0','1') for k in ('X','Y','P')}
SIGNALS=[dict(id='g',scope=['X','Y','P'])]

def packet():
    definition=dict(name='organization',meaning='controlled conceptual relationship',axes=['X','Y'],
        classes=[dict(name='same',cells=[['0','0'],['1','1']]),
                 dict(name='different',cells=[['0','1'],['1','0']])],
        audit_targets=['P'],audit_contexts=[])
    def claim(state,lo):
        return dict(event=dict(axes=['P'],cells=[['1']]),
                    given=dict(concept='organization',states=[state]),lo=lo,hi=lo,min_n=1)
    rivals=[dict(name=n,account=n,grounds=['g'],unmeasured=[],claims=[claim('different',hi),claim('same',lo)])
            for n,lo,hi in (('first','1','0'),('second','0','1'))]
    return dict(reason='bounded conceptual alternative',rivals=rivals,concepts=[definition])

def test_named_multi_claim_roundtrip_and_forged_metadata_refusal():
    compiled=compile_rivals(packet(),DOMAINS,SIGNALS)
    assert recompile(compiled,DOMAINS,SIGNALS)==compiled
    assert len(compiled['concept_uses'][0]['claims'])==2
    assert compiled['concept_uses'][0]['claims'][0]['claim']!=digest(compiled['rivals'][0]['claims'][0])
    for fault in ('claim','rival','state','duplicate','grade','definition','expanded'):
        bad=deepcopy(compiled);u=bad['concept_uses'][0]
        if fault=='claim':u['claims'][0]['claim']='forged'
        if fault=='rival':u['rival_id']='forged'
        if fault=='state':u['claims'][0]['given']['states']=['same']
        if fault=='duplicate':u['claims'].append(u['claims'][0])
        if fault=='grade':bad['concept_grade']='EMPIRICALLY_ESTABLISHED'
        if fault=='definition':bad['concepts'][0]['classes'][0]['cells']=[]
        if fault=='expanded':bad['rivals'][0]['claims'][0]['lo']='1/2'
        with pytest.raises((DiscoveryHold,Held,ValueError)):
            recompile(bad,DOMAINS,SIGNALS)

def test_current_diagnostic_not_historical_payload_and_additive_read(monkeypatch):
    import B125_SEMANTIC_ORIGINATION as origin_module
    monkeypatch.setattr(origin_module,'read_cut',lambda study:study.cut)
    compiled=compile_rivals(packet(),DOMAINS,SIGNALS)
    historical=dict(proposal=dict(compiled,conceptual_diagnostics=[{'status':'FORGED_HISTORICAL'}]))
    frozen=active_packet([historical],compiled['rivals'],DOMAINS,SIGNALS)
    assert frozen==compiled
    cut=dict(cut='old',domains=DOMAINS);old=N(cut=cut,calls=0,panels={})
    before=conceptual_context(old,cut,frozen)
    assert before['diagnostics'][0]['status']=='UNMEASURED_CONCEPT_DIAGNOSTIC_JOINT'
    # Generated count cells: P depends on X even inside the same concept.
    rows=[((x,y,x),3) for x,y in product(DOMAINS['X'],DOMAINS['Y'])]
    panel=('X','Y','P');newcut=dict(cut='new',domains=DOMAINS)
    new=N(cut=newcut,calls=0,panels={panel:None},_scientific_panel=lambda p:('local-pin',rows))
    after=conceptual_context(new,newcut,frozen)
    assert after['definitions']==before['definitions'] and after['uses']==before['uses']
    assert after['diagnostics'][0]['fracture_count']==2
    assert after['diagnostics'][0]['receipt']==digest('local-pin') and after['grade']==GRADE
    assert old.calls==new.calls==0 and 'organization' not in newcut['domains']
    # Same-operation B135 output may be projected without an extra read.
    origin=dict(kind='FROZEN_CONTINUING_RESEARCH',cut='new',conceptual_diagnostics=after['diagnostics'])
    def revoke(p):new.cut=dict(newcut,cut='revoked');return 'local-pin',rows
    new._scientific_panel=revoke
    assert conceptual_context(new,newcut,frozen,origin=origin)==after
    assert new.cut==newcut
    stale=dict(origin,cut='old')
    with pytest.raises(DiscoveryHold):conceptual_context(new,newcut,frozen,origin=stale)
    wrong=deepcopy(origin);wrong['conceptual_diagnostics'][0]['definition_digest']='wrong'
    with pytest.raises(DiscoveryHold):conceptual_context(new,newcut,frozen,origin=wrong)
    with pytest.raises(Held):conceptual_context(new,newcut,frozen)

def test_legacy_expanded_rivals_no_inferred_concept_or_foreign_definition():
    compiled=compile_rivals(packet(),DOMAINS,SIGNALS)
    raw=dict(rivals=[{k:v for k,v in r.items() if k not in ('id','operational_signature')}
                    for r in compiled['rivals']],reason=compiled['reason'])
    legacy=compile_rivals(raw,DOMAINS,SIGNALS)
    assert recompile(legacy,DOMAINS,SIGNALS)==legacy
    cut=dict(cut='old',domains=DOMAINS);s=N(cut=cut,calls=0,panels={})
    assert conceptual_context(s,cut,legacy) is None
    foreign=deepcopy(compiled);foreign['rivals'][0]['id']='foreign'
    assert conceptual_context(s,cut,active_packet([dict(proposal=foreign)],legacy['rivals'],DOMAINS,SIGNALS)) is None
