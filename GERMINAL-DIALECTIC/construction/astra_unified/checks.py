"""Cold JSON reduction and exact restoration of live constituents."""
from copy import deepcopy
import json
from pathlib import Path
import sys

from germ import digest
from person import Person


def check(value, message):
    if not value:
        raise RuntimeError(message)


def fork(world, remove, restore, follow):
    whole, cut = deepcopy(world), deepcopy(world)
    item = remove(cut)
    healed = deepcopy(cut)
    restore(healed, deepcopy(item))
    before, broken, reassembled = [digest(w.state()) for w in (whole, cut, healed)]
    check(before != broken and before == reassembled, 'prestate')
    a, b, c = [follow(w) for w in (whole, cut, healed)]
    check(digest(a) != digest(b) and digest(a) == digest(c), 'observation')
    after, changed, restored = [digest(w.state()) for w in (whole, cut, healed)]
    check(after == restored and changed != after, 'poststate')
    return dict(before=before, broken=broken, reassembled=reassembled,
                whole=a, cut=b, after=after, changed=changed, restored=restored)


def without(w, member, follow, index=-1):
    def remove(s):
        items = member(s)
        at = index if index >= 0 else len(items)+index
        return at, items.pop(at)

    def put(s, item):
        member(s).insert(*item)
    return fork(w, remove, put, follow)


def cold(w):
    out = {}
    for who, p in w.people.items():
        events = json.loads(json.dumps(p.log))
        fresh = Person.replay(events)
        a, b = digest(p.state()), digest(fresh.state())
        check(a == b, 'local replay '+who)
        out[who] = dict(n=len(events), source=digest(events), live=a, cold=b)
    return dict(people=out, world=digest(w.state()))


def verify(run):
    out = run()
    check(digest(out) == digest(run()), 'cold worlds')
    raw = (json.dumps(out, indent=2, sort_keys=True)+'\n').encode()
    dest = Path(__file__).with_name('evidence.json')
    if '--write' in sys.argv:
        dest.write_bytes(raw)
    else:
        check(raw == dest.read_bytes(), 'different evidence')
    print(digest(out))
