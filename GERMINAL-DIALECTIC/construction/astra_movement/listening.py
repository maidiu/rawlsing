"""What reaches the newcomer when the original performance is replayed?"""
from copy import deepcopy

from germ import Breath, digest
from verify import check


def compare(start, live, adult, newcomer, data, play):
    first = start.tick
    sounds = [{who: act for who, act in event['public'].items() if who == adult}
              for event in live.events[first:live.tick-1]]
    # Only public, independently produced material enters the recording.
    tape = [{}] + sounds

    def local(s):
        return digest(s.people[newcomer].state())

    def record(onset, track):
        s = deepcopy(start)
        out = []
        for i, audible in enumerate(track):
            v = Breath((onset,)) if not i else Breath()
            _, made = s.beat(adult, newcomer, None, v, playback=audible)
            out.append(made.words if made else None)
        return dict(made=out, state=local(s))

    same = record(data['onset'], tape)
    changed = record(data['other'], tape)
    displaced = tape[:]
    displaced[2], displaced[4] = displaced[4], displaced[2]
    late = record(data['onset'], displaced)
    other = deepcopy(start)
    adaptive = play(other, 0, len(tape), onset=data['other'])
    check(same['state'] == local(live), 'secret knowledge of the other')
    check(not any(changed['made'][1:]) and not any(late['made'][1:]),
          'mere inventory sufficed')
    check(adaptive[1][0] != tape[2][adult]['words'] and
          [p[1] for p in adaptive[1:]] == same['made'][1:],
          'live work failed to adapt')
    return dict(tape=tape, live=local(live), aligned=same, displaced=late,
                changed=changed, adapted=adaptive)
