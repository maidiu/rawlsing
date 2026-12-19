from copy import deepcopy

from life import form, turn, reopen, M, PAGE, ROOM
from support import replays, need, cut


def _remove_later_exercise(world, issued):
    person = world.people[M]
    found = []
    for center in person.germ.centers.values():
        for index, ref in enumerate(center.exercise):
            receipt = person.germ.history.get(ref)
            if receipt is None:
                continue
            if (receipt.view.place == 'required'
                    and tuple(receipt.view.beside) == ('56/8',)
                    and tuple(receipt.issued) == tuple(issued)):
                found.append((center.exercise, index, ref))
    need(len(found) == 1, 'expected a single later exercise')
    exercise, index, ref = found[0]
    exercise.pop(index)
    return lambda: exercise.insert(index, ref)


def _later_exercise_act(world):
    world.window()
    world.lay('new', PAGE, 18, 48)
    return world.turn(M, 'new', ROOM, cost=15).issued


def again():
    w, _ = form()
    e = turn(w, present=False)

    renewed_world = deepcopy(w)
    renewed = reopen(renewed_world, e)

    different_world = deepcopy(w)
    different = reopen(different_world, e, previous=True)

    missed_world = deepcopy(w)
    missed = reopen(missed_world, e, previous=True, visible=False)

    cases = {
        'renewed': renewed,
        'different': different,
        'missed': missed,
    }

    need(renewed['issued'][-1:] == ('53/13',), 'renewed ends 53/13')
    need(different['shown'] == ('56/8',), 'different shows 56/8')
    need(renewed['contribution'] and different['contribution'] == renewed['contribution'],
         'different M contribution differs from renewed')
    need(different['attempt'] == (), 'different attempts')
    need(missed['sounded'] == different['sounded'],
         'missed R sound differs from different')
    need(missed['contribution'] == (), 'missed M contribution')
    need(missed['attempt'][-1:] == ('53/13',), 'missed attempts to 53/13')

    pairs = []
    for branch in (renewed_world, different_world, missed_world):
        pairs.extend(replays(branch))

    def remove(world):
        return _remove_later_exercise(world, different['contribution'])

    later = cut(different_world, remove, _later_exercise_act)
    need(later['intact_observation'] == (), 'intact silent')
    need(later['cut_observation'][-1:] == ('53/13',), 'cut ends 53/13')
    cuts = {'later_exercise': later}

    other_world, _ = form()
    other = turn(other_world, task=(8, 43))
    need(other['issued'] == ('8/43', '18/33', '28/23', '38/13'),
         'other_means issued')
    need(len(other['rivals']) == 2, 'other_means two rivals')
    cases['other_means'] = other
    pairs.extend(replays(other_world))

    return cases, cuts, pairs
