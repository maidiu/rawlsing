"""Export before any probe. No training API needs future menus or labels."""
import json
from formation import ear, take_turn
from hotel import PAPER, RELAY, fresh, shift_history
from practice import apprentice, rehearsal, turns


def duet(mode):
    a = ear()
    m = 8.
    for i in range(10):
        reply = m if mode == 'echo' else 0.
        m = take_turn(a, m, reply)
    return a


def build():
    # Only the third witness changes between the two committees.
    base = {'I': shift_history(PAPER), 'II': shift_history(RELAY)}
    return {
        'committees': [dict(base, III=shift_history(g)) for g in (PAPER, RELAY)] +
                      [dict(base, III=shift_history(RELAY, mask=True))],
        'docket': fresh(),
        'makers': {p: {'repairs': []} for p in ('I','II','III')},
        'closing': [apprentice(**kw) for kw in (
            {}, dict(paired=True), dict(can_see=False), dict(isolated=True),
            dict(instructed=True))],
        'music': [rehearsal(m) for m in turns()],
        'masked_music': rehearsal(turns()[0], audible=False),
        'ears': [ear(), duet('still'), duet('echo')]
    }


if __name__ == '__main__':
    print(json.dumps(build(), sort_keys=True, separators=(',', ':')))
