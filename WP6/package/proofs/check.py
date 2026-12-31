"""All proof obligations remain executable under python -O."""
from hashlib import sha256
from pathlib import Path
import json

from astra_wp4 import Chronicle, Result, View, digest

ROOT = Path(__file__).resolve().parents[1]


def check(test, detail):
    if not test:
        raise AssertionError(detail)


rejections = {}


def refuse(f, msg='expected a refusal'):
    try:
        f()
    except ValueError as e:
        key=str(e)
        rejections[key]=rejections.get(key,0)+1
        return key
    raise AssertionError(msg)


def hash_file(path):
    return sha256(path.read_bytes()).hexdigest()


def frame(items, place='k', cues=(), **kw):
    return View((), (), tuple(cues), place=place, matter=tuple(items), **kw)


def effect(made, delta=False, after=(), strain=()):
    return Result(made, tuple(strain), tuple(after),
                  (('d', 0, 1),) if delta else ())


def offer(book, who, v, feeds=(), proposal=None, *, delta=False, after=(), success=None):
    a = book.ask(who, v, feeds, proposal)
    made = bool(a.words) if success is None else success
    r = book.commit(who, v, effect(made, delta, after), feeds, proposal, a)
    check(r.motion == a.motion and r.issued == (a.words if made else ()), 'settlement')
    return r


def compare(book):
    other = Chronicle.replay(book.stream, indexed=False)
    check(other.stream == book.stream, 'receipt or solicitation divergence')
    for who in sorted({e.receipt.view.who for e in book.stream}):
        check(other.germ(who).centers == book.germ(who).centers, ('centers', who))
    return digest(book.stream)


def lock_checks():
    locks = json.loads((ROOT/'base.lock.json').read_text())
    for p, m in locks.items():
        check(hash_file(ROOT/p) == m['sha256'], p)
    check(len(locks) == 8, 'incomplete export')
    return locks
