from life import form, turn, M
from support import cut, need


def _pop_center(world, field, target):
    germ = world.people[M].germ
    matches = []
    for center in germ.centers.values():
        entries = getattr(center, field)
        indices = [i for i, entry in enumerate(entries) if entry == target]
        if indices:
            matches.append((entries, indices))
    need(len(matches) == 1, 'center list is not unique')
    entries, indices = matches[0]
    need(len(indices) == 1, 'center entry is not unique')
    index = indices[0]
    entry = entries.pop(index)
    return lambda: entries.insert(index, entry)


def _pop_sheet(world):
    germ = world.people[M].germ
    found = [
        receipt for receipt in germ.history.values()
        if receipt.view.place == 'work-0'
        and receipt.issued
        and receipt.view.sample
    ]
    need(len(found) == 1, 'sheet receipt is not unique')
    return _pop_center(world, 'exercise', found[0].ref)


def _check(record):
    intact = record['intact_observation']
    removed = record['cut_observation']
    need(intact['issued'] and intact['issued'][-1] == '51/13',
         'intact issued does not end 51/13')
    need(not removed['attempt'], 'removed turn attempted')
    need(removed['old'] == intact['old'], 'old result changed')
    need(removed['job'] == intact['job'], 'job result changed')
    need(removed['sale'], 'sale did not follow cut')


def removals():
    out = {}
    w, meetings = form()
    at = meetings[0]['events'][1]['at']
    out['uses'] = cut(
        w, lambda world, target=at: _pop_center(world, 'uses', target), turn)
    _check(out['uses'])

    out['exercise'] = cut(
        w, lambda world, target=at: _pop_center(world, 'exercise', target), turn)
    _check(out['exercise'])

    out['sheet'] = cut(w, _pop_sheet, turn)
    _check(out['sheet'])
    return out
