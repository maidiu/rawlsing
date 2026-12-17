"""Execute B124 Study methods through real retained studies and owner engines."""
from dataclasses import replace
from fractions import Fraction as F

import pytest

from B08_ECONOMY_FIXTURE import acquire, issue_followup
from B78_COMPOSITION_TRANSFER import Interval
from B85_RETAINED_CONTEXT_TRANSFER import Correspondence, Request
from B86_FROZEN_CONTEXT_LAWS import FrozenLaw, LocalClaim
from B89_REFINEMENT_RIVALS import compile
from B99_FROZEN_QUANTITATIVE_BANDS import Band, FrozenBands
from mastra.families import Held
from mastra.test_cycle import study
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError


def test_b124_actual_retained_refinement_cycle(tmp_path):
    roles = ('X', 'Z', 'W', 'Y', 'P')
    studies = []
    for i in range(6):
        path = tmp_path / f'cycle{i}'
        path.mkdir()
        economy = acquire(path, 'ALIGNED' if i % 2 == 0 else 'OPPOSED', edition_suffix=f'-B124-{i}')
        owner = study(economy)
        cold, _, _ = issue_followup(economy, targets=tuple('XWYZP'))
        owner.acquired.append(cold)
        panel = owner.learn('XWYZP')
        economy['path'].unlink()
        studies.append((owner, panel, owner._scientific_panel(panel.axes)))
    source, panel, read = studies[0]
    domains = {a: tuple(dict.fromkeys(rows[panel.axes.index(a)] for rows, n in read[1])) for a in roles}
    requests = []
    for target, target_panel, target_read in studies[1:]:
        x = Correspondence(read[0], target_read[0],
                           tuple((k, k, tuple((z, z) for z in domains[k])) for k in roles),
                           'generated test-only state correspondence')
        requests.append(Request(target, target_panel.axes, x))

    def run(request_tuple=tuple(requests)):
        return source.receive_refinement_cycle(
            panel.axes, read[0], tuple(f'f{i}' for i in range(6)), request_tuple,
            ('X',), ('Z',), 'W', 'Y', 'P', domains, (domains['Y'][1],), (domains['P'][1],),
            training_options={'max_order': 1, 'scope_budget': 1},
            revision_options={'max_order': 1, 'scope_budget': 1})

    result = run()
    assert result['observed_complete_case_n'] == (16,) * 6
    assert result['status'] == 'NO_STABLE_NOMINATION'
    assert result['owner_pins'] == tuple(read[0] for _, _, read in studies)
    assert all(target.calls == 0 for target, _, _ in studies)
    with pytest.raises(Held, match='distinct'):
        run((*requests[:-1], requests[0]))
    resolver = studies[-1][0].acquired[0]._resolver
    resolver.record = replace(resolver.record, currentness='REVOKED')
    with pytest.raises((Held, WorkloadAdmissionError)):
        run()


def test_b124_actual_retained_calibration_provenance(tmp_path):
    from test_B99_FROZEN_QUANTITATIVE_BANDS import GRID

    studies = []
    roles = ('X', 'Y', 'P')
    for i in range(4):
        path = tmp_path / f'cal{i}'
        path.mkdir()
        economy = acquire(path, 'ALIGNED' if i % 2 == 0 else 'OPPOSED', edition_suffix=f'-B124-C{i}')
        owner = study(economy)
        cold, _, _ = issue_followup(economy, targets=tuple('XWYZP'))
        owner.acquired.append(cold)
        panel = owner.learn('XWYZP')
        economy['path'].unlink()
        studies.append((owner, panel, owner._scientific_panel(panel.axes)))
    source, panel, read = studies[0]
    domains = {k: tuple(dict.fromkeys(rows[panel.axes.index(k)] for rows, n in read[1]))
               for k in roles + ('W',)}
    grammar = compile(
        FrozenLaw(('model0', 'model1'), 'generated-premise', ('X',), 'Y', 'P',
                  tuple((k, domains[k]) for k in roles), (domains['Y'][1],), (domains['P'][1],),
                  (LocalClaim((domains['X'][0],), 'NEGATIVE', Interval(F(-2), F(-2)), ()),),
                  F(), ()), ())['grammar']

    def pair(i, requested_roles):
        left, left_panel, left_read = studies[i]
        right, right_panel, right_read = studies[i + 1]
        correspondence = Correspondence(left_read[0], right_read[0],
                                        tuple((k, k, tuple((v, v) for v in domains[k])) for k in requested_roles),
                                        'test-only correspondence')
        return left, left_panel.axes, left_read[0], Request(right, right_panel.axes, correspondence)

    calibration = pair(0, roles + ('W',))
    validation = pair(2, roles)

    def run(receipt=None):
        return calibration[0].receive_quantitative_calibration(
            calibration[1], calibration[2], calibration[3],
            validation[0], validation[1], validation[2], validation[3],
            grammar, 'W', domains['W'], GRID, receipt=receipt)

    result = run()
    assert result['observed_n'] == (16,) * 4
    assert result['status'] in ('VERIFIED', 'NO_STABLE_BAND')
    if result['status'] == 'VERIFIED':
        assert run(result['receipt'])['validation'] == result['validation']
    with pytest.raises(Held, match='distinct'):
        calibration[0].receive_quantitative_calibration(
            calibration[1], calibration[2], calibration[3],
            calibration[0], calibration[1], calibration[2], calibration[3],
            grammar, 'W', domains['W'], GRID)
    resolver = studies[-1][0].acquired[0]._resolver
    resolver.record = replace(resolver.record, currentness='REVOKED')
    with pytest.raises((Held, WorkloadAdmissionError)):
        run()


def test_b124_actual_retained_hybrid_reception(tmp_path):
    from test_D55_ACTUAL_STUDY_TRANSFER import sources

    first, _, third = sources(tmp_path)
    source, panel, domains = first
    target, target_panel, _ = third
    roles = ('X', 'Y', 'P')
    left = source._scientific_panel(panel.axes)
    right = target._scientific_panel(target_panel.axes)
    correspondence = Correspondence(left[0], right[0],
                                    tuple((k, k, tuple((v, v) for v in domains[k])) for k in roles),
                                    'test-only correspondence')
    request = Request(target, target_panel.axes, correspondence)
    grammar = compile(
        FrozenLaw(('model0', 'model1'), 'generated-premise', ('X',), 'Y', 'P',
                  tuple((k, domains[k]) for k in roles), (domains['Y'][1],), (domains['P'][1],),
                  (LocalClaim((domains['X'][0],), 'NEGATIVE', Interval(F(-2), F(-2)), ()),),
                  F(), ()), ())['grammar']
    frozen = FrozenBands(grammar, ('cal0', 'cal1'), 'generated-band', (F(-2), F(0), F(2)),
                         (Band(((0, F(1)),), Interval(F(-2), F(0)), ()),))

    def run(receipt=None):
        return source.receive_retained_hybrid(panel.axes, left[0], request, frozen, receipt=receipt)

    result = run()
    assert result['status'] == 'VERIFIED' and result['observed_n'] == (16, 16)
    assert sum(z == 'NECESSARY' for _, z in result['labels']) == 1
    assert run(result['receipt'])['labels'] == result['labels']
    assert source.calls == target.calls == 0
    resolver = target.acquired[0]._resolver
    resolver.record = replace(resolver.record, currentness='REVOKED')
    with pytest.raises((Held, WorkloadAdmissionError)):
        run(result['receipt'])


def test_b124_actual_retained_retrospective_inquiry(tmp_path):
    from B85_RETAINED_CONTEXT_TRANSFER import align
    from test_D55_ACTUAL_STUDY_TRANSFER import sources

    first, _, third = sources(tmp_path)
    source, panel, domains = first
    target, target_panel, _ = third
    roles = ('X', 'Y', 'P')
    left = source._scientific_panel(panel.axes)
    right = target._scientific_panel(target_panel.axes)
    correspondence = Correspondence(left[0], right[0],
                                    tuple((k, k, tuple((v, v) for v in domains[k])) for k in roles),
                                    'test-only correspondence')
    request = Request(target, target_panel.axes, correspondence)
    grammar = compile(
        FrozenLaw(('model0', 'model1'), 'generated-premise', ('X',), 'Y', 'P',
                  tuple((k, domains[k]) for k in roles), (domains['Y'][1],), (domains['P'][1],),
                  (LocalClaim((domains['X'][0],), 'NEGATIVE', Interval(F(-2), F(-2)), ()),),
                  F(), ()), ())['grammar']
    frozen = FrozenBands(grammar, ('cal0', 'cal1'), 'generated-band', (F(-2), F(0), F(2)),
                         (Band(((0, F(1)),), Interval(F(-2), F(0)), ()),))
    rows, _ = align(right[1], target_panel.axes, roles, dict(grammar.domains), correspondence)
    row, n = rows[0]

    def run():
        return source.retrospective_quantitative_inquiry(
            panel.axes, left[0], request, frozen,
            withholding=((), ((row, ('P',), 1),)),
            field_costs={k: F(1) for k in roles}, sizes=(1,), max_order=1, depth=1)

    result = run()
    assert result['status'] == 'SETTLED' and result['observed_n'] == (16, 16)
    assert result['truth'] == result['state']['labels']
    assert source.calls == target.calls == 0 and result['state']['spent_cost'] <= 1
    resolver = target.acquired[0]._resolver
    resolver.record = replace(resolver.record, currentness='REVOKED')
    with pytest.raises((Held, WorkloadAdmissionError)):
        run()
