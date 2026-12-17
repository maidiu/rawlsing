"""Actual C87 plural lineage support at both retained C6 entrance types."""
from dataclasses import replace
import pytest
from test_C87_LINEAGE_RECIPIENT import fixture as lineage_fixture
from test_actual_retained_compound import fixture
from test_C70_CONSTITUTIVE_RECIPIENT import intent
from C70_CONSTITUTIVE_RECIPIENT import prepare,read,C6Intent
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from mastra import recipient as r
from mastra.families import Held
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,ENTRY_NADIA,HELD_WORLD_STATE


def test_actual_plural_lineage_recipient(tmp_path):
    e=fixture(tmp_path,'ALIGNED');s,f=e.s,e.finding;calls=s.calls
    owner,q=r._resolve(s,f);targets=tuple(map(r.exact_ref,q.target_refs))
    sl=owner.joint_workspace(q.ref).query_by_refs(targets[2:],dict(zip(targets[:2],('0','0')))).ref
    t,ad=lineage_fixture();i=replace(intent(t,q.ref,f.receipt.ref,sl,withdrawn=()),activities=('assist-7',))
    p=prepare(s,f,i,admitted=(*ad,i));ad=(*ad,i,p)
    laws=[]
    for entrance in (ENTRY_PARENT,ENTRY_NADIA):
        spec=C6Intent(p,entrance,'lineage-family',0);out=read(s,f,p,admitted=(*ad,spec),c6=spec)
        c,=out.cases;origins=c.origins[0][1]
        assert len(origins)==2 and len({o.lineage for o in origins})==2
        assert origins[0].terminal_states==origins[1].terminal_states and c.material.state=='FEASIBLE'
        assert c.provision.entrances
        for packet,world in c.provision.entrances:
            assert packet.material()['actor_state_transition'] is None and world.step['state']==HELD_WORLD_STATE
        laws.append(c.law)
    assert laws[0]==laws[1] and s.calls==calls and not e.e['path'].exists()
    with pytest.raises(DiscoveryHold):read(s,f,p,admitted=tuple(x for x in ad if x!=t.family.prepared.search.adjacent[0].menus[0]))
    resolver=s.acquired[0]._resolver;resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):read(s,f,p,admitted=ad)
