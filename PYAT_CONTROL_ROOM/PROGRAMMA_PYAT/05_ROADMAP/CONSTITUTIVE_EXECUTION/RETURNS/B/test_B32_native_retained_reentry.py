"""Full native court: run with A29 c6_provisions and A24 refine_many installed.

Uses existing generated-only I03/cold retained fixtures, not original data.
The detached B environment cannot execute this test (native deps unavailable).
"""
import pytest
from B08_ECONOMY_FIXTURE import acquire, issue_followup
from mastra.test_cycle import study
from mastra.test_field import town
from mastra.recipient import Situated, serve
from mastra.families import Held
from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority
from rawlsing_next.pre553_empirical_objects import canonical_json, exact_ref, semantic_hash
from rawlsing_next.pre553_c6_seam_contextual_entrances import (
    ENTRY_PARENT, ENTRY_NADIA, HELD_WORLD_STATE, C6ContextualEntrance,
)
from c6_provisions import provisions
from c6_provision_replay import PinnedEntrance, replay_provisions
from json import loads


@pytest.mark.parametrize('mode',['ALIGNED','OPPOSED'])
def test_native_plural_cold_reentry(tmp_path,mode,monkeypatch):
    e=acquire(tmp_path,mode)
    s=study(e)
    s.learn('XWYZ');s.learn('XWPQ')
    trail,_=s.explore(issuer=lambda axes:issue_followup(e,targets=axes)[0],budget=1)
    finding=trail[0][1]
    e['path'].unlink()
    field=town(clinic=False)
    req=Situated('parent',field.scope,exact_ref(finding.receipt.material()['source_query_ref']),
                 'explicit test correspondence',('0','0'),('shift','return'))
    _,(answer,)=serve(s,finding,_authority('MASTRA-TEST-ONLY'),field,[req])
    sl=exact_ref(answer['empirical_slice']['projection_ref'])
    entries=[]
    for entrance in (ENTRY_PARENT,ENTRY_NADIA):
        (provision,)=provisions(s,finding,[(field,req)],slice_ref=sl,entrance=entrance,
                               slot='test receiver',seed=17,min_disclosure_cell_n=2)
        assert len(provision.entrances)==2 and not provision.withheld
        for p,w in provision.entrances:
            assert w.step['state']==HELD_WORLD_STATE and w.step['cells']==[]
            m=p.material();v=[c['candidate_state'] for c in m['hypothetical_joint_configuration']]
            assert v[:2]==['0','0'] and (v[2]==v[3])==(mode=='ALIGNED')
            assert m['original_selected_cell_n_if_disclosable']==2
            # Independently retain exact reference, serialize the candidate.
            pin=exact_ref(loads(canonical_json(p.ref.as_dict())))
            entries.append(PinnedEntrance(C6ContextualEntrance(canonical_json(m),semantic_hash(m)),pin,17))
    fresh=study(e)
    fresh.acquired.extend(s.acquired)
    fresh.learn('XWYZ');fresh.learn('XWPQ')
    q=next(q for q in fresh.propose() if q.axes==finding.question.axes)
    same=fresh.investigate(q,require_observed=True)
    assert same.receipt.ref==finding.receipt.ref and fresh.calls==0
    import mastra.recipient as recipient
    native=recipient.build_empirical_field_forge_v3_handoff
    builds=[]
    def counted(**kw):
        builds.append(1);return native(**kw)
    monkeypatch.setattr(recipient,'build_empirical_field_forge_v3_handoff',counted)
    result=replay_provisions(fresh,same,entries)
    assert len(builds)==1 and len(result)==4 and fresh.calls==0
    assert tuple(p.ref for p,w in result)==tuple(x.expected_ref for x in entries)
    assert all(w.step['state']==HELD_WORLD_STATE and w.step['cells']==[] and w.step['denominator'] is None for p,w in result)
    a=entries[0];m=a.receipt.material();m['scenario_slot_not_actor_id']='substituted'
    fake=C6ContextualEntrance(canonical_json(m),semantic_hash(m))
    with pytest.raises(Held,match='independent C6'):
        replay_provisions(fresh,same,[PinnedEntrance(fake,a.expected_ref,17)])
    assert len(builds)==1 and fresh.calls==0
    with pytest.raises(Held,match='path or seed'):
        replay_provisions(fresh,same,[PinnedEntrance(a.receipt,a.expected_ref,18)])
    assert fresh.calls==0
