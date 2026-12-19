import hashlib
import importlib.util
import json
import re
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RETURN = HERE.parent / 'astra_return'
RECIPROCAL = HERE.parent / 'astra_reciprocal'
BANKED_PRIOR = '23a602e164f535f4195bf8f73762cdfec2a616b1f4a287cfe177c9260f649635'
PRELUDE = (
    'import sys; sys.path.insert(0, %r); '
    'import departure, return_kernel; '
    'return_kernel.Participant=departure.Participant'
) % str(HERE)
HEX = re.compile(r'[0-9a-f]{64}').fullmatch


def need(value, label):
    if not value:
        raise ValueError(label)


def compact(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False, allow_nan=False).encode('utf-8')


def sha(value):
    return hashlib.sha256(compact(value)).hexdigest()


def is_digest(value):
    return isinstance(value, str) and HEX(value) is not None


def load_predecessor():
    spec = importlib.util.spec_from_file_location(
        'astra_return_verify', RETURN / 'verify.py')
    need(spec is not None and spec.loader is not None,
         'predecessor verifier unavailable')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_subprocess(lines, cwd):
    flags = ['-B'] + (['-O'] if sys.flags.optimize else [])
    done = subprocess.run(
        [sys.executable, *flags, '-c', '\n'.join(lines)],
        cwd=str(cwd), check=True, stdout=subprocess.PIPE, text=True)
    return done.stdout


def substituted_r102():
    lines = [
        PRELUDE,
        'import reciprocal, runpy',
        'reciprocal.Participant = departure.Participant',
        'sys.argv = sys.argv[:1]',
        'runpy.run_path(%r, run_name="__main__")'
        % str(RECIPROCAL / 'inherit.py'),
    ]
    output = run_subprocess(lines, HERE).strip().splitlines()
    need(output, 'R102 output')
    return output[-1].strip()


def claims_once():
    lines = [
        PRELUDE,
        'import reciprocal',
        'reciprocal.Participant = departure.Participant',
        'import json, claims',
        'value = claims.run()',
        "print(json.dumps(value, sort_keys=True, separators=(',', ':'), "
        "ensure_ascii=False, allow_nan=False))",
    ]
    return json.loads(run_subprocess(lines, HERE))


def validate_claims(value):
    need(isinstance(value, dict), 'claims result')
    need(isinstance(value.get('cases'), dict), 'claims cases')
    cuts = value.get('cuts')
    need(isinstance(cuts, dict) and cuts, 'claims cuts nonempty')
    for name, cut in cuts.items():
        need(isinstance(name, str) and isinstance(cut, dict),
             'claims cut shape')
        for key in ('before', 'removed', 'restored', 'finish',
                    'restored_finish'):
            need(key in cut, 'claims cut missing ' + key)
            need(is_digest(cut[key]), 'claims cut digest ' + key)
        need(cut['before'] == cut['restored'] and
             cut['before'] != cut['removed'], 'claims cut restore')
        need(cut['finish'] == cut['restored_finish'], 'claims cut finish')
    replays = value.get('replays')
    need(isinstance(replays, list) and replays, 'claims replays')
    for index, pair in enumerate(replays):
        need(isinstance(pair, list) and len(pair) == 2,
             'claims replay shape')
        need(is_digest(pair[0]) and is_digest(pair[1]),
             'claims replay digest')
        need(pair[0] == pair[1], 'claims replay differs')


def sources():
    files = list(HERE.glob('*.py')) + [HERE / 'scene.json']
    return {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(files, key=lambda item: item.name)}


def main():
    args = sys.argv[1:]
    if args not in ([], ['--write']):
        raise SystemExit('usage: verify.py [--write]')

    predecessor = load_predecessor()
    original = predecessor.run_child

    def wrapped(lines):
        return original([PRELUDE, *lines])

    predecessor.run_child = wrapped

    inherited_result = predecessor.inherited()
    prior = predecessor.prior_arm()
    contrasts_first = predecessor.contrasts()
    contrasts_second = predecessor.contrasts()
    need(compact(contrasts_first) == compact(contrasts_second),
         'contrasts nondeterministic')
    contrast_replays = predecessor.replay_pairs(contrasts_first)
    second_replays = predecessor.replay_pairs(contrasts_second)
    need(contrast_replays > 0 and contrast_replays == second_replays,
         'contrast replays')

    prior_result = dict(inherited=inherited_result, prior=prior,
                        contrasts=contrasts_first,
                        contrast_replays=contrast_replays)
    need(sha(prior_result) == BANKED_PRIOR, 'banked prior result mismatch')

    r102 = substituted_r102()
    need(r102 == predecessor.EXPECTED_R102, 'substituted R102 mismatch')

    claims_first = claims_once()
    claims_second = claims_once()
    validate_claims(claims_first)
    validate_claims(claims_second)
    need(compact(claims_first) == compact(claims_second),
         'claims nondeterministic')

    result = dict(inherited=inherited_result, prior=prior,
                  contrasts=contrasts_first,
                  contrast_replays=contrast_replays,
                  r102=r102, claims=claims_first)
    evidence = dict(sources=sources(), result=result)
    encoded = (json.dumps(evidence, sort_keys=True, indent=2,
                          ensure_ascii=False, allow_nan=False)
               + '\n').encode('utf-8')
    target = HERE / 'evidence.json'
    if args == ['--write']:
        target.write_bytes(encoded)
    elif not target.is_file() or target.read_bytes() != encoded:
        raise ValueError('evidence.json mismatch')
    print(f"cases={len(claims_first['cases'])} "
          f"cuts={len(claims_first['cuts'])} "
          f"replays={len(claims_first['replays'])} "
          f"compact_sha256={sha(result)} "
          f"evidence_sha256={hashlib.sha256(encoded).hexdigest()}")


if __name__ == '__main__':
    main()
