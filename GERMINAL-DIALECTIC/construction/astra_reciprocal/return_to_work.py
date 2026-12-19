"""Mariam after the joint exercise. No new past and no participant reset."""
import crosscheck  # pin the new participant before loading the original house
from passage import formation, batch, invitation, exchange, M, R, PAGE, CLOTH, DESK, DATA, FAC


def continuation(*, joint=True, witness=True, task=None):
    w = formation()
    batch(w)
    invitation(w)
    exchange(w, witness=joint)
    w.window()
    answer = w.calculate(R, 'notebook', task or DATA['tallies'][2])
    if answer is None:
        raise ValueError('no independent exercise')
    r = w.turn(M, 'notebook', DESK, moving=witness)
    return w, dict(calculation=answer, product=r.view.matter, movement=r.view.beside,
                   uptake=r.ref, through=r.motion.parents)


def subsequent(w, minutes=30):
    # A page remains beside the work. Salwa's earlier cue is absent.
    # A half hour can be spent on the new beginning or on a rush job.
    w.window({**w.free, M: minutes})
    w.lay('remnant', CLOTH, 5, 28)
    a = w.turn(M, 'remnant', (PAGE,) + DESK, cost=15)
    sold = w.piece(M, 'sale')
    w.wait(FAC['terms']['MARIAM']['lag'])
    return dict(attempt=a.motion.target, issued=a.issued, sold=sold,
                purse=w.purses[M], house=w.house, remaining=w.free[M])
