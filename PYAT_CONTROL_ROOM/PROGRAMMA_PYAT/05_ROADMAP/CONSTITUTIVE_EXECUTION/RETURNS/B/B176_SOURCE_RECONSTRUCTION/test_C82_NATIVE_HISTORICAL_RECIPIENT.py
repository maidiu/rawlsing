"""Actual retained generated FORGE/DHIKRYMULCH and C6 read; not a native source grant."""
from dataclasses import replace
import pytest
from C70_CONSTITUTIVE_RECIPIENT import prepare,read,C6Intent
from test_C70_CONSTITUTIVE_RECIPIENT import intent
from test_C78_CONSTITUTIVE_HORIZON import joint


def test_actual_retained_historical_join(tmp_path):
    pytest.importorskip('mastra.recipient')
    from test_actual_retained_compound import fixture
    from mastra import recipient as r
    from mastra.families import Held
    from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,ENTRY_NADIA,HELD_WORLD_STATE
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    e=fixture(tmp_path,'ALIGNED'); s,f=e.s,e.finding
    owner,q=r._resolve(s,f); targets=tuple(map(r.exact_ref,q.target_refs))
    sl=owner.joint_workspace(q.ref).query_by_refs(targets[2:],dict(zip(targets[:2],('0','0')))).ref
    c,ad=joint(); i=replace(intent(c,q.ref,f.receipt.ref,sl),activities=('home-A:care',))
    p=prepare(s,f,i,admitted=(*ad,i)); calls=s.calls
    for entrance in (ENTRY_PARENT,ENTRY_NADIA):
        spec=C6Intent(p,entrance,'constitutive-rivals',0)
        out=read(s,f,p,admitted=(*ad,i,p,spec),c6=spec)
        assert len(out.cases)==2 and len({x.law for x in out.cases})==1
        assert {x.material.state for x in out.cases}=={'FEASIBLE','BLOCKED_IN_MODEL'}
        assert tuple(x.origins for x in out.cases)==p.origins
        assert all(len(x.origins)==2 and not x.recipes and not x.rules for x in out.cases)
        cells=[]
        for x in out.cases:
            found=set()
            for packet,world in x.provision.entrances:
                m=packet.material()
                assert m['entrance']==entrance and m['world_or_actor_issuer'] is None
                assert m['actor_state_transition'] is None and world.step['state']==HELD_WORLD_STATE
                found.add(tuple(c['candidate_state'] for c in m['hypothetical_joint_configuration']))
            cells.append(found)
        assert all(x==cells[0] for x in cells) and cells[0]
        assert s.calls==calls and not e.e['path'].exists()
    resolver=s.acquired[0]._resolver
    resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):read(s,f,p,admitted=(*ad,i,p))
