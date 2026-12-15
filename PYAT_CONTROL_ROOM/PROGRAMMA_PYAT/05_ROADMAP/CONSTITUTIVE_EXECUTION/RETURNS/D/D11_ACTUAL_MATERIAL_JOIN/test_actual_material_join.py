"""D10 court: actual Field/refine bodies and libz3, generated source/C6 boundaries."""
from types import SimpleNamespace as N, ModuleType
from collections import Counter
from dataclasses import replace
from fractions import Fraction
import sys
import pytest
import z3
from mastra.field import Activity, Field, Record
from mastra.families import Held
from mastra import recipient as r
from exposure import Exposure
from history_recipient import read_history, read_historical_provisions


class Packet:
    def __init__(self,ref,m): self.ref,self.m=ref,m
    def material(self): return self.m


@pytest.fixture
def court(monkeypatch):
    # Entirely generated count fixture; NOT retained I03/S04 data or real source refs.
    axes=tuple('abcd'); rows=[(('0','0','0','0'),2),(('0','0','1','1'),1),(('0','0','0','1'),0)]
    raw=[dict(output_states=list(v),raw_count=n) for v,n in rows]
    receipt=Packet('joint',{'complete_output_cells':raw})
    q=N(ref='q',target_refs=axes)
    finding=N(question=N(axes=axes),receipt=receipt)
    calls=Counter()
    class Owner:
        def _question_root(self): return 'root'
        def _question_query(self,ref): assert ref=='q';return q
        def joint_workspace(self,ref): assert ref=='q';calls['workspace']+=1;return self
        def query_by_refs(self,out,given):
            calls['projection']+=1
            cells=Counter()
            for row,n in rows:
                if all(row[axes.index(k)]==v for k,v in given.items()):
                    cells[tuple(row[axes.index(k)] for k in out)]+=n
            total=sum(cells.values())
            return Packet((tuple(out),tuple(sorted(given.items()))),dict(
                state='OBSERVED_FULL_CASE_SUPPORT' if total else 'NO_OBSERVED_PREFIX',
                raw_selected_full_case_n=total,
                complete_output_cells=[dict(output_states=list(v),raw_count=n) for v,n in cells.items()]))
        def read_s04(self,ref,conditioner_index):
            assert (ref,conditioner_index)==('q',0)
            return N(first_consumer=N(execution='generated',knowledge=N(ref='k')))
    class Study:
        positions=('a','b');refs=dict(zip(axes,axes));findings=(finding,)
        cold=Owner();acquired=();calls=0;revision=0
        def _live(self,q): assert q is finding.question;calls['live']+=1
        def _read(self,a):
            assert a==axes;calls['read']+=1
            return dict(answer=receipt,selected_product_root='root',selected_query_ref='q')
        def evidence(self):
            calls['evidence']+=1
            return 'generated',{'revision':(self.revision,)},tuple(rows)
    s=Study()
    monkeypatch.setattr(r,'SOURCEFREE_ASSERTION','generated',raising=False)
    monkeypatch.setattr(r,'DHIKRComparisonRequest',lambda **kw:kw,raising=False)
    monkeypatch.setattr(r,'build_empirical_field_forge_v3_handoff',lambda **kw:N(
        first_consumer=N(knowledge=N(ref='k')),envelope=Packet('env',{'min_branch_n':2}),external_pin='pin'),raising=False)
    def path(**kw): calls['path']+=1;return tuple(kw['starting_conditions'].values())
    def assemble(**kw):
        calls['assembly']+=1;v=kw['path'];n=dict(rows)[v]
        return Packet((kw['entrance'],v),dict(whole_case_state='SOURCEFREE_CELL_PROPOSAL_ONLY__NO_PERSON',
            hypothetical_joint_configuration=[dict(candidate_state=x) for x in v],
            original_selected_cell_n_if_disclosable=n,original_data_usable=False,
            world_or_actor_issuer=None,actor_state_transition=None))
    monkeypatch.setattr(r,'run_v3_sourcefree_context_path',path,raising=False)
    monkeypatch.setattr(r,'assemble_c6_contextual_entrance',assemble,raising=False)
    seam=ModuleType('rawlsing_next.pre553_c6_seam_contextual_entrances')
    seam.ENTRY_PARENT='parent';seam.ENTRY_NADIA='nadia';seam.HELD_WORLD_STATE='held'
    seam.as_nonissuing_world_conditioned_prefix=lambda **kw:N(step={'state':'held','cells':[]})
    monkeypatch.setitem(sys.modules,'rawlsing_next',ModuleType('rawlsing_next'))
    monkeypatch.setitem(sys.modules,seam.__name__,seam)
    # Same stock and exposure after two different historical choices; an old
    # exclusive agreement blocks a later opportunity without changing stocks.
    field=Field('site','edition',1,{'cash':1},(
        Activity('training',0,('role',),'generated training'),
        Activity('old_agreement',0,('role',),'generated prior agreement'),
        Activity('work',1,('role',),'generated work rule',uses={'cash':1},
                 burdens={'role':2},veto=('controller',),excludes=('old_agreement',))),
        committed=('training',))
    record=Record(field.scope,0,(('training',True),),'generated record')
    claim=Exposure(field.scope,'training_exposure','role',(('training',),),'generated warrant')
    req=r.Situated('role',field.scope,'q','generated explicit link',('0','0'),('work',))
    args=(s,finding,field,record,(claim,),req)
    kwargs=dict(admitted=(record,claim),slice_ref=(('c','d'),(('a','0'),('b','0'))))
    def read(**extra):return read_historical_provisions(*args,**kwargs,entrance='parent',slot='test',seed=0,**extra)
    def research(**extra):return read_history(*args,**kwargs,**extra)
    return N(s=s,calls=calls,read=read,research=research,field=field,rows=rows)


def test_real_field_and_refine_preserve_material_histories(court):
    e=court; result=e.read(); a,b=result.alternatives
    assert a.prefix.remaining==b.prefix.remaining and a.exposure==b.exposure==('training_exposure',)
    assert a.prefix.occurred!=b.prefix.occurred and a.scope!=b.scope
    assert a.provision.material.state=='FEASIBLE' and b.provision.material.state=='BLOCKED_IN_MODEL'
    assert a.provision.material.exhaustive and b.provision.material.exhaustive
    assert a.provision.material.routes[0].burdens=={'role':2}
    assert a.provision.material.cuts==(frozenset({'controller'}),)
    assert a.provision.entrances==b.provision.entrances and a.provision.withheld and b.provision.withheld
    assert e.calls['evidence']==2 and e.calls['workspace']==1 and e.calls['projection']==2
    assert e.calls['assembly']==1 and e.calls['path']==1
    assert not hasattr(result,'empirical') and not hasattr(result,'events')
    assert not hasattr(a.provision,'source_full_case_law')
    print('real field:',a.provision.material.state,b.provision.material.state,'same stocks',a.prefix.remaining,'counts',dict(e.calls),'Z3',z3.version().decode())


def test_real_field_withdrawal_budget_and_batch_parity(court):
    e=court
    withdrawn=e.read(withdrawn=('controller',))
    assert all(a.provision.material.state=='BLOCKED_IN_MODEL' for a in withdrawn.alternatives)
    assert all(a.provision.entrances for a in withdrawn.alternatives)
    direct=e.research(batch=False);shared=e.research(batch=True)
    assert direct==shared
    assert direct.empirical[-1]==((('0','0'),Fraction(2,3)),(('1','1'),Fraction(1,3)))
    before=e.calls['workspace']
    with pytest.raises(Held,match='incomplete history expansion'):e.read(budget=1)
    assert e.calls['workspace']==before


def test_real_refine_guard_and_source_drift(court,monkeypatch):
    e=court;old=r.assemble_c6_contextual_entrance
    def changed(**kw): e.s.revision+=1;return old(**kw)
    monkeypatch.setattr(r,'assemble_c6_contextual_entrance',changed)
    with pytest.raises(Held,match='retained evidence changed'):e.read()
    assert e.calls['evidence']==2
