"""B33: native generated I03/cold S04 -> DHIKR/FF01/C4/C5/C6 -> D12/C30.
The Study and cold-owner adapter bind actual owner receipts; not the MASTRA
physical retained-product owner or the original survey. Material premises
are the D12 generated shared-hour/care/work exercise. No actor issuance.
"""
from dataclasses import replace
from fractions import Fraction as F
from types import SimpleNamespace as N
from collections import Counter
import pytest
from rawlsing_next.tests import test_pre553_empirical_query as native
from rawlsing_next.pre553_empirical_objects import exact_ref, canonical_json
from rawlsing_next.pre553_s04_first_consumer import receive_s04_first_consumer
from rawlsing_next.pre553_s04_general_joint_algebra import S04GeneralJointWorkspace
from rawlsing_next.pre553_s04_cold_custody import (SOURCEFREE_ASSERTION, S04ExternalRootPin,
    freeze_s04_i03_sourcefree, write_s04_sourcefree_private, read_s04_sourcefree_private, read_s04_cold_preimages)
from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT, ENTRY_NADIA, HELD_WORLD_STATE
from mastra import recipient as r
from mastra.field import Field, Activity, Record
from mastra.families import Basis, Bound, Event, match, Held
from mastra.participation import Correspondence, Participation
from exposure import Exposure
from C26_INTERPENETRATION import Binding, Conjunction
from C30_JOINED_READER import assemble
from compound_profile_recipient import ProfileBinding, read_compound
from c6_provision_replay import PinnedEntrance, replay_provisions


def native_fixture(tmp_path, monkeypatch, aligned=True):
    tag='B33-ALIGNED' if aligned else 'B33-OPPOSED'
    rows=[dict(id=str(i),responses=dict(X=0,W=0,A=i//2,B=i//2 if aligned else 1-i//2)) for i in range(4)]
    src=native._build_source(tag,rows); qa=native._query_authority(tag)
    pred=native._branch_predicate(src,qa); q=native._query(src,qa,pred,tuple('XWAB'),tag=tag)
    execution=native._run(src,qa,pred,q)
    assert execution.facts[0].typed_state=='SUPPORTED'
    first=receive_s04_first_consumer(query=q,execution=execution,conditioner_index=0)
    pin=S04ExternalRootPin(q.ref,execution.facts[0].ref,execution.release_refs[0])
    bundle=freeze_s04_i03_sourcefree(query=q,execution=execution,knowledge=first.knowledge,sourcefree_origin_assertion=SOURCEFREE_ASSERTION)
    path=write_s04_sourcefree_private(tmp_path/'private',bundle)
    expected=first.knowledge.ref
    del src,qa,pred,q,execution,first,bundle
    def no_i03(*args,**kwargs):raise AssertionError('second I03 execution prohibited')
    monkeypatch.setattr(native,'execute_empirical_query',no_i03)
    from rawlsing_next import pre553_empirical_query as i03
    monkeypatch.setattr(i03,'execute_empirical_query',no_i03)
    read=read_s04_cold_preimages(read_s04_sourcefree_private(path),external_root=pin)
    assert read.knowledge.ref==expected
    q=read.query; axes=tuple('XWAB'); targets=tuple(map(exact_ref,q.target_refs))
    workspace=S04GeneralJointWorkspace(knowledge=read.knowledge,expected_knowledge_ref=expected)
    receipt=workspace.query_by_refs(targets,{})
    baseline=workspace.query_by_refs(targets[2:],dict(zip(targets[:2],('0','0'))))
    finding=N(question=N(axes=axes),receipt=receipt)
    counts=Counter()
    class Owner:
        def _question_root(self):return pin.fact_ref
        def _question_query(self,key):assert key==pin.query_ref;return read.query
        def joint_workspace(self,key):assert key==pin.query_ref;counts['workspace']+=1;return workspace
        def read_s04(self,key,conditioner_index):
            assert key==pin.query_ref and conditioner_index==0
            counts['read_s04']+=1
            fresh=read_s04_cold_preimages(read_s04_sourcefree_private(path),external_root=pin)
            return N(first_consumer=receive_s04_first_consumer(query=fresh.query,execution=fresh.execution,conditioner_index=0))
    class Study:
        basis=Basis('generated','period','raw','same members',('four',4))
        positions=axes[:2];refs=dict(zip(axes,targets));meanings={k:'meaning '+k for k in axes}
        findings=(finding,);cold=Owner();acquired=();calls=0;revision=0
        def _roles(self,a):assert a and len(set(a))==len(a) and set(a)<=self.refs.keys()
        def _live(self,q):assert q is finding.question
        def _read(self,a):assert a==axes;return dict(answer=receipt,selected_product_root=pin.fact_ref,selected_query_ref=pin.query_ref)
        def evidence(self):
            cells=receipt.material()['complete_output_cells']
            domains={a:tuple(sorted({canonical_json(c['output_states'][i]) for c in cells})) for i,a in enumerate(axes)}
            bs=tuple(Bound(self.basis,'native-'+str(self.revision),match(**dict(zip(axes,map(canonical_json,c['output_states'])))),F(c['raw_count'],4),F(c['raw_count'],4)) for c in cells)
            return self.basis,domains,bs
    return N(s=Study(),finding=finding,slice_ref=baseline.ref,pin=pin,counts=counts)


def material_fixture(e,recorded=False):
    s=e.s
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
        return Correspondence(s.basis,f.scope,((k,s.refs[k],s.meanings[k]),),(Participation(act,role,match(**{k:r.canonical_json('1')}),'hypothesis '+k),*extra),'local model')
    link=Participation('claim','p',Event(('A',),frozenset((r.canonical_json(v),) for v in ('0','1'))),'explicit future bearer')
    m,n=model(a,'training','p','A',(link,)),model(b,'course','person','B')
    joined=assemble(s,(a,b),p,((rec,(ex,)),(q,(ey,))),(m,n),admitted=(p,x,y,rec,q,ex,ey,m,n))
    binding=ProfileBinding(r.Situated('p',joined.field.scope,e.pin.query_ref,'explicit generated source link',('0','0'),('apply',)),'apply','independently admitted prospective same-bearer premise')
    admitted=(joined.history.record,*joined.history.exposures,joined.correspondence,binding)
    def read(**kw):
        return read_compound(s,joined,{'application':(('apply',),)},minimum=1,admitted=kw.pop('admitted',admitted),binding=kw.pop('binding',binding),finding=e.finding,slice_ref=e.slice_ref,entrance=kw.pop('entrance',ENTRY_PARENT),slot='test',seed=0,interventions=((),('provider',)),**kw)
    return N(read=read,admitted=admitted,binding=binding,joined=joined)


@pytest.mark.parametrize('entrance',[ENTRY_PARENT,ENTRY_NADIA])
def test_native_join_and_cold_replay(tmp_path,monkeypatch,entrance):
    e=native_fixture(tmp_path,monkeypatch); m=material_fixture(e)
    out=m.read(entrance=entrance)
    assert len(out.research.alternatives)==len(out.recipient.alternatives)==4
    active=next(x for x in out.recipient.alternatives if 'study' in x.prefix.occurred)
    assert active.provision.material.state=='FEASIBLE' and active.interventions[0].joint_material_capacity==(1,1)
    packets={p.ref:p for p,w in active.provision.entrances}
    assert len(packets)==2
    assert all(w.step['state']==HELD_WORLD_STATE and not w.step['cells'] for p,w in active.provision.entrances)
    assert {tuple(c['candidate_state'] for c in packets[g.packet_ref].material()['hypothetical_joint_configuration'])[-2:]:g.state for g in active.interventions[0].profiles}=={('0','0'):'IMPOSSIBLE',('1','1'):'ALL_COHORTS'}
    assert all(g.state=='JOINT_MATERIAL_BLOCKED' for h in out.recipient.alternatives for g in h.interventions[1].profiles)
    assert out.research.revisions is None and sum(c.reach is not None for c in out.courts)==2
    assert e.counts['workspace']==e.counts['read_s04']==1 and e.s.calls==0
    entries=tuple(PinnedEntrance(p,p.ref,0) for p in packets.values())
    replay=replay_provisions(e.s,e.finding,entries)
    assert tuple(p.ref for p,w in replay)==tuple(p.ref for p in packets.values())
    assert all(w.step['state']==HELD_WORLD_STATE and not w.step['cells'] for p,w in replay)
    assert e.counts['read_s04']==2 and e.s.calls==0
    with pytest.raises(Held,match='path or seed'):
        replay_provisions(e.s,e.finding,(replace(entries[0],seed=1),))
    with pytest.raises(Held,match='independent C6'):
        replay_provisions(e.s,e.finding,(replace(entries[0],expected_ref=entries[1].expected_ref),))


def test_native_opposed_record_and_disclosure(tmp_path,monkeypatch):
    e=native_fixture(tmp_path,monkeypatch,aligned=False); m=material_fixture(e,recorded=True)
    out=m.read()
    assert out.research.historical_support.conclusion=='IMPOSSIBLE' and len(out.research.revisions['revisions'])==2
    active,=out.recipient.alternatives
    assert active.provision.material.state=='FEASIBLE' and len(active.provision.entrances)==2
    assert all(g.state=='HISTORICAL_MODEL_IMPOSSIBLE' for g in active.interventions[0].profiles)
    assert all(c.reach is None for c in out.courts)
    builds=e.counts['read_s04']; hidden=m.read(min_disclosure_cell_n=3)
    assert e.counts['read_s04']==builds and not hidden.courts
    assert all(x.provision.withheld and not x.provision.entrances for x in hidden.recipient.alternatives)
    with pytest.raises(Held,match='unadmitted'):m.read(admitted=m.admitted[:-1])
    assert e.s.calls==0
