"""Actual retained generated source and C6 course-family court; no source grant."""
from dataclasses import replace
import pytest
from C98_SITUATED_RETAINED_FAMILY import prepare,bind,read,dependencies,bound_dependencies,Entrance,entrances
from test_C98_SITUATED_RETAINED_FAMILY import inputs


def test_actual_retained_situated_family(tmp_path):
    pytest.importorskip('mastra.recipient')
    from test_actual_retained_compound import fixture
    from mastra import recipient as r
    from mastra.families import Held
    from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,ENTRY_NADIA,HELD_WORLD_STATE
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    e=fixture(tmp_path,'ALIGNED');s,f=e.s,e.finding
    owner,q=r._resolve(s,f);targets=tuple(map(r.exact_ref,q.target_refs))
    sl=owner.joint_workspace(q.ref).query_by_refs(targets[2:],dict(zip(targets[:2],('0','0')))).ref
    search,ad=inputs(q.ref,f.receipt.ref,sl);p=prepare(search,admitted=ad)
    ad=(*ad,*dependencies(p));b=bind(s,f,p,admitted=ad);ad=(*ad,*bound_dependencies(b));calls=s.calls
    for entry in (ENTRY_PARENT,ENTRY_NADIA):
        spec=Entrance(entry,'situated-family',0);specs=entrances(b,spec,admitted=(*ad,spec))
        out=read(s,f,b,admitted=(*ad,spec,*specs),entrance=spec,c6=specs)
        assert len(out.results)==4
        cases=[c for _,_,x in out.results for c in x.cases]
        assert len({c.law for c in cases})==1
        assert {c.material.state for c in cases}=={'FEASIBLE','BLOCKED_IN_MODEL'}
        cells=[]
        for c in cases:
            found=set()
            for packet,world in c.provision.entrances:
                m=packet.material()
                assert m['entrance']==entry and m['world_or_actor_issuer'] is None
                assert m['actor_state_transition'] is None and world.step['state']==HELD_WORLD_STATE
                found.add(tuple(x['candidate_state'] for x in m['hypothetical_joint_configuration']))
            cells.append(found)
        assert cells[0] and all(x==cells[0] for x in cells)
        assert s.calls==calls and not e.e['path'].exists()
    resolver=s.acquired[0]._resolver
    resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):read(s,f,b,admitted=ad)
