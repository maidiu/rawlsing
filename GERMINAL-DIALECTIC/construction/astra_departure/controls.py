"""Track and prior-participant controls for the departure construction."""
import json
import subprocess
import sys
from pathlib import Path

import encounters
import apparatus
from support import need, replays
import germ

HERE = Path(__file__).resolve().parent


def prior_arm():
    lines = [
        'import json',
        'import departure, return_kernel',
        'old = return_kernel.Participant',
        'import encounters as e, household',
        'household.Participant = old',
        'import germ',
        'w = e.prepare()',
        'value = dict(type_ok=all(type(p) is old for p in w.people.values()),',
        '             prepare=germ.digest(w.state()),',
        "             first=e.exchange(w, 'first'),",
        "             second=e.exchange(w, 'second'),",
        '             alone=e.alone(w))',
        'print(json.dumps(value, sort_keys=True, separators=(",", ":"), '
        'ensure_ascii=False, allow_nan=False))',
    ]
    flags = ['-B'] + (['-O'] if sys.flags.optimize else [])
    done = subprocess.run([sys.executable, *flags, '-c', '\n'.join(lines)],
                          cwd=str(HERE), check=True, stdout=subprocess.PIPE,
                          text=True)
    return json.loads(done.stdout)


def controls():
    w_near, near = apparatus.tracks('near')
    w_far, far = apparatus.tracks('far')
    need([x['through'] for x in near] == [x['through'] for x in far],
         'track through marks differ')
    need(near[0]['issued'] == () and far[0]['issued'] == (),
         'first issued not empty')
    need(near[1]['issued'] == ('Hd', 'He'), 'near second issued')
    need(far[1]['issued'] == (), 'far second issued')
    replay_pairs = replays(w_near) + replays(w_far)

    w = encounters.prepare()
    need(all(type(p) is encounters.departure.Participant for p in w.people.values()),
         'common participant throughout the new household')
    prepare = germ.digest(w.state())
    current = dict(prepare=prepare, first=encounters.exchange(w, 'first'),
                   second=encounters.exchange(w, 'second'),
                   alone=encounters.alone(w))
    prior = prior_arm()
    need(prior['type_ok'], 'prior participant type')
    need(prior['prepare'] == prepare,
         'prepare digest differs: %s != %s' % (prior['prepare'], prepare))
    need(prior['first']['reply'] == ['38/4'], 'prior Rima reply')
    need(prior['alone']['answer'] is None, 'prior Mariam private ability')
    need(current['first']['reply'] == ('33/9',) and
         current['alone']['answer'] == (25, 6), 'current departure')

    cases = dict(tracks=dict(near=near, far=far), kernels=dict(prior=prior, current=current))
    return cases, replay_pairs + replays(w)
