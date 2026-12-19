"""Conditional passages through one household. Actors never see the schedule."""
from household import House, S, M, R, FAC, DATA, PAGE, CLOTH, ORDER

# Situated audible cues, deliberately fallible. No hidden identifier reaches
# anyone. Swapping the person behind the same sounds is imperceptible here.
NEAR = ('soft tread',)
DESK = ('scraping stool',)


def prehistory(w, actor, medium, examples, *, width=1, moving=False):
    """Compressed prior. Supply a demonstration, never an exercised skill."""
    for lo, length, d in examples:
        key = f'old/{len(w.surfaces)}'
        s = w.lay(key, medium, lo, length)
        w.turn(actor, key, ('room hum',), begin=True)
        s.apply(tuple(str(lo + j*d) if medium == CLOTH else f'{lo+j*d}/{length-j*d}'
                      for j in range(1, width+1)))
        w.turn(actor, key, ('room hum',), moving=moving)


def formation(*, width=1, watched=True, observed=True, school=True,
              practice=None, offer='live'):
    w = House()
    prehistory(w, S, CLOTH, DATA['apprentice'], width=width, moving=True)
    for i, (lo, length) in enumerate(DATA['practice'] if practice is None else practice):
        k = f'pin/{i}'
        s = w.lay(k, CLOTH, lo, length)
        w.turn(M, k, NEAR, begin=True)
        if offer == 'live':
            w.turn(S, k, NEAR)
        elif offer == 'aligned':
            d = DATA['apprentice'][i][2]
            recorded = DATA['practice'][i][0]
            s.apply(tuple(str(recorded+j*d) for j in range(1, width+1)))
        else:
            raise ValueError('unknown exposure')
        w.turn(M, k, NEAR, moving=watched)
        if offer == 'live':
            w.turn(S, k, NEAR, moving=observed)
    if school:
        # Beside an earlier exercise book. No responsive return at this site.
        prehistory(w, M, PAGE, DATA['school'])
    # Rima already counts for herself. Supply a tiny unit exchange, then
    # require her own execution here and in every subsequent computation.
    prehistory(w, R, PAGE, [(3, 5, 1)])
    return w


def batch(w):
    """Reconstruct the first batch, including a slipped pin and a real redo."""
    w.window({a: FAC['machine'] for a in w.people})
    accepted = [w.piece(M, f'hem/{i}', slip=int(i == 3)) for i in range(ORDER['pieces'])]
    w.wait(1)
    w.window()
    redone = [w.piece(M, f'redo/{i}') for i, ok in enumerate(accepted) if not ok]
    w.wait(FAC['terms']['MARIAM']['lag'])
    return dict(accepted=sum(accepted), redone=sum(redone),
                purse=w.purses[M], house=w.house)


def invitation(w, pair=None):
    """The sum is already done. Supply only Rima's first public mark."""
    w.window()
    task = pair or DATA['tallies'][0]
    result = w.calculate(R, 'private/0', task)
    if result is None:
        raise ValueError('no completed work to bring')
    w.lay('shared', PAGE, *task)
    w.turn(R, 'shared', DESK, begin=True, cost=3)
    return result


def exchange(w, *, witness=True, exercise=True):
    """Cost of exposure and exercise from E010344 / E010347."""
    m = w.turn(M, 'shared', DESK, cost=FAC['events']['E010344']['minutes'])
    available = w.bodies[R].access
    if not exercise:
        w.bodies[R].access = False
    r = w.turn(R, 'shared', DESK, cost=FAC['events']['E010347']['minutes'])
    w.bodies[R].access = available
    # Lasting material remains visible even when the movement was missed.
    w.turn(M, 'shared', DESK, moving=witness)
    return (m.issued if m else ()), (r.issued if r else ())


def onwards(w, *, company=DESK, gap=2, machine=20):
    """Both older participants face a new surface before the same deadline."""
    w.wait(gap)
    w.window(machine=machine)
    calc = w.calculate(R, 'private/1', DATA['tallies'][1])
    # An actual second problem in the remaining private interval.
    notebook = w.calculate(R, 'private/2', DATA['tallies'][2])
    w.lay('fresh/cloth', CLOTH, 5, 28)
    s = w.turn(S, 'fresh/cloth', NEAR, cost=15)
    w.lay('fresh/page', PAGE, DATA['tallies'][0][0], DATA['tallies'][2][1])
    m = w.turn(M, 'fresh/page', company, cost=15)
    # Ownership gives first use. Both must attempt and have time to deliver.
    jobs = {S: 'rush/1', M: 'rush/2'}
    sold = {a: w.piece(a, jobs[a]) for a in sorted(jobs, key=lambda a: a != w.owner)}
    sales = sold[S], sold[M]
    r = w.turn(R, 'fresh/page', company, cost=8)
    # Either party can now be the one who started. An attempted return can
    # run up against time actually spent on a rush job. A second look at a
    # finished product alone never enters the other's unobserved exercise.
    back = w.turn(M, 'fresh/page', company, cost=15)
    again = w.turn(R, 'fresh/page', company, cost=8)
    cloth = w.turn(M, 'fresh/cloth', NEAR, cost=8)
    w.turn(S, 'fresh/cloth', NEAR, cost=15)
    w.wait(max(t['lag'] for t in FAC['terms'].values()))
    return dict(calc=calc, notebook=notebook, salwa=s.issued, mariam=m.issued,
                rima=r.issued, attempted=back.motion.target, reply=back.issued,
                further=again.issued, cloth=cloth.issued, sales=sales, purse=w.purses[M], house=w.house,
                free=w.free.copy(), machine=w.machine)
