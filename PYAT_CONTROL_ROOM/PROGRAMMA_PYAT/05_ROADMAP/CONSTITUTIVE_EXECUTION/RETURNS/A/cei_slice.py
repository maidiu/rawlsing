#!/usr/bin/env python3
"""CEI-A read-only first slice. No authority selection or native execution."""
import argparse
import hashlib
import json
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


def load(raw, key, expected):
    if blob(raw) != expected:
        raise ValueError('WRONG_BLOB')
    rows = {}
    for line in raw.splitlines(keepends=True):
        value = json.loads(line)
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


def project(row, view):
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
        if 'golddust' in s:
            g = s['golddust']
            result['golddust'] = dict(priority=g['priority'], reference=g['reference'],
                                     common_executor=g['common_executor']['frontier'], paused=g['paused'],
                                     common_executor_selection='NOT_ESTABLISHED_BY_THIS_VIEW',
                                     frontier_grade='RECORDED_HISTORICAL_METADATA_NOT_LIVE_SELECTION')
    return result


def native_resolver(root, resolver_root, candidate_root, ident):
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
    return dict(exit=proc.returncode, stdout=proc.stdout, stderr=proc.stderr)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('repo', type=Path)
    p.add_argument('view', choices=['INTENT', 'STATE', 'BUILD', 'COMPARE', 'RAW', 'DIFF'])
    p.add_argument('--id', default='S-C11')
    p.add_argument('--table', choices=TABLES, default='CURRENT_SEAM_STATES.jsonl')
    p.add_argument('--cut', choices=['base', 'candidate'], default='candidate')
    p.add_argument('--resolver-root', type=Path)
    p.add_argument('--candidate-root', type=Path)
    a = p.parse_args()
    base, bm = read_cut(a.repo, BASE, 0)
    cand, cm = read_cut(a.repo, CANDIDATE, 1)
    if a.view == 'COMPARE':
        result = dict(base=BASE, candidate=CANDIDATE,
                      comparison={f: dict(delta(base[f], cand[f]), fields=field_summary(base[f], cand[f]),
                                          source_locks=[source_lock(f, 0), source_lock(f, 1)]) for f in TABLES},
                      metrics=[bm, cm], semantic_conservation='NOT_ADJUDICATED')
    elif a.view == 'DIFF':
        result = row_diff(base[a.table], cand[a.table], a.id)
        result['source_locks'] = [source_lock(a.table, 0), source_lock(a.table, 1)]
    else:
        if a.view != 'RAW' and a.table != 'CURRENT_SEAM_STATES.jsonl':
            p.error('use RAW or DIFF for non-seam registers')
        row = (base if a.cut == 'base' else cand)[a.table][a.id]
        if a.view == 'RAW':
            import sys
            sys.stdout.buffer.write(row[0]); return
        result = project(row, a.view)
        result['source_cut'] = BASE if a.cut == 'base' else CANDIDATE
        result['source_lock'] = source_lock(a.table, int(a.cut == 'candidate'))
        if a.cut == 'candidate' and a.view in ('STATE', 'BUILD') and a.id in base[a.table]:
            result['baseline_projection'] = project(base[a.table][a.id], a.view)
            result['baseline_source_lock'] = source_lock(a.table, 0)
            result['changed_existing_fields'] = [x['path'] for x in field_delta(base[a.table][a.id][1], row[1]) if x['kind'] == 'replaced']
            result['semantic_conservation'] = 'NOT_ADJUDICATED'
        result['resolver'] = {'status': 'NOT_RUN', 'reason': 'exact owner checkout and live gh access required'}
        if a.resolver_root and a.candidate_root:
            result['resolver'] = native_resolver(a.repo, a.resolver_root, a.candidate_root, a.id)
        result['authority'] = 'SOURCE_DERIVED_ONLY__NO_NEW_SELECTION_OR_NATIVE_RECEIVING'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
