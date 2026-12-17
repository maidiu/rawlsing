"""Actual signed R08/C11/N10E world reader: admission identity across consumption."""
from dataclasses import replace
import pytest
from rawlsing_next.tests.test_l01_evidence_world_consumer import build_evidence_world, view
from rawlsing_next.tests.l01_evidence_world_fixture import admit_readers
import rawlsing_next.pre553_universal_world_binding as owner


def test_independently_signed_same_observation_is_not_original_admission():
    handle, readers, _, _, (_, _, prefixes, world) = build_evidence_world()
    original = readers[0].result, readers[0].verifier
    before = view(handle)
    substitutes, _, _ = admit_readers(prefixes, world)
    assert substitutes[0].request.key == readers[0].request.key
    assert substitutes[0].read()['consumer_result_hash'] == readers[0].read()['consumer_result_hash']
    assert substitutes[0].result.envelope_signature != original[0].envelope_signature
    readers[0].result, readers[0].verifier = substitutes[0].result, substitutes[0].verifier
    out = view(handle)
    assert out.state == 'REFUSED' and out.reason_code == 'R08_CONFIGURED_ADMISSION_CHANGED'
    readers[0].result, readers[0].verifier = original
    assert view(handle).view_hash == before.view_hash


@pytest.mark.parametrize('mutation', ['verifier', 'request', 'result'])
def test_mid_read_signed_frontier_change_refuses(monkeypatch, mutation):
    handle, readers, _, _, _ = build_evidence_world()
    before = view(handle)
    original = getattr(readers[0], mutation)
    altered = {'verifier': None,
               'request': replace(readers[0].request, permission_ref=replace(readers[0].request.permission_ref, object_id='withdrawn')),
               'result': replace(readers[0].result, envelope_signature='a'*64)}[mutation]
    ctx = owner._PROGRESSIVE_CONTEXTS[handle]
    read = ctx.catalog.read
    hit = False
    def changing(snapshot, key):
        nonlocal hit
        value = read(snapshot, key)
        if not hit and key == 'civil_sanction':
            hit = True
            setattr(readers[0], mutation, altered)
        return value
    monkeypatch.setattr(ctx.catalog, 'read', changing)
    out = view(handle)
    assert hit
    assert out.state == 'REFUSED' and not out.n10e_steps and out.n10w is None
    assert out.reason_code == 'R08_CONFIGURED_ADMISSION_CHANGED'
    setattr(readers[0], mutation, original)
    monkeypatch.setattr(ctx.catalog, 'read', read)
    assert view(handle).view_hash == before.view_hash


@pytest.mark.parametrize('mutation', ['native_geometry', 'trust_key'])
def test_in_place_signed_material_change_after_read_refuses(monkeypatch, mutation):
    handle, readers, _, _, _ = build_evidence_world()
    ctx = owner._PROGRESSIVE_CONTEXTS[handle]
    read = ctx.catalog.read
    hit = False
    if mutation == 'native_geometry':
        data = readers[0].result.evidence_object.geometry['cells'][0]
        key = 'raw_numerator_support'
        original = data[key]
        def alter(): data[key] += 1
        def restore(): data[key] = original
    else:
        verifier = readers[0].verifier
        original = verifier._key
        def alter(): verifier._key = b'z'*32
        def restore(): verifier._key = original
    def changing(snapshot, key):
        nonlocal hit
        value = read(snapshot, key)
        if not hit and key == 'civil_sanction':
            hit = True
            alter()
        return value
    monkeypatch.setattr(ctx.catalog, 'read', changing)
    out = view(handle)
    assert hit
    assert out.state == 'REFUSED' and out.reason_code == 'R08_CONFIGURED_ADMISSION_CHANGED'
    restore()
    monkeypatch.setattr(ctx.catalog, 'read', read)
    assert view(handle).state == 'PROGRESSIVE_WORLD_SELECTED_VIEW'
