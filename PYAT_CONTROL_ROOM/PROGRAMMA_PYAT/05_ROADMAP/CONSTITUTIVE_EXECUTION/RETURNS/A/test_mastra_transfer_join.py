"""Use exact MASTRA checkout and its check.py dependencies."""
from mastra_transfer_reader import transfer_and_project


def test_actual_mastra_transfer_reaches_cei(tmp_path, monkeypatch):
    from mastra import participation
    from mastra.test_participation import test_learn_and_break_practice_analogies
    actual = participation.investigate_transfer
    seen = []
    def intercept(*args, **kwargs):
        with monkeypatch.context() as m:
            m.setattr(participation, 'investigate_transfer', actual)
            reading = transfer_and_project(*args, **kwargs)
        seen.append(reading)
        return reading.rounds
    monkeypatch.setattr(participation, 'investigate_transfer', intercept)
    test_learn_and_break_practice_analogies(tmp_path, monkeypatch)
    reading, = seen
    assert reading.rounds[0].request == ('Z','P')
    assert len(reading.rivals) == 2
    assert all(r['status'] == 'CONTRADICTED_AT_MODELED_SCOPE' for r in reading.rivals)
    assert reading.next_operation.startswith('REOPEN_PRACTICE')
    assert reading.request is None
    assert reading.authority.startswith('GENERATED_CANDIDATE_ONLY')
