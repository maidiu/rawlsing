"""Actual generated C11/N10E/P41/R112 selected-world reader integration."""
from copy import deepcopy
import pytest
from rawlsing_next.tests.test_l01_reviewed_progressive_world import _progressive_fixture
import rawlsing_next.pre553_universal_world_binding as binding


def fixture():
    h=_progressive_fixture()
    ctx=binding._PROGRESSIVE_CONTEXTS[h]
    req=binding.ProgressiveWorldRequest(h,'T0','GENERIC_POSITIONED_SUBJECT','HISTORICAL')
    return ctx,req


def test_live_empirical_permission_not_stale_snapshot():
    ctx,req=fixture()
    before=binding.progressive_world_view(req)
    assert before.state=='PROGRESSIVE_WORLD_SELECTED_VIEW'
    assert ctx.snapshots['T0'].material['empirical']['state']=='SUPPORTED_TEST_ONLY'
    ctx.catalog.revoke('empirical')
    view=binding.progressive_world_view(req)
    assert view.state=='PROGRESSIVE_WORLD_UNAVAILABLE'
    assert view.reason_code=='WORLD_EMPIRICAL_REVOKED_OR_UNAVAILABLE'
    assert view.n9_world['empirical']['state']=='REVOKED'
    assert view.world_snapshot_hash==before.world_snapshot_hash
    assert view.n10w['world_conditioned_state']=='TYPED_PARTIAL_OPTIONS_OR_SOURCE_SUPPORT'
    assert ctx.snapshots['T0'].material['empirical']['state']=='SUPPORTED_TEST_ONLY'


def test_live_structural_permission_redacts_value_without_rewriting_snapshot():
    ctx,req=fixture(); original=deepcopy(ctx.snapshots['T0'].material)
    ctx.catalog.revoke('training_fee')
    view=binding.progressive_world_view(req)
    assert view.state=='PROGRESSIVE_WORLD_UNAVAILABLE'
    assert view.world_routes['training']=='UNAVAILABLE_AUTHORITY_OR_CLOCK'
    assert view.n9_world['rules']['training_fee']['value'] is None
    assert view.n9_world['rules']['training_fee']['state']=='REVOKED'
    assert ctx.snapshots['T0'].material==original
    assert view.n9_world['rules']['training_access']['value'] is True


@pytest.mark.parametrize('scope,occurrence',[('empirical',1),('training_fee',2)])
def test_live_revocation_across_p41_and_r112_refuses(monkeypatch,scope,occurrence):
    ctx,req=fixture(); original=ctx.catalog.read; count=0
    def changing(snapshot,key):
        nonlocal count
        v=original(snapshot,key)
        if key=='civil_sanction':
            count+=1
            if count==occurrence:ctx.catalog.revoke(scope)
        return v
    monkeypatch.setattr(ctx.catalog,'read',changing)
    out=binding.progressive_world_view(req)
    assert count>=occurrence and scope in ctx.catalog.revoked
    assert out.state=='REFUSED'
    assert out.reason_code=='WORLD_AUTHORITY_CHANGED_DURING_PREFIX_READ'
    assert out.n10w is None and out.n9_world is None and out.n10e_steps==()


def test_tampered_p41_receipt_refuses(monkeypatch):
    ctx,req=fixture(); original=binding._progressive_world_receipt
    def changed(*args):
        r=original(*args)
        r['n10e_steps'][0]['cells'][0]['raw_numerator_support']+=1
        return r
    monkeypatch.setattr(binding,'_progressive_world_receipt',changed)
    out=binding.progressive_world_view(req)
    assert out.state=='REFUSED' and out.reason_code=='PROGRESSIVE_RECEIPT_CONTENT_CHANGED'
    assert not out.n10e_steps
