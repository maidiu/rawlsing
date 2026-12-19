from passage import formation, batch, invitation, exchange, onwards
from support import need, replays

PLANS = {
    'full': ({}, {}, {}),
    'example': ({'watched': False}, {}, {}),
    'covered': ({}, {'witness': False}, {}),
    'absent': ({}, {'exercise': False}, {}),
    'two': ({'width': 2}, {}, {}),
    'unseen': ({'observed': False}, {}, {}),
    'no_school': ({'school': False}, {}, {}),
    'elsewhere': ({}, {}, {'company': ('quick tap',)}),
    'both_missed': ({'observed': False}, {'witness': False}, {}),
    'both_jobs': ({'observed': False}, {'witness': False}, {'machine': 40}),
    'interval': ({}, {}, {'gap': 180}),
}


def histories():
    cases, pairs = {}, []
    for name, (form, swap, later) in PLANS.items():
        w = formation(**form)
        b = batch(w)
        q = invitation(w)
        m, r = exchange(w, **swap)
        marks = w.surfaces['shared'].marks
        f = onwards(w, **later)
        pairs.extend(replays(w))
        cases[name] = dict(batch=b, first=q, offer=m, exercise=r,
                           marks=marks, later=f)
    for name, c in cases.items():
        need(c['batch'] == dict(accepted=11, redone=1, purse=1800,
                                house=1200), f'{name}: batch')
        need(c['first'] == (42, 29), f'{name}: first')
        need(c['later']['calc'][0] == 24, f'{name}: calc answer')
    full = cases['full']
    need(full['offer'] == ('23/19',), 'full: offer')
    need(full['exercise'] == ('33/9',), 'full: exercise')
    need(full['later']['calc'][1] == 6, 'full: calc minutes')
    need(full['later']['mariam'] == ('13/32', '23/22'), 'full: mariam')
    need(full['later']['notebook'][0] == 51, 'full: notebook')
    for name in ('example', 'no_school'):
        c = cases[name]
        need(not c['offer'], f'{name}: no offer')
        need(not c['later']['mariam'], f'{name}: no mariam')
        need(c['later']['calc'][1] == 20, f'{name}: calc minutes')
    c = cases['covered']
    need(c['exercise'] == full['exercise'], 'covered: exercise')
    need(c['marks'] == full['marks'], 'covered: marks')
    need(c['later']['calc'] == full['later']['calc'], 'covered: calc')
    need(not c['later']['mariam'], 'covered: no mariam')
    need(c['later']['rima'] == ('13/32',), 'covered: rima')
    need(c['later']['sales'] == (False, True), 'covered: sales')
    c = cases['absent']
    need(c['marks'] == full['marks'], 'absent: marks')
    need(not c['exercise'], 'absent: exercise')
    need(not c['later']['mariam'], 'absent: no mariam')
    need(c['later']['calc'][1] == 20, 'absent: calc minutes')
    c = cases['two']
    need(c['offer'] == ('23/19', '33/9'), 'two: offer')
    need(c['marks'] == full['marks'], 'two: marks')
    need(not c['exercise'] and c['later']['calc'] == (24, 20), 'two: no step remains')
    need(not c['later']['mariam'] and not c['later']['notebook'], 'two: no reprise')
    need(full['later']['sales'] == (False, False), 'full: work displaced')
    need(full['later']['salwa'] == ('5', '9'), 'full: earlier generation')
    c = cases['unseen']
    need(not c['later']['salwa'], 'unseen: no salwa')
    need(c['later']['sales'] == (True, False), 'unseen: sales')
    need(not cases['elsewhere']['later']['mariam'], 'elsewhere: no mariam')
    need(cases['interval']['later']['mariam'] == full['later']['mariam'],
         'interval: mariam')
    late = cases['covered']['later']
    early = cases['both_missed']['later']
    extra = cases['both_jobs']['later']
    need(late['attempted'] == early['attempted'] == extra['attempted'] ==
         ('23/22',), 'same attempted reply')
    need(not late['reply'] and early['reply'] and not extra['reply'], 'time spent')
    need(early['further'] == ('33/12', '43/2'), 'renewed exercise')
    need(early['sales'] == (True, False) and extra['sales'] == (True, True),
         'actual contention')
    need((early['house'], early['purse']) == (1450, 1800) and
         (late['house'], late['purse']) == (1300, 1950) and
         (extra['house'], extra['purse']) == (1550, 1950), 'cash custody')
    return cases, pairs
