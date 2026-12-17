from copy import deepcopy
import pytest
from mastra.families import Held
from B125_SEMANTIC_ORIGINATION import digest
from B144_CONCEPTUAL_ABSTRACTION import prior_definitions
from B145_CONCEPTUAL_TRANSPORT import rebind,source_packet
from B147_FROZEN_CONCEPTS import recompile,active_packet
from test_B145_CONCEPTUAL_TRANSPORT import source,inputs,D

G=[dict(id='s',scope=list(D))]


def test_original_multi_claim_reference_order_conserved():
    p=source()
    assert [r['claim'] for r in p['concept_uses'][0]['claims']] != [digest(c) for c in p['rivals'][0]['claims']]
    assert recompile(p,D,G)==p
    a,raw,c,*args=inputs(p)
    local=rebind(a,raw,c,*args)
    local.pop('concept_transfer')
    assert recompile(local,args[1],[args[-1]])==local
    assert len(local['concept_uses'][0]['claims'])==2


@pytest.mark.parametrize('reverse',[False,True])
def test_reference_order_survives_exact_replay(reverse):
    p=source()
    if reverse:
        for row in p['concept_uses']:row['claims'].reverse()
    assert recompile(p,D,G)==p


def test_latest_explicit_plain_revision_does_not_resurrect_named_concept():
    p=source();plain={k:p[k] for k in ('reason','rivals')}
    history=[dict(proposal=p),dict(proposal=plain),dict(proposal=dict(rivals=[],reason='declined'))]
    assert prior_definitions(history,p['rivals'])==[]
    assert 'concepts' not in source_packet(history,p['rivals'],'transfer')
    assert 'concepts' not in active_packet(history,p['rivals'],D,G)
    assert prior_definitions(history[:1]+history[2:],p['rivals'])==p['concepts']


def test_new_named_revision_with_same_rivals_supersedes_prior_semantics():
    p=source();q=deepcopy(p);q['concepts'][0]['meaning']='Changed conceptual interpretation'
    h=[dict(proposal=p),dict(proposal=q),dict(proposal=dict(rivals=[],reason='declined'))]
    assert prior_definitions(h,q['rivals'])==q['concepts']
    assert active_packet(h,q['rivals'],D,G)==q
    assert source_packet(h,q['rivals'],'transfer')['concepts']==q['concepts']


@pytest.mark.parametrize('bad',['missing_uses','missing_definition','bad_grade','empty','changed_rival'])
def test_malformed_latest_record_cannot_fall_back_to_old_definition(bad):
    p=source();q=deepcopy(p)
    if bad=='missing_uses':q.pop('concept_uses')
    elif bad=='missing_definition':q.pop('concepts')
    elif bad=='bad_grade':q['concept_grade']='authority'
    elif bad=='empty':q['concepts']=[]
    else:q['rivals'][0]['account']='changed'
    h=[dict(proposal=p),dict(proposal=q)]
    for fn in (lambda:prior_definitions(h,p['rivals']),lambda:source_packet(h,p['rivals'],'transfer'),lambda:active_packet(h,p['rivals'],D,G)):
        with pytest.raises(Held):fn()
