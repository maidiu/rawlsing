"""Actual M1-M5 selected catalog and native R112/nonparent; controlled N10E steps.
No original source, N9/N10W installation, or authenticated empirical issuer.
"""
from types import SimpleNamespace
from copy import deepcopy
import pytest
from rawlsing_next.pre553_empirical_objects import ExactRef, semantic_hash
from rawlsing_next.sourcefree_world.world import SelectedWorldCatalog
from rawlsing_next.pre553_world_conditioned_progressive_service import (
    WorldConditionedPrefix, WorldConditionedProgressiveError,
    consume_world_conditioned_prefixes,
)


def fixture():
    # Controlled empirical identity, not an issued N10E result.
    ref=lambda k:ExactRef(k,'urn:test:B46:'+k,semantic_hash(k))
    u=SimpleNamespace(ref=ref('universe'),field_or_reference_time='2026',sampling_geography='synthetic')
    c=SelectedWorldCatalog({'source':{'universe':u,'release_ref':ref('release'),
        'risk_refs':{'R':ref('risk')}},'rows_hash':semantic_hash('rows'),'publication':'2026-03-01'},
        structural_revision=True,sanction_revision=True)
    snap=c.select(valid_at='2026-09-01',published_asof='2026-09-01')
    ps=[]
    for n in (1,2):
        conds=tuple((k,1) for k in ('X','W')[:n]); cells=[{'cell':'0','raw_numerator_support':n},{'cell':'1','raw_numerator_support':4-n}]
        step={'state':'EXACT_SUPPORTED','target':'Y','conditioners':conds,'denominator':4,
              'cells':cells,'evidence_ref':ref('fixture-'+str(n)).as_dict()}
        step['content_hash']=semantic_hash(step)
        ps.append(WorldConditionedPrefix(str(n),'Y',conds,step))
    return c,snap,tuple(ps)


def test_unchanged_and_preexisting_revocation():
    c,snap,p=fixture()
    a=consume_world_conditioned_prefixes(snapshot=snap,catalog=c,prefixes=p)
    assert all(x.native_material['state']=='OPTIONS_AND_SOURCE_SUPPORT_PRODUCED' for x in a)
    assert a[0].native_material['source_balance_reads'][0]['source_balance_count']==2
    assert a[1].native_material['source_balance_reads'][0]['source_balance_count']==0
    assert a[0].native_material['structural_routes']==a[1].native_material['structural_routes']
    assert all(x.native_receipt_hash==semantic_hash(x.native_material) for x in a)
    c.revoke('training_fee')
    b=consume_world_conditioned_prefixes(snapshot=snap,catalog=c,prefixes=p)
    assert all(x.native_material['structural_routes']['training']['state']=='UNAVAILABLE_AUTHORITY_OR_CLOCK' for x in b)
    c.revoke('empirical')
    z=consume_world_conditioned_prefixes(snapshot=snap,catalog=c,prefixes=p)
    assert all(x.native_material['state']=='EMPIRICAL_REVOKED_OR_UNAVAILABLE' for x in z)


@pytest.mark.parametrize('scope,trigger', [('empirical','civil_sanction'),('training_access','civil_sanction'),('civil_open','training_access')])
def test_live_change_refuses_entire_batch(monkeypatch,scope,trigger):
    c,snap,p=fixture(); original=c.read; count=0
    def changing(snapshot,key):
        nonlocal count
        result=original(snapshot,key)
        if key==trigger:
            count+=1
            if count==2: c.revoke(scope)
        return result
    monkeypatch.setattr(c,'read',changing)
    with pytest.raises(WorldConditionedProgressiveError,match='WORLD_AUTHORITY_CHANGED_DURING_PREFIX_READ'):
        consume_world_conditioned_prefixes(snapshot=snap,catalog=c,prefixes=p)
    assert count==2 and scope in c.revoked


def test_live_step_mutation_refuses(monkeypatch):
    c,snap,p=fixture(); original=c.read
    def changing(snapshot,key):
        result=original(snapshot,key)
        if key=='civil_sanction':p[0].step['cells'][0]['raw_numerator_support']=99
        return result
    monkeypatch.setattr(c,'read',changing)
    with pytest.raises(WorldConditionedProgressiveError,match='WORLD_PREFIX_INPUT_CHANGED_DURING_READ'):
        consume_world_conditioned_prefixes(snapshot=snap,catalog=c,prefixes=p)


def test_return_does_not_alias_input():
    c,snap,p=fixture()
    out=consume_world_conditioned_prefixes(snapshot=snap,catalog=c,prefixes=p)
    before=deepcopy(out[0].material())
    p[0].step['cells'][0]['raw_numerator_support']=99
    assert out[0].material()==before
    assert out[0].native_receipt_hash==semantic_hash(out[0].native_material)
