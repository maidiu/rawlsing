"""David/Nathan Beat 2 (`gated-while-underway`) & Tip-manufactured unconscious closure (13 §7, 18 §VII).

1. Unguarded 'song' (parable/symphony) wakes Center 2 at place='hold'.
2. Immediately confronting guarded 'brass' at place='hold' triggers a mid-course
   gate collision (`m.blocked` + `m.parents`) which NOW opens `Person.packet()`
   without loosening the `{'packet', 'take'}` proposal contract (`gate=True` still rejected).
3. Two divergent historical consequences from the very same clash packet:
   - Breakthrough ("Thou art the man"): exercising the focal composition into
     `('brass', 'witness')` without new compression opens a selective `gate.exception`
     (whereas an unperformed `busy=True` attempt or external `substitution` leaves
     `('brass', 'witness')` closed).
   - Tip-manufactured closure ("Conscious defense manufactures future unconscious
     incapacity to recognize"): exercising a costly defensive focal act into
     `('song', 'suspect')` under load=20 crystallizes a real `Gate` on `'suspect'`,
     subsequently blocking `'song' + 'suspect'` automatically inside `Germ.register()`
     before focal awareness (`packet() is None` when cold).
"""
from copy import deepcopy
from checks import check, cold, fork
from fixture import A, F, center, prior, view
from germ import digest
from world import World


def parable():
    w = World(A)
    prior(w, A)
    # Acute compression gates 'brass' on Center 2.
    w.step(A, view('brass', 'hold', matter=('zz',)), load=15)
    # Beat 1 (Nathan's parable / wordless symphony): unguarded 'song' wakes Center 2 at 'hold'.
    r_parable = w.step(A, view('song', 'hold', matter=('oo',)))
    check(r_parable.issued == ('oo',) + F + ('oo',), 'parable failed to wake center')
    # Beat 2 ("Thou art the man"): guarded 'brass' confronts the active genealogy at 'hold'.
    r_clash = w.step(A, view('brass', 'hold', matter=('pp',)))
    check(not r_clash.issued and r_clash.motion.blocked and r_clash.motion.parents,
          'no mid-course gate clash')

    packet = w.people[A].packet()
    check(packet is not None and packet.get('blocked') == [2],
          'gated-while-underway failed to open packet')
    proposal = dict(packet=digest(packet), take=[[packet['at'], 0, 1], [r_parable.ref, 1, 4]])

    # Verify `gate=True` is STILL strictly rejected with zero state mutation.
    before = digest(w.state())
    try:
        w.step(A, view('distant', 'hold'), proposal=dict(proposal, gate=True))
        raise RuntimeError('gate opcode should be rejected')
    except ValueError:
        check(digest(w.state()) == before, 'mutated on rejected gate opcode')

    # --- Branch A: Self-implicating breakthrough into ('brass', 'witness') ---
    w_open = deepcopy(w)
    w_busy = deepcopy(w)
    w_sub = deepcopy(w)
    v_witness = View_with_milieu = view('brass', 'hold', milieu=('brass', 'witness'))
    r_break = w_open.step(A, v_witness, proposal=proposal)
    w_busy.step(A, v_witness, proposal=proposal, busy=True)
    w_sub.step(A, v_witness, substitution=r_break.issued)
    check(r_break.issued == ('pp',) + F, 'breakthrough utterance')

    def test_witness(s):
        return s.step(A, view('brass', 'later', milieu=('brass', 'witness'), matter=('ya',))).issued

    exc_cut = fork(
        w_open,
        lambda s: center(s, A).gates[0].exceptions.popitem(),
        lambda s, item: center(s, A).gates[0].exceptions.update([item]),
        test_witness,
    )
    check(exc_cut['whole'] == ('ya',) + F + ('ya',)
          and not exc_cut['cut']
          and not test_witness(w_busy)
          and not test_witness(w_sub)
          and not w_open.step(A, view('brass', 'later', matter=('ya',))).issued,
          'selective focal breakthrough vs busy/substitution/plain-brass')

    # --- Branch B: Tip-manufactured unconscious closure on ('song', 'suspect') ---
    w_close = deepcopy(w)
    w_close_busy = deepcopy(w)
    v_defend = view('song', 'hold', milieu=('song', 'suspect'))
    # Costly defensive policing exertion (load=20 > prior max 15) manufactures a Gate on 'suspect'.
    r_def = w_close.step(A, v_defend, proposal=proposal, load=20)
    w_close_busy.step(A, v_defend, proposal=proposal, load=20, busy=True)
    check(r_def.issued == ('pp',) + F and len(center(w_close, A).gates) == 2
          and len(center(w_close_busy, A).gates) == 1,
          'defensive tip exercise failed to manufacture gate')

    def probe_suspect(s):
        # Cold place='fresh' (no ongoing genealogy): unconscious registration is now closed!
        r_p = s.step(A, view('song', 'fresh', milieu=('song', 'suspect'), matter=('ya',)))
        return dict(issued=r_p.issued, registered=s.people[A].germ.register(r_p.view),
                    packet=s.people[A].packet())

    gate_cut = fork(
        w_close,
        lambda s: center(s, A).gates.pop(),
        lambda s, g: center(s, A).gates.append(g),
        probe_suspect,
    )
    check(not gate_cut['whole']['issued']
          and not gate_cut['whole']['registered']
          and gate_cut['whole']['packet'] is None
          and gate_cut['cut']['issued'] == ('ya',) + F + ('ya',)
          and probe_suspect(w_close_busy)['issued'] == ('ya',) + F + ('ya',),
          'tip-manufactured unconscious incapacity')

    return dict(
        packet=packet,
        proposal=proposal,
        breakthrough=exc_cut,
        manufactured_gate=gate_cut,
        replay_open=cold(w_open),
        replay_close=cold(w_close),
    )
