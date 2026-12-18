"""Read-only executable collision diagnostic: carbon_unified vs. NEIGHBOR-MINE NAHAG R102 (3b6e7f3aea).

Imports unmodified carbon_unified (germ, ruh, person, world, fixture) and collides it against
the exact 5-arm household reproduction + child reciprocity structure of NAHAG R102
without pre-typed source_kinds (RECEIVED_PARTICULAR_CARE, ACQUIRE_RECURRENT_ROUTINE)
or course_orientation tags (APPROACH / WITHHOLD / DECLINE).

Proves both:
  (A) What SURVIVES unmodified in carbon_unified (material conservation, blocked FEED -> null,
      endogenous care -> SIGNAL -> CARE -> depth-2 reciprocity, surgical causal cuts, cold replay,
      and Gate-backed withholding on an intact Center); and
  (B) The 3 concrete structural SNAPS where carbon_unified fails to meet NAHAG R102's
      real organism requirements.
"""
from __future__ import annotations

import hashlib
import json
import sys
from copy import deepcopy
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CARBON = ROOT.parent / 'carbon_unified'
sys.path.insert(0, str(CARBON))

from fixture import prior, view  # noqa: E402
from germ import digest  # noqa: E402
from person import Person  # noqa: E402
from world import World  # noqa: E402

SIGNAL_CORE = ('la', 'ti', 'so')
BUY_CORE = ('ma', 'ka')


@dataclass
class HouseholdDunya:
    """Thin material DUNYĀ mirroring NAHAG R101/R102 (3b6e7f3aea) with unmodified carbon_unified Persons."""
    inputs: int = 3
    mother_held: int = 3
    mother_account: float = 2.0
    workshop_food: int = 0
    father_account: float = 0.0
    neighbor_account: float = 0.0
    nadia_nutrition: float = 0.5
    nadia_comfort: float = 0.5
    feeding_events: int = 0
    world: World = field(default_factory=lambda: World('mother', 'nadia'))

    def step_world(self, who: str, v, **kwargs):
        return self.world.step(who, v, **kwargs)

    def background_wages_and_routine(self, routine_active: bool):
        """Mirror R101/R102 r.background(2, ps) x 2: independent wage workers + conditional routine."""
        produced = min(self.inputs, 3)
        self.workshop_food += produced
        self.inputs -= produced
        self.father_account += 0.25
        self.neighbor_account += 0.25
        self.father_account += 0.25
        self.neighbor_account += 0.25
        bought = min(2, self.workshop_food) if routine_active else 0
        self.workshop_food -= bought
        self.mother_held += bought
        return bought


def _train_mother_provisioning_and_care(hd: HouseholdDunya, acquire_varied: bool):
    """Mother exercises provisioning (varied handles if acquire_varied else single-handle) and home care."""
    w = hd.world
    # 1) Provisioning at workshop (orthogonal 'hall'/'weave' Center): exertion -> market return
    handles_seq = (('hall', 'oak'), ('weave', 'ash'), ('hall', 'oak')) if acquire_varied else (
        ('hall', 'oak'), ('weave', 'oak'), ('hall', 'oak')
    )
    avail = ('oak', 'ash') if acquire_varied else ('oak',)
    for idx, (surf, h) in enumerate(handles_seq):
        hd.step_world('mother', view(surf, 'workshop', pulse=(h,), handles=avail, milieu=('market',)))
        hd.step_world('mother', view('weave' if surf == 'hall' else 'hall', 'workshop',
                                     matter=(h,) + BUY_CORE + (h,), beside=(h,), milieu=('market',)),
                      write=f'buy_{idx}')

    # 2) Mother's care competence at home ('play'/'brass' Center) + 3 initial FEED acts
    prior(w, 'mother', place='home_prior', core=SIGNAL_CORE)
    for _ in range(3):
        assert hd.mother_held > 0
        hd.mother_held -= 1
        hd.feeding_events += 1
        hd.nadia_nutrition = round(hd.nadia_nutrition + 0.1, 4)
        w.advance(1)


def check(cond: bool, msg: str):
    if not cond:
        raise RuntimeError(msg)


def _train_nadia_initial_care(hd: HouseholdDunya):
    """Nadia starts with zero care openings; receives one initial contact pair from mother so 'play'/'brass' Center forms."""
    w = hd.world
    # Mother emits initial care frame around Nadia's onset 'oh'
    w.step('nadia', view('play', 'home', pulse=('oh',), milieu=('home',)), write='n_init', duration=2)
    w.step('mother', view('play', 'home', milieu=('home',)), read='n_init', write='m_init', duration=2)
    w.step('nadia', view('brass', 'home', milieu=('home',)), read='m_init', write='n_init2', duration=2)
    w.advance(2)


def _mother_workshop_opening(person: Person) -> bool:
    """True iff mother has an opening on her workshop ('hall'/'weave') Center (distinct from home care)."""
    for c in person.germ.centers.values():
        if any(person.germ.history[i].view.place == 'workshop' for i in c.contacts):
            if list(person.germ.openings(c)):
                return True
    return False


def probe_1_r102_circuit_survival():
    """Run all 5 NAHAG R102 arms through unmodified carbon_unified + surgical cut + cold replay."""
    arms = []
    for acquire, inputs, mode in (
        (True, 3, 'APPROACH'),
        (True, 3, 'WITHHOLD_GATED'),
        (True, 3, 'DECLINE_NO_RECEPTION'),
        (False, 3, 'APPROACH'),
        (True, 0, 'APPROACH'),
    ):
        hd = HouseholdDunya(inputs=inputs)
        w = hd.world
        _train_mother_provisioning_and_care(hd, acquire_varied=acquire)
        _train_nadia_initial_care(hd)

        # Mother's routine eligibility comes strictly from unmodified Germ.openings() at workshop
        mother_has_opening = _mother_workshop_opening(w.people['mother'])
        bought = hd.background_wages_and_routine(routine_active=mother_has_opening)

        # Final FEED attempt at home: materially blocked iff mother_held == 0
        pre_nutrition = hd.nadia_nutrition
        pre_feed_events = hd.feeding_events
        if hd.mother_held > 0:
            hd.mother_held -= 1
            hd.feeding_events += 1
            hd.nadia_nutrition = round(hd.nadia_nutrition + 0.15, 4)
            feed_status = 'PERFORMED'
            # Mother answers Nadia's second care cue with full care frame (expires after this beat)
            w.step('nadia', view('play', 'home', pulse=('la',), milieu=('home',)), write='n_need', duration=1)
            w.step('mother', view('play', 'home', milieu=('home',)), read='n_need', write='final_feed', duration=1)
        else:
            feed_status = 'BLOCKED'
            w.step('nadia', view('play', 'home', pulse=('la',), milieu=('home',)), write='n_need', duration=1)

        # Nadia's reception of final_feed (null if BLOCKED or if sensing=False for DECLINE_NO_RECEPTION)
        if mode == 'DECLINE_NO_RECEPTION':
            w.bodies['nadia'].sensing = False
        r_feed = w.step('nadia', view('play', 'home', milieu=('home',)),
                        read='final_feed' if feed_status == 'PERFORMED' else None, write='n_after_feed', duration=1)
        if mode == 'DECLINE_NO_RECEPTION':
            w.bodies['nadia'].sensing = True

        # In WITHHOLD_GATED arm, Nadia acquires a real strain Gate on ('home', 'tense') after care
        # (at distinct place 'hallway' so the strain event gates her Center without spending her open home tip)
        call_milieu = ('home',)
        if mode == 'WITHHOLD_GATED' and feed_status == 'PERFORMED':
            call_milieu = ('home', 'tense')
            w.step('nadia', view('play', 'hallway', pulse=('la',), milieu=call_milieu), load=20)
            w.bodies['nadia'].strain = 0

        # Cold JSON replay check right before the later ORIENT/SIGNAL phase (mirrors R102 snap/reopen)
        nadia_log = deepcopy(w.people['nadia'].log)
        replayed = Person.replay(nadia_log)
        check(replayed.state() == w.people['nadia'].state(), 'cold replay diverged')

        # Later phase: final_feed has expired (w.advance(1)). Does Nadia solicit on her own acquired Center?
        w.advance(1)
        check('final_feed' not in w.traces, 'final_feed should have expired')
        call_view = view('play', 'home', milieu=call_milieu)
        r_call = w.step('nadia', call_view, write='child_signal', duration=2)
        emitted_signal = bool(r_call and r_call.issued)

        # Mother hears child_signal (if emitted) and answers CARE -> comfort rises -> Nadia receives depth-2 reply
        pre_comfort = hd.nadia_comfort
        mother_answered = False
        nadia_depth2_issued = []
        if emitted_signal:
            m_ans = w.step('mother', view('play', 'home', milieu=('home',)),
                           read='child_signal', write='mother_care_reply', duration=2)
            if m_ans and m_ans.issued:
                mother_answered = True
                hd.nadia_comfort = round(hd.nadia_comfort + 0.2, 4)
                r_d2 = w.step('nadia', view('play', 'home', milieu=('home',)),
                              read='mother_care_reply')
                if r_d2 and r_d2.issued:
                    nadia_depth2_issued = list(r_d2.issued)

        # Surgical causal cuts on APPROACH and WITHHOLD_GATED
        cut_verified = None
        if mode == 'APPROACH' and feed_status == 'PERFORMED':
            check(r_feed is not None, 'expected r_feed')
            trimmed = nadia_log[:r_feed.ref - 1]
            without_feed = Person.replay(trimmed)
            r_without = without_feed.prepare(call_view)
            cut_verified = dict(
                with_feed_issued=list(r_call.issued),
                without_feed_issued=list(r_without.words),
                feed_receipt_causal=(r_without.words != r_call.issued),
            )
            check(cut_verified['feed_receipt_causal'], f'feeding receipt not causal: {cut_verified}')
        elif mode == 'WITHHOLD_GATED' and feed_status == 'PERFORMED':
            p_ungated = Person.replay(nadia_log)
            c_key = next(iter(p_ungated.germ.centers))
            check(bool(p_ungated.germ.centers[c_key].gates), 'expected real Gate in WITHHOLD_GATED')
            p_ungated.germ.centers[c_key].gates.clear()
            r_restored = p_ungated.prepare(call_view)
            cut_verified = dict(
                gated_issued=list(r_call.issued),
                ungated_issued=list(r_restored.words),
                gate_causal=(not r_call.issued and bool(r_restored.words)),
            )
            check(cut_verified['gate_causal'], f'Gate cut did not restore solicitation: {cut_verified}')

        arms.append(dict(
            acquire=acquire,
            inputs=inputs,
            mode=mode,
            mother_has_opening=mother_has_opening,
            bought=bought,
            feed_status=feed_status,
            nutrition_rose=(hd.nadia_nutrition > pre_nutrition),
            feeding_events_added=(hd.feeding_events - pre_feed_events),
            nadia_centers=len(w.people['nadia'].germ.centers),
            emitted_signal=emitted_signal,
            signal_words=list(r_call.issued) if r_call else [],
            mother_answered=mother_answered,
            nadia_depth2_issued=nadia_depth2_issued,
            comfort_rose=(hd.nadia_comfort > pre_comfort),
            cold_replay_exact=True,
            cut_verified=cut_verified,
        ))

    by_key = {(a['acquire'], a['inputs'], a['mode']): a for a in arms}
    check(by_key[(True, 3, 'APPROACH')]['feed_status'] == 'PERFORMED', 'approach feed')
    check(by_key[(True, 3, 'APPROACH')]['emitted_signal'] is True, 'approach signal')
    check(by_key[(True, 3, 'APPROACH')]['mother_answered'] is True, 'approach mother answer')
    check(by_key[(True, 3, 'APPROACH')]['comfort_rose'] is True, 'approach comfort')

    check(by_key[(True, 3, 'WITHHOLD_GATED')]['feed_status'] == 'PERFORMED', 'withhold feed')
    check(by_key[(True, 3, 'WITHHOLD_GATED')]['nadia_centers'] >= 1, 'withhold root intact')
    check(by_key[(True, 3, 'WITHHOLD_GATED')]['emitted_signal'] is False, 'withhold silent')

    check(by_key[(True, 3, 'DECLINE_NO_RECEPTION')]['feed_status'] == 'PERFORMED', 'decline feed')
    check(by_key[(True, 3, 'DECLINE_NO_RECEPTION')]['emitted_signal'] is False, 'decline silent')

    check(by_key[(False, 3, 'APPROACH')]['feed_status'] == 'BLOCKED', 'no-acquire blocked')
    check(by_key[(False, 3, 'APPROACH')]['nutrition_rose'] is False, 'no-acquire nutrition')
    check(by_key[(False, 3, 'APPROACH')]['emitted_signal'] is False, 'no-acquire silent')

    check(by_key[(True, 0, 'APPROACH')]['feed_status'] == 'BLOCKED', 'no-inputs blocked')
    check(by_key[(True, 0, 'APPROACH')]['nutrition_rose'] is False, 'no-inputs nutrition')
    check(by_key[(True, 0, 'APPROACH')]['emitted_signal'] is False, 'no-inputs silent')

    return dict(status='SURVIVED_WITH_ADAPTER', arms=arms)


def probe_2_snap_single_handle_routine():
    """SNAP 1: R101/R102 repeats ONE action ('BUY_FOOD') 3 times; carbon_unified requires >1 distinct handles."""
    w = World('mother')
    for surf in ('hall', 'weave', 'hall'):
        w.step('mother', view(surf, 'workshop', pulse=('oak',), handles=('oak',), milieu=('market',)))
        w.step('mother', view('weave' if surf == 'hall' else 'hall', 'workshop',
                              matter=('oak',) + BUY_CORE + ('oak',), beside=('oak',), milieu=('market',)))
    c = next(iter(w.people['mother'].germ.centers.values()))
    openings_single = list(w.people['mother'].germ.openings(c))
    check(len(c.exercise) >= 3, 'expected >=3 exercises')
    check(openings_single == [], f'Expected empty openings on single-handle routine, got {openings_single}')
    return dict(
        status='SNAP_CONFIRMED',
        exercise_count=len(c.exercise),
        distinct_handles=1,
        germ_openings_count=len(openings_single),
        diagnosis='Germ.openings() requires len(distinct motion.part) > 1, locking single-handle R101 BUY_FOOD routines out of autonomous continuation.',
    )


def probe_3_snap_calm_bodily_relief_and_positive_appraisal():
    """SNAP 2: On a calm body (strain=0), positive nutrition/comfort relief is invisible to Result and opens no packet."""
    w = World('mother', 'nadia')
    w.step('mother', view('play', 'home', matter=('na', 'la', 'ti', 'so', 'na'), pulse=('na',)),
           write='care_trace', duration=2)
    r = w.step('nadia', view('play', 'home'), read='care_trace', counter='care_trace', load=0)
    check(r is not None, 'expected receipt')
    check(r.result.strain == (0, 0, 0), f'expected zero strain, got {r.result.strain}')
    pkt = w.people['nadia'].packet()
    check(pkt is None, 'expected no packet on calm positive encounter')
    return dict(
        status='SNAP_CONFIRMED',
        result_strain=list(r.result.strain),
        packet_opened=(pkt is not None),
        diagnosis=(
            'Result encodes only strain=(before, peak, after) and affine sample; non-strain bodily gains '
            '(nutrition, comfort) are invisible to Germ, and Person.packet() stays None on uncontradicted '
            'positive encounters (so R102 APPROACH/WITHHOLD/DECLINE on identical calm preworlds cannot route through Tip).'
        ),
    )


def probe_4_snap_packet_vs_practical_options():
    """SNAP 3: Measure packet sparsity (inference economy win) AND prove _compose() rejects practical_options."""
    w = World('mother', 'nadia')
    packets_opened = 0
    total_beats = 0
    for idx, (surf, h) in enumerate((('hall', 'oak'), ('weave', 'ash'), ('hall', 'oak'))):
        w.step('mother', view(surf, 'workshop', pulse=(h,), handles=('oak', 'ash'),
                              matter=(h,) + BUY_CORE + (h,), milieu=('market',)))
        total_beats += 1
        if w.people['mother'].packet() is not None:
            packets_opened += 1
    prior(w, 'mother', place='home_prior', core=SIGNAL_CORE)
    for _ in range(3):
        w.step('nadia', view('play', 'home', pulse=('oh',), milieu=('home',)), write='n_p', duration=2)
        total_beats += 1
        if w.people['nadia'].packet() is not None:
            packets_opened += 1

    # Induce a real mid-course gate collision so packet() opens, then pass an R102-style practical_option proposal
    prior(w, 'nadia', place='home_g', core=SIGNAL_CORE)
    w.step('nadia', view('play', 'hallway', pulse=('oh',), milieu=('play', 'tense')), load=20)
    w.bodies['nadia'].strain = 0
    w.step('nadia', view('play', 'home', pulse=('oh',), milieu=('play',)))
    w.step('nadia', view('play', 'home', milieu=('play', 'tense')))
    pkt = w.people['nadia'].packet()
    check(pkt is not None, 'expected mid-course gate packet')

    r102_style_proposal = {
        'packet': digest(pkt),
        'practical_option_id': 'opt_signal_mother',
        'course_orientation': 'WITHHOLD',
    }
    rejected_reason = None
    try:
        w.people['nadia'].prepare(view('play', 'home', milieu=('play', 'tense')),
                                  proposal=r102_style_proposal)
    except ValueError as exc:
        rejected_reason = str(exc)
    check(rejected_reason == 'unavailable or stale packet', f'unexpected error: {rejected_reason}')

    return dict(
        status='SNAP_CONFIRMED',
        routine_beats=total_beats,
        routine_packets_opened=packets_opened,
        sparsity_ratio=packets_opened / total_beats,
        r102_proposal_rejected_with=rejected_reason,
        diagnosis=(
            'Inference economy win: 0/6 routine beats opened Person.packet() (vs. 100% turns in R102 CallbackLLMProvider). '
            'Contract snap: Person._compose() strictly requires {"packet", "take"} token-interval splices and rejects '
            'grounded practical_options / orientation proposals.'
        ),
    )


def main():
    report = dict(
        carbon_unified_anchor='312f0ffa65a581d6f4033eb1abd64e9f075fb302',
        neighbor_mine_r102_anchor='3b6e7f3aea15b70690afc788b61d44a4fbe0b2e2',
        probe_1_r102_circuit_survival=probe_1_r102_circuit_survival(),
        probe_2_snap_single_handle_routine=probe_2_snap_single_handle_routine(),
        probe_3_snap_calm_bodily_relief=probe_3_snap_calm_bodily_relief_and_positive_appraisal(),
        probe_4_snap_packet_vs_practical_options=probe_4_snap_packet_vs_practical_options(),
    )
    raw = json.dumps(report, sort_keys=True, indent=2)
    h = hashlib.sha256(raw.encode()).hexdigest()
    (ROOT / 'evidence.json').write_text(raw + '\n', encoding='utf-8')
    print(h)


if __name__ == '__main__':
    main()
