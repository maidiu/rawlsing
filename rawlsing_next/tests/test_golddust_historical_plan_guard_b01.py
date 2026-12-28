import copy
import hashlib
import json
import pytest
from rawlsing_next import pre553_source_mapping_metadata as m
from rawlsing_next.tests.test_golddust_typed_conformance_b2 import typed
from rawlsing_next.tests.test_pre553_source_mapping_metadata import SOURCE_SHA, _row


def _fixture():
    doc, row_q = typed('DTA', 'numeric', [], {'1': 'Yes'}, [1.0, None])
    doc = copy.deepcopy(doc)
    doc['slot_owner_sets'] = []
    country_row = _row(var_name='country', labels={})
    country_row.update(question_text='Synthetic country', note='Synthetic country note')
    row_q.update(question_text='Synthetic q101', note='Synthetic q101 note')
    for p in doc['physical_slots']:
        if p['name'] == 'q101':
            p['codebook_mapping']['row_hash'] = m.canonical_sha256(row_q)
        if p['name'] == 'country':
            p['codebook_mapping']['row_hash'] = m.canonical_sha256(country_row)
    q0 = copy.deepcopy(doc['questions'][0])
    qc = copy.deepcopy(q0)
    qc['question_id'] = 'country'
    qc['native_question_ref'] = {
        'kind': 'QUESTION_NATIVE',
        'object_id': 'urn:rawlsing:s1b:question:country',
        'content_hash': m.canonical_sha256('country'),
    }
    it0 = copy.deepcopy(doc['items'][0])
    itc = copy.deepcopy(it0)
    itc['implementation_id'] = 'question_impl.s1b.country'
    itc['source_variable_code'] = 'country'
    itc['question_text'] = 'Synthetic country'
    doc['items'].append(itc)
    doc['questions'].append(qc)
    edition = 'e' * 64
    codebook = 'c' * 64
    receipt_sha = 'r' * 64
    review_sha = 'v' * 64
    survey = 'SYNTHETIC_HIST'
    grade = 'INHERITED_SCOPED_REVIEW_REFERENCE_NOT_REBOUND'
    successor = {
        'codebook_sha256': codebook,
        'receipt_sha256': receipt_sha,
        'review_sha256': review_sha,
        'selection': 'NOT_SELECTED_BY_THIS_READER',
        'scope': 'TEST',
    }
    rows = {'q101': row_q, 'country': country_row}
    doc['evidence']['pinned_inputs'] = [
        {'kind': 'GOLDENMOP_S1_R3_CODEBOOK', 'sha256': codebook},
        {'kind': 'GOLDENMOP_S1_R3_RECEIPT', 'sha256': receipt_sha},
        {'kind': 'GOLDENMOP_S1_FIELD_WVS_SCIENTIFIC_RECEIVING', 'sha256': review_sha},
    ]
    for q in doc['questions']:
        f = q['question_id']
        q['item_evidence'] = {
            'configuration_role': 'RESPONDENT_EVENT' if f == 'q101' else 'EMPIRICAL_COORDINATE',
            'exact_identity_sha256': m.canonical_sha256('q:' + f),
            'implementation_id': 'question_impl.s1b.' + f,
            'question_text': rows[f]['question_text'],
            'relation_join_status': 'EXACT',
            'source_variable_code': f,
            'source_native_documentary': {
                'source_sha256': SOURCE_SHA,
                'var_name': f,
                'codebook_sha256': codebook,
                'section1_receipt_sha256': receipt_sha,
                'codebook_row_sha256': m.canonical_sha256(rows[f]),
                'effective_question_text': rows[f]['question_text'],
                'documentary_note': rows[f]['note'],
                'empirical_roles': ['RESPONDENT_EVENT'] if f == 'q101' else ['EMPIRICAL_COORDINATE'],
                'inherited_OD_references': {},
            },
        }
    for it in doc['items']:
        it['question_text'] = rows[it['source_variable_code']]['question_text']
    for r in doc['routing']:
        r['typed_state'] = 'ROUTING_UNKNOWN'
    pool = {}
    accepted = {'O': [], 'D': []}

    def obj(stage, key, body, bindings):
        h = m.canonical_sha256(body)
        rid = survey + ':' + stage + ':' + key + ':' + h
        pool[rid] = {
            'id': rid,
            'stage': stage,
            'key': key,
            'survey': survey,
            'source_version_sha': edition,
            'grade': grade,
            'native_workload': None,
            'kind': 'ODCRISJ_' + stage,
            'body': body,
            'object_sha256': h,
            'bindings': bindings,
        }
        accepted[stage].append(rid)
        return rid

    headers = {
        s: obj(s, s + '_LEDGER:header', {'kind': 'header', 'stage': s}, {})
        for s in ('O', 'D')
    }
    fields = {}
    for f, row in rows.items():
        hrow = m.canonical_sha256(row)
        binds = {f: {'row_sha256': hrow, 'var_id': survey + '@' + edition + ':' + f}}
        ob_body = {'field_id': f, 'rule': 'rule_' + f, 'answer_semantic_contract': {'field': f, 'question': 'q'}}
        oid = obj('O', 'O_LEDGER:records:' + f, ob_body, binds)
        osha = m.canonical_sha256(ob_body)
        orule_body = {'rule': 'O', 'field': f}
        orule = obj('O', 'O_LEDGER:rules:rule_' + f, orule_body, binds)
        orule_sha = m.canonical_sha256(orule_body)
        drule_body = {'rule': 'D', 'field': f, 'group_refs': []}
        drule = obj('D', 'D_LEDGER:rules:rule_' + f, drule_body, binds)
        d_body = {
            'field': f,
            'native_labels_sha256': m.canonical_sha256(json.loads(row['native_value_labels_json'])),
            'native_missing_declaration': json.loads(row['native_missing_declarations_json']),
            'state_roles': {},
            'group_refs': [],
            'O_rule_id': 'rule_' + f,
            'D_rule': 'rule_' + f,
            'O_rule_sha256': orule_sha,
            'O_record_sha256': osha,
            'O_contract_sha256': m.canonical_sha256(ob_body['answer_semantic_contract']),
        }
        did = obj('D', 'D_LEDGER:records:' + f, d_body, binds)
        field_records = {'O': oid, 'D': did}
        object_ids = [oid, did, orule, drule, headers['O'], headers['D']]

        def refobj(rid):
            ob = pool[rid]
            return {
                'id': rid,
                'object_sha256': ob['object_sha256'],
                'source_version_sha': edition,
                'grade': grade,
            }

        refs = {
            'original_OD_source_row_sha256': hrow,
            'O': refobj(oid),
            'D': refobj(did),
            'O_rule': refobj(orule),
            'D_rule': refobj(drule),
            'groups': [],
        }
        for q in doc['questions']:
            if q['item_evidence']['source_variable_code'] == f:
                q['item_evidence']['source_native_documentary']['inherited_OD_references'] = refs
        fields[f] = {
            'row': row,
            'field_records': field_records,
            'object_ids': object_ids,
            'domain_disposition': 'TEST_ONLY',
            'disposition': 'SOURCE_STATIC_RECEIVED_INHERITANCE',
            'documentary_successor_row': row,
            'documentary_qualification': None,
        }
    body = {
        'phase': 'OD',
        'status': 'ACCEPT_SCOPED_SOURCE_STATIC',
        'accepted_objects': accepted,
        'review_artifact_sha256': 'a' * 64,
        'native_workload': None,
    }
    receipt = {
        'id': 'FIXTURE:receipt',
        'source_sha': 'b' * 64,
        'source_version_sha': edition,
        'survey': survey,
        'stage': 'RECEIPT',
        'grade': grade,
        'native_workload': None,
        'body': body,
        'object_sha256': m.canonical_sha256(body),
    }
    extraction = {
        'survey': survey,
        'operation': 'source-local preparation',
        'native_authority': 'NOT_GRANTED',
        'scientific_edition': edition,
        'receipt': receipt,
        'fields': fields,
        'objects': pool,
        'documentary_successor': successor,
    }
    raw = json.dumps(extraction, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()
    result = m.compile_received_od(
        doc,
        raw,
        expected_parent_canonical_sha256=m.canonical_sha256(doc),
        expected_source_sha256=SOURCE_SHA,
        expected_inheritance_sha256=hashlib.sha256(raw).hexdigest(),
        expected_receipt_id=receipt['id'],
        expected_receipt_artifact_sha256=receipt['source_sha'],
        expected_documentary_codebook_sha256=successor['codebook_sha256'],
    )
    return doc, extraction, result['document']


def _guard(parent, extraction, candidate, **kwargs):
    return m.verify_effective_od_local_binding(
        candidate,
        extraction,
        expected_extraction_sha256=m.canonical_sha256(extraction),
        expected_config_sha256=m.canonical_sha256(candidate),
        expected_source_sha256=SOURCE_SHA,
        parent_document=parent,
        expected_parent_sha256=m.canonical_sha256(parent),
        **kwargs,
    )


def test_historical_plan_positive_and_coherent_mutants_refused():
    parent, extraction, candidate = _fixture()
    m.verify_received_od_projection(candidate)
    assert _guard(parent, extraction, candidate)['fields'] == 2
    keys = ['receipt_id', 'receipt_artifact_sha256', 'scientific_edition', 'source_sha256',
            'input_sha256', 'object_hashes', 'fields', 'groups', 'incidence', 'documentary']
    for key in keys:
        mutated = copy.deepcopy(candidate)
        plan = mutated['evidence']['received_od']
        old = plan[key]
        plan[key] = ('0' * 64 if isinstance(old, str) else {'MUTANT': True} if isinstance(old, dict)
                     else [] if isinstance(old, list) else None)
        assert plan[key] != old
        with pytest.raises(m.SourceMappingMetadataError):
            _guard(parent, extraction, mutated)
        for pin in mutated['evidence']['pinned_inputs']:
            if pin.get('kind') == 'RECEIVED_OD_COMPILED_PLAN':
                pin['sha256'] = m.canonical_sha256(plan)
            if key == 'input_sha256' and pin.get('kind') == 'RECEIVED_OD_EFFECTIVE_READER':
                pin['sha256'] = plan['input_sha256']
        with pytest.raises(m.SourceMappingMetadataError, match='HISTORICAL_'):
            _guard(parent, extraction, mutated)


def test_historical_expected_input_pin():
    parent, extraction, candidate = _fixture()
    raw = json.dumps(extraction, sort_keys=True, indent=2).encode()
    result = m.compile_received_od(
        parent,
        raw,
        expected_parent_canonical_sha256=m.canonical_sha256(parent),
        expected_source_sha256=SOURCE_SHA,
        expected_inheritance_sha256=hashlib.sha256(raw).hexdigest(),
        expected_receipt_id=extraction['receipt']['id'],
        expected_receipt_artifact_sha256=extraction['receipt']['source_sha'],
        expected_documentary_codebook_sha256=extraction['documentary_successor']['codebook_sha256'],
    )
    candidate = result['document']
    with pytest.raises(m.SourceMappingMetadataError, match='HISTORICAL_COMPILED_INPUT_PIN'):
        _guard(parent, extraction, candidate)
    assert _guard(parent, extraction, candidate, expected_input_sha256=hashlib.sha256(raw).hexdigest())['fields'] == 2
    with pytest.raises(m.SourceMappingMetadataError, match='HISTORICAL_COMPILED_INPUT_PIN'):
        _guard(parent, extraction, candidate, expected_input_sha256='f' * 64)
