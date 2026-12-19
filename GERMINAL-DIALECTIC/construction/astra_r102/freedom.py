"""Endogenous key transfer, exceeding novelty, and the press-key contradiction (16 §IV–VII, 18 §VIII).

Zero caller-injected `pulse` at the test decision boundary:
1. Exceeding novelty: Noor uses her independent key + stock to print a novel core G
   ('mi', 're', 'do') inside the shared frame ('ash', ..., 'ash'). Salma extracts G
   via shared slot-skeleton recognition and begins acquiring G herself.
2. Surpassing history (History S): Because transferring the key ('elm') mediated
   Noor's novel G and expanded Salma's own powers, Salma subsequently transfers
   a restored key ('elm') endogenously — even when Salma has 0 paper stock of her
   own — enabling Noor to print G for third party Rana.
3. Monopolistic history (History M): When unmediated/transfer routes failed to return
   while 'oak' (commission) carried Salma's ongoing work forward under ('play', 'desk'),
   Salma endogenously withholds 'elm' and enforces 'oak' (commission), keeping the key
   and denying Rana public access.
4. Contradictory history (History C): One Salma carrying both active genealogies
   experiences live simultaneous rivalry (('oak',), ('elm',)) on the key, opening
   focal Person.packet(); surgical causal cuts to either contact flip her between
   releasing Noor and retaining monopoly.
"""
from copy import deepcopy
from checks import check, cold, without
from field import A, B, C, F, center, feed, view, x, y, z
from fixture import G, prior
from world import Press, World


def _base_salma_with_two_openings():
    """Salma masters F=('la','ti','so') across 'oak' and 'ash' while Noor holds G=('mi','re','do')."""
    w = World(A, B, C)
    prior(w, B, core=G)
    prior(w, C, core=F)
    w.press = Press(A, {A: 6, B: 3, C: 2}, {x: 'commission', y: 'open', z: 'transfer'})
    # Salma first develops her F opening with C via 'oak' and 'ash' before C leaves.
    w.press.operate(w, A, C, view(place='bench', milieu=('play', 'guarded'), pulse=(x,)))
    w.press.print(w, C, 0, view(place='type'))
    w.press.read(w, A, 0, view('brass', 'bench'))
    w.press.key = C
    w.press.operate(w, A, C, view(place='bench', milieu=('play', 'open_floor'), pulse=(y,)))
    w.press.print(w, C, 1, view(place='type'))
    w.press.read(w, A, 1, view('play', 'bench'))
    w.press.operate(w, A, C, view(place='bench', milieu=('play', 'guarded'), pulse=(x,)))
    w.press.print(w, C, 2, view(place='type'))
    r_master = w.press.read(w, A, 2, view('play', 'bench'))
    check(r_master.issued == F, 'Salma F mastery')
    w.press.key = A
    return w


def freedom():
    # --- History S & C setup: Salma transfers key ('elm') once; Noor independently prints novel G ---
    w = _base_salma_with_two_openings()
    w.press.operate(w, A, B, view(place='bench', milieu=('play', 'shared'), pulse=(z,)))
    check(w.press.key == B, 'initial transfer')
    # Noor uses her OWN stock and key to print her novel core G=('mi','re','do')!
    w.press.operate(w, B, A, view(place='store', pulse=(y,)))
    idx_g = len(w.press.sheets) - 1
    r_noor = w.press.print(w, B, idx_g, view(place='type'))
    check(r_noor.issued == (y,) + G + (y,), 'Noor novel print')
    # Salma reads Noor's novel sheet at 'bench' — extracting ('mi',) from G via shared skeleton!
    r_salma_g = w.press.read(w, A, idx_g, view('play', 'bench'))
    check(r_salma_g.issued == G[:1] and r_salma_g.motion.target == G,
          'Salma failed to apprehend Noor exceeding novelty')

    # --- Test 1 (Surpassing even at zero own paper stock): key returns to Salma, stock[A] = 0 ---
    surpass_zero = deepcopy(w)
    surpass_zero.press.key = A
    surpass_zero.press.stock[A] = 0

    def release_at_zero_stock(s):
        # ZERO pulse! Salma has 0 sheets of her own; only 'elm' (transfer) is materially available.
        r_op = s.press.operate(s, A, B, view(place='bench', milieu=('play', 'shared')))
        if s.press.key != B:
            return (r_op.issued, s.press.key, None)
        s.press.operate(s, B, C, view(place='store', pulse=(y,)))
        j = len(s.press.sheets) - 1
        s.press.print(s, B, j, view(place='type'))
        rana_read = s.press.read(s, C, j, view('play', 'hall'))
        return (r_op.issued, s.press.key, s.press.sheets[j].product, rana_read is not None)

    def clear_contacts(s):
        c = center(s, A)
        saved = c.contacts[:]
        del c.contacts[1:]
        return saved

    from checks import fork
    surpass_cut = fork(surpass_zero, clear_contacts,
                       lambda s, t: setattr(center(s, A), 'contacts', t),
                       release_at_zero_stock)
    check(surpass_cut['whole'] == ((z,), B, (y,) + G + (y,), True)
          and surpass_cut['cut'] == ((), A, None),
          'endogenous zero-stock key release causal cut')

    # --- Test 2 (History M — Monopolistic retention vs History S — Surpassing with full stock) ---
    # Complete G mastery in a branch so completion doesn't trivially pin one unfinished prefix:
    w_full = deepcopy(w)
    for _ in range(2):
        w_full.press.operate(w_full, B, A, view(place='store', pulse=(y,)))
        j = len(w_full.press.sheets) - 1
        w_full.press.print(w_full, B, j, view(place='type'))
        r_done = w_full.press.read(w_full, A, j, view('play', 'bench'))
    check(r_done.issued == G, 'Salma G mastery through Noor')
    w_full.press.key = A
    w_full.press.covered[:] = [y]  # Decision is strictly between 'oak' (commission) and 'elm' (transfer).

    # Under ('play', 'shared'), Salma endogenously chooses 'elm' (transferring key to Noor).
    s_choice = deepcopy(w_full)
    r_s = s_choice.press.operate(s_choice, A, B, view(place='bench', milieu=('play', 'shared')))
    check(r_s.issued == (z,) and s_choice.press.key == B, 'endogenous surpassing choice')

    # Under ('play', 'guarded') — or after monopolistic displacement where 'elm' is unavailable
    # under ('play', 'desk') and Salma advances via 'oak' — Salma endogenously chooses 'oak' (commission).
    m_choice = deepcopy(w_full)
    r_m = m_choice.press.operate(m_choice, A, B, view(place='bench', milieu=('play', 'guarded')))
    check(r_m.issued == (x,) and m_choice.press.key == A
          and m_choice.press.sheets[-1].delegate == B,
          'endogenous monopolistic commission choice')

    # --- Test 3 (History C — Live internal contradiction in neutral ('play',) milieu) ---
    c_world = deepcopy(w_full)

    def neutral_encounter(s):
        r_c = s.press.operate(s, A, B, view(place='bench', milieu=('play',)))
        return dict(issued=r_c.issued, rivals=r_c.motion.rivals, key=s.press.key)

    # Cut 'elm' contact (-1) -> collapses to pure monopoly ('oak'); cut 'oak' contacts -> collapses to ('elm').
    cut_transfer = without(c_world, lambda s: center(s, A).contacts, neutral_encounter, -1)
    check(not cut_transfer['whole']['issued']
          and set(cut_transfer['whole']['rivals']) == {(x,), (y,), (z,)}
          and cut_transfer['cut']['issued'] == (x,)
          and cut_transfer['cut']['key'] == A,
          'contradiction collapse to monopoly')

    def drop_oak(s):
        c = center(s, A)
        saved = c.contacts[:]
        c.contacts[:] = [i for i in saved
                         if s.people[A].germ.history[s.people[A].germ.history[i].motion.parents[0]].issued != (x,)]
        return saved

    from checks import fork
    cut_monopoly = fork(c_world, drop_oak, lambda s, t: setattr(center(s, A), 'contacts', t),
                        neutral_encounter)
    check(cut_monopoly['cut']['issued'] == (z,) and cut_monopoly['cut']['key'] == B,
          'contradiction collapse to key transfer')

    return dict(
        noor_novel_print=r_noor.issued,
        salma_novel_uptake=r_salma_g.issued,
        zero_stock_release=surpass_cut,
        surpassing_choice=r_s.issued,
        monopolistic_choice=r_m.issued,
        divided_salma_cut_transfer=cut_transfer,
        divided_salma_cut_monopoly=cut_monopoly,
        replay_surpass=cold(s_choice),
        replay_monopoly=cold(m_choice),
    )
