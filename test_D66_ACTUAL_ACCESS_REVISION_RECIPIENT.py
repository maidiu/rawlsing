"""Actual retained C6 read across independently warranted same-date access revision."""
from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C73_RELATIONAL_POSITIONS import fields
from C93_SITUATED_OPPORTUNITIES import basis
from C95_SITUATED_ACCESS_REVISION import Answer
from test_C95_SITUATED_ACCESS_REVISION import update
from test_C94_SITUATED_REPRODUCTION import fixture as situated_fixture
from test_actual_retained_compound import fixture
from test_C70_CONSTITUTIVE_RECIPIENT import intent
from C70_CONSTITUTIVE_RECIPIENT import prepare,read,C6Intent
from mastra import recipient as r
from mastra.families import Held
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,ENTRY_NADIA,HELD_WORLD_STATE


def test_actual_retained_access_revision_preserves_law_and_identity(tmp_path):
    e=fixture(tmp_path,'ALIGNED');s,f=e.s,e.finding;calls=s.calls
    owner,q=r._resolve(s,f);targets=tuple(map(r.exact_ref,q.target_refs))
    sl=owner.joint_workspace(q.ref).query_by_refs(targets[2:],dict(zip(targets[:2],('0','0')))).ref
    search,ad=situated_fixture();root=search.root;old=basis(root)
    deny=Answer('labor',6,'worker','other',False,'dated labor denial','independent exact access evidence')
    missing=Answer('assist',7,'worker','other',None,'unavailable care receipt','no inference')
    mid,ad=update(root,(deny,missing),ad)
    grant=replace(missing,available=True,receipt='independent dated care permission',warrant='exact resolved care access')
    end,ad=update(mid,(grant,),ad)
    def key(t,b):return next(o.key for a,o in old.assignments if a.template==t and dict(a.roles)['worker']==b)
    labor=key('labor','other');care=key('assist','other');before,=fields(root,admitted=ad);after,=fields(end,admitted=ad)
    assert set(before[0].field.rules)==set(after[0].field.rules) and before[1]==after[1]
    expected=((root,care,'CONTINGENT'),(mid,care,'CONTINGENT'),(end,care,'FEASIBLE'),(end,labor,'BLOCKED_IN_MODEL'))
    laws=[];final=None
    for t,k,status in expected:
        i=replace(intent(t,q.ref,f.receipt.ref,sl,withdrawn=()),role='other',activities=(k,))
        p=prepare(s,f,i,admitted=(*ad,i));full=(*ad,i,p);final=(p,full)
        for entrance in (ENTRY_PARENT,ENTRY_NADIA):
            spec=C6Intent(p,entrance,'revised-situated-access',0)
            out=read(s,f,p,admitted=(*full,spec),c6=spec);case,=out.cases
            assert case.material.state==status and case.usable_in_model==(status=='FEASIBLE')
            assert case.origins[0][1]==before[1] and case.provision.entrances
            assert out.selected is out.route_probability is out.actor_state_transition is None
            for packet,world in case.provision.entrances:
                assert packet.material()['actor_state_transition'] is None and world.step['state']==HELD_WORLD_STATE
            laws.append(case.law)
    assert all(law==laws[0] for law in laws) and s.calls==calls and not e.e['path'].exists()
    p,full=final
    for dependency in (root,mid,deny,grant):
        with pytest.raises(DiscoveryHold):read(s,f,p,admitted=tuple(x for x in full if x!=dependency))
    resolver=s.acquired[0]._resolver;resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):read(s,f,p,admitted=full)
