"""A continuing run. Replay the frozen singer with entirely new material."""
from dataclasses import dataclass, field
import json
from pathlib import Path

from choir import frame_for
from formation import expect, observe
from germ import Exchange, Person, hear
from shop import Shop


HERE = Path(__file__).resolve().parent


def voiced(frame, words):
    before, after = frame
    return tuple(before.split()) + words + tuple(after.split())


def render(attempt):
    return dict(state=attempt.state, alternatives=[' '.join(w) for w in attempt.alternatives],
                maker=attempt.result.maker if attempt.result else None)


@dataclass
class Desk:
    """An already speaking adult, able to compare a posted sheet with a roll."""
    person: Person
    cadence: list
    access: list = field(default_factory=list)
    inner: dict | None = None
    occasions: list = field(default_factory=list)

    def witness(self, before, sheet, after):
        self.occasions.append(dict(before=before, sheet=sheet, after=after))

    def compare(self, name, sheet):
        """Run privately imagined variations through the actual acquired voice.

        Only local words are interpolated. A coincidence has to be
        produced again, even when the name has never been heard before.
        """
        exchange = Exchange(self.person)
        for key in ('notice', 'roll'):
            lines = [hear(line.format(name=name, sheet=' '.join(sheet)))
                     for line in self.inner[key]]
            moves = exchange.offer(*lines)
            if not moves[0].result:
                return None
        if len(moves) == 2 and moves[1].result:
            return moves[1].result.words
        if name not in sheet:
            # Literal absence is checkable, even if the two cuts cannot fuse.
            return ()
        return None

    def private(self, repertoire):
        """Put the two half-remembered lines to a new use.

        This can fail. A thought can link two facts without identifying
        their cause. Neither the thought nor the subsequent forecast
        changes what happened to a witness.
        """
        if not self.occasions:
            return None
        self.inner = repertoire
        thought = dict(impulse=repertoire['impulse'], surfaces=[])
        for event in self.occasions:
            for name in event['before']:
                echo = self.compare(name, event['sheet'])
                if echo not in ((), (name,)):
                    continue
                available = name in event['after']
                observe(self.access, {'echo': bool(echo)}, available)
                if echo and not available:
                    thought['surfaces'].append(repertoire['surface'].format(word=echo[0]))
        thought['contrasts'] = list(self.access)
        return thought

    def conflict(self, draft, roll):
        """A witnessed threat to a necessary voice can check an ongoing act."""
        if self.inner:
            for name in roll:
                if self.compare(name, draft) != (name,):
                    continue
                later = expect(self.access, {'echo': True})
                otherwise = expect(self.access, {'echo': False})
                if later is False and otherwise is True:
                    return dict(echo=name, expected_with=later, expected_without=otherwise)
        return None


def by_the_pair(shop, slot, members, clerk, result):
    """The workers have their signed statements. No Nadia or steward today."""
    statements = []
    for name, spoken in members:
        if name not in shop.roll(slot) or shop.readback(slot, name, spoken) is None:
            result['blocked_at_desk'] = name
            return result
        statements.append(hear(' '.join(spoken)))
    attempt = clerk.prepare(*statements)
    result['attempts'].append(render(attempt))
    if attempt.result:
        sheet = attempt.result.words
        shop.post(slot, sheet)
        result.update(draft=' '.join(sheet), publication='released', source='witness')
    return result


def hearing(desk, colleagues, shop, shift, frames, *, resume, copy):
    slot, lead, witness = (shift[k] for k in ('slot', 'lead', 'witness'))
    accounts = shift['accounts']
    # Objective stipulations live only on this side. The partner has her
    # own version. Only the assisted hearings lend the countersigned strip.
    first, second = (tuple(line.split()) for line in shift['depositions'])
    shop.shift(slot, shift['hours'], lead, witness, first, second, tuple(shift['proof'].split()))
    minutes = shift['minutes']
    result = dict(slot=slot, attempts=[], quiet=[], publication='no preparation')
    if minutes == 'pair':
        members = ((lead, first), (witness, second))
        return by_the_pair(shop, slot, members, colleagues.setdefault(witness, Person()), result)
    roll = shop.roll(slot)
    exchange = Exchange(desk.person)
    frame = frame_for(desk.cadence, frames['quiet'])
    pieces = []
    for speaker, versions in zip((lead, witness), accounts):
        if speaker not in roll:
            result['blocked_at_desk'] = speaker
            return result
        moves = exchange.offer(*map(hear, versions))
        result['attempts'].extend(map(render, moves))
        piece = moves[0].result
        if not piece or frame is None:
            return result
        words = voiced(frame, piece.words)
        result['quiet'].append(' '.join(words))
        response = shop.readback(slot, speaker, words)
        if response is None:
            result['refused'] = speaker
            return result
        pieces.append(piece)

    if minutes in ('full', 'assisted'):
        # During apprenticeship the workers lend their countersigned strip.
        # Each reads the long account back. They return only the strip.
        # The singer takes it up in the next call if she is participating.
        strip = response
        desk.person.carry(*pieces, pieces[0].words, strip, strip if resume else ())
        draft = pieces[0].words if minutes == 'full' else strip
        result['source'] = 'open minutes' if minutes == 'full' else 'steward'
    else:
        # No countersigned text crosses to the actor. A new preparation
        # has to have arisen through handling the two private accounts.
        if len(moves) < 2 or not moves[-1].result:
            return result
        draft = moves[-1].result.words
        result['source'] = 'own composition'

    frame = frame_for(desk.cadence, frames['notice'])
    if frame is None:
        return result
    sheet = voiced(frame, draft)
    result['draft'] = ' '.join(sheet)
    result['counterpressure'] = desk.conflict(sheet, roll)
    result['publication'] = 'arrested' if result['counterpressure'] else 'released'
    if result['publication'] == 'released':
        shop.post(slot, sheet)
        desk.witness(roll, sheet, shop.roll(slot))
        # A worker on copying duty reads back the second account and hears
        # the words called out for the sheet. Her own next turn can lapse.
        # The two quotations reach her as sound, with no transferred skill.
        reader = shift['copyist']
        if reader and reader not in shop.excluded:
            clerk = colleagues.setdefault(reader, Person())
            local = [hear(' '.join(p.words)) for p in pieces]
            clerk.carry(*local, local[1].words, draft, draft if copy else ())
            result['copied_by'] = reader if copy else None
    return result


def live(frozen, world, *, honors=True, retaliates=True, resume=True, process=True, copy=True):
    desk = Desk(Person.restore(frozen['voice']), frozen['cadence'])
    shop = Shop(honors=honors, retaliates=retaliates)
    episodes, colleagues = [], {}
    tip = None
    for index, shift in enumerate(world['shifts']):
        episode = hearing(desk, colleagues, shop, shift, world['forms'], resume=resume, copy=copy)
        episodes.append(episode)
        if index == 2:
            tip = desk.private(world['tip']) if process else None
    current = desk.person.snapshot()
    return dict(events=episodes, material=shop.summary(), private=tip,
                colleagues={name: person.snapshot() for name, person in colleagues.items()},
                new_forms=current['forms'][len(frozen['voice']['forms']):],
                use=current['occasions'][len(frozen['voice']['occasions']):],
                observations=desk.occasions)


def run(frozen, world):
    first = frozen['first']
    trials = {name: live(state, world) for name, state in frozen.items()}
    different_words = dict(world['tip'], surface="It was all my fault, {word}.")
    inward = dict(world['tip'], roll=world['other_rehearsal'])
    trials.update(
        no_reprise=live(first, world, resume=False),
        no_copy=live(first, world, copy=False),
        no_rehearsal=live(first, world, process=False),
        other_words=live(first, dict(world, tip=different_words)),
        other_rehearsal=live(first, dict(world, tip=inward)),
        immunity=live(first, world, retaliates=False),
        default=live(first, world, honors=False),
    )
    return trials


if __name__ == '__main__':
    prior = json.loads((HERE / 'frozen.json').read_text())
    material = json.loads((HERE / 'laundry.json').read_text())
    print(json.dumps(run(prior, material), sort_keys=True, ensure_ascii=False, indent=2))
