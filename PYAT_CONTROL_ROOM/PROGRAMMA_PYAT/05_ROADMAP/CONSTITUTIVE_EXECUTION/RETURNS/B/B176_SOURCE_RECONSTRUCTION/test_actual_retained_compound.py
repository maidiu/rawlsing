"""Actual retained source -> MASTRA Study -> C30/D12 -> C6 held world.
Generated-only B08 permissions; native libz3 via limited test bridge.
No replacement empirical workspace, C6 assembler, or solver operation.
"""
from dataclasses import replace
from collections import Counter
from time import perf_counter
from types import SimpleNamespace as N
import pytest
from B08_ECONOMY_FIXTURE import acquire, issue_followup
from mastra.test_cycle import study
from mastra.field import Field,Activity,Record
from mastra.families import Event,match,Held
from mastra.participation import Correspondence,Participation
from mastra import recipient as r
from exposure import Exposure
from C26_INTERPENETRATION import Binding,Conjunction
from joined_entrance import prepare, read_profile
from compound_profile_recipient import ProfileBinding,read_compound
from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,ENTRY_NADIA,HELD_WORLD_STATE
from rawlsing_next.pre553_saved_durable_delivery import open_country_product


def reopen(p, receipt):
    return open_country_product(p._closure.root_path,expected_root=p._question_root(),
        expected_release_ref=p._closure.release_identities[0].release_ref,country_receipt=receipt,
        workload=p._workload,resolver=p._resolver,host=p._host,purpose=p._purpose)


def fixture(tmp_path,mode,recorded=False):
    t=perf_counter();e=acquire(tmp_path,mode);acquisition=perf_counter()-t
    s=study(e);s.learn('XWYZ');s.learn('XWPQ')
    t=perf_counter();trail,pending=s.explore(issuer=lambda axes:issue_followup(e,targets=axes)[0],budget=1)
    inquiry=perf_counter()-t
    assert s.calls==1 and len(trail)==1 and trail[0][0].axes==tuple('XWYP')
    finding=trail[0][1];assert finding.rate==(1 if mode=='ALIGNED' else 0)
    e['path'].unlink();assert not e['path'].exists()
    basis=s.evidence()[0];assert basis.frame[1]==16
    a=Field('work','one',3,{'hours':1,'income':0},(
        Activity('entry',0,('p',),'arrival'),
        Activity('shift',1,('p','firm'),'work shift',uses={'hours':1},yields={'income':1}),
        Activity('training',1,('p','firm'),'paid study',uses={'hours':1},yields={'income':1}),
        Activity('claim',2,('p','office'),'income recognized',requires={'income':1},veto=('firm',))))
    b=Field('care','one',3,{'time':1,'standing':0},(
        Activity('care',1,('person','house'),'care',uses={'time':1}),
        Activity('course',1,('person','school'),'recognized study',uses={'time':1},yields={'standing':1}),
        Activity('apply',2,('person','bureau'),'standing required',requires={'standing':1},veto=('school',))))
    x=Binding(a.scope,(('hours','hour'),('income','income')),(('entry','entry'),('shift','shift'),('training','study'),('claim','apply')),(('p','p'),('firm','provider'),('office','office')),(),'work map')
    y=Binding(b.scope,(('time','hour'),('standing','standing')),(('care','care'),('course','study'),('apply','apply')),(('person','p'),('house','house'),('school','provider'),('bureau','office')),(),'care map')
    p=Conjunction('joint','one',3,(x,y),'generated shared hour, study, and application')
    rec=Record(a.scope,1,(('entry',True),)+((('training',True),) if recorded else ()), 'work record')
    q=Record(b.scope,1,(),'care record incomplete')
    ex=Exposure(a.scope,'study','p',(('training',),),'income exposure')
    ey=Exposure(b.scope,'study','person',(('course',),),'standing exposure')
    def model(f,act,role,k,extra=()):
        return Correspondence(basis,f.scope,((k,s.refs[k],s.meanings[k]),),(Participation(act,role,match(**{k:r.canonical_json('1')}),'hypothesis '+k),*extra),'local model')
    # Prospective activity has an explicit, nondiscriminating bearer link;
    # the C6-specific constraint is not inferred from that activity.
    link=Participation('claim','p',Event(('Y',),frozenset((r.canonical_json(v),) for v in ('0','1'))),'explicit future bearer')
    m,n=model(a,'training','p','Y',(link,)),model(b,'course','person','P')
    prepared=prepare(s,(a,b),p,((rec,(ex,)),(q,(ey,))),(m,n),admitted=(p,x,y,rec,q,ex,ey,m,n))
    joined=prepared.joined
    owner,q=r._resolve(s,finding);targets=tuple(map(r.exact_ref,q.target_refs))
    sl=owner.joint_workspace(q.ref).query_by_refs(targets[2:],dict(zip(targets[:2],('0','0')))).ref
    binding=ProfileBinding(r.Situated('p',joined.field.scope,q.ref,'explicit generated source link',('0','0'),('apply',)), 'apply','independently admitted prospective same-bearer premise')
    admitted=(joined.history.record,*joined.history.exposures,joined.correspondence,binding)
    def read(**kw):
        return read_profile(s,finding,prepared,kw.pop('binding',binding),{'application':(('apply',),)},minimum=1,admitted=kw.pop('admitted',admitted),slice_ref=sl,entrance=kw.pop('entrance',ENTRY_PARENT),slot='test',seed=0,interventions=((),('provider',)),**kw)
    print('SOURCE',mode,'country acquisition',round(acquisition,3),'inquiry',round(inquiry,3),'retained bytes',sum(f.stat().st_size for f in e['products'].rglob('*') if f.is_file()),flush=True)
    return N(e=e,s=s,joined=joined,read=read,admitted=admitted,binding=binding,finding=finding)


def timed(e):
    t=perf_counter();out=e.read();elapsed=perf_counter()-t
    assert e.s.calls==1 and not e.e['path'].exists()
    print('READ',round(elapsed,3),'histories',len(out.recipient.alternatives),'profile reaches',sum(c.reach is not None for c in out.courts),flush=True)
    return out


def check_packets(out,expected):
    for h in out.recipient.alternatives:
        cells={}
        for packet,world in h.provision.entrances:
            m=packet.material();value=tuple(c['candidate_state'] for c in m['hypothetical_joint_configuration'])
            assert m['original_selected_cell_n_if_disclosable']==2
            assert m['world_or_actor_issuer'] is None and m['actor_state_transition'] is None
            assert world.step['state']==HELD_WORLD_STATE and not world.step['cells']
            cells[value[-2:]]=packet.ref
        assert set(cells)==expected
    return cells


def test_actual_retained_alignment(tmp_path,monkeypatch):
    e=fixture(tmp_path,'ALIGNED');count=[];original=e.joined.field.prefixes
    monkeypatch.setattr(e.joined.field,'prefixes',lambda *a,**k:(count.append(1),original(*a,**k))[1])
    out=timed(e);assert len(count)==1 and len(out.recipient.alternatives)==4
    cells=check_packets(out,{('0','0'),('1','1')})
    active=next(x for x in out.recipient.alternatives if 'study' in x.prefix.occurred)
    assert active.provision.material.state=='FEASIBLE' and active.interventions[0].joint_material_capacity==(1,1)
    assert {g.packet_ref:g.state for g in active.interventions[0].profiles}=={cells['0','0']:'IMPOSSIBLE',cells['1','1']:'ALL_COHORTS'}
    assert all(g.state=='JOINT_MATERIAL_BLOCKED' for h in out.recipient.alternatives for g in h.interventions[1].profiles)
    assert sum(c.reach is not None for c in out.courts)==2 and out.research.revisions is None
    again=timed(e);assert check_packets(again,set(cells))==cells
    assert [[g.state for i in h.interventions for g in i.profiles] for h in again.recipient.alternatives]==[[g.state for i in h.interventions for g in i.profiles] for h in out.recipient.alternatives]
    assert len(count)==2
    t=perf_counter();e.s.cold=reopen(e.s.cold,e.e['receipt']);e.s.acquired[:]=[reopen(p,e.e['receipt']) for p in e.s.acquired]
    print('FRESH_ARCHIVE_REOPEN',round(perf_counter()-t,3),flush=True)
    cold=timed(e);assert check_packets(cold,set(cells))==cells
    assert [[g.state for i in h.interventions for g in i.profiles] for h in cold.recipient.alternatives]==[[g.state for i in h.interventions for g in i.profiles] for h in out.recipient.alternatives]
    assert len(count)==3
    from c6_provision_replay import PinnedEntrance,replay_provisions
    # Expected refs kept by test receiver from the previous accepted read,
    # not recomputed from the candidate being replayed.
    accepted={p.ref:p for p,_ in out.recipient.alternatives[0].provision.entrances}
    entries=tuple(PinnedEntrance(p,ref,0) for ref,p in accepted.items())
    t=perf_counter();replayed=replay_provisions(e.s,e.finding,entries)
    print('B32_REENTRY',round(perf_counter()-t,3),flush=True)
    assert {p.ref for p,w in replayed}==set(accepted)
    assert all(w.step['state']==HELD_WORLD_STATE and not w.step['cells'] for _,w in replayed)
    assert e.s.calls==1 and not e.e['path'].exists()
    with pytest.raises(Held):replay_provisions(e.s,e.finding,(replace(entries[0],seed=9),))
    with pytest.raises(Held):replay_provisions(e.s,e.finding,entries,packet_budget=1)
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    resolver=e.s.acquired[0]._resolver
    resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):e.read()


def test_actual_retained_counterevidence(tmp_path):
    e=fixture(tmp_path,'OPPOSED',recorded=True);out=timed(e)
    check_packets(out,{('0','1'),('1','0')})
    assert out.research.historical_support.conclusion=='IMPOSSIBLE'
    assert len(out.research.revisions['revisions'])==2
    active,=out.recipient.alternatives
    assert active.provision.material.state=='FEASIBLE'
    assert all(g.state=='HISTORICAL_MODEL_IMPOSSIBLE' for g in active.interventions[0].profiles)
    assert all(c.reach is None for c in out.courts)


def test_actual_guards(tmp_path):
    e=fixture(tmp_path,'ALIGNED')
    with pytest.raises(Held,match='unadmitted'):e.read(admitted=e.admitted[:-1])
    with pytest.raises(Held,match='packet budget'):e.read(packet_budget=1)
    hidden=e.read(min_disclosure_cell_n=3)
    assert all(x.provision.withheld and not x.provision.entrances for x in hidden.recipient.alternatives)
    assert not hidden.courts
    e.s.meanings['P']=replace(e.s.meanings['P'],edition='changed')
    with pytest.raises(Held):e.read()
