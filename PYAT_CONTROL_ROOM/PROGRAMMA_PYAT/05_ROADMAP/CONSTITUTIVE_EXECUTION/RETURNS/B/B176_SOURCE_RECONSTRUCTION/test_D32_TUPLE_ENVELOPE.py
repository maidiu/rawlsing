"""Actual generated country workload/retained reader, no new source rights."""
from dataclasses import replace
from pathlib import Path
from statistics import median
from time import perf_counter
from tempfile import TemporaryDirectory
import json
import pytest
from B08_ECONOMY_FIXTURE import acquire, Resolver
from rawlsing_next import pre553_issued_workload as w
from rawlsing_next.pre553_empirical_objects import semantic_hash
from rawlsing_next.pre553_source_backed_c11_facade import _PackedRoutingFacts

@pytest.fixture(scope='module')
def actual(tmp_path_factory):
    return acquire(tmp_path_factory.mktemp('d32'),'ALIGNED')

def scope(e,workload=None,resolver=None):
    return w._CountryAdmissionScope(workload or e['workload'],resolver or e['resolver'],
                 host=e['record'].host,purpose=e['record'].purpose,allow_test_only=True)

def test_exact_owner_and_work_elimination(actual,monkeypatch):
    s=scope(actual);p=s._prepared
    assert type(p.routing) is tuple and len(p.routing)==256
    assert p.digest()==semantic_hash(actual['workload'].envelope())==actual['record'].envelope_sha256
    # External currentness must still be checked every time; only repeated
    # deterministic material serialization and catalog joins may disappear.
    counts={'digest_parts':0,'resolver':0}
    parts=w._routing_envelope_parts; resolve=s.resolver.resolve_current
    def counted_parts(*a,**k):
        counts['digest_parts']+=1;return parts(*a,**k)
    def counted_resolve(*a,**k):
        counts['resolver']+=1;return resolve(*a,**k)
    monkeypatch.setattr(w,'_routing_envelope_parts',counted_parts)
    monkeypatch.setattr(s.resolver,'resolve_current',counted_resolve)
    for _ in range(10):assert s.check()==actual['record']
    assert counts=={'digest_parts':0,'resolver':10}

@pytest.mark.parametrize('target,field,value',[
    ('workload','original_u_root','changed-root'),
    ('workload','descriptor',b'{}'),
    ('projection','instrument_release_id','changed-instrument'),
    ('routing','typed_state','UNKNOWN'),
    ('query','typed_state','UNKNOWN'),
    ('requestref','content_hash','b'*64),
    ('routeauth','authority_content_hash','c'*64),
])
def test_mutated_preimage_refuses(actual,target,field,value):
    s=scope(actual);p=s._prepared;workload=s.workload
    targets={'workload':workload,'projection':workload.projection,'routing':workload.projection.routing[0],
             'query':workload.catalog.queries[0],'requestref':workload.requests[0].query_ref,
             'routeauth':workload.projection.routing[0].authority_snapshot_refs[0]}
    obj=targets[target];old=getattr(obj,field)
    object.__setattr__(obj,field,value)
    try:
        try:
            got=p.digest()
        except (w.WorkloadAdmissionError,ValueError,KeyError):
            # The old streaming digest can itself refuse malformed material.
            got=None
        assert got is None or got!=actual['record'].envelope_sha256
        with pytest.raises((w.WorkloadAdmissionError,ValueError,KeyError)):s.check()
    finally:object.__setattr__(obj,field,old)
    assert s.check()==actual['record']

@pytest.mark.parametrize('field,value',[('currentness','REVOKED'),('purpose','wrong-purpose'),('envelope_sha256','f'*64),('expected_jobs',())])
def test_external_record_change_refuses(actual,field,value):
    s=scope(actual);r=s.resolver;old=r.record
    r.record=replace(old,**{field:value})
    try:
        with pytest.raises(w.WorkloadAdmissionError):s.check()
    finally:r.record=old
    assert s.check()==old

def test_exact_record_in_place_change_refuses(actual):
    s=scope(actual);r=s.resolver;old=r.record.currentness
    object.__setattr__(r.record,'currentness','REVOKED')
    try:
        with pytest.raises(w.WorkloadAdmissionError):s.check()
    finally:object.__setattr__(r.record,'currentness',old)
    assert s.check()==actual['record']

def test_bounded_fallback_and_packed_parity(actual):
    workload=actual['workload'];h=actual['record'].envelope_sha256
    p=w._PreparedRoutingEnvelope.prepare(workload,h,max_bytes=30000)
    assert p is None or p.digest()==h
    if p is not None:assert p.nonrouting_pin is None
    assert w._PreparedRoutingEnvelope.prepare(workload,h,max_bytes=128) is None
    packed=replace(workload,projection=replace(workload.projection,routing=_PackedRoutingFacts(workload.projection.routing)))
    assert semantic_hash(packed.envelope())==h
    s=scope(actual,packed);assert s._prepared.digest()==h and s.check()==actual['record']

def test_detached_cold_recipient(actual):
    # Exercise the same live retained product, not just the digest primitive.
    cold=actual['cold'];q=actual['workload'].requests[0].query_ref
    a=cold.read_s04(q);r=actual['resolver'];old=r.record
    r.record=replace(old,currentness='REVOKED')
    try:
        with pytest.raises(w.WorkloadAdmissionError):cold.read_s04(q)
    finally:r.record=old
    z=cold.read_s04(q)
    assert a.observation_scope.ref==z.observation_scope.ref
    assert a.first_consumer.knowledge.ref==z.first_consumer.knowledge.ref


def measure():
    with TemporaryDirectory() as d:
        e=acquire(Path(d),'ALIGNED');s=scope(e);p=s._prepared;h=e['record'].envelope_sha256
        rows=[]
        for label,fn in [('digest',p.digest),('scope',s.check)]:
            times=[]
            for _ in range(3):
                t=perf_counter()
                for i in range(100):
                    v=fn();assert (v if label=='digest' else v.envelope_sha256)==h
                times.append(perf_counter()-t)
            rows.append(dict(operation=label,seconds=times,median=median(times),calls=100))
        print(json.dumps(dict(hash=h,route_rows=len(p.routing),pin_bytes=p.retained_pin_bytes,
                         nonrouting_pin=p.nonrouting_pin is not None,measurements=rows),indent=2))
if __name__=='__main__':measure()
