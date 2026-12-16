import csv
import hashlib
from native_priority_readers import NativePack, FILES
import pytest


def pack_csv(tmp_path, files):
    rows=[]
    for source, text in files.items():
        rel=FILES[source]; path=tmp_path/rel
        path.parent.mkdir(parents=True,exist_ok=True)
        raw=text.encode('utf-8');path.write_bytes(raw)
        rows.append(dict(relative_path=rel,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
    with (tmp_path/'PACK_MANIFEST.tsv').open('w',newline='',encoding='utf-8') as out:
        writer=csv.DictWriter(out,fieldnames=('relative_path','sha256','bytes'),delimiter='\t')
        writer.writeheader();writer.writerows(rows)
    return NativePack(tmp_path)


def test_nullable_integer_identifier_is_not_rounded_or_matched_to_neighbor(tmp_path):
    n=9007199254740993
    pack=pack_csv(tmp_path,{'EPR':f'gwid,gwgroupid,from,to,size\n1,{n},2000,2005,0.25\n1,,2000,2005,0.50\n'})
    rows=pack.select('EPR',{'gwid':1},year=2002)['rows']
    assert rows[0]['values']['gwgroupid']==n
    assert type(rows[0]['values']['gwgroupid']) is int
    assert rows[1]['values']['gwgroupid'] is None
    assert pack.select('EPR',{'gwgroupid':n-1})['status']=='NO_MATCH'
    assert len(pack.select('EPR',{'gwgroupid':n})['rows'])==1


def test_lexical_codes_are_not_merged_by_implicit_numeric_or_na_inference(tmp_path):
    pack=pack_csv(tmp_path,{'TEK':'gwid,gwgroupid,tekid\n1,10,5\n1,10,005\n1,10,NA\n1,10,\n'})
    rows=pack.select('TEK',{'gwid':1})['rows']
    assert [r['values']['tekid'] for r in rows]==[5,'005','NA',None]
    for key in (5,'005','NA'):
        assert len(pack.select('TEK',{'tekid':key})['rows'])==1


def test_duplicate_original_csv_header_not_hidden_by_pandas_mangling(tmp_path):
    pack=pack_csv(tmp_path,{'EPR':'gwid,gwgroupid,gwgroupid\n1,10,20\n'})
    with pytest.raises(ValueError,match='ambiguous native CSV header'):
        pack.select('EPR',{'gwid':1})
