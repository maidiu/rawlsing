from dataclasses import replace
import json
import pytest
import B151_HISTORICAL_CONTINUATION as m
from B149_HISTORICAL_SCIENCE import ScienceHold
from B152_HISTORICAL_WIRE import export_chain,restore
from test_B151_HISTORICAL_CONTINUATION import controlled,Answer


def history(monkeypatch):
    q,ad,p,s,o,calls,propose,revision=controlled(monkeypatch)
    a=m.start(q,propose,admitted=ad)
    r,extra=revision(a,(Answer(q.inquiry.offers[0],(1,)),),'contracted',[x for x in s.rows if x[0][0]==1]);ad=(*ad,*extra)
    b=m.advance(a,r,admitted=ad);c=m.revise_conjectures(b,propose,admitted=ad)
    return q,ad,(r,),(a,b,c),calls,o


def test_cold_wire_reconstructs_live_science_without_callback(monkeypatch):
    q,ad,revs,h,calls,o=history(monkeypatch);raw=export_chain(h,admitted=ad)
    v=restore(raw,q,revs,admitted=ad)
    assert v==h and len(calls)==2 and export_chain(v,admitted=ad)==raw
    assert 'rows' not in json.loads(raw)['records'][0]


def test_wire_cannot_mint_owner_or_revive_revoked_revision(monkeypatch):
    q,ad,revs,h,calls,o=history(monkeypatch);raw=export_chain(h,admitted=ad)
    for bad in ((),(*revs,*revs)):
        with pytest.raises(ScienceHold):restore(raw,q,bad,admitted=ad)
    with pytest.raises(ScienceHold):restore(raw,q,revs,admitted=tuple(x for x in ad if x!=revs[0]))
    with pytest.raises(ScienceHold):restore(raw,replace(q,warrant='other'),revs,admitted=ad)


def test_noncanonical_duplicate_or_changed_packet_refused(monkeypatch):
    q,ad,revs,h,calls,o=history(monkeypatch);raw=export_chain(h,admitted=ad)
    for bad in (raw+b' ',b'{"version":"x",'+raw[1:],raw.replace(b'CEI-HISTORICAL-SCIENCE-1',b'CEI-HISTORICAL-SCIENCE-0')):
        with pytest.raises(ScienceHold):restore(bad,q,revs,admitted=ad)
    body=json.loads(raw);body['records'][0]['answer']='{}'
    with pytest.raises(ScienceHold):restore(m._json(body).encode(),q,revs,admitted=ad)
    body=json.loads(raw);body['records'][1]['parent']=None
    with pytest.raises(ScienceHold):restore(m._json(body).encode(),q,revs,admitted=ad)


def test_cold_support_is_live_not_saved_authority(monkeypatch):
    q,ad,revs,h,calls,o=history(monkeypatch);raw=export_chain(h,admitted=ad)
    o['support']=replace(o['support'],rows=o['support'].rows[:-1])
    with pytest.raises(ScienceHold,match='live support'):restore(raw,q,revs,admitted=ad)


def test_wire_cap_and_receipt_grade_conservation(monkeypatch):
    q,ad,revs,h,calls,o=history(monkeypatch);raw=export_chain(h,admitted=ad)
    with pytest.raises(ScienceHold):restore(raw,q,revs,admitted=ad,byte_cap=10)
    with pytest.raises(ScienceHold):export_chain(h,admitted=ad,byte_cap=10)
    body=json.loads(raw);r=json.loads(body['records'][0]['receipt']);r['world_write']=True
    body['records'][0]['receipt']=m._json(r)
    with pytest.raises(ScienceHold):restore(m._json(body).encode(),q,revs,admitted=ad)
