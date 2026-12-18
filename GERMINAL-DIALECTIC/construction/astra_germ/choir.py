"""Ordinary prior activity. This module knows only the singing inputs."""
import json
from pathlib import Path
import sys

from germ import Person, hear

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'astra_r1'))
from formation import observe, prepare


def parts(lines):
    """The leader has both scores. Sing the insertion from one of them."""
    a, b = (line.split() for line in lines)
    start = 0
    while start < min(len(a), len(b)) and a[start] == b[start]:
        start += 1
    stop = 0
    while stop < min(len(a), len(b)) - start and a[-1-stop] == b[-1-stop]:
        stop += 1
    return [tuple(line[start:len(line) - stop]) for line in (a, b)]


def cadence(frame):
    first, last = frame
    return {'rise': last.endswith('?'), 'lead_in': bool(first)}


def frame_for(memory, frames):
    alternatives = {tuple(frame): cadence(frame) for frame in frames}
    return prepare(memory, alternatives)['selected']


def sing(pairs, score, *, audible=True, resume=True, rising=True):
    singer = Person()
    ear = []
    for turn, lines in enumerate(pairs):
        # The whole verses, attempted in the same order by every singer.
        # The other voice answers from a particular part in its own score.
        voices = tuple(map(hear, lines))
        answers = parts(lines)
        for line in voices:
            for ending in ('', '?'):
                frame = ('Oh' if turn % 2 else '', ending)
                style = cadence(frame)
                taken_up = style['rise'] if rising else not any(style.values())
                heard = audible and taken_up
                response = answers[score] if heard else None
                observe(ear, style, None if not audible else heard)
                # Give the returned sound back to the room. The leader can
                # answer from a different verse than the one we sang.
                reprise = response if response and resume else ()
                singer.carry(*voices, line.words, response, reprise)
    return {'voice': singer.snapshot(), 'cadence': ear}


def freeze(pairs):
    return {
        'first': sing(pairs, 0),
        'second': sing(pairs, 1),
        'masked': sing(pairs, 0, audible=False),
        'listening_only': sing(pairs, 0, resume=False),
        'falling': sing(pairs, 0, rising=False),
    }


if __name__ == '__main__':
    pairs = json.loads(Path(__file__).with_name('songs.json').read_text())
    print(json.dumps(freeze(pairs), ensure_ascii=False, sort_keys=True, indent=2))
