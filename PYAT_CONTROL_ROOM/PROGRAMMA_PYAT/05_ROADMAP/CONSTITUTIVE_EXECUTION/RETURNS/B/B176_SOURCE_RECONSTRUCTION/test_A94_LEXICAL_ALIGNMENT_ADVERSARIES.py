"""Adversarial CSV lexical identity and parser-alignment controls."""
import csv
import hashlib
from pathlib import Path
import pandas as pd
import pytest
import native_priority_readers as readers
from native_priority_readers import NativePack, FILES


def pack(tmp_path, text, encoding='utf-8'):
    rel = FILES['TEK']
    path = tmp_path / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = text.encode(encoding)
    path.write_bytes(raw)
    with (tmp_path / 'PACK_MANIFEST.tsv').open('w', newline='', encoding='utf-8') as out:
        writer = csv.DictWriter(out, fieldnames=('relative_path', 'sha256', 'bytes'), delimiter='\t')
        writer.writeheader()
        writer.writerow(dict(relative_path=rel, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw)))
    return NativePack(tmp_path)


def test_multiline_quoted_blank_na_and_huge_integer_conserve_exact_identity(tmp_path):
    huge = 9007199254740993
    text = (
        'gwid,gwgroupid,tekid,note\n'
        f'1,{huge},NA,"line one\n\nline two"\n'
        f'1,{huge},005,""\n'
        f'1,{huge}, 5 ," "'
        '\n'
    )
    pack_ = pack(tmp_path, text)
    rows = pack_.select('TEK', {'gwid': 1})['rows']
    assert len(rows) == 3
    assert [row['data_row_index'] for row in rows] == [0, 1, 2]
    assert [row['values']['tekid'] for row in rows] == ['NA', '005', ' 5 ']
    assert all(row['values']['gwgroupid'] == huge and type(row['values']['gwgroupid']) is int
               for row in rows)
    assert rows[0]['values']['note'] == 'line one\n\nline two'
    assert rows[1]['values']['note'] is None
    assert rows[2]['values']['note'] == ' '
    assert pack_.select('TEK', {'tekid': 'NA'})['rows'][0]['data_row_index'] == 0
    assert pack_.select('TEK', {'tekid': 9007199254740993})['status'] == 'NO_MATCH'


@pytest.mark.parametrize('text,match', [
    ('gwid,gwgroupid,tekid\n1,10\n', 'native CSV row width'),
    ('gwid,gwgroupid,tekid\n1,10,5,extra\n', 'native CSV row width'),
    ('gwid,gwgroupid,tekid\n1,10,5\n1,10\n', 'native CSV row width'),
    ('gwid,gwgroupid,tekid\n1,10,5\n   \n1,10,6\n', 'native CSV row width'),
    ('gwid,gwgroupid,tekid\n1,10,5\x00x\n', 'native CSV NUL'),
    ('gwid,gwgroupid,gwgroupid\n1,10,20\n', 'ambiguous native CSV header'),
])
def test_ragged_shifted_and_ambiguous_records_refused(tmp_path, text, match):
    with pytest.raises(ValueError, match=match):
        pack(tmp_path, text).select('TEK', {'gwid': 1})


def test_bom_and_quoted_crlf_are_conserved_without_row_shift(tmp_path):
    text = '\ufeffgwid,gwgroupid,tekid,note\r\n1,10,5,"a\r\n\r\nb"\r\n1,10,6,"x,y"\r\n'
    pack_ = pack(tmp_path, text)
    rows = pack_.select('TEK', {'gwid': 1})['rows']
    assert len(rows) == 2
    assert [row['values']['tekid'] for row in rows] == [5, 6]
    assert rows[0]['values']['note'] == 'a\r\n\r\nb'
    assert rows[1]['values']['note'] == 'x,y'


@pytest.mark.parametrize("phase", ["both", "lexical", "typed"])
def test_misaligned_parser_rows_are_refused_not_overwritten(tmp_path, monkeypatch, phase):
    pack_ = pack(tmp_path, 'gwid,gwgroupid,tekid,note\n1,10,5,first\n1,10,6,second\n')
    original = pd.read_csv

    def shifted(*args, **kwargs):
        frame = original(*args, **kwargs)
        stage = "lexical" if kwargs.get("na_filter") is False else "typed"
        return frame.iloc[::-1].reset_index(drop=True) if phase in ("both", stage) else frame

    monkeypatch.setattr(readers.pd, 'read_csv', shifted)
    with pytest.raises(ValueError, match='native CSV (record identity|linkage) differs from parser'):
        pack_.select('TEK', {'gwid': 1})


def test_ordinal_name_collision_and_empty_input(tmp_path):
    p = pack(tmp_path, 'gwid,tekid,__pyat_checked_row__\n1,NA,x\n2,005,y\n')
    result = p.select('TEK', {'gwid': 1})['rows'][0]['values']
    assert result['__pyat_checked_row__'] == 'x' and result['tekid'] == 'NA'
    empty = pack(tmp_path / 'empty', 'gwid,tekid\n')
    assert empty.select('TEK', {'gwid': 1})['status'] == 'NO_MATCH'
