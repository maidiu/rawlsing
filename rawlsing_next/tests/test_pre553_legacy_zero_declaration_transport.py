import copy
import json
import pytest
from rawlsing_next.pre553_source_mapping_metadata import (
    _legacy_zero_declaration_answer_transport as transport,
    SourceMappingMetadataError,
)


def fixture():
    labels = {'1.0': 'yes', '2.0': 'no', '98.0': 'do not know', '99.0': 'unknown role'}
    missing = {'kind': 'none', 'record_count': 0, 'numeric_declarations': [], 'raw_hex': []}
    row = {'native_missing_declarations_json': json.dumps(missing)}
    roles = ['substantive_answer', 'substantive_answer', 'epistemic_nonresponse', 'unrecognized_role']
    answer = {'native_missing_declarations': missing, 'literal_native': labels,
              'effective_answer_states': {k: {'native_literal': v, 'state_role': role}
                                          for (k, v), role in zip(labels.items(), roles)}}
    return row, answer, labels


def test_exact_zero_transport_is_ephemeral_and_preserves_partitions():
    row, answer, labels = fixture()
    originals = copy.deepcopy((row, answer, labels))
    r, a = transport(row, answer, labels, 'q1')
    assert (row, answer, labels) == originals
    assert json.loads(r['native_missing_declarations_json']) == {'kind': 'none', 'raw_type': 0, 'values': []}
    assert set(a['effective_alternatives']) == {'1.0', '2.0'}
    assert set(a['special_states']) == {'98.0'}
    assert a['special_states']['98.0']['native_declared_missing'] is False
    assert set(a['unresolved_alternatives']) == {'99.0'}
    assert a['effective_answer_states'] == answer['effective_answer_states']


@pytest.mark.parametrize('mutation', ['count', 'boolean_count', 'raw', 'nonzero', 'mismatch', 'literal', 'omission', 'mixed'])
def test_legacy_transport_refuses_unproved_inputs(mutation):
    row, answer, labels = fixture()
    d = json.loads(row['native_missing_declarations_json'])
    if mutation == 'count': d['record_count'] = 1
    elif mutation == 'boolean_count': d['record_count'] = False
    elif mutation == 'raw': d['raw_hex'] = ['aa']
    elif mutation == 'nonzero': d['numeric_declarations'] = [-9.0]
    elif mutation == 'mismatch': answer['native_missing_declarations'] = {'kind': 'none'}
    elif mutation == 'literal': answer['effective_answer_states']['1.0']['native_literal'] = 'different'
    elif mutation == 'omission': del answer['effective_answer_states']['1.0']
    elif mutation == 'mixed': answer['effective_alternatives'] = {}
    row['native_missing_declarations_json'] = json.dumps(d)
    if mutation in ('count', 'boolean_count', 'raw', 'nonzero'):
        answer['native_missing_declarations'] = d
    with pytest.raises(SourceMappingMetadataError):
        transport(row, answer, labels, 'q1')


def test_uniform_and_other_legacy_wires_are_not_rewritten():
    row, answer, labels = fixture()
    row['uniform_contract'] = 'GOLDDUST_ALIGNED_MINE_FIELD@1-candidate'
    assert transport(row, answer, labels, 'q1') == (row, answer)
    row.pop('uniform_contract'); answer.pop('effective_answer_states')
    assert transport(row, answer, labels, 'q1') == (row, answer)
