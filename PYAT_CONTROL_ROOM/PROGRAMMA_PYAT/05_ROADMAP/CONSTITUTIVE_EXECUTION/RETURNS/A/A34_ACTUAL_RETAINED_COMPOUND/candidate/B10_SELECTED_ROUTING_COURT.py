"""B04+B08 selected question routing: actual generated SQLite -> S2F, then cold.
Reuse exact B08_ECONOMY_FIXTURE.py; no original source or issuer authority.
"""
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from rawlsing_next.pre553_saved_durable_delivery import (
    SelectedCountryQuestionSource,read_country_s04_questions_selected,
    read_country_s04_selected,open_country_product)
from rawlsing_next.pre553_s04_general_joint_algebra import S04Projection
from rawlsing_next.pre553_empirical_objects import exact_ref
from rawlsing_next import pre553_durable_empirical_closure as closure
from rawlsing_next import pre553_saved_durable_delivery as delivery


def source(e,c=None):
    c=e['cold'] if c is None else c
    return SelectedCountryQuestionSource(c._closure.root_path,c._closure.root_identity,
        c._closure.release_identities[0].release_ref,e['receipt'],c._workload,c._resolver,c._host,c._purpose)


def opts(s):
    return dict(expected_root=s.expected_root,expected_release_ref=s.expected_release_ref,
                country_receipt=s.country_receipt,workload=s.workload,resolver=s.resolver,host=s.host,purpose=s.purpose)


def basis(e,name='entitlement'):return e['menu'][name]['question'].query_ref


def route(s,q,d,**kw):return read_country_s04_questions_selected(s,basis_query_ref=q,requests=d,**kw)


def assert_same(full,selected):
    assert len(full)==len(selected.results)
    for a,b in zip(full,selected.results):
        for k in a:
            if k in ('answer','cohort_comparison'):
                assert (None if a[k] is None else a[k].ref)==(None if b[k] is None else b[k].ref)
            else:assert a[k]==b[k],k


@pytest.fixture
def estate(tmp_path):return acquire(tmp_path)


def test_selected_full_and_b04_exact_parity_with_economy(estate):
    e=estate;c=e['cold'];s=source(e);q=basis(e);r=e['refs'];e['path'].unlink()
    d=[((r['Y'],),{r['X']:'0'}),((r['X'],),{r['Y']:'1'}),((r['P'],),{r['W']:'1'}),((r['A'],),{r['X']:'0'}),((r['Y'],r['P']),{})]
    # Record actual CAS path reads on full open; no archive cached before selected call.
    with patch.object(closure,'_load_blob',wraps=closure._load_blob) as blobs:
        full=open_country_product(s.closure_path,**opts(s));full_result=full.project_retained_questions(q,d)
        full_unique=len({str(x.args[0]) for x in blobs.call_args_list})
    with patch.object(closure,'_load_blob',wraps=closure._load_blob) as blobs:
        selected=route(s,q,d);selected_unique=len({str(x.args[0]) for x in blobs.call_args_list})
    assert_same(full_result,selected)
    assert [a['route'] for a in selected.results]==['EXACT_RETAINED_PROJECTION']*3+['COVERING_JOINT_NOT_COMPATIBLE__FURTHER_AUTHORIZED_EVIDENCE_REQUIRED','NO_SINGLE_RETAINED_JOINT__FURTHER_AUTHORIZED_EVIDENCE_REQUIRED']
    assert len(selected.selected_sources[0]['selected_unit_hashes'])==2
    assert selected_unique==selected.selected_sources[0]['blobs_read']<full_unique
    repeat=route(s,q,[d[0]]*100)
    once=route(s,q,[d[0]])
    assert repeat.selected_sources==once.selected_sources
    assert all(a['answer'] is repeat.results[0]['answer'] for a in repeat.results)
    assert len(once.selected_sources[0]['selected_unit_hashes'])==1
    assert all(a['new_i03_executions']==0 for a in repeat.results)
    direct=read_country_s04_selected(s.closure_path,**opts(s),requests=((q,None),),projections=((q,S04Projection((2,),{0:'0'})),))
    assert direct.projection_answers[0].ref==once.results[0]['answer'].ref
    assert once.selected_sources[0]['blobs_read']==direct.blobs_read
    print(f'full archive unique CAS reads {full_unique}; selected 2 units {selected_unique}; one/100 repeated {once.selected_sources[0]["blobs_read"]}; zero new I03')


def test_unrelated_corruption_not_a_global_gate(estate):
    e=estate;s=source(e);r=e['refs'];q=basis(e);p=basis(e,'property');e['path'].unlink()
    a=closure._SelectedI03Archive(s.closure_path,expected_root=s.expected_root)
    ref=exact_ref(a.direct[p.key]['fact_refs'][0]);path=a.blob_dir/(a.objects[ref.key]['document_hash']+closure.BLOB_SUFFIX)
    saved=path.read_bytes();path.write_bytes(b'corrupt unvisited property fact')
    try:
        demand=[((r['Y'],),{r['X']:'0'})]
        assert route(s,q,demand).results[0]['answer'] is not None
        with pytest.raises(ValueError):route(s,q,[((r['P'],),{r['X']:'0'})])
        with pytest.raises(ValueError):open_country_product(s.closure_path,**opts(s))
    finally:path.write_bytes(saved)


def test_separate_fresh_archive_reused_without_source(estate):
    e=estate;r=e['refs'];s=source(e);q=basis(e);d=[((r['Y'],r['P']),{r['X']:'0',r['W']:'0'})]
    assert route(s,q,d).results[0]['answer'] is None
    fresh,fq,_=issue_followup(e);new=source(e,fresh);e['path'].unlink()
    got=route(s,q,d,additional_sources=(new,));full=e['cold'].project_retained_questions(q,d,additional_products=(fresh,));assert_same(full,got)
    assert got.results[0]['selected_query_ref']==fq.ref and got.results[0]['selected_product_root']==new.expected_root
    assert len(got.selected_sources)==2 and all(len(x['selected_unit_hashes'])==1 for x in got.selected_sources)
    assert got.results[0]['new_i03_executions']==0
    with pytest.raises(ValueError):route(s,q,d,additional_sources=(s,))
    with pytest.raises(ValueError):route(s,q,d,additional_sources=(replace(new,host='foreign'),))
    print('fresh independently fixture-issued joint becomes reusable across two separately guarded retained roots')


def test_wrong_pins_and_revocation_no_cached_result(estate):
    e=estate;s=source(e);r=e['refs'];q=basis(e);e['path'].unlink();d=[((r['Y'],),{r['X']:'0'}),((r['P'],),{r['W']:'1'})]
    for bad in (replace(s,expected_root='0'*64),replace(s,host='foreign'),replace(s,expected_release_ref=e['refs']['Y'])):
        with pytest.raises(ValueError):route(bad,q,d)
    original=delivery._read_s04
    def revoke(*a,**kw):
        result=original(*a,**kw);e['resolver'].record=replace(e['record'],currentness='REVOKED');return result
    with patch.object(delivery,'_read_s04',side_effect=revoke) as calls:
        with pytest.raises(ValueError):route(s,q,d)
        assert calls.call_count==1
    with pytest.raises(ValueError):route(s,q,d)
    e['resolver'].record=e['record'];assert route(s,q,d).results[0]['answer'] is not None


def test_held_missing_and_exact_typed_demand(tmp_path):
    e=acquire(tmp_path,'MISSING');s=source(e);r=e['refs'];q=basis(e);e['path'].unlink()
    d=[((r['P'],),{r['X']:'0'})];g=route(s,q,d)
    assert_same(e['cold'].project_retained_questions(q,d),g)
    assert g.results[0]['answer'] is None
    assert g.results[0]['rejected_covering_queries'][0][2]=='UNRESOLVED_OR_HELD_COHORT__NO_MEMBERSHIP_COMPARISON'
    assert route(s,basis(e,'property'),[((r['Y'],),{})]).results[0]['route']=='BASIS_HELD__NO_POSITIVE_COMPOSITION'
    for bad in ([((r['Y'],),{r['Y']:'0'})],[((r['Y'],r['Y']),{})],[((r['Y'],),{r['X']:'invalid'})]):
        with pytest.raises(ValueError):route(s,q,bad)
