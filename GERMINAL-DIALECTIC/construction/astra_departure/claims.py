"""Gather the independent histories and the surgical interventions."""
from trials import trials
from surgeries import surgeries
from controls import controls
from recursion import recursion
from encounters import M, R, prepare, exchange, alone
from support import need, replays as replay_people


def longer():
    """The very same final stroke can remain bound in a longer movement."""
    w = prepare()
    first = exchange(w, 'first')
    second = exchange(w, 'second', pair=(9, 33))
    private = alone(w)
    need(second['reply'] == ('24/18',) and second['issued'] == ('34/8', '39/3'),
         'larger movement')
    need(not private['marks'], 'unexpected independent part')
    return dict(first=first, second=second, private=private), replay_people(w)


def run():
    cases, replays = trials()
    checks, more = controls()
    smaller, continued = recursion()
    embedded, long_replays = longer()
    cuts = surgeries()
    live, still = cases['live'], cases['watch_false']
    need(still['r_means_prepare'] == live['r_means_prepare']
         and still['second']['issued'] == live['second']['issued']
         and still['follow']['reply'] == live['follow']['reply']
         and still['follow']['issued'] == ('14/10',), 'same means and endings')
    need(embedded['second']['marks'][-2:] == live['second']['marks'][-2:],
         'same last movement')
    for stage in ('first', 'second', 'alone'):
        need(checks['kernels']['current'][stage] == live[stage], 'kernel comparison')
    need(cases['first_visible_false']['logs'][R] == live['logs'][R]
         and cases['first_visible_false']['logs'][M] != live['logs'][M],
         'asymmetric reception')
    for name, stage in (('r_outside_contact', 'first'), ('m_seeing_reply', 'second'),
                        ('m_exercise_alone', 'alone'), ('m_exercise_follow', 'follow')):
        need(cuts[name]['intact_observation'] == live[stage], 'cut baseline ' + name)
    histories = {**cases, **checks, 'further': smaller, 'embedded': embedded}
    if len(histories) != len(cases) + len(checks) + 2:
        raise ValueError('duplicate history')
    return dict(cases=histories, cuts=cuts,
                replays=replays + more + continued + long_replays)
