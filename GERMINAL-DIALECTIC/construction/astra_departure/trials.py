from copy import deepcopy
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import encounters
from encounters import SCENE, prepare, exchange, alone, follow
from bridge import M, R
from germ import digest
import support

FIVE = ('+5/-5',)
SIX = ('+6/-6',)


def _means(person):
    return tuple(sorted(person.germ.means(tuple(person.germ.centers))))


def _run(replays, *, practice='practice', watch=True, first=None, second=None,
         minutes=30):
    w = prepare(practice=practice, watch=watch)
    outside = {k: tuple(v.marks) for k, v in sorted(w.surfaces.items())
               if k.startswith('outside')}
    r_prepare = _means(w.people[R])
    first_result = exchange(w, 'first', **(first or {}))
    second_result = exchange(w, 'second', **(second or {}))
    means = {M: _means(w.people[M]), R: _means(w.people[R])}
    logs = {M: digest(w.people[M].log), R: digest(w.people[R].log)}
    states = {M: digest(w.people[M].state()), R: digest(w.people[R].state())}
    private = deepcopy(w)
    private_result = alone(private)
    shared_result = follow(w, pair=SCENE['short'], minutes=minutes)
    replays.extend(support.replays(private))
    replays.extend(support.replays(w))
    return dict(outside=outside, first=first_result, second=second_result,
                alone=private_result, follow=shared_result,
                means=means, r_means_prepare=r_prepare, logs=logs,
                states=states)


def _no_new_private(obs, live, label):
    support.need(obs['alone']['answer'] is None and obs['alone']['marks'] == (),
                 label + ' alone none')
    support.need(FIVE not in obs['means'][M], label + ' M no five')
    support.need('19/5' not in obs['follow']['attempt'],
                 label + ' follow no five offer')
    support.need(obs['states'][M] != live['states'][M],
                 label + ' M state differs')


def trials():
    cases, replays = {}, []

    live = _run(replays)
    cases['live'] = live
    e1, e2 = live['first'], live['second']
    f30, al = live['follow'], live['alone']
    support.need(e1['start'] == ('18/24', '28/14'), 'live first start')
    support.need(e1['reply'] == ('33/9',), 'live first reply')
    support.need(e1['attempt'] == () and e1['issued'] == (),
                 'live first M silent')
    support.need(e1['seen'] == ('33/9',)
                 and e1['marks'] == ('18/24', '28/14', '33/9'),
                 'live first marks')
    support.need(e2['start'] == ('19/23', '29/13'), 'live second start')
    support.need(e2['reply'] == ('34/8',), 'live second reply')
    support.need(e2['attempt'] == ('39/3',) and e2['issued'] == ('39/3',),
                 'live second M issues')
    support.need(e2['marks'] == ('19/23', '29/13', '34/8', '39/3'),
                 'live second marks')
    support.need(al['answer'] == (25, 6)
                 and al['marks'] == ('16/9', '21/4'),
                 'live alone 25 in 6 via 21/4')
    support.need(f30['attempt'] == ('14/10', '19/5')
                 and f30['issued'] == ('14/10', '19/5'),
                 'live follow M offers 14/10 19/5')
    support.need(f30['reply'] == ('24/0',)
                 and f30['product'] == ('14/10', '19/5', '24/0'),
                 'live follow R completes 24/0')
    support.need(f30['sold'] is False and f30['purse'] == 1800
                 and f30['house'] == 1200, 'live follow no sale purse house')

    m40 = _run(replays, minutes=40)
    cases['minutes_40'] = m40
    f40 = m40['follow']
    support.need(m40['first'] == e1 and m40['second'] == e2,
                 'minutes 40 same exchange')
    support.need(f40['attempt'] == f30['attempt']
                 and f40['issued'] == f30['issued']
                 and f40['reply'] == f30['reply'],
                 'minutes 40 same offer reply')
    support.need(f40['product'] == f30['product'], 'minutes 40 same marks')
    support.need(f40['sold'] is True and f40['purse'] == 1950
                 and f40['house'] == 1300, 'minutes 40 sale')

    wf = _run(replays, watch=False)
    cases['watch_false'] = wf
    support.need(wf['outside'] == live['outside'],
                 'watch false outside marks same')
    support.need(FIVE in wf['r_means_prepare'] and FIVE in wf['means'][R],
                 'watch false R still has five')
    support.need(wf['first']['reply'] == ('38/4',),
                 'watch false familiar tens on first')
    support.need(wf['first']['reply'] != e1['reply'],
                 'watch false first not five')
    _no_new_private(wf, live, 'watch false')

    oth = _run(replays, practice='other')
    cases['other'] = oth
    support.need(SIX in oth['r_means_prepare'] and SIX in oth['means'][R],
                 'other R six')
    support.need(FIVE not in oth['r_means_prepare']
                 and FIVE not in oth['means'][R],
                 'other R cannot split ten into five')
    support.need(oth['first']['reply'] == ('38/4',),
                 'other first familiar ten')
    support.need(oth['first']['reply'] != e1['reply'], 'other first no five')
    _no_new_private(oth, live, 'other')

    inv = _run(replays, first={'visible': False})
    cases['first_visible_false'] = inv
    support.need(inv['first']['seen'] == (), 'first invisible seen empty')
    support.need(inv['first']['reply'] == e1['reply']
                 and inv['first']['marks'] == e1['marks'],
                 'first invisible material same')
    support.need(inv['second']['reply'] == e2['reply'],
                 'first invisible second reply')
    support.need(inv['second']['attempt'] == ()
                 and inv['second']['issued'] == (),
                 'first invisible M silent at second')
    _no_new_private(inv, live, 'first visible false')

    m15 = _run(replays, second={'minutes': 15})
    cases['second_minutes_15'] = m15
    s15 = m15['second']
    support.need(s15['reply'] == e2['reply'], 'second 15 R reply')
    support.need(s15['attempt'] == ('39/3',), 'second 15 attempt 39/3')
    support.need(s15['issued'] == () and s15['remaining'] == 0,
                 'second 15 blocked no issue')
    support.need(s15['marks'] == ('19/23', '29/13', '34/8'),
                 'second 15 marks')
    _no_new_private(m15, live, 'second minutes 15')

    rep = _run(replays, second={'pair': SCENE['first']})
    cases['repeated_beginning'] = rep
    srep = rep['second']
    support.need(srep['start'] == e1['start'] and srep['reply'] == e1['reply'],
                 'repeated beginning start reply')
    support.need(srep['marks'] == e1['marks'], 'repeated beginning marks')
    support.need(srep['attempt'] == () and srep['issued'] == (),
                 'repeated beginning M silent')
    _no_new_private(rep, live, 'repeated beginning')

    fr = _run(replays, first={'playback': ('33/9',)},
              second={'playback': ('33/9',)})
    cases['frozen_playback'] = fr
    support.need(fr['first']['reply'] == () and fr['second']['reply'] == (),
                 'frozen playback bypass R')
    support.need(fr['first']['seen'] == ('33/9',)
                 and fr['second']['seen'] == ('33/9',),
                 'frozen playback seen')
    support.need(fr['first']['marks'] == ('18/24', '28/14', '33/9'),
                 'frozen playback first legal')
    support.need(fr['second']['marks'] == ('19/23', '29/13', '33/9'),
                 'frozen playback second legal')
    support.need(fr['first']['attempt'] == () and fr['first']['issued'] == ()
                 and fr['second']['attempt'] == ()
                 and fr['second']['issued'] == (),
                 'frozen playback M silent')
    _no_new_private(fr, live, 'frozen playback')

    ex = _run(replays, first={'playback': e1['reply']},
              second={'playback': e2['reply']})
    cases['exact_adapted'] = ex
    support.need(e1['reply'] == ('33/9',) and e2['reply'] == ('34/8',),
                 'exact source adapted')
    support.need(ex['first']['reply'] == () and ex['second']['reply'] == (),
                 'exact playback bypass R')
    support.need(ex['first']['marks'] == e1['marks']
                 and ex['second']['marks'] == e2['marks'],
                 'exact adapted material same')
    support.need(ex['first']['seen'] == e1['seen']
                 and ex['second']['seen'] == e2['seen'],
                 'exact adapted seen same')
    support.need(ex['second']['attempt'] == e2['attempt']
                 and ex['second']['issued'] == e2['issued'],
                 'exact adapted M second same')
    support.need(ex['logs'][M] == live['logs'][M],
                 'exact adapted M log digest same')
    support.need(ex['states'][M] == live['states'][M],
                 'exact adapted M state digest same')
    support.need(ex['logs'][R] != live['logs'][R],
                 'exact adapted R log differs')
    support.need(ex['states'][R] != live['states'][R],
                 'exact adapted R state differs')
    support.need(ex['alone'] == al, 'exact adapted alone same live')
    support.need(ex['follow'] == f30, 'exact adapted follow same live')

    sh = _run(replays, first={'pair': SCENE['shifted']})
    cases['shifted_live'] = sh
    support.need(sh['first']['start'] == ('17/24', '27/14'),
                 'shifted live start')
    support.need(sh['first']['reply'] == ('32/9',), 'shifted live adapts')
    support.need(sh['first']['reply'] != e1['reply'],
                 'shifted live not frozen old')
    support.need(sh['first']['seen'] == ('32/9',)
                 and sh['first']['marks'] == ('17/24', '27/14', '32/9'),
                 'shifted live marks')
    support.need(sh['first']['attempt'] == () and sh['first']['issued'] == (),
                 'shifted live M silent')

    return cases, replays
