import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
A = HERE.parent / 'astra_reciprocal'
EXPECTED_INHERITED = '769b8b16c13fc03cbfedc3f4636a2fb94a53a32d50e3a24b469874195d480745'
EXPECTED_R102 = '4a5f77e25683bfb4b20219c1f8c160066e6f21cf68e7637959b82258a9ccfe73'


def need(value, label):
    if not value:
        raise ValueError(label)


def compact(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False, allow_nan=False).encode('utf-8')


def sha(value):
    return hashlib.sha256(compact(value)).hexdigest()


def run_child(lines):
    flags = ['-B'] + (['-O'] if sys.flags.optimize else [])
    done = subprocess.run([sys.executable, *flags, '-c', '\n'.join(lines)],
                          cwd=str(HERE), check=True, stdout=subprocess.PIPE,
                          text=True)
    return json.loads(done.stdout)


def child(expression, imports):
    lines = ['import json', 'import sys',
             'sys.path.insert(0, %r)' % str(A),
             'import reciprocal, return_kernel',
             'reciprocal.Participant = return_kernel.Participant']
    lines += ['import ' + name for name in imports]
    lines += ['value = ' + expression,
              "print(json.dumps(value, sort_keys=True, separators=(',', ':'), "
              "ensure_ascii=False, allow_nan=False))"]
    return run_child(lines)


def replay_pairs(value):
    count = 0
    if isinstance(value, dict):
        for key, item in value.items():
            if key == 'replays':
                need(isinstance(item, list), 'replays list')
                for pair in item:
                    need(isinstance(pair, list) and len(pair) == 2
                         and pair[0] == pair[1], 'replay pair')
                    count += 1
            else:
                count += replay_pairs(item)
    elif isinstance(value, list):
        for item in value:
            count += replay_pairs(item)
    return count


def cut_count(value):
    return sum(len(v.get('cuts', {})) for v in value.values()
               if isinstance(v, dict))


def inherited():
    actual = {
        'cases': child('cases.run()', ['cases']),
        'playback': child('playback.run()', ['playback']),
        'conflict': child('playback.conflict()', ['playback']),
        'crosscheck': child('crosscheck.crosscheck()', ['crosscheck']),
        'house_checks': child('house_checks.run()', ['crosscheck', 'house_checks']),
    }
    expected = json.loads((A / 'evidence.json').read_text(encoding='utf-8'))['result']
    need(actual == expected, 'inherited result mismatch')
    digest = sha(actual)
    need(digest == EXPECTED_INHERITED, 'inherited compact digest mismatch')
    replays = sum(len(v.get('replays', [])) for v in actual.values()
                  if isinstance(v, dict))
    cuts = cut_count(actual)
    need(replays == 161 and cuts == 19, 'inherited counts')
    lines = ['import runpy', 'import sys',
             'sys.path.insert(0, %r)' % str(A),
             'import reciprocal, return_kernel',
             'reciprocal.Participant = return_kernel.Participant',
             'sys.argv = sys.argv[:1]',
             'runpy.run_path(%r, run_name="__main__")' % str(A / 'inherit.py')]
    flags = ['-B'] + (['-O'] if sys.flags.optimize else [])
    done = subprocess.run([sys.executable, *flags, '-c', '\n'.join(lines)],
                          cwd=str(HERE), check=True, stdout=subprocess.PIPE,
                          text=True)
    r102 = done.stdout.strip().splitlines()[-1]
    need(r102 == EXPECTED_R102, 'R102 digest mismatch')
    return dict(matches_predecessor=True, compact_sha256=digest,
                expected_sha256=EXPECTED_INHERITED,
                sections={k: sha(v) for k, v in actual.items()},
                replays=replays, cuts=cuts, r102=r102)


def prior_arm():
    lines = [
        'import json', 'import sys',
        'sys.path.insert(0, %r)' % str(HERE),
        'import bridge, reciprocal, return_kernel, encounter, household',
        'from germ import digest',
        'M = bridge.M',
        'w_new = encounter.bank()',
        'h_new = digest(w_new.state())',
        'household.Participant = return_kernel.Prior',
        'w_old = encounter.bank()',
        'h_old = digest(w_old.state())',
        'type_ok = type(w_old.people[M]) is return_kernel.Prior',
        'if h_old != h_new or not type_ok: raise ValueError("prior bank")',
        'e = encounter.encounter(w_old)',
        'f = encounter.follow(w_old)',
        "value = dict(world_sha256=h_old, world_hash_match=h_old == h_new,",
        "             prior_type_ok=type_ok, prior=dict(encounter=e, follow=f))",
        "print(json.dumps(value, sort_keys=True, separators=(',', ':'), "
        "ensure_ascii=False, allow_nan=False))",
    ]
    value = run_child(lines)
    follow = value['prior']['follow']
    need(value['world_hash_match'] and value['prior_type_ok'], 'prior world type')
    need(follow['attempt'] == [] and follow['issued'] == [], 'prior M silent')
    need(follow['sold'] is True, 'prior sale')
    return value


def contrasts():
    lines = ['import json', 'import sys',
             'sys.path.insert(0, %r)' % str(HERE),
             'sys.path.insert(0, %r)' % str(A),
             'import reciprocal, return_kernel',
             'reciprocal.Participant = return_kernel.Participant',
             'import runpy',
             "value = runpy.run_path('return_checks.py')['run']()",
             "print(json.dumps(value, sort_keys=True, separators=(',', ':'), "
             "ensure_ascii=False, allow_nan=False))"]
    return run_child(lines)


def sources():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(HERE.glob('*.py'))}


def main():
    args = sys.argv[1:]
    if args not in ([], ['--write']):
        raise SystemExit('usage: verify.py [--write]')
    inherited_result = inherited()
    prior = prior_arm()
    first = contrasts()
    second = contrasts()
    need(compact(first) == compact(second), 'contrasts nondeterministic')
    first_replays = replay_pairs(first)
    second_replays = replay_pairs(second)
    need(first_replays > 0 and first_replays == second_replays, 'contrast replays')
    result = dict(inherited=inherited_result, prior=prior, contrasts=first,
                  contrast_replays=first_replays)
    evidence = dict(sources=sources(), result=result)
    encoded = (json.dumps(evidence, sort_keys=True, indent=2,
                          ensure_ascii=False, allow_nan=False) + '\n').encode('utf-8')
    target = HERE / 'evidence.json'
    if args == ['--write']:
        target.write_bytes(encoded)
    elif not target.is_file() or target.read_bytes() != encoded:
        raise ValueError('evidence.json mismatch')
    print(sha(result))


if __name__ == '__main__':
    main()
