"""Actual alternate generated retained delivery with identical observation bytes."""
from dataclasses import replace
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup,Resolver
from mastra.test_cycle import study
from mastra.families import Held
from rawlsing_next.tests.test_pre553_empirical_query import _ref
from rawlsing_next.pre553_empirical_objects import semantic_hash
from rawlsing_next.pre553_saved_durable_delivery import execute_publish_country,open_country_product


def second_delivery(e,first):
    # Same native question, empirical preimage and exact release; a separate
    # generated-only workload decision produces a distinct retained root.
    w=replace(first._workload,decision_ref=_ref('TEST_ONLY_DECISION','B42-second'))
    record=replace(first._record,decision_ref=w.decision_ref,
        source_permission_ref=_ref('TEST_ONLY_SOURCE_PERMISSION','B42-second'),
        scientific_permission_refs=(_ref('TEST_ONLY_SCIENCE_PERMISSION','B42-second'),),
        envelope_sha256=semantic_hash(w.envelope()))
    resolver=Resolver(record)
    p=execute_publish_country(w,resolver,host=record.host,purpose=record.purpose,
        country_path=e['path'],country_receipt=e['receipt'],root_dir=e['products'])
    return open_country_product(p.receipt.root_path,expected_root=p.receipt.root_identity,
        expected_release_ref=p.release_identity.release_ref,country_receipt=e['receipt'],
        workload=w,resolver=resolver,host=record.host,purpose=record.purpose)


def test_identical_observation_does_not_silently_replace_pinned_retained_owner(tmp_path,monkeypatch):
    e=acquire(tmp_path,'ALIGNED');s=study(e)
    s.learn('XWYZ');s.learn('XWPQ')
    first,q,_=issue_followup(e);second=second_delivery(e,first)
    assert first._question_root()!=second._question_root()
    s.acquired.append(first)
    finding=s.investigate(s.propose()[0]);axes=finding.question.axes
    pin=s.panels[axes].product_root
    assert pin==first._question_root()
    e['path'].unlink()
    s.acquired[:]=[second,first]
    raw=s.project(axes)
    assert raw['selected_product_root']==second._question_root()
    assert raw['answer'].ref==finding.receipt.ref
    # Explicit pinned original remains present; router's cheaper/equal
    # observation choice must not alter the learned finding's owner.
    assert s._read(axes)['selected_product_root']==pin
    assert s.panels[axes].product_root==pin
    # The actual scientific finding diagnostics must also stay on that owner,
    # even when the general router initially selects the other delivery.
    calls=[]
    original=first.joint_workspace
    def record(ref):
        calls.append(ref);return original(ref)
    def wrong(ref):raise AssertionError('diagnostics switched retained owner')
    monkeypatch.setattr(first,'joint_workspace',record)
    monkeypatch.setattr(second,'joint_workspace',wrong)
    reread=s.investigate(finding.question)
    assert reread.receipt.ref==finding.receipt.ref and calls==[q.ref]
    from mastra import recipient
    assert recipient._resolve(s,finding)[0] is first
    s.acquired[:]=[second]
    first._resolver.record=replace(first._resolver.record,currentness='REVOKED')
    assert s.project(axes)['answer'].ref==finding.receipt.ref
    with pytest.raises(Held):s.evidence()
    with pytest.raises(Held):recipient._resolve(s,finding)
    assert s.panels[axes].product_root==pin and s.calls==0
