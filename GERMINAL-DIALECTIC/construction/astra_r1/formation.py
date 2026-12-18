"""An observer learns from finite contrasts. Everything here is actor-local."""
from itertools import combinations


def require(ok, why):
    if not ok:
        raise ValueError(why)


def subsets(values):
    ordered = sorted(values)
    for n in range(len(ordered) + 1):
        yield from combinations(ordered, n)


def observe(memory, seen, later):
    """Only things distinguished before the return may enter 'seen'.
    Missing a return is different from experiencing a negative return.
    """
    if later is None:
        return
    require(all(type(v) is bool for v in seen.values()), 'binary register')
    if memory:
        require(seen.keys() == memory[0][0].keys(), 'changed observation alphabet')
    memory.append([dict(seen), bool(later)])


def hypotheses(memory):
    """All inclusion-minimal projections that separate observed opposites.
    Tiny exact, noiseless alphabets. Refuse inconsistent evidence. No guess
    for never-seen cells. Multiple sufficient readings may coexist.
    """
    if len({y for _, y in memory}) < 2:
        return []
    fits = []
    for keys in subsets(memory[0][0]):
        if any(set(used).issubset(keys) for used, _ in fits):
            continue
        table = {}
        for x, y in memory:
            cell = tuple(x[k] for k in keys)
            if table.setdefault(cell, y) != y:
                break
        else:
            fits.append((keys, table))
    return fits


def expect(memory, view):
    predictions = {table.get(tuple(view.get(k) for k in keys))
                   for keys, table in hypotheses(memory)}
    return predictions.pop() if len(predictions) == 1 else None


def prepare(memory, offers, underway=True):
    """An act that can resume an actual interrupted undertaking has precedence
    over one that cannot. No casting vote from name, order, multiplicity or
    ignorance. This is a proposed local precedence, not universal psychology.
    """
    possible = {name: expect(memory, state) if underway else None
                for name, state in offers.items()}
    live = [name for name, value in possible.items() if value is True]
    selected = live[0] if len(live) == 1 and None not in possible.values() else None
    return dict(selected=selected, forecast=possible,
                unresolved=[k for k, v in possible.items() if v is not False])


def take_turn(state, own, heard, pacer=0., withdrawal=False):
    """Borrow Carbon R1's discrepancy sensitization, ridge estimate and cap.
    Fix the observation boundary at action production as well as uptake.
    """
    x = own - pacer
    state['touches'] += int(withdrawal)
    if heard is None:
        state['last'] = None
        return own
    y = heard - pacer
    if state['last'] is not None:
        u, v = state['last']
        state['cross'] += (x-u)*(y-v)
        state['square'] += (x-u)**2
        state['s'] = max(-1., min(1.5, state['cross']/(1+state['square'])))
    state['last'] = [x, y]
    d = abs(y-x)
    state['g'] += max(0., .12*d/(d+4)*(.65-state['g']))
    return own + state['g'] * (heard-own)


def ear():
    return dict(g=0., s=0., last=None, touches=0, cross=0., square=0.)
