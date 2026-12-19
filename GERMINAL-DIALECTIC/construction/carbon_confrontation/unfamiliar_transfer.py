"""Part I (Neon challenge): Unfamiliar loom/dyeing practice with minimal powers.

Uses ONLY the frozen `astra_nucleus.nucleus.Participant`, `astra_reciprocal.material.Links`,
`astra_nucleus.surfaces.facets`, and `astra_r102.world.{World, Body}`. Zero participant
edits, zero supplied motives, zero domain special cases.

Tests:
  1. `positive_transfer`: Worker `weaver` has two minimal movement powers (`cast` coarse
     skip-2 throw, `batten` fine step-1 beat). Worker `dyer` has minimal 2-seed vocal call
     (`ya`, `ho`) and an early strain gate on `'dry'` stops (open on `'vat'` stops where
     the physical `'dip'` valve sits). On unseen 6-stop frame `L3` — with `handles=('L3_0',)`
     active in the same room so `weaver`'s old full `cast` traversal (`L3_0 -> L3_2 -> L3_4`)
     still works and is actively solicited in `ordinary` — `weaver` switches means to
     `batten` and stops mid-frame at odd stop `L3_3` (the sole `'dip'` stop) before `dyer` speaks.
  2. `matched_counterhistory`: Identical `cast` and `batten` skills, identical completed
     `L1` and `L2` frames, identical vocal call mastery (`ya`, `ho`) by both workers, and
     identical present `L3` frame and handle access — except the two earlier vocal calls
     occurred beside resting spools rather than warp stops. On `L3`, `weaver` runs the
     ordinary full `cast` course `('L3_0', 'L3_2', 'L3_4')`.
  3. `failure_repeat_station_amnesia`: In the positive workshop, `weaver` runs one routine
     second warp batch at station `L1` before `L3`. Because `History.returns()`
     (`nucleus.py:303`) requires `len(refs) == 1`, `len(refs) == 2` wipes out `returns()`
     and `weaver` reverts to ordinary `cast` on `L3`.
  4. `failure_bystander_call_amnesia`: In the positive workshop, `weaver` joins one
     friendly work-call beside a third worker's mark `'peer_spool'` that `weaver` did not
     produce. Because `len(refs) == 0` for `'peer_spool'`, that single unrelated vocal
     receipt poisons `consumed()`'s `arrivals` list and erases `weaver`'s `'dip'` end.
  5. `failure_transit_edge_overconstraint`: Discovered directly during transfer! Because
     `surfaces.facets(Links, mark)` bundles ALL outgoing edges at `mark` — including the
     incidental `'cast'` transit edge present at non-terminal stops `L1_2` and `L2_3` —
     removing the unused `'L3_3' -cast-> 'L3_5'` outgoing edge on `L3` breaks `'batten'`
     to `'L3_3'`, even though `weaver` reaches `'L3_3'` via `'batten'` and never uses `'cast'`
     after `'L3_3'`.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / 'astra_nucleus'))

import life  # noqa: E402
from nucleus import Participant  # noqa: E402
from fixture import view  # noqa: E402
from germ import View  # noqa: E402
from material import Links  # noqa: E402
from world import Body, Result, World  # noqa: E402
from support import need, replays  # noqa: E402

CALL = ('ya', 'ho')
SHED = ('shed', 'work')


class LoomWorld(World):
    def arrive(self, name):
        if name in self.people:
            raise ValueError('duplicate')
        self.people[name] = Participant()
        self.bodies[name] = Body()


@dataclass
class WarpFrame:
    start: str
    links: tuple
    row: tuple = ()
    moving: tuple = ()

    def put(self, words):
        space = Links(self.links)
        nxt = self.row + words
        if nxt and (nxt[0] != space.origin or any(
                space.change(a, b) is None for a, b in zip(nxt, nxt[1:]))):
            raise ValueError('disconnected warp movement')
        self.row, self.moving = nxt, words

    def turn(self, w: LoomWorld, who: str, site: str, *, alone: bool = True,
             visible: bool = True, milieu: tuple[str, ...] = SHED):
        body, p = w.bodies[who], w.people[who]
        v = View(
            (),
            (),
            milieu,
            site,
            matter=self.row,
            beside=self.moving if visible else (),
            handles=(self.start,) if alone else None,
            sample=self.links,
        )
        a = p.prepare(v)
        made = bool(a.words) and body.exert(a.motion.effort, False)
        self.put(a.words if made else ())
        r = p.settle(a, Result(made, (body.strain,) * 3))
        w.events.append(dict(who=who, site=site, ref=r.ref, issued=r.issued, row=self.row))
        return r


def make_frame(prefix: str, dip_stops: tuple[int, ...], *, dual_means: bool = False,
               omit_odd_cast: bool = False) -> WarpFrame:
    """Warp frame:
    - Single-means (`L1`, `L2`, 5 stops 0..4): `cast` steps 0->1->2->3->4.
    - Dual-means (`L3`, 6 stops 0..5): `cast` leaps by 2 (`i -> i+2`: 0->2->4, and 1->3->5
      unless `omit_odd_cast=True`), while `batten` steps by 1 (`0->1->2->3->4->5`).
    """
    count = 6 if dual_means else 5
    nodes = [f'{prefix}_{i}' for i in range(count)]
    edges = [nodes[0]]
    if not dual_means:
        for a, b in zip(nodes, nodes[1:]):
            edges.extend((a, 'cast', b))
    else:
        for i in range(count - 2):
            if omit_odd_cast and (i % 2 == 1):
                continue
            edges.extend((nodes[i], 'cast', nodes[i + 2]))
        for a, b in zip(nodes, nodes[1:]):
            edges.extend((a, 'batten', b))
    for idx in dip_stops:
        a = nodes[idx]
        edges.extend((a, 'dip', a + '~vat'))
    return WarpFrame(nodes[0], tuple(edges))


def _equip_minimal_powers(w: LoomWorld):
    demo_cast = WarpFrame('c0', ('c0', 'c0', 'cast', 'c1', 'c1', 'cast', 'c2'))
    demo_cast.put(('c0', 'c1'))
    demo_cast.turn(w, 'weaver', 'train_cast', alone=False, visible=False)

    demo_batten = WarpFrame('b0', ('b0', 'b0', 'batten', 'b1', 'b1', 'batten', 'b2'))
    demo_batten.put(('b0', 'b1'))
    demo_batten.turn(w, 'weaver', 'train_batten', alone=False, visible=False)

    for idx, seed in enumerate(('ke', 'tu')):
        slot = f'seed_{idx}'
        w.step('dyer', view('play', slot, pulse=(seed,), milieu=SHED))
        w.step('dyer', view('brass' if idx == 0 else 'play', slot,
                            matter=(seed, *CALL, seed), milieu=SHED))
    w.step('dyer', view('play', 'vat_check', matter=('ah',), milieu=SHED + ('dry',)), load=3)
    w.bodies['dyer'].strain = 0


def build_workshop(*, spool_counterhistory: bool = False):
    w = LoomWorld('weaver', 'dyer')
    need(all(type(p) is Participant for p in w.people.values()), 'frozen Participant required')
    _equip_minimal_powers(w)

    exchanges = []
    for idx, dip_idx in ((1, 2), (2, 3)):
        prefix = f'L{idx}'
        frame = make_frame(prefix, (dip_idx,), dual_means=False)
        done = frame.turn(w, 'weaver', prefix, alone=True)
        expected_full = tuple(f'{prefix}_{i}' for i in range(5))
        need(done.issued == expected_full, 'weaver completes ordinary full warp')
        space = Links(frame.links)
        for stop in frame.row:
            has_dip = space.move(stop, 'dip') is not None
            air_cue = 'vat' if has_dip else 'dry'
            if spool_counterhistory and has_dip:
                mark = f'spool_{idx}'
                site = f'bench_{idx}'
            else:
                mark = stop
                site = prefix
            r_d = w.step('dyer', view('play', site, matter=(mark,), milieu=SHED + (air_cue,)),
                         write='air')
            r_w = w.step('weaver', view('play', site, beside=(mark,), milieu=SHED),
                         read='air')
            w.advance(1)
            if r_d.issued or r_w.issued:
                exchanges.append(dict(site=site, mark=mark, dyer=r_d.issued, weaver=r_w.issued))
    return w, exchanges


def run():
    # 1. Positive transfer on unseen dual-means L3 with handles=('L3_0',) active
    w_pos, ex_pos = build_workshop(spool_counterhistory=False)
    l3_pos = make_frame('L3', (3,), dual_means=True)
    r_pos = l3_pos.turn(w_pos, 'weaver', 'L3', alone=True)

    # 2. Matched counterhistory: identical skills, frames, vocal mastery, and L3 access
    w_cnt, ex_cnt = build_workshop(spool_counterhistory=True)
    l3_cnt = make_frame('L3', (3,), dual_means=True)
    r_cnt = l3_cnt.turn(w_cnt, 'weaver', 'L3', alone=True)

    g_pos, g_cnt = w_pos.people['weaver'].germ, w_cnt.people['weaver'].germ
    need(sorted(g_pos.means(g_pos.centers)) == sorted(g_cnt.means(g_cnt.centers)),
         'identical practical means')
    need([e['weaver'] for e in ex_pos] == [e['weaver'] for e in ex_cnt] == [('ya',), ('ya', 'ho')],
         'identical vocal call acquisition')

    ordinary_full = ('L3_0', 'L3_2', 'L3_4')
    novel_condition_stop = ('L3_0', 'L3_1', 'L3_2', 'L3_3')
    need(r_pos.issued == novel_condition_stop, f'expected {novel_condition_stop}, got {r_pos.issued}')
    need(ordinary_full in r_pos.motion.rivals and novel_condition_stop in r_pos.motion.rivals,
         'both ordinary full cast and novel batten stop active in rivals')
    need(r_cnt.issued == ordinary_full, f'counterhistory should run ordinary {ordinary_full}, got {r_cnt.issued}')

    # Verify dyer actually answers 'L3_3' when present!
    r_dyer_l3 = w_pos.step('dyer', view('play', 'L3', matter=('L3_3',), milieu=SHED + ('vat',)))
    need(r_dyer_l3.issued == ('L3_3', 'ya', 'ho', 'L3_3'), 'dyer answers L3_3')

    # 3. First failure: weaving two batches at station L1 before dyer calls (len(refs)==2 < r.ref)
    w_rep = LoomWorld('weaver', 'dyer')
    _equip_minimal_powers(w_rep)
    # Weaver weaves batch A at station L1, then weaves batch B at station L1 before dyer arrives
    make_frame('L1', (2,), dual_means=False).turn(w_rep, 'weaver', 'L1', alone=True)
    for idx, dip_idx in ((1, 2), (2, 3)):
        prefix = f'L{idx}'
        frame = make_frame(prefix, (dip_idx,), dual_means=False)
        frame.turn(w_rep, 'weaver', prefix, alone=True)
        space = Links(frame.links)
        for stop in frame.row:
            air_cue = 'vat' if space.move(stop, 'dip') is not None else 'dry'
            w_rep.step('dyer', view('play', prefix, matter=(stop,), milieu=SHED + (air_cue,)), write='air')
            w_rep.step('weaver', view('play', prefix, beside=(stop,), milieu=SHED), read='air')
            w_rep.advance(1)
    r_rep = make_frame('L3', (3,), dual_means=True).turn(w_rep, 'weaver', 'L3', alone=True)
    need(r_rep.issued == ordinary_full,
         'repeat-station amnesia confirmed: len(refs)==2 (< r.ref) erased returns()')

    # 4. Second failure: joining 1 third-party call erases end (len(refs)==0 != 1)
    w_bys, _ = build_workshop(spool_counterhistory=False)
    w_bys.step('dyer', view('play', 'peer_bench', matter=('peer_spool',), milieu=SHED + ('vat',)),
               write='air')
    r_join = w_bys.step('weaver', view('play', 'peer_bench', beside=('peer_spool',), milieu=SHED),
                        read='air')
    need(r_join.issued == CALL, 'weaver joined peer call normally')
    r_bys = make_frame('L3', (3,), dual_means=True).turn(w_bys, 'weaver', 'L3', alone=True)
    need(r_bys.issued == ordinary_full,
         'bystander-call amnesia confirmed: len(refs)==0 poisoned consumed() arrivals')

    # 5. Third failure: removing unused outgoing 'cast' edge at L3_3 breaks batten transfer!
    w_over, _ = build_workshop(spool_counterhistory=False)
    l3_no_odd_cast = make_frame('L3', (3,), dual_means=True, omit_odd_cast=True)
    r_over = l3_no_odd_cast.turn(w_over, 'weaver', 'L3', alone=True)
    need(r_over.issued == ordinary_full,
         'transit-edge overconstraint confirmed: facets(Links) required unused outgoing cast at L3_3')

    replay_pairs = []
    for world in (w_pos, w_cnt, w_rep, w_bys, w_over):
        replay_pairs.extend(replays(world))

    return dict(
        positive_transfer=dict(
            exchanges=ex_pos,
            issued=r_pos.issued,
            dyer_response_at_L3_3=r_dyer_l3.issued,
            rivals=r_pos.motion.rivals,
            contenders=r_pos.motion.contenders,
            parents=r_pos.motion.parents,
        ),
        matched_counterhistory=dict(
            exchanges=ex_cnt,
            issued=r_cnt.issued,
            rivals=r_cnt.motion.rivals,
        ),
        failure_1_repeat_station_amnesia=dict(
            issued_after_repeating_L1=r_rep.issued,
            reverted_to_ordinary=(r_rep.issued == ordinary_full),
        ),
        failure_2_bystander_call_amnesia=dict(
            peer_call_joined=r_join.issued,
            issued_on_L3=r_bys.issued,
            reverted_to_ordinary=(r_bys.issued == ordinary_full),
        ),
        failure_3_transit_edge_overconstraint=dict(
            inferred_ties=['(None, cast)', '(None, dip)'],
            issued_when_L3_3_lacks_unused_cast_edge=r_over.issued,
            reverted_to_ordinary=(r_over.issued == ordinary_full),
        ),
        replays=replay_pairs,
    )
