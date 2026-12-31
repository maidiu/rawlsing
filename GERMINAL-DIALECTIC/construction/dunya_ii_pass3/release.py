"""Rerun frozen verifiers (astra_reopen, dunya_i, Pass 1, Pass 2) and Pass 3 under both required hashseeds/modes."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dunya_ii_pass3.controls import C, PASS1_EVIDENCE_SHA256, PASS2_EVIDENCE_SHA256, need, pins

K = 'e561e10c7d387757799748e5977cfa784d94e98a402b8f27af57f9f9fd8ce2b8'
D = [
    '174f890be4608ee7e8bcff527e3a42792d5478c58f7602ef3438e3fca8fc4fa1',
    '791b0be55ab04f66c1408c545e64cff5240c8bf4224757ed70e15a9fc652ea7d',
    '11d21b8a62b0bff35bc3f387bd528a630a38578c765f6ce0d8d0cdca92268235',
]


def pair(script):
    outputs = []
    for seed, flags in [('5', []), ('89', ['-O'])]:
        env = dict(os.environ, PYTHONHASHSEED=seed)
        env.pop('PYTHONOPTIMIZE', None)
        outputs.append(subprocess.check_output([sys.executable, '-B', *flags, script], cwd=C, env=env))
    need(outputs[0] == outputs[1], script + ' dual-run byte mismatch')
    pins()
    print(script, 'matched', hashlib.sha256(outputs[0]).hexdigest(), flush=True)
    return outputs[0]


if __name__ == '__main__':
    pins()
    need('json_sha256=' + K in pair('astra_reopen/verify.py').decode().splitlines(), 'kernel digest')
    control = pair('dunya_i/verify_dunya_i_d3.py').decode().split()
    need(
        'ALL_THIRTEEN_COURTS_PASSED' in control
        and all(k + '=' + v in control for k, v in zip(('d1_sha256', 'd2_sha256', 'd3_json_sha256'), D)),
        'D1-D3 digests',
    )
    p1_out = pair('dunya_ii/verify.py')
    need(
        p1_out == (C / 'dunya_ii/evidence.json').read_bytes()
        and hashlib.sha256(p1_out).hexdigest() == PASS1_EVIDENCE_SHA256,
        'Pass 1 candidate evidence',
    )
    p2_out = pair('dunya_ii_pass2/verify.py')
    need(
        p2_out == (C / 'dunya_ii_pass2/evidence.json').read_bytes()
        and hashlib.sha256(p2_out).hexdigest() == PASS2_EVIDENCE_SHA256,
        'Pass 2 candidate evidence',
    )
    p3_out = pair('dunya_ii_pass3/verify.py')
    p3_ev_path = C / 'dunya_ii_pass3/evidence.json'
    if p3_ev_path.is_file():
        need(p3_out == p3_ev_path.read_bytes(), 'Pass 3 candidate evidence')
    print('PASS_3_VERIFIED')
