import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def _child(expression, imports):
    lines = ['import json'] + ['import ' + name for name in imports]
    lines += [
        'value = ' + expression,
        "print(json.dumps(value, sort_keys=True, separators=(',', ':'), "
        "ensure_ascii=False, allow_nan=False))",
    ]
    flags = ['-B'] + (['-O'] if sys.flags.optimize else [])
    done = subprocess.run([sys.executable, *flags, '-c', '\n'.join(lines)],
                          cwd=str(HERE), check=True, stdout=subprocess.PIPE, text=True)
    return json.loads(done.stdout)


def _collect():
    return {
        'cases': _child('cases.run()', ['cases']),
        'playback': _child('playback.run()', ['playback']),
        'conflict': _child('playback.conflict()', ['playback']),
        'crosscheck': _child('crosscheck.crosscheck()', ['crosscheck']),
        'house_checks': _child('house_checks.run()', ['crosscheck', 'house_checks']),
    }


def _sources():
    files = list(HERE.glob('*.py')) + [
        HERE / 'entrances.json',
        HERE.parent / 'astra_smr' / 'evidence.json',
        HERE.parent / 'astra_r102' / 'evidence.json',
    ]
    out = {}
    for path in sorted(files, key=lambda p: os.path.relpath(p, HERE)):
        key = Path(os.path.relpath(path, HERE)).as_posix()
        out[key] = hashlib.sha256(path.read_bytes()).hexdigest()
    return out


def _compact(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False, allow_nan=False).encode('utf-8')


def main():
    args = sys.argv[1:]
    if args not in ([], ['--write']):
        raise SystemExit('usage: verify.py [--write]')
    first, second = _collect(), _collect()
    c1, c2 = _compact(first), _compact(second)
    if first != second or c1 != c2:
        raise ValueError('run is not deterministic')
    evidence = {'sources': _sources(), 'result': first}
    encoded = (json.dumps(evidence, sort_keys=True, indent=2,
                          ensure_ascii=False, allow_nan=False) + '\n').encode('utf-8')
    target = HERE / 'evidence.json'
    if args == ['--write']:
        target.write_bytes(encoded)
    elif not target.is_file() or target.read_bytes() != encoded:
        raise ValueError('evidence.json mismatch')
    print(hashlib.sha256(c1).hexdigest())


if __name__ == '__main__':
    main()
