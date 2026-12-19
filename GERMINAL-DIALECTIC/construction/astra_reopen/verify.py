import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
N = HERE.parent / 'astra_nucleus'
C = HERE.parent / 'carbon_confrontation'
HEX = re.compile(r'[0-9a-f]{64}').fullmatch
EXPECTED_INHERIT = '9c8d6aeef16b5aaf35858f317712e6675dd03c4febf4dc3cfb11b2e057887923'
EXPECTED_FROZEN = {
    'astra_nucleus': {
        'file_sha256': 'bb3d69bdc8e2b2d16d19a348d14bce73c5af5c227a1047100b1cd27a0699c705',
        'json_sha256': '85830762f0c53379458a0e5a3a0a8cbedbc899f2c384941c5cab9b2d8ceea2f8',
    },
    'carbon_confrontation': {
        'file_sha256': '28fa4c2774008962804d55a5b4eef7d95d490311c9b2718e2f72e5eee2699f59',
        'json_sha256': '7bb94698fc8680334340b2f3273d3a72ad437903624453c94e73f21771283970',
    },
}
EXPECTED_COUNTS = {
    'regression': {'cases': 20, 'cuts': 5, 'replays': 68},
    'confront': {'cases': 12, 'cuts': 1, 'replays': 41},
    'priority': {'cases': 3, 'cuts': 4, 'replays': 39},
}
CUT_KEYS = ('before', 'removed', 'restored', 'start', 'cut_start',
            'finish', 'restored_finish')
NOUNS = re.compile(
    r'\b(loom|weaver|dyer|warp|batten|vat|spool|shed|Mariam|Rima|Salwa|'
    r'priority|precedence|balance|ledger|shifted|shortcut|special_case|'
    r'fixture|music|required|cast|dip|L[123](?:_\d+)?|gate\s*=\s*True|'
    r'APPROACH|RECEIVED_PARTICULAR_CARE|WITHHOLD|purse|comfort|reward)\b',
    re.IGNORECASE,
)


def need(value, label):
    if not value:
        raise ValueError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def compact(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False, allow_nan=False).encode('utf-8')


def _child(module, flags):
    code = '\n'.join([
        'import json, sys',
        'from pathlib import Path',
        'D = Path.cwd().resolve()',
        'sys.path.insert(0, str(D))',
        'import ' + module + ' as target',
        'import nucleus, surfaces',
        'def origin_ok():',
        '    if Path(nucleus.__file__).resolve() != (D / "nucleus.py").resolve():',
        '        raise ValueError("nucleus origin")',
        '    if Path(surfaces.__file__).resolve() != (D / "surfaces.py").resolve():',
        '        raise ValueError("surfaces origin")',
        '    forbidden = {(D.parent / "astra_nucleus" / "nucleus.py").resolve(),',
        '                 (D.parent / "astra_nucleus" / "surfaces.py").resolve()}',
        '    for m in list(sys.modules.values()):',
        '        p = getattr(m, "__file__", None)',
        '        if p is not None and Path(p).resolve() in forbidden:',
        '            raise ValueError("see-through import " + p)',
        'origin_ok()',
        'value = target.run()',
        'origin_ok()',
        'print(json.dumps(value, sort_keys=True, separators=(",", ":"), ',
        '                 ensure_ascii=False, allow_nan=False))',
    ])
    done = subprocess.run([sys.executable, *flags, '-c', code],
                          cwd=str(HERE), capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(module + ' child failed: ' + done.stderr.strip())
    return json.loads(done.stdout)


def _frozen():
    out = {}
    for name, path in (('astra_nucleus', N), ('carbon_confrontation', C)):
        raw = (path / 'evidence.json').read_bytes()
        out[name] = {'file_sha256': sha(raw),
                     'json_sha256': sha(compact(json.loads(raw)))}
    need(out == EXPECTED_FROZEN, 'frozen evidence hashes: ' + repr(out))
    return out


def _core_delta():
    hits, added = [], 0
    digests = {}
    for filename in ('nucleus.py', 'surfaces.py'):
        old = (N / filename).read_text(encoding='utf-8').splitlines()
        new_path = HERE / filename
        digests[filename] = sha(new_path.read_bytes())
        new = new_path.read_text(encoding='utf-8').splitlines()
        for line in difflib.unified_diff(old, new, n=0):
            if line.startswith('+') and not line.startswith('+++'):
                added += 1
                for match in NOUNS.findall(line[1:]):
                    hits.append(filename + ': ' + match)
    return dict(nucleus_sha256=digests['nucleus.py'],
                surfaces_sha256=digests['surfaces.py'],
                added_lines=added, noun_hits=hits)


def _validate_group(name, value):
    need(isinstance(value, dict)
         and set(value) == {'cases', 'cuts', 'replays'}, name + ' shape')
    need(isinstance(value['cases'], dict) and value['cases'], name + ' cases')
    need(isinstance(value['cuts'], dict) and value['cuts'], name + ' cuts')
    need(isinstance(value['replays'], list) and value['replays'],
         name + ' replays')
    for index, pair in enumerate(value['replays']):
        need(isinstance(pair, (list, tuple)) and len(pair) == 2
             and all(isinstance(x, str) and HEX(x) is not None for x in pair)
             and pair[0] == pair[1], name + ' replay pair ' + str(index))
    for cut_name, cut in value['cuts'].items():
        need(isinstance(cut, dict), name + ' cut ' + cut_name)
        for key in CUT_KEYS:
            item = cut.get(key)
            need(isinstance(item, str) and HEX(item) is not None,
                 name + ' cut digest ' + cut_name + '.' + key)
        need(cut['before'] == cut['restored'], name + ' restored ' + cut_name)
        need(cut['before'] != cut['removed'], name + ' cut changed ' + cut_name)
        need(cut['start'] != cut['cut_start'], name + ' cut prestate ' + cut_name)
        need(cut['finish'] == cut['restored_finish'],
             name + ' restored poststate ' + cut_name)
        need(cut.get('intact_observation') != cut.get('cut_observation'),
             name + ' changed observation ' + cut_name)


def _sources():
    return {path.relative_to(HERE.parent).as_posix(): sha(path.read_bytes())
            for path in sorted(HERE.glob('*.py'))}


def _collect(flags):
    frozen = _frozen()
    inherit_digest = _child('inherit_all', flags)
    need(inherit_digest == EXPECTED_INHERIT,
         'inherit_all digest mismatch: ' + repr(inherit_digest))
    groups = {}
    for name in ('regression', 'confront', 'priority'):
        value = _child(name, flags)
        _validate_group(name, value)
        groups[name] = value
    counts = {}
    for name, value in groups.items():
        counts[name] = {
            'cases': len(value['cases']),
            'cuts': len(value['cuts']),
            'replays': len(value['replays']),
            'distinct': len({pair[0] for pair in value['replays']}),
        }
    for name, expected in EXPECTED_COUNTS.items():
        need(all(counts[name][k] == v for k, v in expected.items()),
             name + ' counts ' + repr(counts[name]))
    total = {k: sum(counts[name][k] for name in groups)
             for k in ('cases', 'cuts', 'replays')}
    total['distinct'] = len({pair[0] for value in groups.values()
                             for pair in value['replays']})
    counts['total'] = total
    core_delta = _core_delta()
    need(not core_delta['noun_hits'],
         'core delta noun/shortcut hits: ' + repr(core_delta['noun_hits']))
    return dict(frozen=frozen, inherit_all=inherit_digest, groups=groups,
                counts=counts, core_delta=core_delta)


def main():
    args = sys.argv[1:]
    if args not in ([], ['--write']):
        raise SystemExit('usage: verify.py [--write]')
    flags = ['-B'] + (['-O'] if sys.flags.optimize else [])
    first = _collect(flags)
    evidence = {'sources': _sources(), 'result': first}
    encoded = (json.dumps(evidence, sort_keys=True, indent=2,
                          ensure_ascii=False, allow_nan=False) + '\n').encode('utf-8')
    target = HERE / 'evidence.json'
    if args == ['--write']:
        target.write_bytes(encoded)
    else:
        need(target.is_file(), 'evidence.json missing')
        need(target.read_bytes() == encoded, 'evidence.json mismatch')
    for name in ('regression', 'confront', 'priority'):
        c = first['counts'][name]
        print(f"{name} cases={c['cases']} cuts={c['cuts']} "
              f"replays={c['replays']} distinct={c['distinct']}")
    c = first['counts']['total']
    print(f"total cases={c['cases']} cuts={c['cuts']} "
          f"replays={c['replays']} distinct={c['distinct']}")
    print('inherit_all=' + first['inherit_all'])
    print('core_delta_noun_hits=' + str(len(first['core_delta']['noun_hits'])))
    print('json_sha256=' + sha(compact(evidence)))
    print('file_sha256=' + sha(encoded))


if __name__ == '__main__':
    main()
