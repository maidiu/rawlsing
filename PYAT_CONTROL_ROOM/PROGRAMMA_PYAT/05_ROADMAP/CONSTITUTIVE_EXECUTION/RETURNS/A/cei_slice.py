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
                changed=sorted(k for k in a.keys() & b.keys() if a[k][1] != b[k][1]))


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
                                     common_executor=g['common_executor']['frontier'], paused=g['paused'])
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
    p.add_argument('view', choices=['INTENT', 'STATE', 'BUILD', 'COMPARE', 'RAW'])
    p.add_argument('--id', choices=SLICE, default='S-C11')
    p.add_argument('--cut', choices=['base', 'candidate'], default='candidate')
    p.add_argument('--resolver-root', type=Path)
    p.add_argument('--candidate-root', type=Path)
    a = p.parse_args()
    base, bm = read_cut(a.repo, BASE, 0)
    cand, cm = read_cut(a.repo, CANDIDATE, 1)
    if a.view == 'COMPARE':
        result = dict(base=BASE, candidate=CANDIDATE, comparison={f: delta(base[f], cand[f]) for f in TABLES}, metrics=[bm, cm])
    else:
        row = (base if a.cut == 'base' else cand)['CURRENT_SEAM_STATES.jsonl'][a.id]
        if a.view == 'RAW':
            import sys
            sys.stdout.buffer.write(row[0]); return
        result = project(row, a.view)
        result['source_cut'] = BASE if a.cut == 'base' else CANDIDATE
        result['resolver'] = {'status': 'NOT_RUN', 'reason': 'exact owner checkout and live gh access required'}
        if a.resolver_root and a.candidate_root:
            result['resolver'] = native_resolver(a.repo, a.resolver_root, a.candidate_root, a.id)
        result['authority'] = 'SOURCE_DERIVED_ONLY__NO_NEW_SELECTION_OR_NATIVE_RECEIVING'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
