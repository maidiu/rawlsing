from contrasts import histories
from surgery import surgery
from household import FAC, DATA
from support import need
from limits import limits


def run():
    tasks = [FAC['events'][k] for k in ('E010305', 'E010410')]
    need(DATA['tallies'][:2] == [[t['x'], t['y']] for t in tasks], 'task drift')
    cases, a = histories()
    probes, b = limits()
    return dict(cases=cases, probes=probes, cuts=surgery(), replays=a + b)
