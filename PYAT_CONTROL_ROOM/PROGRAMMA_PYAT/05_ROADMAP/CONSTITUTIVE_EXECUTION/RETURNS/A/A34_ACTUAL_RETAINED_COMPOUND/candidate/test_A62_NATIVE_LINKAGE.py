"""Generated retrospective linkage; no source-specific equivalence or world grant."""
import pytest
from test_C66_NATIVE_IDENTITY import pack_csv


@pytest.mark.parametrize('value', [True, 1.0])
def test_caller_cannot_alias_an_integer_linkage_with_bool_or_float(tmp_path, value):
    pack = pack_csv(tmp_path, {'TEK': 'gwid,gwgroupid,tekid\n1,10,5\n'})
    with pytest.raises(ValueError, match='exact CSV linkage key'):
        pack.select('TEK', {'gwid': value})
    assert pack.select('TEK', {'gwid': 1})['status'] == 'ROWS'
    assert pack.select('TEK', {'gwid': '1'})['status'] == 'NO_MATCH'


def test_ragged_csv_cannot_assign_unpublished_row_index_or_shift_keys(tmp_path):
    pack = pack_csv(tmp_path, {'EPR': 'gwid,gwgroupid,from,to\n0,1,10,2000,2005\n'})
    with pytest.raises(ValueError, match='native CSV row width'):
        pack.select('EPR', {'gwid': 1}, year=2002)


def test_nul_cannot_truncate_linkage_to_an_existing_id(tmp_path):
    pack = pack_csv(tmp_path, {'TEK': 'gwid,gwgroupid,tekid\n1,10,5\x00x\n'})
    with pytest.raises(ValueError, match='native CSV NUL'):
        pack.select('TEK', {'tekid': 5})


def test_quoted_multiline_fields_and_blank_lines_preserve_row_identity(tmp_path):
    pack = pack_csv(tmp_path, {'TEK': 'gwid,gwgroupid,tekid,note\n1,10,"005","one\ntwo"\n\n1,10,5,plain\n'})
    rows = pack.select('TEK', {'gwid': 1})['rows']
    assert [r['data_row_index'] for r in rows] == [0, 1]
    assert [r['values']['tekid'] for r in rows] == ['005', 5]
    assert rows[0]['values']['note'] == 'one\ntwo'
