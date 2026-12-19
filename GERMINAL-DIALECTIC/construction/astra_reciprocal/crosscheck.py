"""Isolated reciprocal crosscheck against the unmodified SMR fixtures and checks."""
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SMR = HERE.parent / 'astra_smr'
R102 = HERE.parent / 'astra_r102'
HEX = re.compile(r'[0-9a-f]{64}').fullmatch

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import reciprocal

sys.modules['interval'] = reciprocal
if str(R102) not in sys.path:
    sys.path.append(str(R102))
if str(SMR) in sys.path:
    sys.path.remove(str(SMR))
sys.path.insert(0, str(SMR))
import checks as smr_checks


def need(condition, label):
    if not condition:
        raise ValueError(label)


def norm(value):
    return json.loads(json.dumps(value, ensure_ascii=False, allow_nan=False,
                                 sort_keys=True))


def _sha(value):
    raw = json.dumps(value, ensure_ascii=False, allow_nan=False,
                     sort_keys=True, separators=(',', ':')).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()


def _module_path(module):
    path = getattr(module, '__file__', None)
    return None if path is None else str(Path(path).resolve())


def _imports():
    need(Path(_module_path(reciprocal)) == (HERE / 'reciprocal.py').resolve(),
         'reciprocal import collision')
    for name in ('Participant', 'Result', 'View', 'point', 'axes'):
        need(hasattr(reciprocal, name), 'reciprocal missing ' + name)
    need(sys.modules.get('interval') is reciprocal, 'interval substitution')
    need(Path(_module_path(smr_checks)) == (SMR / 'checks.py').resolve(),
         'checks import collision')
    smr_interval = str((SMR / 'interval.py').resolve())
    r102_checks = str((R102 / 'checks.py').resolve())
    loaded = {_module_path(m) for m in list(sys.modules.values())}
    need(smr_interval not in loaded, 'original interval imported')
    need(r102_checks not in loaded, 'R102 checks imported')
    return dict(
        reciprocal=Path(_module_path(reciprocal)).relative_to(HERE.parent).as_posix(),
        interval=Path(_module_path(sys.modules['interval'])).relative_to(HERE.parent).as_posix(),
        checks=Path(_module_path(smr_checks)).relative_to(HERE.parent).as_posix(),
        interval_is_reciprocal=sys.modules['interval'] is reciprocal,
        r102_checks_loaded=False,
        original_interval_loaded=False,
    )


def _validate(actual, expected):
    actual, expected = norm(actual), norm(expected)
    need(set(actual) == {'cases', 'probes', 'cuts', 'replays'}, 'run keys')
    need(len(actual['cases']) == 11, '11 cases')
    need(len(actual['probes']) == 3, '3 probes')
    need(actual['cases'] == expected['cases'], 'cases differ')
    need(actual['probes'] == expected['probes'], 'probes differ')
    need(set(actual['cuts']) == set(expected['cuts']), 'cut names differ')
    need(len(actual['cuts']) == 10, '10 cuts')
    need(len(actual['replays']) == 51, '51 replays')
    digest_keys = ('before', 'removed', 'restored', 'start', 'cut_start',
                   'finish', 'restored_finish')
    for name, cut in actual['cuts'].items():
        ref = expected['cuts'][name]
        need(set(cut) == set(ref), name + ' shape')
        for key in digest_keys:
            need(isinstance(cut[key], str) and HEX(cut[key]) is not None,
                 name + ' digest ' + key)
        need(cut['intact_observation'] == ref['intact_observation'],
             name + ' intact_observation')
        need(cut['cut_observation'] == ref['cut_observation'],
             name + ' cut_observation')
        need(cut['before'] == _sha(cut['intact_observation']),
             name + ' intact digest')
        need(cut['removed'] == _sha(cut['cut_observation']),
             name + ' cut digest')
        need(cut['before'] == cut['restored'], name + ' restored observation')
        need(cut['finish'] == cut['restored_finish'], name + ' restored poststate')
        need(cut['start'] != cut['cut_start'], name + ' cut prestate')
        need(cut['before'] != cut['removed'], name + ' cut observation hash')
        need(cut['intact_observation'] != cut['cut_observation'],
             name + ' cut observation')
    for index, pair in enumerate(actual['replays']):
        need(isinstance(pair, list) and len(pair) == 2, 'replay shape')
        need(isinstance(pair[0], str) and HEX(pair[0]) is not None,
             'replay digest')
        need(pair[0] == pair[1], 'replay differs %d' % index)
    return actual


def crosscheck():
    imports = _imports()
    actual = smr_checks.run()
    expected = json.loads((SMR / 'evidence.json').read_text(encoding='utf-8'))['result']
    actual = _validate(actual, expected)
    imports = _imports()
    return dict(
        imports=imports,
        checks=dict(
            cases_equal=True,
            probes_equal=True,
            cut_names_equal=True,
            intact_observations_equal=True,
            cut_observations_equal=True,
            restored_pre_post=True,
            different_cuts=True,
            live_equals_cold=True,
        ),
        counts=dict(
            cases=len(actual['cases']),
            probes=len(actual['probes']),
            cuts=len(actual['cuts']),
            replays=len(actual['replays']),
        ),
        cases=actual['cases'],
        probes=actual['probes'],
        cuts=actual['cuts'],
        replays=actual['replays'],
    )


if __name__ == '__main__':
    result = crosscheck()
    raw = json.dumps(result, ensure_ascii=False, allow_nan=False,
                     sort_keys=True, separators=(',', ':')).encode('utf-8')
    print('digest=%s cases=%d probes=%d cuts=%d replays=%d' % (
        hashlib.sha256(raw).hexdigest(),
        len(result['cases']), len(result['probes']),
        len(result['cuts']), len(result['replays']),
    ))
