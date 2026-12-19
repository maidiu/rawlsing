from reciprocal import Participant
from world import World, Body
from fixture import view
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / 'entrances.json').read_text())
COMMON, LIVES = DATA['common'], DATA['lives']
OLDER, YOUNG, T1, T2, T3 = 'older', 'younger', 'first', 'second', 'third'
PASS, KEEP = 'reed', 'latch'
BOTH = (PASS, KEEP)
VARIED, REPEATED, SOFT = ('light', 'heavy'), ('ring', 'ring'), ('soft', 'accent')
PRACTICE = (('place-1', 'to'), ('place-2', 'ke'))
PUBLIC = 'public'
RENT, FEE = COMMON['rent'], COMMON['fee']


def _need(condition, message):
    if not condition:
        raise ValueError(message)


class Studio(World):
    def __init__(self, *names):
        super().__init__(*names)
        self.ledger = {'purse': COMMON['purse'], 'minutes': COMMON['minutes'],
                       'holder': OLDER}
        self.early_ledger = {'purse': COMMON['purse'], 'minutes': 0,
                             'arrangements': [], 'custody': []}

    def arrive(self, name):
        if name in self.people:
            raise ValueError('duplicate')
        self.people[name] = Participant()
        self.bodies[name] = Body()

    def state(self):
        out = super().state()
        out['ledger'] = dict(self.ledger)
        e = self.early_ledger
        out['early_ledger'] = {
            'purse': e['purse'], 'minutes': e['minutes'],
            'arrangements': [dict(x) for x in e['arrangements']],
            'custody': [dict(x) for x in e['custody']],
        }
        return out


def _sessions(w, life, collective, reverse):
    early = LIVES[life]['early']
    _need(len(early) == 2, 'early sessions')
    scores = {}
    for index, row in enumerate(early):
        expected = KEEP if index == 0 else PASS
        _need(row.get('control') == expected, 'control order')
        score = tuple(row.get('score', ()))
        _need(len(score) == 2 and all(isinstance(x, str) and x for x in score), 'score')
        start, minutes, fee = row['start'], row['minutes'], row['fee']
        _need(type(start) is int and 2 <= start <= 20, 'start')
        _need(type(minutes) is int and minutes > 0, 'minutes')
        _need(type(fee) is int and fee >= 0, 'fee')
        _need(isinstance(row['keyholder'], str) and bool(row['keyholder']), 'access')
        _need(w.early_ledger['purse'] >= fee, 'early purse')
        w.early_ledger['purse'] -= fee
        w.early_ledger['minutes'] += minutes
        scores[expected] = score
    if reverse:
        scores[PASS], scores[KEEP] = scores[KEEP], scores[PASS]
    sessions = [(KEEP, scores[KEEP], T1, 'press-', 'seed1'),
                (PASS, scores[PASS], T2, 'press-', 'seed2')]
    for index, row in enumerate(early):
        control = row['control']
        w.early_ledger['arrangements'].append(dict(
            arrangement=control, custody=row['keyholder'], start=row['start'],
            minutes=row['minutes'], fee=row['fee'], access=True,
            control=control, score=list(scores[control])))
    if collective:
        extra = DATA['collective']['session']
        control, score = extra['control'], tuple(extra['score'])
        _need(control == PASS and score == SOFT, 'collective fixture')
        _need(extra['start'] == 18 and extra['minutes'] == 45 and extra['fee'] == 0,
              'collective terms')
        _need(extra['keyholder'] == 'rota member', 'collective custody')
        w.early_ledger['minutes'] += extra['minutes']
        w.early_ledger['arrangements'].append(dict(
            arrangement=control, custody=extra['keyholder'], start=extra['start'],
            minutes=extra['minutes'], fee=extra['fee'], access=True,
            control=control, score=list(score)))
        sessions.append((control, score, T3, 'member-', 'seed3'))
    w.early_ledger['custody'] = [
        dict(control=control, teacher=teacher, suffix=list(score))
        for control, score, teacher, _, _ in sessions]
    return sessions


def _open_and_master(w, person, suffix):
    p = w.people[person]
    _need(any(tuple(x for x in path if x is not None) == suffix
               for c in p.germ.centers.values() for path, _ in p.germ.openings(c)),
          'opening ' + person)
    _need(p.prepare(view('play', 'probe', milieu=('room',),
                         matter=('probe',) + suffix)).words == suffix,
          'mastery ' + person)


def _play_session(w, control, suffix, teacher, prefix, seed):
    # At this earlier turn there is only one way to get at this part.
    # The score first becomes perceptible in the teacher's response.
    site = prefix + control
    w.step(OLDER, view('play', site, pulse=(control,), handles=(control,),
                       milieu=('room',)), write=PUBLIC)
    answer = w.step(teacher, view('play', site, milieu=('room',)),
                    read=PUBLIC, write=PUBLIC)
    _need(answer.issued == (control,) + suffix, 'teacher answer')
    w.step(OLDER, view('brass', site, milieu=('room',)), read=PUBLIC)
    again = 'repeat-' + site
    w.step(OLDER, view('play', again, pulse=(seed,), milieu=('room',)),
           write=PUBLIC)
    answer = w.step(teacher, view('play', again, milieu=('room',)),
                    read=PUBLIC, write=PUBLIC)
    _need(answer.issued == (seed,) + suffix, 'teacher answer repeat')
    done = w.step(OLDER, view('play', again, milieu=('room',)), read=PUBLIC)
    _need(done.issued == suffix, 'older suffix mastery')
    w.advance(1)
    _need(not w.traces, 'trace expiry')


def training(life='Mary', reverse=False, collective=False):
    names = (OLDER, YOUNG, T1, T2) + ((T3,) if collective else ())
    w = Studio(*names)
    sessions = _sessions(w, life, collective, reverse)
    for control, suffix, teacher, prefix, seed in sessions:
        for site, initial in PRACTICE:
            w.step(teacher, view('play', site, milieu=('room',), pulse=(initial,)))
            w.step(teacher, view('brass', site, milieu=('room',),
                                 matter=(initial,) + suffix))
            w.step(teacher, view('play', site, milieu=('room',),
                                 matter=(initial,) + suffix))
        _open_and_master(w, teacher, suffix)
    for entry, (_, _, teacher, prefix, seed) in zip(w.early_ledger['arrangements'], sessions):
        _play_session(w, entry['control'], tuple(entry['score']), teacher, prefix, seed)
    _open_and_master(w, OLDER, VARIED)
    _open_and_master(w, OLDER, REPEATED)
    return w


def decide(w, funds=None, absent=False):
    if funds is not None:
        w.ledger['purse'] = funds
    r = w.step(OLDER, view('play', 'cabinet', milieu=('room', 'breath'),
                           handles=BOTH))
    solo = retained = ()
    control = r.issued[0] if len(r.issued) == 1 and r.issued[0] in BOTH else None
    cost = RENT + (FEE if control == PASS else 0)
    enough = (control is not None and w.ledger['purse'] >= cost
              and w.ledger['minutes'] >= COMMON['minutes'])
    if enough:
        w.ledger['purse'] -= cost
        w.ledger['minutes'] -= COMMON['minutes']
        from instrument import private
        if control == PASS:
            w.ledger['holder'] = YOUNG
            solo = tuple(private(w, YOUNG, 'solo', 'extra', busy=absent).issued)
        else:
            w.ledger['holder'] = OLDER
            retained = tuple(private(w, OLDER, 'solo', 'extra').issued)
    return dict(attempted=r.motion.target, issued=r.issued,
                options=r.motion.rivals, contenders=r.motion.contenders,
                holder=w.ledger['holder'], purse=w.ledger['purse'],
                minutes=w.ledger['minutes'], solo=solo, retained=retained)
