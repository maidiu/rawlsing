"""Earlier openings, ordinary continuation, subordination and conflict."""
from formation import observe, expect, prepare


def evening(hand, bell, peer, end, closing, asked, delivered, worker, early):
    """Before clock-out one worker sees the cart and hears a bell. Later
    she can compare the finish to the clock. The prompt can precede
    discovery. Only an exercised and seen remedy informs its efficacy.
    """
    if peer:
        worker['prompt'] = peer
    over = end > closing
    if early:
        observe(worker['warning'], dict(load=hand, bell=bell), over)
    if over:
        observe(worker['means'], dict(request=asked), delivered)


def apprentice(paired=False, isolated=False, can_see=True, instructed=False):
    # Peer initiates the comparison. The worker practises both making
    # a request and proceeding without one. No instructor supplies p.
    w = dict(warning=[], means=[], prompt=None, instruction=instructed, prep=None)
    if instructed:
        return w
    for cart, chime, ask in [(True, True, True),(False, False,False),
                             (True, True, False),(True,False,True),(False,True,False)]:
        if paired and cart != chime:
            continue
        finish = 960 + 120*cart
        paid = finish if ask else 960
        evening(cart, chime, 'comparison', finish, 960, ask,
                None if isolated else paid == finish, w, can_see)
    return w


def prepare_closing(w, load=None, bell=None, prompt=None, order=False,
                    gaze=False, opening=False, named=False, slot=None):
    # A protected reopening cannot insert an observation of the discrepancy.
    if slot is not None:
        w['prep'] = None
    if w['instruction'] and order:
        return 'log'
    forecast = expect(w['warning'], dict(load=load, bell=bell))
    effective = (expect(w['means'], {'request': True}) is True and
                 expect(w['means'], {'request': False}) is False)
    if slot is not None and effective and (forecast or (prompt and prompt == w['prompt'])):
        w['prep'] = dict(slot=slot, inhibit=gaze and not opening,
                         anticipate=forecast is True)
    if not w['prep']:
        return None
    if w['prep'].get('spent'):
        return None
    if not opening and (gaze or w['prep']['inhibit']):
        if w['prep'].get('alerted'):
            return None
        w['prep']['alerted'] = True
        return 'relay'
    w['prep']['inhibit'] = False
    w['prep']['spent'] = True
    # Available operations write named evidence or request overlap through
    # the delegate. Here protecting a known coverer constrains the means.
    return 'request_overlap' if named else 'log'


def revise(signal, cards, reachable, signers, cash, boss_honors, veto, roster):
    """A knows which slot needs checking. B holds the work/clock pair.
    A signer can commit a finite guarantee. Management controls the clock.
    """
    lead = signal['slot'] if signal and 'A' in reachable else None
    visible = lead in cards and 'B' in reachable
    paid, worked = cards[lead] if visible else (None, None)
    difference = max(0, worked-paid) if visible else 0
    cost = difference*18//60
    available = (set(signers) & set(reachable)) - set(veto)
    # In this example any single independent signer can bind a guarantee.
    pledged = cost if available and cost and cash >= cost else 0
    clock_extension = difference if pledged and boss_honors else 0
    scheduled, actual = roster
    unpaid = max(0, actual - scheduled - clock_extension)*18//60
    # After the following handover, A and B together can document a
    # continuing shortfall even if C cannot bind the guarantee.
    filed = bool(unpaid and visible and difference)
    return dict(operative_minutes=difference, pledged=pledged,
                free=cash-pledged, clock_extension=clock_extension,
                next_unpaid=unpaid, signers=sorted(available), claims=int(filed))


def turns():
    """Earlier return to a shared turn depends, across separate histories,
    on variation, on being asked, or on neither. Only arrivals are seen.
    """
    result = []
    for rule in (0, 1, 2, 3):
        memory = []
        for changed, asked in [(0,0),(0,1),(1,0),(1,1)]:
            invited = [changed, asked, True, changed and asked][rule]
            observe(memory, dict(change=bool(changed), appeal=bool(asked)), invited)
        result.append(memory)
    return result


def rehearsal(memory, audible=True):
    # Same present actions. These are perceived differences, not labels
    # for which of them matters. The partner's response is contingent.
    outcomes = {}
    for volume in (1, 0):
        invited_to_help = bool(volume)
        variation_heard = not volume if audible else None
        outcomes[volume] = dict(change=variation_heard, appeal=invited_to_help)
    return dict(prior=memory, episodes=[outcomes[1], outcomes[0]])


def sing(history, options, underway=True):
    # Options supply a potential change to the means. No named future
    # outcome or goal tag. False leaves the other room, True takes it.
    loud, soft = history['episodes']
    return prepare(history['prior'],
                   {k: (loud if takes else soft) for k,takes in options.items()},
                   underway)
