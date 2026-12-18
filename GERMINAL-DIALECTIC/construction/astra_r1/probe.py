"""Read and challenge the exported cut without replaying training."""
import json
import sys
from copy import deepcopy
from hashlib import sha256
from itertools import permutations
from pathlib import Path

from formation import expect, hypotheses, observe, prepare, require, take_turn, ear
from hotel import (FILE, BURN, PAPER, RELAY, arrears, pay, vote, settle, learn_loss,
                   produce, design, exposed, proves)
from practice import prepare_closing, revise, sing

FROZEN = '3b7b25c28e98fa030f70e221445cf5c1974a7d907e6d8d9c87ab4ffdca4c08d3'


def timing(frozen):
    def intervention(source, intensity, hidden):
        # Only this world operation can read the actual reply.
        actor = deepcopy(source)
        masked = intensity == 'loud'
        other = None if masked else hidden
        m = take_turn(actor, 8., other, withdrawal=masked)
        take_turn(actor, m, 0.)
        return round(m, 7), actor

    previous, post, echo = frozen['ears']
    masked = [intervention(post, 'loud', x) for x in (0., 4.)]
    require(masked[0] == masked[1] and masked[0][1]['touches'] == 1, 'mask failure')
    audible = [intervention(post, 'normal', x)[0] for x in (0., 4.)]
    require(audible == [5.4167008, 6.7367928], 'Carbon audible control mismatch')
    # An actual new turn updates g before acting. A pure read does not.
    acute = [intervention(previous, 'normal', x)[0] for x in (0., 4.)]
    pure = [[round(8. + s['g']*(x-8.), 7) for x in (0., 4.)] for s in (previous,post)]
    require(pure[0] == [8.,8.] and pure[1] == [5.64424,6.82212]
            and acute[0] < acute[1] < 8., 'preparation versus first learning')
    require(echo['g'] == 0 and echo['square'] == 0, 'unexcited history')
    # Same heard replies. Different local movement. Replay is not an
    # intervention on what mother would have done if the child differed.
    echoing, replay, organ = ear(), ear(), ear()
    for t in range(17):
        x = 3.*(-1)**t
        take_turn(echoing, x, x)
        take_turn(replay, 3.*(-1)**(t//4), x)
        take_turn(organ, x, x, x)
    require(echoing['s'] > .99 and echoing['g'] == replay['s'] == 0
            and replay['g'] > 0 and organ['square'] == 0, 'contingency controls')
    return dict(untrained_first_turn=acute, frozen_reads=pure, trained_g=post['g'], masked=[m for m,_ in masked], heard=audible,
                responsive=[echoing['s'],echoing['g']], replay=[replay['s'],replay['g']],
                common_excitation=organ['square'])


def music(frozen):
    before = frozen['music']
    options = {'fill': True, 'leave': False}
    picks = [sing(s, options)['selected'] for s in before]
    require(picks == ['leave','fill',None,None], 'prior differentiation')
    require(sing(frozen['masked_music'], options)['selected'] is None, 'false capture')
    # New means operate on a shared rehearsal channel. Both give Nadia
    # proximity. No novice outcome is stipulated in the offers.
    slots = {'book_soloist': {9,10}, 'release_room': {11,12}}
    overlap = {k: bool(v & {9,10}) for k,v in slots.items()}
    off = [sing(s, overlap)['selected'] for s in before]
    require(off == ['release_room','book_soloist',None,None], 'novel transfer')
    require(sing(before[0], overlap, underway=False)['selected'] is None,
            'invented autonomous end')

    # A real refusal. Nadia leaves space. The novice does vary the line,
    # then declines to sing another phrase together. The old premise breaks.
    prior = deepcopy(before[0]['prior'])
    observe(prior, dict(change=True, appeal=False), False)
    require(not hypotheses(prior), 'deterministic account should break')
    # Remove an unrelated cell too? A deliberate adverse result.
    before_cell = expect(before[0]['prior'], dict(change=False, appeal=False))
    after_cell = expect(prior, dict(change=False, appeal=False))
    require(before_cell is False and after_cell is None, 'lost limitation witness')
    return dict(rehearsal=picks, absent=off, both_required=sing(before[3],options),
                independent_end_after_old_activity_lapses=False,
                after_refusal_unrelated_forecast=[before_cell,after_cell])


def crisis(frozen):
    outcomes = []
    for group, expected in zip(frozen['committees'], ['filed','destroyed','seized']):
        baseline = vote(group)
        for order in permutations(group):
            for letters in [(FILE,BURN), ('z','a'), ('a','z')]:
                g = {k: group[k] for k in order}
                decisions = vote(g, letters)
                undo = dict(zip(letters, [FILE,BURN]))
                require(all(undo.get(decisions[k]['selected']) == baseline[k]['selected']
                            for k in group), 'alphabet or listing determined ballot')
                w = deepcopy(frozen['docket'])
                require(settle(w,list(group),decisions,letters) == expected, 'changed disposition')
                saved = deepcopy(w)
                require(settle(w,list(group),vote(frozen['committees'][0])) == 'spent'
                        and saved == w, 'spent document reused')
        if expected == 'seized':
            require(baseline['III']['selected'] is None and not w['claims']
                    and w['fired'] and w['breaches'], 'manufactured authorization')
        if expected == 'destroyed':
            pay(w, 'Salma', 5, 'dues')
            require(w['fund'] == 10 and arrears(w,'Salma') == w['employer_savings'] == 54,
                    'horizontal transfer discharged employer')
        if expected == 'filed':
            require(w['claims'] == ['Salma'] and len(w['fired']) == 2
                    and arrears(w,'Salma') == 54, 'filing equals payment')
            alternative = deepcopy(frozen['docket'])
            settle(alternative, list(group), baseline, retaliate=False)
            require(alternative['breaches'] and not alternative['fired'], 'threat equals firing')
            pay(alternative,'Salma',18,'employer')
            require(arrears(alternative,'Salma') == alternative['employer_savings'] == 36,
                    'payment failure')
        outcomes.append(dict(ballots={k:v['selected'] for k,v in baseline.items()},
                             pivotal=baseline['III'], world=w))
    # Directly attack our own analogy from one document to another.
    offers = {FILE:{PAPER:False,RELAY:False}, BURN:{PAPER:False,RELAY:True}}
    # If neither action sustains the old documentary condition, the
    # record-trained witness no longer has a reason to break the conflict.
    require(prepare(frozen['committees'][0]['III'], offers)['selected'] is None,
            'invented continuity of record')
    require(all(v['selected'] is None for v in vote(frozen['committees'][1],
            active=False).values()), 'precedence survived removal of its support')
    return outcomes


def redesign(frozen):
    group = frozen['committees'][1]
    w = deepcopy(frozen['docket'])
    settle(w, list(group), vote(group))
    # T+1. New work, no reconstruction of the previous claimant's proof.
    raw = dict(worker='Marta', day=12, zone=4, out=960, end=1080,
               w1='I', w2='II', cover='Tariq')
    public = [dict(cover=s,day=d,zone=z,end=1080)
              for d,z,s in [(12,4,'Tariq'),(12,3,'Luz'),(13,4,'Tariq'),(13,7,'Asha')]]
    trained = deepcopy(frozen['makers'])
    before = produce(trained,raw,public,public)
    for p in ('I','II'):
        learn_loss(trained[p], [PAPER,RELAY], {PAPER,RELAY}-set(w['loss']), True)
    learn_loss(trained['III'], [PAPER,RELAY], {PAPER,RELAY}-set(w['loss']), False)
    require(trained['III'] == frozen['makers']['III'], 'unseen loss leaked')
    after = produce(trained,raw,public,public)
    require(before['exposed'] == ['Tariq'] and 'cover' in before['fields']
            and after['dollars'] == before['dollars'] == 36 and not after['exposed']
            and 'zone' not in after['fields'] and 'cover' not in after['fields'],
            'new form did not separate uses')
    for order in permutations(trained):
        require(produce({k:trained[k] for k in order},raw,public,public) == after,
                'first voter dictated instrument')
    single = [r for r in public if r['cover'] == 'Tariq']
    surprise = produce(trained,raw,public,single)
    known = produce(trained,raw,single,single)
    require(surprise['fields'] == after['fields'] and surprise['exposed'] == ['Tariq']
            and not known['fields'] and known['dollars'] == 0, 'roster join ignored')
    # Same worker covers both days and this link is known to the recipient.
    # Each single report has two plausible coverers. Only one fits both.
    m = trained['II']
    first = design(m,raw,public)
    second = design(m,dict(raw,day=13),public)
    joint = exposed([first,second],public)
    require(not exposed([second],public) and joint == ['Tariq'] and
            design(m,dict(raw,day=13),public,[first]) is None, 'linked release')
    require(not proves(dict(raw,w2='I')), 'same witness twice')
    # The same witnessed breach before disposal also suffices. Prediction
    # about the necessity of betrayal loses inside our own construction.
    warned = deepcopy(frozen['makers'])
    for p in ('I','II'):
        learn_loss(warned[p], [PAPER,RELAY], [PAPER], True)
    require(produce(warned,raw,public,public) == after, 'failed prior rehearsal')
    return dict(before=before, after=after, hidden_join=surprise, known_join=known,
                linked_two_days=joint, informed_no_safe_release=True,
                rehearsal_sufficed=True)
def closing(frozen):
    def attempt(i, **kw):
        w = deepcopy(frozen['closing'][i])
        return prepare_closing(w, **kw)
    room = dict(load=True, bell=False, slot='412')
    solo = [attempt(i, **room) for i in range(5)]
    require(solo == ['log', None, None, None, None], 'mere exposure transferred')
    require(attempt(1, load=True, bell=True, slot='412') == 'log'
            and attempt(2, **room, prompt='comparison') == 'log', 'unsupported positive')
    require(attempt(0, **room, order=True,named=True) == 'request_overlap'
            and attempt(4, **room, order=True,named=True) == 'log', 'rote reversal')
    require(attempt(0, load=False, bell=True, slot='412', gaze=True) is None,
            'gaze invented an alert')
    w = deepcopy(frozen['closing'][0])
    relay = prepare_closing(w, **room, gaze=True)
    signal = deepcopy(w['prep'])
    blocked = prepare_closing(w, gaze=True)
    unblocked = prepare_closing(w, opening=True)
    repeated = prepare_closing(w, opening=True)
    require([relay,blocked,unblocked,repeated] == ['relay',None,'log',None]
            and signal['inhibit'] and signal['slot'] == '412', 'opening is not content')
    require(attempt(2, opening=True) is None, 'opening supplied the comparison')

    # Same account, same employer file, same refusal. Each removal is a
    # separate reachability or resource intervention, no political types.
    def exercise(members='ABCR', mandate='CR', cash=36, honors=True, present=signal):
        return revise(present, {'412':(960,1080)}, members, mandate, cash, honors,
                      veto={'R'}, roster=(960,1080))
    good = exercise()
    lost = {k: exercise(members='ABCR'.replace(k,'')) for k in 'ABC'}
    require(good['clock_extension'] == 120 and good['next_unpaid'] == 0
            and all(v['next_unpaid'] == 36 for v in lost.values()), 'distributed competence')
    require(exercise(members='ABC') == good, 'incumbent secretly essential')
    refused, depleted, defeated = exercise(mandate='R'), exercise(cash=35), exercise(honors=False)
    require(refused['operative_minutes'] == 120 and refused['pledged'] == depleted['pledged'] == 0
            and defeated['pledged'] == 36 and defeated['next_unpaid'] == 36
            and defeated['claims'] == 1, 'power collapse')
    require(exercise(present=None)['operative_minutes'] == 0, 'independent comparison invented')
    # The last meeting time is set by people already present. This is
    # a concrete way of manufacturing unanimity without a night-ID test.
    windows = {'A':(20,23),'B':(16,22),'C':(15,21),'R':(14,21)}
    def meeting(hour):
        voters = {k for k,(a,b) in windows.items() if a <= hour < b}
        out = exercise(members=voters)
        return dict(attend=sorted(voters), objection='A' in voters, result=out)
    early, late = meeting(18), meeting(20)
    require(early['result']['claims'] == late['result']['claims'] == 0
            and early['result']['next_unpaid']==36 and late['result']['next_unpaid']==0,
            'silence counted as prevention')
    # Change just the private witness's observation. A given room cannot
    # organize the next shift if her preparation concerns another room.
    stale = exercise(present=dict(signal, slot='411'))
    require(stale['pledged'] == 0 and stale['next_unpaid'] == 36, 'wrong comparison')
    return dict(solo=solo, alert=signal, release=[relay,blocked,unblocked,repeated],
                removed=lost, veto=refused, broke=depleted, cancelled=defeated,
                exclusion=early, encounter=late)


def run(path):
    b = path.read_bytes()
    require(sha256(b).hexdigest()==FROZEN, 'unexpected frozen state')
    state = json.loads(b)
    baseline = deepcopy(state)
    reports = {test.__name__:test(state) for test in (timing, music, crisis, redesign, closing)}
    require(state == baseline, 'wrote back into biography')
    return dict(source=FROZEN, preserved=True, **reports)


if __name__ == '__main__':
    source = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('frozen.json')
    print(json.dumps(run(source), sort_keys=True, indent=2))
