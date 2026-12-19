"""Doc29 proof rerun with the reopened participant and two changed expectations."""
from copy import deepcopy
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'astra_nucleus'

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import nucleus
import surfaces


def need(value, label):
    if not value:
        raise ValueError(label)


def norm(value):
    return json.loads(json.dumps(value, sort_keys=True, ensure_ascii=False))


def check_origins():
    need(Path(nucleus.__file__).resolve() == (HERE / 'nucleus.py').resolve(),
         'nucleus origin')
    need(Path(surfaces.__file__).resolve() == (HERE / 'surfaces.py').resolve(),
         'surfaces origin')
    need(Path(life.__file__).resolve() == (PREVIOUS / 'life.py').resolve(),
         'life origin')
    for name, module in (('histories', histories), ('removals', removals),
                         ('again', again), ('rival', rival),
                         ('passage_test', passage_test)):
        need(Path(module.__file__).resolve()
             == (PREVIOUS / (name + '.py')).resolve(), name + ' origin')
    need(life.nucleus is nucleus, 'life nucleus')
    need(histories.Participant is nucleus.Participant, 'histories Participant')
    need(life.departure.Participant is nucleus.Participant,
         'departure Participant')
    need(passage_test.life.nucleus is nucleus, 'dial life nucleus')
    forbidden = {(PREVIOUS / 'nucleus.py').resolve(),
                 (PREVIOUS / 'surfaces.py').resolve()}
    for module in list(sys.modules.values()):
        path = getattr(module, '__file__', None)
        if path is not None:
            need(Path(path).resolve() not in forbidden, 'predecessor kernel imported')


if str(PREVIOUS) not in sys.path:
    sys.path.insert(0, str(PREVIOUS))
import life
import histories
import removals
import again
import rival
import passage_test


def _dial_run():
    out, pairs = {}, []
    for label, separate, extra, rename in (
            ('unvaried', False, False, False),
            ('one', False, False, False), ('two', False, True, False),
            ('elsewhere', True, False, False), ('renamed', False, False, True)):
        w, uses = passage_test.build(separate, varied=label != 'unvaried')
        s = passage_test.device(2, extra, rename)
        before = deepcopy(w)
        private = deepcopy(s).turn(before, 'p', s.start, alone=True, sound='away')
        a = s.turn(w, 'p', s.start)
        out[label] = dict(uses=uses, attempt=a.motion.target, issued=a.issued,
                          through=a.motion.parents, private=private.issued)
        pairs.extend(passage_test.replays(w))
        pairs.extend(passage_test.replays(before))
    full = tuple(passage_test.OBJECT['paths'][2])
    early = full[:passage_test.OBJECT['outlets'][2][0] + 1]
    need(all(v['private'] == full for v in out.values()), 'private ability')
    need(all(not a and not b for _, a, b in out['unvaried']['uses']),
         'first run had no uptake')
    need(out['one']['attempt'] == out['one']['issued'] == early,
         'stop at new position')
    need(out['one']['uses'][-1][2] == tuple(passage_test.OBJECT['sound']),
         'participation')
    need(out['two'] == out['one'], 'dial_two first reachable outlet')
    for name in ('renamed', 'elsewhere'):
        need(out[name]['uses'] == out['one']['uses'], name + ' history')
    for name in ('unvaried', 'renamed', 'elsewhere'):
        case = out[name]
        need(not case['attempt'] and not case['issued'], name + ' attempt')
        need(bool(case['through']) == (name == 'renamed'),
             name + ' historical constraint')
    return {'dial_' + key: value for key, value in out.items()}, pairs


def _both_details():
    w, _ = life.form(0)
    task = life.DATA['test']
    w.window()
    w.calculate(life.M, 'required', task)
    old = w.surfaces['required'].marks
    w.window({**w.free, life.M: 30})
    w.lay('loose', life.PAGE, *task)
    receipt = w.turn(life.M, 'loose', life.ROOM, private=True, cost=15)
    packet = w.people[life.M].packet()
    need(type(w.people[life.M]) is nucleus.Participant, 'actual Participant')
    return dict(old=old, attempt=receipt.motion.target, issued=receipt.issued,
                rivals=receipt.motion.rivals,
                contenders=receipt.motion.contenders, packet=packet)


def _check_both(cases):
    end = cases['both']['end']
    live = cases['live']['end']
    ordinary = norm(live['old'])
    condition = norm(live['issued'])
    need(ordinary[-1] == '56/8' and condition[-1] == '51/13',
         'both full alternatives')
    extra = _both_details()
    need(norm(end['old']) == ordinary, 'both ordinary old')
    need(norm(end['rivals']) == [ordinary, condition],
         'both exact full rivals')
    need(norm(end['issued']) == [ordinary[0]], 'both tied shared start issued')
    need(norm(extra['rivals']) == [ordinary, condition], 'motion full rivals')
    need(norm(extra['issued']) == [ordinary[0]], 'motion tied shared start')
    contenders = norm(extra['contenders'])
    need(len(contenders) == 2
         and sorted(contenders) == sorted([ordinary, condition]),
         'both contenders')
    packet = extra['packet']
    need(isinstance(packet, dict), 'both packet')
    need(sorted(norm(packet.get('contenders', [])))
         == sorted([ordinary, condition]), 'packet contenders')


def _check_histories(cases):
    live = cases['live']
    end = {k: v['end'] for k, v in cases.items()}
    a = end['live']
    need(a['old'][-1] == '56/8' and a['job'][0] == 64, 'original result')
    for name, case in cases.items():
        need(case['means'] == live['means'], name + ' practical means')
        for x, y in zip(live['meetings'], case['meetings'], strict=True):
            need((x['work'], x['job']) == (y['work'], y['job']), name + ' work')
        if name != 'unreachable':
            need((a['old'], a['job']) == (end[name]['old'], end[name]['job']),
                 name + ' original end')
    for name, marks, stop in (('live', ['29/13', '42/13'], '51/13'),
                              ('switched', ['19/23', '32/23'], '41/23')):
        events = [e for m in cases[name]['meetings'] for e in m['events']]
        need([e['mark'] for e in events if e['contribution']] == marks, name)
        need(sum(bool(e['blocked']) for e in events) == 2, name + ' gates')
        t = end[name]
        need(t['issued'] == t['attempt'] and t['issued'][-1] == stop and
             t['answer'][0] == stop and not t['sale'], name + ' endpoint')
    need(live['meetings'] == cases['outside']['meetings'], 'same exchange')
    for name in ('outside', 'unseen', 'no_reply', 'unreachable'):
        t = end[name]
        need(not t['attempt'] and not t['issued'] and t['sale'], name)
        need(bool(t['through']) == (name == 'unreachable'), name + ' constraint')
    need(end['short']['attempt'] == a['attempt'] and not end['short']['issued'],
         'attempt before exertion')
    for name in ('ample', 'absent'):
        need(end[name]['issued'] == a['issued'], name + ' movement')
    need(not end['absent']['answer'] and end['absent']['sale'] == a['sale'],
         'no promised answer')
    need(a['old'] in end['both']['rivals'] and
         a['issued'] in end['both']['rivals'], 'active alternatives')
    need(end['ample']['sale'] and end['ample']['purse'] - a['purse'] == 150 and
         end['ample']['house'] - a['house'] == 100, 'opportunity cost')


def run():
    check_origins()
    cases, pairs = histories.histories()
    _check_histories(cases)
    _check_both(cases)
    cuts = removals.removals()
    for name, record in cuts.items():
        need(record['intact_observation'] == cases['live']['end'], name)
    more, extra, p2 = again.again()
    dials, p3 = _dial_run()
    playback, link, p4 = rival.compare(cases['live']['meetings'])
    need(playback['actual']['end'] == cases['absent']['end'], 'same absence')
    result_cases = {**cases, **more, 'playback': playback, **dials}
    result_cuts = {**cuts, **extra, 'other_contact': link}
    replays = pairs + p2 + p3 + p4
    need(len(result_cases) == 20, '20 cases')
    need(len(result_cuts) == 5, '5 cuts')
    need(len(replays) == 68, '68 replays')
    for index, pair in enumerate(replays):
        need(len(pair) == 2 and pair[0] == pair[1], 'replay %d' % index)
    base = json.loads((PREVIOUS / 'evidence.json').read_text(encoding='utf-8'))
    need(norm(result_cuts) == base['proof']['cuts'], 'all five frozen cuts and states')
    expected_cases = base['proof']['cases']
    observed_cases = norm(result_cases)
    need(set(observed_cases) == set(expected_cases), 'case names')
    for name, expected in expected_cases.items():
        if name in ('both', 'dial_two'):
            continue
        need(observed_cases[name] == expected, 'baseline case ' + name)
    need(observed_cases['dial_two'] == observed_cases['dial_one'],
         'dial_two equals dial_one')
    both = observed_cases['both']['end']
    need(both['attempt'] == both['issued'] == ['16/48'] and
         both['answer'] == ['16/48', *life.F, '16/48'] and not both['sale'],
         'both paid the cost and exposed only the actual first mark')
    return dict(cases=result_cases, cuts=result_cuts, replays=replays)
