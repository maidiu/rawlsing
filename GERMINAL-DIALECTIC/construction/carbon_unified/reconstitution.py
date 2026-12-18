"""Multi-Center Cessation & Reconstitution — 'Everything goes somewhere' (Doc 19, Reagon Doc 21 §3).

One person carries TWO genuinely independent geometric Centers:
- C1 (contour 'hall'/'weave', core F=('la','ti','so'), handle 'oak')
- C2 (contour 'play'/'brass', core G=('mi','re','do'), handle 'ash')

Using a calibrated distance channel on C1 so composite encounters in 'hall' route
BOTH (k1, k2) simultaneously, we demonstrate four distinct historical consequences
when C1's institutional support ceases:
1. Liberation of subordinated C2: when C2 was only externally blocked (covered),
   C1's cessation + uncovering immediately liberates C2 ('ash' -> G).
2. Internalized repression outliving the institution (19 §III: 'She leaves the church;
   the church continues its activity through her'): when the person actively exercised
   C1 ('oak') across an unmet C2 ('ash') under cue ('hall', 'strict'), C2 remains
   internally blocked in ('hall', 'strict') EVEN AFTER C1 ceases and 'ash' is uncovered,
   while liberating outside 'strict' (and restoring on surgical cut of C1's exclusions).
3. Unrealized longing / reified incompletion (19 §IV.3, §V): when C1 is interrupted
   before completion and its handle 'oak' vanishes, C1 continues soliciting with
   `unmet=('oak',)` rather than disappearing, and an incomplete C1 performance opens
   focal `Person.packet()`.
4. Reagon continuation in a new form (19 §IV.1, 21 §3): focal composition across C1
   and C2 weaves C1's liturgical F with C2's liberated G into a new public form that
   enters C2's own exercise repertoire after C1's handle is gone.
"""
from copy import deepcopy
from checks import check, cold, without
from fixture import A, B, C, F, G, view
from germ import digest
from world import Press, World

x, y, z = 'oak', 'ash', 'elm'


def _two_center_person():
    w = World(A, B, C)
    # Build Center 1 on 'hall'/'weave' contour around F=('la','ti','so').
    w.step(A, view('hall', 'sanctuary', pulse=('hm',)))
    w.step(A, view('hall', 'sanctuary', matter=('hm',) + F + ('hm',)))
    w.step(A, view('weave', 'sanctuary', matter=('la',) + F + ('la',)))
    # Calibrate C1 on 3D sample channel (3 non-collinear points -> exact affine fit (a+z)/2 - s):
    w.step(A, view('hall', 'cal', matter=('la', 'ti') + F + ('la', 'ti'), sample=(0, 2, 8)))
    w.step(A, view('weave', 'cal', pulse=('zu',)))
    w.step(A, view('weave', 'cal', matter=('zu',) + F + ('zu',), sample=(2, 5, 14)))
    w.step(A, view('hall', 'cal', pulse=('ya',)))
    w.step(A, view('hall', 'cal', matter=('ya',) + F + ('ya',), sample=(6, 6, 10)))

    # Build Center 2 on orthogonal 'play'/'brass' contour around G=('mi','re','do').
    w.step(A, view('brass', 'yard', pulse=('oh',)))
    w.step(A, view('brass', 'yard', matter=('oh',) + G + ('oh',)))
    w.step(A, view('play', 'yard', matter=('mi',) + G + ('mi',)))

    centers = list(w.people[A].germ.centers)
    check(len(centers) == 2, 'failed to form two distinct centers')
    k1, k2 = centers[0], centers[1]

    # Connect C1 to press handle 'oak' and C2 to press handle 'ash' (leaving G at 'mi re' unfinished!).
    w.press = Press(B, {A: 8, B: 4}, {x: 'commission', y: 'open', z: 'transfer'})
    w.step(B, view('hall', 'type', pulse=('hm',)))
    w.step(B, view('hall', 'type', matter=('hm',) + F + ('hm',)))
    w.step(B, view('weave', 'type', matter=('la',) + F + ('la',)))
    w.step(B, view('weave', 'type', matter=('la', 'ti') + F + ('la', 'ti')))

    w.step(C, view('brass', 'type2', pulse=('oh',)))
    w.step(C, view('brass', 'type2', matter=('oh',) + G + ('oh',)))
    w.step(C, view('play', 'type2', matter=('mi',) + G + ('mi',)))
    w.step(C, view('play', 'type2', matter=('mi', 're') + G + ('mi', 're')))

    # Link 'oak' -> C1 (via B) and 'ash' -> C2 (via C) in composite encounters!
    # Composite view: 'play' contour (routes k2) + calibrated sample=(1, 5, 15) (routes k1)!
    comp_base = view('play', 'commons', milieu=('hall', 'play'), sample=(1, 5, 15))
    check(w.people[A].germ.register(comp_base) == (k1, k2), 'composite failed to route both centers')

    # Exercise 'oak' -> F (C1) under ('hall', 'play'):
    w.press.operate(w, A, B, view('hall', 'commons', milieu=('hall', 'play'), pulse=(x,)))
    w.press.print(w, B, 0, view('hall', 'type'))
    # Reset A's C1 exercise to partial on a fresh C1 variant or use 'ash' -> G on C2:
    # Actually let 'ash' expand C2 (new 'mi re do'!) OR let a fresh C1 contact expand!
    # Wait: A already issued ('la','ti','so') on C1 during calibration, and on C2 issued ('mi','re').
    # So reading C's sheet ('ash', 'mi', 're', 'do', 'ash') gives A ('mi','re','do') — NEW exercise on C2!
    w.press.key = C
    w.press.operate(w, A, C, view('play', 'commons', milieu=('hall', 'play'), pulse=(y,)))
    w.press.print(w, C, 1, view('play', 'type2'))
    r_c2 = w.press.read(w, A, 1, view('play', 'commons', milieu=('hall', 'play')))
    check(r_c2.issued == G and k2 in r_c2.motion.via, 'C2 handle contact')
    w.press.key = B

    # Also give C1 a press handle contact on 'oak' via an exceeding core H=('vo','fa','na') from B!
    H = ('vo', 'fa', 'na')
    w.press.operate(w, A, B, view('hall', 'commons', milieu=('hall', 'play'), pulse=(x,)))
    w.press.sheets[-1].author = B
    w.press.sheets[-1].product = (x,) + H + (x,)
    r_c1 = w.press.read(w, A, 2, view('hall', 'commons', milieu=('hall', 'play')))
    check(r_c1.issued == H[:1] and k1 in r_c1.motion.via, 'C1 handle contact')
    return w, k1, k2, H


def reconstitution():
    w, k1, k2, H = _two_center_person()
    comp_strict = view('play', 'commons', milieu=('hall', 'play', 'strict'), sample=(1, 5, 15))
    comp_free = view('play', 'commons', milieu=('hall', 'play'), sample=(1, 5, 15))

    # --- Arm 1 vs Arm 2: External suppression vs Self-exercised internalized repression ---
    # First get an unfinished 'ash' stem on C2 via a new core ('so', 'fa', 'mi') so 'ash' can be `unmet`:
    G2 = ('so', 'fa', 'mi')
    w.press.operate(w, A, C, view('play', 'commons', milieu=('hall', 'play'), pulse=(y,)))
    w.press.sheets[-1].author = C
    w.press.sheets[-1].product = (y,) + G2 + (y,)
    r_g2 = w.press.read(w, A, 3, view('play', 'commons', milieu=('hall', 'play')))
    check(r_g2.issued == G2[:1], 'unfinished C2 stem')

    external = deepcopy(w)
    internal = deepcopy(w)

    # In `external`, both 'oak' and 'ash' are temporarily covered (purely external bar), then 'oak' ceases:
    external.press.covered[:] = [x, y]
    external.press.operate(external, A, C, comp_strict)
    # Institution dissolves: 'oak' (C1) ceases permanently, external cover on 'ash' (C2) lifts!
    external.press.covered[:] = [x]
    r_lib = external.press.operate(external, A, C, comp_strict)
    check(r_lib.issued == (y,), 'C2 failed to liberate after external suppression ceased')

    # In `internal`, institution covers ONLY 'ash' (C2) under 'strict', and actor actively exercises
    # C1 ('oak') across unmet 'ash', advancing C1 through B (`H[:2]`):
    internal.press.covered[:] = [y]
    r_shift = internal.press.operate(internal, A, B, comp_strict)
    check(r_shift.issued == (x,) and r_shift.motion.unmet == (y,), 'redirected into C1')
    internal.press.sheets[-1].author = B
    internal.press.sheets[-1].product = (x,) + H + (x,)
    r_adv = internal.press.read(internal, A, len(internal.press.sheets) - 1, comp_strict)
    check(r_adv.issued == H[:2], 'C1 advanced while suppressing C2')
    check(bool(internal.people[A].germ.centers[k1].exclusions
               or internal.people[A].germ.centers[k2].exclusions),
          'exclusion not formed')

    # Now C1 ceases ('oak' covered) AND external cover on 'ash' is completely removed!
    internal.press.covered[:] = [x]

    def try_in_strict(s):
        return s.press.operate(s, A, C, comp_strict).issued

    # "She leaves the church; the church continues its activity through her":
    repression_cut = without(
        internal,
        lambda s: (s.people[A].germ.centers[k1].exclusions
                   if s.people[A].germ.centers[k1].exclusions
                   else s.people[A].germ.centers[k2].exclusions),
        try_in_strict,
    )
    check(not repression_cut['whole'] and repression_cut['cut'] == (y,),
          'internalized repression failed to outlive external institution')
    # Stepping outside 'strict' into free commons liberates C2 without erasing history:
    r_outside = internal.press.operate(deepcopy(internal), A, C, comp_free)
    check(r_outside.issued == (y,), 'outside strict should liberate C2')

    # --- Arm 3: Unrealized longing / reified incompletion opening Focal Tip ---
    longing = deepcopy(w)
    # Trigger C1 unfinished performance on H ('vo','fa' != 'vo','fa','na') right before C1's supply vanishes:
    longing.press.operate(longing, A, B, view('hall', 'commons', milieu=('hall', 'play'), pulse=(x,)))
    r_inc = longing.step(A, view('hall', 'commons', milieu=('hall', 'play'), matter=(x,) + H + (x,)))
    check(r_inc.issued == H[:2] and r_inc.motion.target == H, 'incomplete C1 performance')
    pkt_longing = longing.people[A].packet()
    check(pkt_longing is not None and pkt_longing['target'] == list(H),
          'incompletion failed to open focal packet')
    longing.press.covered[:] = [x, y]
    r_unmet = longing.press.operate(longing, A, B, view('hall', 'commons', milieu=('hall', 'play')))
    check(not r_unmet.issued and r_unmet.motion.unmet == (x,),
          'ceased incomplete undertaking lost unmet solicitation')

    # --- Arm 4: Reagon transfer — composing C1's acquired voice with liberated C2 in focal Tip ---
    reagon = deepcopy(external)
    # Trigger composite utterance where both C1 (F) and C2 (G) offer rival continuations on ('oh',):
    r_both = reagon.step(A, view('play', 'commons', milieu=('hall', 'play'),
                                 matter=('oh',), sample=(1, 5, 15)))
    check(r_both.issued == ('oh',) and len(r_both.motion.rivals) >= 2,
          'cross-center rivalry')
    pkt = reagon.people[A].packet()
    check(pkt is not None and len(pkt['spans']) == 2, 'two-center packet')
    srcs = [s['ref'] for s in pkt['sources']]
    prop = dict(packet=digest(pkt), take=[[srcs[0], 0, 1], [srcs[1], 0, 1]])
    r_new = reagon.step(A, view('play', 'commons', milieu=('hall', 'play'), sample=(1, 5, 15)),
                        proposal=prop, write='anthem')
    check(len(r_new.issued) == 2 and r_new.ref in reagon.people[A].germ.centers[k2].exercise,
          'Reagon composition failed to enter C2 exercise')

    return dict(
        liberated=r_lib.issued,
        internalized_repression=repression_cut,
        outside_strict=r_outside.issued,
        unmet_longing=r_unmet.motion.unmet,
        incompletion_packet=pkt_longing,
        reagon_product=r_new.issued,
        replay_external=cold(external),
        replay_internal=cold(internal),
        replay_reagon=cold(reagon),
    )
