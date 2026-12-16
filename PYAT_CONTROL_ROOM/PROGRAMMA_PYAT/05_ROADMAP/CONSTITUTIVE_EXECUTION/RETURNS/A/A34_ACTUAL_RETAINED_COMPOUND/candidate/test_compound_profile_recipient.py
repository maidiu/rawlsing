"""Actual C26–30, Field, reach, challenge and D10 refine bodies via libz3.
Generated source workspace and C6 assembly boundaries, not retained I03.
"""
from dataclasses import replace
from fractions import Fraction as F
from collections import Counter
from itertools import product
from types import ModuleType, SimpleNamespace as N
import hashlib
import sys
import pytest
from mastra.field import Field,Activity,Record
from mastra.families import Basis,Bound,Event,match,Held
from mastra.participation import Correspondence,Participation
from mastra import recipient as r
from rawlsing_next.pre553_empirical_objects import ExactRef
from exposure import Exposure
from C26_INTERPENETRATION import Binding,Conjunction
from C30_JOINED_READER import assemble
from compound_profile_recipient import ProfileBinding
from joined_entrance import Prepared,read_profile


class Packet:
    def __init__(self,ref,m):self.ref,self.m=ref,m
    def material(self):return self.m


def fixture(monkeypatch, aligned=True,recorded=False):
    axes=tuple('XWAB')
    ref=tuple(ExactRef('TEST_TARGET',k,hashlib.sha256(k.encode()).hexdigest()) for k in 'xwab')
    counts=Counter()
    for a in ('0','1'):
        b=a if aligned else str(1-int(a))
        counts[('0','0',a,b)]=2
    rows=[(v,counts[v]) for v in product(('0',),('0',),('0','1'),('0','1'))]
    receipt=Packet('joint',{'complete_output_cells':[dict(output_states=list(v),raw_count=n) for v,n in rows]})
    finding=N(question=N(axes=axes),receipt=receipt)
    query=N(ref='q',target_refs=ref); calls=Counter()
    class Owner:
        def _question_root(self):return 'root'
        def _question_query(self,q):assert q=='q';return query
        def joint_workspace(self,q):assert q=='q';calls['workspace']+=1;return self
        def query_by_refs(self,out,given):
            calls['projection']+=1;c=Counter()
            for row,n in rows:
                if all(row[ref.index(k)]==v for k,v in given.items()):
                    c[tuple(row[ref.index(k)] for k in out)]+=n
            total=sum(c.values())
            ordered=tuple(sorted(given.items(),key=lambda item:item[0].key))
            return Packet((tuple(out),ordered),dict(state='OBSERVED_FULL_CASE_SUPPORT' if total else 'NO_OBSERVED_PREFIX',raw_selected_full_case_n=total,complete_output_cells=[dict(output_states=list(v),raw_count=n) for v,n in c.items()]))
        def read_s04(self,q,conditioner_index):return N(first_consumer=N(execution='generated',knowledge=N(ref='k')))
    class Study:
        basis=Basis('generated','period','raw','same members',('four',4))
        positions=axes[:2];refs=dict(zip(axes,ref));meanings={k:'meaning '+k for k in axes}
        findings=(finding,);cold=Owner();acquired=();calls=0;revision=0
        def _roles(self,a):assert a and len(set(a))==len(a) and set(a)<=self.refs.keys()
        def _live(self,q):assert q is finding.question
        def _read(self,a):assert a==axes;return dict(answer=receipt,selected_product_root='root',selected_query_ref='q')
        def evidence(self):
            calls['evidence']+=1
            domains={a:tuple(sorted({r.canonical_json(v[i]) for v,n in rows})) for i,a in enumerate(axes)}
            bs=tuple(Bound(self.basis,'generated-'+str(self.revision),match(**dict(zip(axes,map(r.canonical_json,v)))),F(n,4),F(n,4)) for v,n in rows)
            return self.basis,domains,bs
    s=Study()
    monkeypatch.setattr(r,'SOURCEFREE_ASSERTION','generated',raising=False)
    monkeypatch.setattr(r,'DHIKRComparisonRequest',lambda **kw:kw,raising=False)
    monkeypatch.setattr(r,'build_empirical_field_forge_v3_handoff',lambda **kw:N(first_consumer=N(knowledge=N(ref='k')),envelope=Packet('env',{'min_branch_n':2}),external_pin='pin'),raising=False)
    def path(**kw):calls['path']+=1;return tuple(kw['starting_conditions'].values())
    def c6(**kw):
        calls['assembly']+=1;v=kw['path'];n=dict(rows)[v]
        return Packet((kw['entrance'],v),dict(entrance=kw['entrance'],scenario_slot_not_actor_id=kw['slot'].strip(),min_disclosure_cell_n=kw['min_disclosure_cell_n'],conditioned_raw_n_if_disclosable=n,source_states_conditioning=[dict(axis=i,exact_state=x) for i,x in enumerate(v)],whole_case_state='SOURCEFREE_CELL_PROPOSAL_ONLY__NO_PERSON',hypothetical_joint_configuration=[dict(source_dimension=i,target_ref=k.as_dict(),candidate_state=x) for i,(k,x) in enumerate(zip(ref,v))],original_selected_cell_n_if_disclosable=n,original_data_usable=False,world_or_actor_issuer=None,actor_state_transition=None))
    monkeypatch.setattr(r,'run_v3_sourcefree_context_path',path,raising=False)
    monkeypatch.setattr(r,'assemble_c6_contextual_entrance',c6,raising=False)
    seam=ModuleType('rawlsing_next.pre553_c6_seam_contextual_entrances');seam.ENTRY_PARENT='parent';seam.ENTRY_NADIA='nadia';seam.HELD_WORLD_STATE='held';seam.as_nonissuing_world_conditioned_prefix=lambda **kw:N(step={'state':'held','cells':[]})
    monkeypatch.setitem(sys.modules,'rawlsing_next',ModuleType('rawlsing_next'));monkeypatch.setitem(sys.modules,seam.__name__,seam)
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
    # Prospective activity has an explicit, nondiscriminating bearer link;
    # the C6-specific constraint is not inferred from that activity.
    link=Participation('claim','p',Event(('A',),frozenset((r.canonical_json(v),) for v in ('0','1'))),'explicit future bearer')
    m,n=model(a,'training','p','A',(link,)),model(b,'course','person','B')
    joined=assemble(s,(a,b),p,((rec,(ex,)),(q,(ey,))),(m,n),admitted=(p,x,y,rec,q,ex,ey,m,n))
    binding=ProfileBinding(r.Situated('p',joined.field.scope,'q','explicit generated source link',('0','0'),('apply',)),'apply','independently admitted prospective same-bearer premise')
    admitted=(joined.history.record,*joined.history.exposures,joined.correspondence,binding)
    def read(**kw):
        return read_profile(s,finding,Prepared(joined),kw.pop('binding',binding),{'application':(('apply',),)},minimum=1,admitted=kw.pop('admitted',admitted),slice_ref=(ref[2:],((ref[1],'0'),(ref[0],'0'))),entrance=kw.pop('entrance','parent'),slot='test',seed=0,interventions=((),('provider',)),**kw)
    return N(s=s,joined=joined,read=read,admitted=admitted,binding=binding,calls=calls)


def test_joined_recipient_distinguishes_profile_from_material(monkeypatch):
    e=fixture(monkeypatch)
    count=[];original=e.joined.field.prefixes
    monkeypatch.setattr(e.joined.field,'prefixes',lambda *a,**k:(count.append(1),original(*a,**k))[1])
    out=e.read();assert len(count)==1 and len(out.research.alternatives)==len(out.recipient.alternatives)==4
    assert e.calls['workspace']==1 and e.calls['projection']==2 and e.calls['assembly']==2
    active=next(x for x in out.recipient.alternatives if 'study' in x.prefix.occurred)
    assert active.provision.material.state=='FEASIBLE' and len(active.provision.entrances)==2
    assert active.interventions[0].joint_material_capacity==(1,1)
    assert {g.packet_ref[1][-2:]:g.state for g in active.interventions[0].profiles}=={('0','0'):'IMPOSSIBLE',('1','1'):'ALL_COHORTS'}
    assert all(g.state=='JOINT_MATERIAL_BLOCKED' for h in out.recipient.alternatives for g in h.interventions[1].profiles)
    assert sum(c.reach is not None for c in out.courts)==2
    assert out.research.revisions is None
    assert not hasattr(out.recipient,'research') and not hasattr(active,'received')
    print('joined histories',len(out.recipient.alternatives),'actual profile reach',sum(c.reach is not None for c in out.courts),'C6 assemblies',e.calls['assembly'])


def test_recorded_counterevidence_preserves_disclosed_profiles_and_revision(monkeypatch):
    e=fixture(monkeypatch,aligned=False,recorded=True);out=e.read()
    assert out.research.historical_support.conclusion=='IMPOSSIBLE'
    assert len(out.research.revisions['revisions'])==2
    active,=out.recipient.alternatives
    assert len(active.provision.entrances)==2 and active.provision.material.state=='FEASIBLE'
    assert all(g.state=='HISTORICAL_MODEL_IMPOSSIBLE' for g in active.interventions[0].profiles)
    assert all(c.reach is None for c in out.courts)


def test_admission_disclosure_and_mutation_guards(monkeypatch):
    e=fixture(monkeypatch)
    with pytest.raises(Held,match='unadmitted'):e.read(admitted=e.admitted[:-1])
    with pytest.raises(Held,match='unadmitted'):e.read(binding=replace(e.binding,activity='study'))
    assert e.calls['workspace']==0
    hidden=e.read(min_disclosure_cell_n=3)
    assert all(x.provision.withheld and not x.provision.entrances for x in hidden.recipient.alternatives)
    assert not hidden.courts
    old=r.assemble_c6_contextual_entrance
    def changed(**kw):e.s.revision+=1;return old(**kw)
    monkeypatch.setattr(r,'assemble_c6_contextual_entrance',changed)
    with pytest.raises(Held,match='retained family or interpretation changed'):e.read()


def test_B26_packet_budget_and_conditioning_conserved(monkeypatch):
    e=fixture(monkeypatch)
    with pytest.raises(Held,match='packet budget'):
        e.read(packet_budget=1)
    assert e.calls['assembly']==0
    original=r.assemble_c6_contextual_entrance
    def changed(**kw):
        p=original(**kw)
        p.m['source_states_conditioning'][0]['exact_state']='forged'
        return p
    monkeypatch.setattr(r,'assemble_c6_contextual_entrance',changed)
    with pytest.raises(Held,match='entrance or conditioning'):
        e.read()
