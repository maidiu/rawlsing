"""Generated physical readers: actual RDS and Parquet cold reconstruction.

No original source, population or world/actor authority. Exercises the existing
native_priority_readers and source-direct Parquet estate owners.
"""
import csv
import hashlib
from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq
import pyreadr
import pytest
from native_priority_readers import NativePack


def write_manifest(root, relative, raw):
    with (root / 'PACK_MANIFEST.tsv').open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=('relative_path', 'sha256', 'bytes'), delimiter='\t')
        writer.writeheader()
        writer.writerow(dict(relative_path=relative,
                             sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw)))


def test_actual_generated_rds_cold_read_through_native_pack(tmp_path):
    rel = '02_ILOSTAT/indicator/fixture.rds'
    path = tmp_path / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    pyreadr.write_rds(str(path), pd.DataFrame({'year': [2000, 2001], 'value': [5, 6]}))
    raw = path.read_bytes()
    assert len(raw) > 0
    write_manifest(tmp_path, rel, raw)
    pack = NativePack(tmp_path)
    first = pack.select('ILO:fixture', {'year': 2000})
    assert first['status'] == 'ROWS' and first['sha256'] == hashlib.sha256(raw).hexdigest()
    assert len(first['rows']) == 1
    assert first['rows'][0]['values']['year'] == 2000
    assert first['rows'][0]['values']['value'] == 5
    assert pack.select('ILO:fixture', {'year': 2000}) == first
    path.write_bytes(b'changed')
    with pytest.raises(ValueError, match='source file differs from manifest'):
        NativePack(tmp_path).select('ILO:fixture', {'year': 2000})


def test_actual_parquet_direct_estate_cold_read_and_live_authority(tmp_path, monkeypatch):
    import rawlsing_next.tests.test_pre553_empirical_query as qfx
    from rawlsing_next._pre553_direct_i02_sourcefree import direct_sections_from_candidate
    from rawlsing_next.pre553_source_direct_parquet_estate import (
        DirectEstateError, VerifiedDirectEstate, write_direct_estate,
    )
    from rawlsing_next.pre553_carrier_execution import (
        CarrierNeutralResearchExecutor, RuntimeObjectCatalog,
    )

    original = qfx.C11SourceReleaseCandidate
    captured = []

    def capture(*args, **kwargs):
        candidate = original(*args, **kwargs)
        captured.append(candidate)
        return candidate

    monkeypatch.setattr(qfx, 'C11SourceReleaseCandidate', capture)
    source = qfx._build_source(
        'a93-parquet',
        [{'id': 'R1', 'responses': {'Y': 1}},
         {'id': 'R2', 'responses': {'Y': 0}}],
        question_namespace='a93', risk_namespace='a93',
    )
    candidate = captured[-1]
    release = source['repo'].resolve_release_exact(source['release_ref'])
    replay = release.replay_manifest
    sections = direct_sections_from_candidate(
        candidate,
        replay_protocol_authority_ref=replay.replay_protocol_authority_ref,
        replay_protocol_version=replay.replay_protocol_version,
        deterministic_tie_order_rules_ref=replay.deterministic_tie_order_rules_ref,
    )
    root = tmp_path / 'estate-root'
    root.mkdir(mode=0o700)
    root.chmod(0o700)
    receipt = write_direct_estate(sections, source['universe'].ref, root, chunk_rows=1)
    estate_dir = Path(receipt.path)
    assert estate_dir.is_dir()
    assert all((estate_dir / (name + '.parquet')).is_file()
               for name in ('EmpiricalUniverse', 'RespondentEvent', 'event_locator'))
    assert pq.ParquetFile(estate_dir / 'RespondentEvent.parquet').metadata.num_rows == 2
    assert receipt.family_counts['RespondentEvent'] == 2
    assert receipt.family_counts['EmpiricalUniverse'] == 1

    state = {'authorized': True}
    estate = VerifiedDirectEstate(
        root, exact_path=receipt.path,
        independently_held_manifest_sha256=receipt.manifest_sha256,
        independently_held_i02=receipt.i02,
        current_authorizer=lambda i02: state['authorized'],
    )
    for family, count in receipt.family_counts.items():
        objects = list(estate.iter_family(family, batch_size=1))
        assert len(objects) == count

    query_authority = qfx._query_authority('a93-parquet-query')
    predicate = qfx._branch_predicate(source, query_authority, tag='a93')
    query = qfx._query(source, query_authority, predicate, ('Y',), tag='a93')
    direct = qfx._run(source, query_authority, predicate, query)
    catalog = RuntimeObjectCatalog(
        (*source['authorities'], query_authority), (predicate,), (query,), (),
    )
    executor = CarrierNeutralResearchExecutor(
        repository=estate,
        release_refs=(estate.reconstructed_v1_release_ref,),
        runtime_catalog=catalog,
    )
    cold = executor.execute_i03(query_ref=query.ref, predicate_ref=predicate.ref)
    assert tuple(fact.ref for fact in cold.facts) == tuple(fact.ref for fact in direct.facts)
    assert cold.facts[0].semantic_projection() == direct.facts[0].semantic_projection()
    assert cold.facts[0].raw_denominator_support == 2

    state['authorized'] = False
    with pytest.raises(DirectEstateError, match='current source/operation authority refused'):
        list(estate.iter_family('RespondentEvent'))
    with pytest.raises(DirectEstateError, match='current source/operation authority refused'):
        VerifiedDirectEstate(
            root, exact_path=receipt.path,
            independently_held_manifest_sha256=receipt.manifest_sha256,
            independently_held_i02=receipt.i02,
            current_authorizer=lambda i02: False,
        )
