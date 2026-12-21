import frozen_probes as f


def _require(condition, message):
    if not condition:
        raise RuntimeError(message)


def run():
    so = {k: f.second_open(k) for k in
          ('root', 'normalization', 'gravity', 'sharing')}
    for k, v in so.items():
        _require(v.get('chain_valid') is True,
                 'second_open %s chain invalid: %r' % (k, v))
        _require(v.get('reopen') == 'exact',
                 'second_open %s reopen not exact: %r' % (k, v))

    h = f.hidden()
    live, cold, without = h['live'], h['cold'], h['without_vector']
    _require(live == cold, 'hidden live/cold mismatch: %r != %r' % (live, cold))
    _require(live.get('strains') == 5 and cold.get('strains') == 5,
             'hidden strain count not 5: %r / %r' %
             (live.get('strains'), cold.get('strains')))
    _require(not (live.get('brake') == 'FALSIFICATION_VERIFIED_SYNTHESIS' and
                  without.get('brake') != 'FALSIFICATION_VERIFIED_SYNTHESIS'),
             'unrelated strain alone caused FALSIFICATION_VERIFIED_SYNTHESIS')

    m = f.mask()
    _require(m.get('reopen') == 'exact' and 'failure' not in m,
             'mask replay not exact: %r' % (m,))

    alt = f.alternatives()
    _require(alt['missing_witness'] and not alt['reactivated'], 'witness')
    modes = alt['modes']
    together = modes['together']
    _require(together['mode'] == 'ORDINARY' and together['selected'] == 'open',
             'mixed availability')
    u = f.unrelated()
    _require(u.get('after_unrelated_synthesis') == u.get('before'),
             'unrelated synthesis changed residue: %r' % (u,))
    _require(u.get('after_unrelated_rupture') == u.get('before'),
             'unrelated rupture discharged residue: %r' % (u,))
    _require(u.get('driven') == u.get('baseline'),
             'unrelated residue cross-drove rupture: %r' % (u,))

    return dict(second_open=so, hidden=h, mask=m,
                alternatives=alt,
                unrelated=u, ok=True)
