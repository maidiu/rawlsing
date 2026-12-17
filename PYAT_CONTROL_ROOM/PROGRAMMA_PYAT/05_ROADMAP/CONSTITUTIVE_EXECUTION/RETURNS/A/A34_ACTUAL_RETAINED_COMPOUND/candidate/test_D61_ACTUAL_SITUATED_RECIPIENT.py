"""Generated situated practice family through the actual retained C6 reader."""
from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C93_SITUATED_OPPORTUNITIES import prepare as generate, receive, dependencies
from C70_CONSTITUTIVE_RECIPIENT import prepare, read, C6Intent
from test_C93_SITUATED_OPPORTUNITIES import fixture as situated_fixture
from test_C70_CONSTITUTIVE_RECIPIENT import intent
from test_actual_retained_compound import fixture
from mastra import recipient as r
from mastra.families import Held
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT, ENTRY_NADIA, HELD_WORLD_STATE


def test_actual_situated_opportunities_reach_both_entrances(tmp_path):
    e=fixture(tmp_path,'ALIGNED');s,f=e.s,e.finding;calls=s.calls
    owner,q=r._resolve(s,f);targets=tuple(map(r.exact_ref,q.target_refs))
    sl=owner.joint_workspace(q.ref).query_by_refs(targets[2:],dict(zip(targets[:2],('0','0')))).ref
    search,ad=situated_fixture(); p=generate(search,admitted=ad);ad=(*ad,*dependencies(p))
    root=receive(p,admitted=ad,warrant='independently modeled situated carry');ad=(*ad,root)
    def activity(t,roles):
        return next(o.key for a,o in p.assignments if a.template==t and dict(a.roles)==roles)
    child=activity('assist',{'worker':'worker','beneficiary':'child'})
    elder=activity('assist',{'worker':'worker','beneficiary':'elder'})
    uncertain=activity('assist',{'worker':'other','beneficiary':'elder'})
    requests=(('worker',(child,),(),'FEASIBLE'),('worker',(child,elder),(),'BLOCKED_IN_MODEL'),
              ('other',(uncertain,),(),'CONTINGENT'),('worker',(child,),('company',),'BLOCKED_IN_MODEL'))
    laws=[]; prepared=[]
    for role,activities,withdrawn,expected in requests:
        i=replace(intent(root,q.ref,f.receipt.ref,sl,withdrawn=withdrawn),role=role,activities=activities)
        prep=prepare(s,f,i,admitted=(*ad,i)); full=(*ad,i,prep);prepared.append((prep,full))
        for entrance in (ENTRY_PARENT,ENTRY_NADIA):
            spec=C6Intent(prep,entrance,'situated-practice',0)
            out=read(s,f,prep,admitted=(*full,spec),c6=spec);case,=out.cases
            assert case.material.state==expected and case.usable_in_model==(expected=='FEASIBLE')
            assert len(case.origins[0][1])==2 and len({o.lineage for o in case.origins[0][1]})==2
            assert case.provision.entrances and out.selected is out.route_probability is out.actor_state_transition is None
            for packet,world in case.provision.entrances:
                assert packet.material()['actor_state_transition'] is None and world.step['state']==HELD_WORLD_STATE
            laws.append(case.law)
    assert all(law==laws[0] for law in laws) and s.calls==calls and not e.e['path'].exists()
    prep,full=prepared[0]
    for dependency in (search.menus[0].candidates[0],search.constraints[0],p):
        with pytest.raises(DiscoveryHold):read(s,f,prep,admitted=tuple(x for x in full if x!=dependency))
    resolver=s.acquired[0]._resolver;resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):read(s,f,prep,admitted=full)
