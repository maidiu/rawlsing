"""Actual Study owner exposes B124 entrypoints and delegates exact arguments."""
from mastra.inquiry import Study
import B94_RETAINED_REFINEMENT_CYCLE as b94
import B104_CALIBRATION_PROVENANCE as b104
import B120_RETAINED_HYBRID_RECEPTION as b120
import B121_RETROSPECTIVE_INQUIRY as b121


def test_actual_study_owner_exposes_b124_entrypoints(monkeypatch):
    seen = []
    def spy(name, result):
        def delegated(self, *args, **kwargs):
            seen.append((name, self, args, kwargs))
            return result
        return delegated
    for module, result in ((b94, 'b94'), (b104, 'b104'), (b120, 'b120'), (b121, 'b121')):
        monkeypatch.setattr(module, 'receive', spy(module.__name__, result))
    owner = Study(None, 'basis', {}, {}, ())
    panel, pin = ('Y',), 'source-pin'
    assert owner.receive_refinement_cycle(panel, pin, ('f0',), ('r',), ('X',), ('Z',), 'W', 'Y', 'P',
                                              'domains', (1,), (1,), training_options={'max_order': 1}) == 'b94'
    calibration = owner.receive_quantitative_calibration(panel, pin, 'target', 'val-source', 'val-panel',
                                                         'val-pin', 'val-target', 'grammar', 'block', (0, 1),
                                                         'grid', receipt='cal-receipt')
    assert calibration == 'b104'
    hybrid = owner.receive_retained_hybrid(panel, pin, 'request', 'frozen', receipt='hybrid-receipt',
                                           prepare_options={'depth': 0}, proof_options={'query_cap': 1},
                                           allocation_options={'allocation_cap': 1}, wire_options={'byte_cap': 2})
    assert hybrid == 'b120'
    retrospective = owner.retrospective_quantitative_inquiry(panel, pin, 'request', 'frozen',
                                                              withholding=((),), field_costs={'Y': 1}, depth=1)
    assert retrospective == 'b121'
    assert [name for name, *_ in seen] == ['B94_RETAINED_REFINEMENT_CYCLE',
                                           'B104_CALIBRATION_PROVENANCE',
                                           'B120_RETAINED_HYBRID_RECEPTION',
                                           'B121_RETROSPECTIVE_INQUIRY']
    assert all(owner_obj is owner for _, owner_obj, _, _ in seen)
    assert seen[1][3]['receipt'] == 'cal-receipt'
    assert seen[2][3] == {'receipt': 'hybrid-receipt', 'prepare_options': {'depth': 0},
                          'proof_options': {'query_cap': 1},
                          'allocation_options': {'allocation_cap': 1},
                          'wire_options': {'byte_cap': 2}}
    assert seen[3][3] == {'withholding': ((),), 'field_costs': {'Y': 1}, 'depth': 1}
