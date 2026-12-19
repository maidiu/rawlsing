"""Discriminations on what actually reached each participant and what followed."""
from histories import histories
from removals import removals
from support import need
import passage_test
import rival


def check(cases):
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
    for name in ('ample', 'absent', 'both'):
        need(end[name]['issued'] == a['issued'], name + ' movement')
    need(not end['absent']['answer'] and end['absent']['sale'] == a['sale'],
         'no promised answer')
    need(a['old'] in end['both']['rivals'] and
         a['issued'] in end['both']['rivals'], 'active alternatives')
    need(end['ample']['sale'] and end['ample']['purse'] - a['purse'] == 150 and
         end['ample']['house'] - a['house'] == 100, 'opportunity cost')


def run():
    from again import again
    cases, pairs = histories()
    check(cases)
    cuts = removals()
    for name, record in cuts.items():
        need(record['intact_observation'] == cases['live']['end'], name)
    more, extra, p2 = again()
    probes, p3 = passage_test.run()
    playback, link, p4 = rival.compare(cases['live']['meetings'])
    need(playback['actual']['end'] == cases['absent']['end'], 'same absence')
    return dict(cases={**cases, **more, 'playback': playback,
                       **{'dial_' + k: v for k, v in probes.items()}},
                cuts={**cuts, **extra, 'other_contact': link},
                replays=pairs + p2 + p3 + p4)
