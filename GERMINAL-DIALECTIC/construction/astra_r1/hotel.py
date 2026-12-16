"""A fictional hotel. Minutes, admissions and transfers are different things."""
from formation import observe, prepare, require, subsets

FILE, BURN = 'submit', 'destroy'
PAPER, RELAY = 'record', 'relay'


def shift_history(van_gate, mask=False):
    """Old nights. An extension voucher releases a paid relief worker.
    Alternatively a swap brings the relief worker. Exactly one route
    was available on this assignment. Everyone still completes every job.
    What the closer lives is whether she catches the van after handover.
    """
    history = []
    for certified, swap in [(True, True), (False, True), (True, False), (True, True)]:
        relief = (certified and van_gate == PAPER) or (swap and van_gate == RELAY)
        departure = 10 if relief else 30
        observe(history, {PAPER: certified, RELAY: swap},
                None if mask and not (swap and certified) else departure <= 15)
    return history


def fresh():
    return dict(minutes={'Salma': 180}, employer_paid={}, employer_savings=54,
                mutual_paid={}, fund=15, status='sole', fired=[], claims=[],
                subjects=['Rosa', 'Tariq'], accepted=[], loss=[], breaches=[])


def arrears(w, worker):
    return w['minutes'][worker]*18//60 - w['employer_paid'].get(worker, 0)


def pay(w, worker, amount, source):
    require(type(amount) is int and amount > 0, 'positive dollars')
    if source == 'dues':
        require(w['fund'] >= amount, 'finite fund')
        w['fund'] -= amount
        key = 'mutual_paid'
    else:
        require(source == 'employer' and amount <= arrears(w, worker), 'invalid payment')
        w['employer_savings'] -= amount
        key = 'employer_paid'
    w[key][worker] = w[key].get(worker, 0) + amount


def vote(members, labels=(FILE, BURN), active=True):
    # The opposed duties are present on BOTH ballots of EVERY informed member.
    f, b = labels
    require(f != b, 'two dispositions')
    offers = {f: {PAPER: True, RELAY: False}, b: {PAPER: False, RELAY: True}}
    decisions = {}
    for person, history in members.items():
        res = prepare(history, offers, active)
        res['conflicts'] = {k: {'sustain': [c for c in state if state[c]],
                                'sacrifice': [c for c in state if not state[c]]}
                            for k, state in offers.items()}
        decisions[person] = res
    return decisions


def settle(world, electorate, decisions, labels=(FILE, BURN), retaliate=True):
    require(set(decisions) == set(electorate) and len(set(electorate)) == len(electorate),
            'invalid roll')
    if world['status'] != 'sole':
        return 'spent'
    f, b = labels
    choices = [d['selected'] for d in decisions.values()]
    require(all(c in (f, b, None) for c in choices), 'unknown ballot')
    majority = len(electorate)//2 + 1
    if choices.count(f) >= majority:
        world['status'] = 'filed'
        world['claims'].append('Salma')
    elif choices.count(b) >= majority:
        world['status'] = 'destroyed'
    else:
        # Stipulation of this forced scene. The records desk takes custody
        # at closing. No valid claim is lodged by that act.
        world['status'] = 'seized'
    if world['status'] != 'filed':
        world['loss'].append(PAPER)
    if world['status'] != 'destroyed':
        world['breaches'].extend(world['subjects'])
        if retaliate:
            world['fired'].extend(world['subjects'])
            world['loss'].append(RELAY)
    return world['status']


def learn_loss(worker, sought, still_possible, seen_by_worker):
    """Keep the demands that came apart together, provided the worker
    actually witnessed the failure. No menu of future designs is supplied.
    """
    if seen_by_worker and set(sought) - set(still_possible):
        worker['repairs'].append(sorted(sought))


def proves(log):
    # A fictional pay office accepts two independent non-claimant attestations.
    essential = {'worker','day','out','end','w1','w2'}
    if not essential <= log.keys() or len({log['w1'],log['w2'],log['worker']}) != 3:
        return 0
    return max(0, log['end'] - log['out'])*18//60


def matches(log, roster):
    # Available keys and the adversary's roster are separate. In this
    # small world the roster is complete, with one actual coverer per trace.
    keys = {'cover','day','zone','end'} & log.keys()
    return {r['cover'] for r in roster if all(r[k] == log[k] for k in keys)}


def exposed(logs, roster):
    # Caller stipulates the traces are known to share a coverer.
    if not logs:
        return []
    possible = set.intersection(*(matches(log, roster) for log in logs))
    return sorted(possible) if len(possible) == 1 else []


def design(worker, raw, perceived_roster, linked=()):
    """Enumerate field projections after a failed joint undertaking.
    Before it, only the inherited operation is available. Refuse an
    ambiguous minimum instead of returning the first enumerated choice.
    """
    if not worker['repairs']:
        return dict(raw)
    required = set().union(*worker['repairs'])
    options = []
    for keys in subsets(raw):
        if options and len(keys) > len(options[0]):
            break
        log = {k: raw[k] for k in keys}
        if PAPER in required and proves(log) != proves(raw):
            continue
        if RELAY in required and (not matches(log, perceived_roster)
                                 or exposed([*linked, log], perceived_roster)):
            continue
        options.append(log)
    return options[0] if len(options) == 1 else None


def produce(crew, raw, public, actual, linked=()):
    """Repeat the same full-roll majority rule on instrument proposals.
    No proposal means no new record, not a secure proof.
    """
    proposals = [design(w, raw, public, linked) for w in crew.values()]
    log = next((p for p in proposals if p and proposals.count(p) > len(crew)//2), None)
    return dict(fields=sorted(log or {}), dollars=proves(log or {}),
                exposed=exposed([*linked, log], actual) if log else [],
                proposals={k: sorted(p or {}) for k,p in zip(crew,proposals)})
