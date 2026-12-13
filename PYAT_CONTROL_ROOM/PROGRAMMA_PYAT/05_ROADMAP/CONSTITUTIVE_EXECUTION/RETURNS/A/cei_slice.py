#!/usr/bin/env python3
"""CEI-A read-only first slice. No authority selection or native execution."""
import argparse
import hashlib
import json
import math
import subprocess
import time
from pathlib import Path

G4 = 'PYAT_CONTROL_ROOM/PROGRAMMA_PYAT/05_ROADMAP/'
BASE = 'a75b49ea80fbcd4c50654b982efce18009090687'
CANDIDATE = 'f66d102ff09d76b6a125307e775669222b363b1a'
RESOLVER = '1ded5986030253b730f0b2c5d9aa5e0aefc64664'
RESOLVER_PATH = 'WORKER_RETURNS/ANVIL_ALL35_C11_INPUTS_20261118/resolve_config.py'
RESOLVER_BLOB = '4b734f0fa5bfa6bd6f829f9d412326cf0bcb4168'
TABLES = {
    'INDEX.jsonl': ('id', '5fd0c99b5fece5936017899ee5aefeb657f3938f', '4fe33557d0d251996271d4cf3ac93acd7e3c92ed'),
    'FUNCTION_PARITY.jsonl': ('obligation_id', '71dc793cc9d604ceb9e0e56a680e9691a5f7d874', 'a4030ceb5c8b23e01fffb57f8370dd2fdbe4b868'),
    'COMPONENT_STATUS.jsonl': ('id', '8670dc77925a8b6caaa7020d1b0c9a45c1547c55', '50f5f0237b003648bd4282b257a0dcadaec34b00'),
    'CURRENT_SEAM_STATES.jsonl': ('edge_id', '2584e331950f4aaa4b54a7863e65c68b403c3ed4', '22884723054efa2bf94f2a3447b7729fca04122b'),
}
SLICE = ('S-C11', 'S-I03', 'S-I05', 'S-BATCH', 'S-F1F4')

# Inherited exact Git blob identity contract: NEIGHBOR-MINE neighbor_mine.py::blob.
def blob(b):
    return hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest()


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], stderr=subprocess.PIPE)


def strict_object(pairs):
    value = {}
    for key, member in pairs:
        if key in value:
            raise ValueError('DUPLICATE_JSON_MEMBER:' + key)
        value[key] = member
    return value


def nonfinite(value):
    raise ValueError('NONFINITE_JSON_NUMBER:' + value)


def finite_float(value):
    number = float(value)
    if not math.isfinite(number):
        nonfinite(value)
    return number


def strict_json(value):
    return json.loads(value, object_pairs_hook=strict_object, parse_constant=nonfinite,
                      parse_float=finite_float)


def load(raw, key, expected):
    if blob(raw) != expected:
        raise ValueError('WRONG_BLOB')
    rows = {}
    for line in raw.splitlines(keepends=True):
        value = strict_json(line)
        ident = value[key]
        if not isinstance(ident, str) or not ident or ident in rows:
            raise ValueError('INVALID_OR_DUPLICATE_NATIVE_ID')
        rows[ident] = (line, value)
    if b''.join(line for line, _ in rows.values()) != raw:
        raise ValueError('LOSSLESS_RECONSTRUCTION_FAILED')
    return rows


def delta(a, b):
    return dict(rows=[len(a), len(b)], added=sorted(b.keys()-a.keys()),
                removed=sorted(a.keys()-b.keys()),
                changed=sorted(k for k in a.keys() & b.keys() if not same_value(a[k][1], b[k][1])))


def same_value(old, new):
    return json.dumps(old, sort_keys=True, allow_nan=False) == json.dumps(new, sort_keys=True, allow_nan=False)


def field_delta(old, new, path=()):
    """Preserve both preimages; arrays are ordered and atomic, not sets."""
    if isinstance(old, dict) and isinstance(new, dict):
        for key in sorted(old.keys() | new.keys()):
            child = path + (key,)
            if key not in new:
                yield dict(path=list(child), kind='removed', old=old[key])
            elif key not in old:
                yield dict(path=list(child), kind='added', new=new[key])
            else:
                yield from field_delta(old[key], new[key], child)
    elif not same_value(old, new):
        yield dict(path=list(path), kind='replaced', old=old, new=new)


def field_summary(old, new):
    """Locations only: expand exact old/new fields with DIFF, never infer conservation."""
    result = dict(added=0, removed=0, replaced=0, replacement_locations=[])
    for ident in sorted(old.keys() & new.keys()):
        for change in field_delta(old[ident][1], new[ident][1]):
            result[change['kind']] += 1
            if change['kind'] == 'replaced':
                result['replacement_locations'].append(dict(id=ident, path=change['path']))
    return result


def row_diff(old, new, ident):
    if ident not in old and ident not in new:
        raise ValueError('UNKNOWN_NATIVE_ID')
    a, b = old.get(ident), new.get(ident)
    if a is None:
        return dict(id=ident, kind='added_record', new=b[1])
    if b is None:
        return dict(id=ident, kind='removed_record', old=a[1])
    return dict(id=ident, kind='shared_record', fields=list(field_delta(a[1], b[1])),
                semantic_conservation='NOT_ADJUDICATED')


def source_lock(file, side):
    return dict(cut=(BASE, CANDIDATE)[side], path=G4+file, blob=TABLES[file][side+1],
                policy=('DESIGNATED_BASELINE_AT_PIN', 'UNRECEIVED_NAMED_CANDIDATE')[side])


def read_table(root, file, side):
    key, old, new = TABLES[file]
    cut = (BASE, CANDIDATE)[side]
    return load(git(root, 'show', cut + ':' + G4 + file), key, (old, new)[side])


def read_cut(root, cut, side):
    out, metrics = {}, {}
    for file, (key, old, new) in TABLES.items():
        raw = git(root, 'show', cut + ':' + G4 + file)
        start = time.perf_counter_ns()
        rows = load(raw, key, (old, new)[side])
        load_ns = time.perf_counter_ns()-start
        ids = list(rows)
        start = time.perf_counter_ns()
        direct = [next(v for k, v in rows.items() if k == ident) for ident in ids]
        linear_ns = time.perf_counter_ns()-start
        start = time.perf_counter_ns()
        indexed = [rows[ident] for ident in ids]
        indexed_ns = time.perf_counter_ns()-start
        if direct != indexed:
            raise ValueError('LOOKUP_DISAGREEMENT')
        out[file] = rows
        metrics[file] = dict(bytes=len(raw), load_ns=load_ns,
                             linear_lookup_all_ns=linear_ns, indexed_lookup_all_ns=indexed_ns)
    return out, metrics


def project(row, view, source=None):
    r = row[1]
    s = r.get('functional_succession_r3', {})
    result = dict(id=r['edge_id'], view=view, native_grade=r.get('current'),
                  candidate_grade=s.get('qualification'), selection=s.get('selection_status'),
                  execution_authorized=False, production_certified=False)
    if view == 'INTENT':
        result.update(requiredness=r['original_requiredness'], predicate=r['original_predicate'],
                      required_output=r['required_output'], required_input=r['required_input'])
    if view in ('STATE', 'BUILD'):
        result.update(actual=r['actual'], recorded_target=s.get('observed_target'),
                      recorded_baseline=s.get('protected_baseline'),
                      remaining=s.get('remaining', [r['smallest_next_work']]),
                      paused=s.get('current_work_disposition'))
        if view == 'BUILD':
            # Existing base observation and candidate succession have different grades.
            result.update(actual_scope='NATIVE_RECORD_OBSERVATION_AT_SOURCE_CUT',
                          candidate_scope=s.get('scope'), frontier=s.get('frontier', []),
                          compatibility=s.get('compatibility', []),
                          receipts=s.get('receipts', []),
                          r4_successor=s.get('r4_successor'),
                          field_authority_input_disposition=s.get('field_authority_input_disposition'),
                          next_action=r.get('g4_next_action', r.get('smallest_next_work')),
                          retained_negative=r.get('retained_negative'))
        if source is not None:
            from cei_views import source_specific
            result['source_specific'] = source_specific(r, source)
        if 'golddust' in s:
            g = s['golddust']
            result['golddust'] = dict(priority=g['priority'], reference=g['reference'],
                                     common_executor=g['common_executor']['frontier'], paused=g['paused'],
                                     common_executor_selection='NOT_ESTABLISHED_BY_THIS_VIEW',
                                     frontier_grade='RECORDED_HISTORICAL_METADATA_NOT_LIVE_SELECTION')
    return result


def native_resolver(root, resolver_root, candidate_root, ident, raw=False):
    # Delegate to existing #1445 CLI; no replacement selector or re-pin.
    path = Path(resolver_root) / RESOLVER_PATH
    if git(resolver_root, 'rev-parse', 'HEAD').decode().strip() != RESOLVER or blob(path.read_bytes()) != RESOLVER_BLOB:
        raise ValueError('WRONG_RESOLVER_CUT')
    if git(candidate_root, 'rev-parse', 'HEAD').decode().strip() != CANDIDATE:
        raise ValueError('WRONG_G4_CANDIDATE_CUT')
    import sys
    proc = subprocess.run([sys.executable, str(path), '--operation', 'functional-succession',
                           '--g4-root', str(candidate_root), '--seam', ident], capture_output=True, text=True)
    # Preserve native refusal, including nonzero exit; never infer execution permission.
    try:
        value = strict_json(proc.stdout)
        if not isinstance(value, dict):
            raise ValueError('NON_OBJECT_RESOLVER_OUTPUT')
        result = {k: value[k] for k in ('status', 'holds', 'seam', 'live_target_head',
                 'live_protected_head', 'live_development_branches', 'execution_authorized',
                 'production_certified', 'exhaustive_frontier_check') if k in value}
    except (ValueError, TypeError):
        result = dict(status='RESOLVER_OUTPUT_UNPARSEABLE', execution_authorized=False)
    result.update(exit=proc.returncode, resolver_code_cut=RESOLVER, resolver_g4_cut=CANDIDATE,
                  stdout_sha256=hashlib.sha256(proc.stdout.encode()).hexdigest(), stderr=proc.stderr)
    if raw or result.get('status') == 'RESOLVER_OUTPUT_UNPARSEABLE':
        result['stdout'] = proc.stdout
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('repo', type=Path)
    p.add_argument('view', choices=['INTENT', 'STATE', 'BUILD', 'COMPARE', 'RAW', 'DIFF', 'IMPACT', 'FRONTIER', 'RECEIVE', 'FIELD'])
    p.add_argument('--id')
    p.add_argument('--table', choices=TABLES, default='CURRENT_SEAM_STATES.jsonl')
    p.add_argument('--cut', choices=['base', 'candidate'], default='candidate')
    p.add_argument('--resolver-root', type=Path)
    p.add_argument('--candidate-root', type=Path)
    p.add_argument('--source', help='Exact native source identity, e.g. SRC04')
    p.add_argument('--resolver-raw', action='store_true')
    p.add_argument('--offset', type=int, default=0)
    p.add_argument('--limit', type=int, default=10)
    p.add_argument('--expand', action='store_true')
    p.add_argument('--proposal', type=Path)
    p.add_argument('--brief', action='store_true', help='Compact expandable BUILD projection')
    p.add_argument('--mode', help='Source-specific operation mode for brief BUILD')
    p.add_argument('--field', help='Exact RFC6901 pointer for FIELD')
    p.add_argument('--verify-evidence', action='store_true',
                   help='RECEIVE only: verify exact evidence bytes, not authority or grade')
    a = p.parse_args()
    if a.view != 'RECEIVE':
        if a.proposal is not None:
            p.error('--proposal applies only to RECEIVE')
        if a.id is None:
            a.id = 'S-C11'
    if a.brief and a.view != 'BUILD':
        p.error('--brief applies only to BUILD')
    if a.mode is not None and (not a.brief or not a.source):
        p.error('--mode requires BUILD --brief --source')
    if (a.view == 'FIELD') != (a.field is not None):
        p.error('FIELD requires --field; other views do not accept it')
    if bool(a.resolver_root) != bool(a.candidate_root):
        p.error('resolver-root and candidate-root must be supplied together')
    if a.resolver_root and (a.cut != 'candidate' or a.view not in ('STATE', 'BUILD')):
        p.error('the pinned candidate resolver can only qualify candidate STATE/BUILD')
    if a.source and a.view not in ('STATE', 'BUILD', 'FRONTIER'):
        p.error('--source applies to STATE/BUILD/FRONTIER')
    if a.verify_evidence and a.view != 'RECEIVE':
        p.error('--verify-evidence applies to RECEIVE only')
    if a.view in ('IMPACT', 'FRONTIER', 'RECEIVE'):
        import cei_views as v
        side = int(a.cut == 'candidate')
        if a.view == 'RECEIVE':
            if a.proposal is None:
                p.error('RECEIVE requires an exact --proposal JSON file')
            if a.table not in ('COMPONENT_STATUS.jsonl', 'CURRENT_SEAM_STATES.jsonl'):
                p.error('first RECEIVE scope is component/seam documentary fields only')
            proposal = strict_json(a.proposal.read_bytes())
            if a.id is not None and (type(proposal) is not dict or proposal.get('id') != a.id):
                p.error('explicit RECEIVE --id differs from proposal identity')
            result = v.receive_preview(read_table(a.repo, a.table, side), proposal,
                                       source_lock(a.table, side), blob, same_value,
                                       evidence_reader=(lambda commit, path: git(a.repo, 'show', commit+':'+path))
                                       if a.verify_evidence else None)
        else:
            if a.table != v.SEAMS:
                p.error('IMPACT/FRONTIER use the existing seam and INDEX source locks')
            seams = read_table(a.repo, v.SEAMS, side)
            index = read_table(a.repo, v.INDEX, side)
            lock = source_lock(v.SEAMS, side)
            if a.view == 'IMPACT':
                result = v.impact(seams, index, a.id, lock, blob, a.offset, a.limit, a.expand)
            else:
                agenda = git(a.repo, 'show', BASE + ':' + G4 + v.AGENDA)
                result = v.frontier(seams, index, a.id, lock, blob, agenda, BASE, a.offset, a.limit, source=a.source)
            result['scope_identity_lock'] = source_lock(v.INDEX, side)
        result['authority'] = 'SOURCE_DERIVED_ONLY__NO_NEW_SELECTION_OR_NATIVE_RECEIVING'
    elif a.view == 'FIELD':
        import cei_views as v
        side = int(a.cut == 'candidate')
        row = read_table(a.repo, a.table, side)[a.id]
        result = v.exact_field(row, a.field, source_lock(a.table, side), blob)
        result['id'] = a.id
    elif a.view == 'COMPARE':
        base, bm = read_cut(a.repo, BASE, 0)
        cand, cm = read_cut(a.repo, CANDIDATE, 1)
        result = dict(base=BASE, candidate=CANDIDATE,
                      comparison={f: dict(delta(base[f], cand[f]), fields=field_summary(base[f], cand[f]),
                                          source_locks=[source_lock(f, 0), source_lock(f, 1)]) for f in TABLES},
                      metrics=[bm, cm], semantic_conservation='NOT_ADJUDICATED')
    elif a.view == 'DIFF':
        old = read_table(a.repo, a.table, 0)
        new = read_table(a.repo, a.table, 1)
        result = row_diff(old, new, a.id)
        result['source_locks'] = [source_lock(a.table, 0), source_lock(a.table, 1)]
    else:
        if a.view != 'RAW' and a.table != 'CURRENT_SEAM_STATES.jsonl':
            p.error('use RAW or DIFF for non-seam registers')
        side = int(a.cut == 'candidate')
        row = read_table(a.repo, a.table, side)[a.id]
        if a.view == 'RAW':
            import sys
            sys.stdout.buffer.write(row[0]); return
        if a.brief:
            import cei_views as v
            baseline = read_table(a.repo, a.table, 0).get(a.id) if side else None
            resolver = (native_resolver(a.repo, a.resolver_root, a.candidate_root, a.id, a.resolver_raw)
                        if a.resolver_root else {'status':'NOT_RUN','reason':'exact owner checkout and live gh access required'})
            result = v.brief_build(row, source_lock(a.table, side), blob, a.source, a.mode,
                                   baseline, source_lock(a.table, 0) if baseline else None, resolver)
            print(json.dumps(result, ensure_ascii=False, separators=(',',':')))
            return
        result = project(row, a.view, a.source)
        result['source_cut'] = BASE if a.cut == 'base' else CANDIDATE
        result['source_lock'] = source_lock(a.table, int(a.cut == 'candidate'))
        result['verified_scope'] = 'SELECTED_PINNED_REGISTER_NOT_FULL_G4_CENSUS'
        if a.cut == 'candidate' and a.view in ('STATE', 'BUILD'):
            base_rows = read_table(a.repo, a.table, 0)
            if a.id in base_rows:
                result['baseline_projection'] = project(base_rows[a.id], a.view, a.source)
                result['baseline_source_lock'] = source_lock(a.table, 0)
                result['changed_existing_fields'] = [x['path'] for x in field_delta(base_rows[a.id][1], row[1]) if x['kind'] == 'replaced']
                result['semantic_conservation'] = 'NOT_ADJUDICATED'
        result['resolver'] = {'status': 'NOT_RUN', 'reason': 'exact owner checkout and live gh access required'}
        if a.resolver_root and a.candidate_root:
            result['resolver'] = native_resolver(a.repo, a.resolver_root, a.candidate_root, a.id, a.resolver_raw)
        result['authority'] = 'SOURCE_DERIVED_ONLY__NO_NEW_SELECTION_OR_NATIVE_RECEIVING'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
