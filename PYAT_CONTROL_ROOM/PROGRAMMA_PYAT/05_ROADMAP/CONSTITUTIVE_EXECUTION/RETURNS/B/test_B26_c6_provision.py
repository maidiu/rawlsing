"""Adverse C6 binding and economy court; original owner operations are doubles."""
import pytest
from test_c6_provisions import setup, Held


def test_withhold_all_without_c4_build(setup,monkeypatch):
    e=setup; builds=[]; original=e.rec.build_empirical_field_forge_v3_handoff
    def build(**kw):
        builds.append(kw);return original(**kw)
    monkeypatch.setattr(e.rec,'build_empirical_field_forge_v3_handoff',build)
    result=e.read(min_disclosure_cell_n=3)
    assert all(x.withheld and not x.entrances and x.empirical_state=='CONDITIONAL_SOURCE_SUPPORT' for x in result)
    assert not builds and not e.calls
    result=e.read()
    assert len(builds)==1 and len(e.calls)==1 and all(len(x.entrances)==1 for x in result)


@pytest.mark.parametrize('field,value',[('entrance','nadia'),('scenario_slot_not_actor_id','different'),
    ('min_disclosure_cell_n',3),('conditioned_raw_n_if_disclosable',9),
    ('source_states_conditioning',[dict(axis=0,exact_state='0')])])
def test_exact_requested_entrance_and_full_context(setup,monkeypatch,field,value):
    e=setup;original=e.rec.assemble_c6_contextual_entrance
    def mutate(**kw):
        packet=original(**kw);packet.m[field]=value;return packet
    monkeypatch.setattr(e.rec,'assemble_c6_contextual_entrance',mutate)
    with pytest.raises(Held,match='requested entrance or conditioning'):e.read()


def test_packet_budget_separate_from_scan_and_disclosure(setup):
    e=setup
    a,b=e.read(packet_budget=1)
    assert len(a.entrances)==len(b.entrances)==1 and a.withheld and len(e.calls)==1
    e.calls.clear();e.rows.append(dict(output_states=['0','0','1','0'],raw_count=2))
    with pytest.raises(Held,match='packet budget'):e.read(packet_budget=1)
    assert not e.calls
    with pytest.raises(Held,match='plural C6 budget'):e.read(budget=1,packet_budget=8)
    assert not e.calls
    with pytest.raises(ValueError,match='packet budget'):e.read(packet_budget=0)
