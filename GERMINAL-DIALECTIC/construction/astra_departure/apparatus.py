"""A finite track. Two routes can meet, or terminate at distinct stops."""
from dataclasses import dataclass

from instrument import Strip
from material import Links
from studio import Studio


@dataclass
class Track(Strip):
    landing: str = 'far'

    def sample(self):
        a, b, c, d, e, f = (self.start + s for s in ('', 'b', 'c', 'd', 'e', 'f'))
        return (a, a, 'sweep', b, b, 'sweep', f if self.landing == 'far' else e,
                b, 'tap', c, c, 'tap', d, d, 'tap', e)

    def put(self, words):
        links = Links(self.sample())
        row = self.row + words
        if row and (row[0] != links.origin or any(
                not links.change(a, b) for a, b in zip(row, row[1:]))):
            raise ValueError('off track')
        self.row, self.moving = row, words


def tracks(landing):
    w = Studio('p')
    for mark in ('A', 'B'):
        t = Track(mark)
        t.turn(w, 'p', mark, onset=True)
        t.put((mark + 'b',))
        t.turn(w, 'p', mark)
    out = []
    for mark in ('G', 'H'):
        t = Track(mark, landing=landing)
        t.put((mark,))
        t.turn(w, 'p', mark)
        t.put((mark + 'c',))
        r = t.turn(w, 'p', mark)
        out.append(dict(through=r.view.matter, issued=r.issued))
    return w, out
