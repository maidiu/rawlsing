"""Source-free regression of the existing local decision resolver; no issued grants."""
import dataclasses
from types import SimpleNamespace
import pytest
from tools import pyat_src35_wvs7_local_c11 as w
from rawlsing_next.pre553_r157_projection_adapter import SourceReadRequest

@pytest.mark.parametrize('sid', ['SRC01','SRC35','SRC24'])
@pytest.mark.parametrize('successor', [False,True])
def test_issued_namespace_and_exact_binding(sid, successor):
    req=SourceReadRequest(sid,'1'*64,'SAV','TEST_ONLY_LOCATOR','TEST_ONLY_HOST','TEST_ONLY_PURPOSE','TEST_ONLY_USE',metadata_freeze_refs=(w.ExactRef('TEST_ONLY','urn:fixture:metadata','4'*64),),semantic_use_scope=('TEST_ONLY',))
    policy=dataclasses.replace(w.WVS7_POLICY,source_id=sid,config_successor_path='TEST_ONLY' if successor else None,config_successor_file_sha256='2'*64 if successor else None)
    fake={'issued_at':'TEST_ONLY','retention_export_limits':dict(w.RETENTION_LIMITS)}
    result=w.LocalDecisionResolver._issued(SimpleNamespace(request=req,policy=policy),fake,'3'*64)
    expected={'construction-decision':'3'*64,'source-configuration':policy.config_file_sha256}
    if successor:expected['source-configuration-mapping-successor']='2'*64
    expected={f'urn:rawlsing:local:{sid.lower()}:{k}':v for k,v in expected.items()}
    assert {x.object_id:x.content_hash for x in result.source_permission_refs}==expected
    assert result.decision_ref.object_id==f'urn:rawlsing:local:{sid.lower()}:construction-decision'
    assert all(getattr(result,k)==getattr(req,k) for k in ('source_id','source_sha256','source_format','custody_locator_binding','host','purpose','consumer_use','read_operation','physical_read_extent','metadata_freeze_refs','semantic_use_scope'))
    assert result.retention_export_limits==fake['retention_export_limits']

@pytest.mark.parametrize('sid,policy_id',[('SRC01','SRC35'),('SRC35','SRC01'),('SRC24','SRC35')])
def test_cross_source_refusal(sid,policy_id):
    req=SourceReadRequest(sid,'1'*64,'SAV','TEST_ONLY_LOCATOR','TEST_ONLY_HOST','TEST_ONLY_PURPOSE','TEST_ONLY_USE',metadata_freeze_refs=(w.ExactRef('TEST_ONLY','urn:fixture:metadata','4'*64),),semantic_use_scope=('TEST_ONLY',))
    policy=dataclasses.replace(w.WVS7_POLICY,source_id=policy_id)
    with pytest.raises(Exception,match='LOCAL_SOURCE_REQUEST_POLICY_ID_MISMATCH'):
        w.LocalDecisionResolver._issued(SimpleNamespace(request=req,policy=policy),{'issued_at':'TEST_ONLY','retention_export_limits':dict(w.RETENTION_LIMITS)},'3'*64)
